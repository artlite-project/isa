---
title: Vector load with upshift (memory to accumulator)
mnemonics: [vlda.ups.2x, vlda.ups.4x, vlda.2d.ups.2x, vlda.2d.ups.4x, vlda.3d.ups.2x, vlda.3d.ups.4x]
defs: ["VLDA_(2D_|3D_)?UPS_.*"]
summary: Loads 32 or 64 bytes and puts every lane, shifted left, into an accumulator lane of twice (2x) or four times (4x) its width.
group: Vector loads
control: {crUPSMode: "accumulator lanes of 32 bits (0) or 64 bits (1)", crSat: "wrap (0) or saturate (1, 2, 3) a value that does not fit", upsSign0: "the memory lanes are signed (1) or unsigned (0), for the forms that name upssign0", upsSign1: "the same, for the forms that name upssign1"}
status: {srUPS_of: "set when a shifted value does not fit its accumulator lane, with any crSat; sticky"}
api: ["aie::load_v", "aie::accum::from_vector", "sups", "lups", "__builtin_aie2p_acc32_v16_I256_ups", "__builtin_aie2p_acc64_v32_I512_ups"]
see_also: [vups, vst-srs, vld, vld-2d-3d]
---
## Description

A vector load and a `vups` in one instruction: the bytes come from memory, the accumulator gets what `vups` with the same
`s` register and the same control state would make of them. No vector register is written. Memory, flags and the accumulator are afterwards those of
the load followed by `vups`. Only the time differs.

| memory | destination | `2x`, `crUPSMode` 0 | `2x`, `crUPSMode` 1 | `4x`, `crUPSMode` 0 | `4x`, `crUPSMode` 1 |
|---|---|---|---|---|---|
| 32 bytes | `bm` (512 bits) | 16 x 16 bits to acc32 | 8 x 32 bits to acc64 | | |
| 64 bytes | `cm` (1024) | 32 x 16 bits to acc32 | 16 x 32 bits to acc64 | | |
| 32 bytes | `cm` (1024) | | | 32 x 8 bits to acc32 | 16 x 16 bits to acc64 |
| 64 bytes | `dm` (2048) | | | 64 x 8 bits to acc32 | 32 x 16 bits to acc64 |

Addressing is that of the plain vector loads: `[ptr, dj]`, `[ptr, #imm]`, `[ptr], mod`, `[ptr], #imm`
([vld](vld.md)), and the 2D and 3D post-modify forms ([vld-2d-3d](vld-2d-3d.md)). There is no `[sp, #imm]` form.
`#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    data = load(address, size)
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vlda.2d, vlda.3d

    A = 64 if crUPSMode else 32                  # accumulator lane
    n = A // 2 (2x) or A // 4 (4x)               # memory lane
    s = su & 63
    is_signed = upsSign<k>                       # k: 0 or 1, as the form names it
    top, bottom = 2**(A-1) - 1, -2**(A-1)
    for each lane: v = signed(data[i], n) if is_signed else unsigned(data[i], n)
        t = v * 2**s                             # exact
        if v != 0 and (s >= A - 1 or not bottom <= t <= top):
            srUPS_of = 1
            if crSat != 0: t = top if v > 0 else bottom
        dst[i] = t mod 2**A

## Control and status

As in [vups](vups.md): `crSat` 1, 2 and 3 are the same, an unsigned lane clamps to the signed maximum, and `srUPS_of` is one
sticky bit for all lanes, set with every `crSat`. `crRnd` and `crSRSMode` have no effect. A value that does not fit also raises core event 49
(ups overflow), which no mask register holds back ([events](../core/events.md#events-of-the-flags)).

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer loads the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.
- The width of the access, not of the register, sets the alignment: a `4x` load into `cm` (128 bytes) reads 32 bytes, the `2x`
  load into the same register 64.
- A lane of -1 shifted by `A - 1` sets `srUPS_of` although its result `-2**(A-1)` is exact, as in `vups`.

## Timing

Only the address is read at the start. The shift, `crSat` and the sign register are read when the data has arrived, in cycle 7,
and `crUPSMode` in cycle 8. So a `mov` into the `s` register, `crSat` or the sign register issued up to 5 bundles *after* the
load still applies to it, and one into `crUPSMode` up to 6 bundles after it: a mode may be set later than the load, and code that
restores one has to wait for that long.

`srUPS_of` is raised together with the result and can be read 9 bundles after the load. A `mov` that clears it has to be issued
at least 8 bundles after the load; after an earlier one the load's flag still arrives.

**A `vups` issued 6 bundles after the load spoils it**: both use one conversion unit in the same cycle. The `vups` is right. The unit works with the
factor, the shift and the sign of the `vups`, on two halves of input:

- The lower half is the data of the `vups`. The upper half is too if the source of the `vups` has 64 bytes; else it is the data of the load.
- The load's register takes the unit's outputs at its usual places: a `2x` load the first output of each half, a `4x` load both outputs of each
  half, of which the second is 0 when the `vups` is a `2x` form.
- `srUPS_of` shows the overflow of the `vups` only. When a `4x` load of 32 bytes meets a `2x` `vups` of 64 bytes, it shows only that of the lower
  half of the `vups` ([hazards](../core/hazards.md#conversion-units)).

The cycles of all operands are those of llvm-aie's TableGen.

## Notes

- Peano forms this instruction from a load and the intrinsic of a `vups`; there is no intrinsic for the pair.
- Against `vlda` followed by `vups`, the one instruction saves the vector register, the `mv` slot and one cycle: the accumulator can be
  read 9 cycles after the load, instead of 10.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vlda-ups.svg)

### `vlda.2d.ups.2x`, `vlda.2d.ups.4x`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.2d.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_2D_UPS_2x_dmw_lda_ups_w2b_upsSign0` | `ptr[2:0] mod[2:0] 100 dst[4:0] su[1:0] 0001` |
| `vlda.2d.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_2D_UPS_2x_dmw_lda_ups_w2b_upsSign1` | `ptr[2:0] mod[2:0] 100 dst[4:0] su[1:0] 1001` |
| `vlda.2d.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_2D_UPS_2x_dmx_lda_ups_x2c_upsSign0` | `ptr[2:0] mod[2:0] 100 dst[3:0] su[1:0] 00110` |
| `vlda.2d.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_2D_UPS_2x_dmx_lda_ups_x2c_upsSign1` | `ptr[2:0] mod[2:0] 100 dst[3:0] su[1:0] 10110` |
| `vlda.2d.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_2D_UPS_4x_dmw_lda_ups_w2c_upsSign0` | `ptr[2:0] mod[2:0] 100 dst[3:0] su[1:0] 01010` |
| `vlda.2d.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_2D_UPS_4x_dmw_lda_ups_w2c_upsSign1` | `ptr[2:0] mod[2:0] 100 dst[3:0] su[1:0] 11010` |
| `vlda.2d.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_2D_UPS_4x_dmx_lda_ups_x2d_upsSign0` | `ptr[2:0] mod[2:0] 100 dst[2:0] su[1:0] 011110` |
| `vlda.2d.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_2D_UPS_4x_dmx_lda_ups_x2d_upsSign1` | `ptr[2:0] mod[2:0] 100 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.3d.ups.2x`, `vlda.3d.ups.4x`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.3d.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_3D_UPS_2x_dmw_lda_ups_w2b_upsSign0` | `ptr[2:0] x mod[1:0] 110 dst[4:0] su[1:0] 0001` |
| `vlda.3d.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_3D_UPS_2x_dmw_lda_ups_w2b_upsSign1` | `ptr[2:0] x mod[1:0] 110 dst[4:0] su[1:0] 1001` |
| `vlda.3d.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_3D_UPS_2x_dmx_lda_ups_x2c_upsSign0` | `ptr[2:0] x mod[1:0] 110 dst[3:0] su[1:0] 00110` |
| `vlda.3d.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_3D_UPS_2x_dmx_lda_ups_x2c_upsSign1` | `ptr[2:0] x mod[1:0] 110 dst[3:0] su[1:0] 10110` |
| `vlda.3d.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_3D_UPS_4x_dmw_lda_ups_w2c_upsSign0` | `ptr[2:0] x mod[1:0] 110 dst[3:0] su[1:0] 01010` |
| `vlda.3d.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_3D_UPS_4x_dmw_lda_ups_w2c_upsSign1` | `ptr[2:0] x mod[1:0] 110 dst[3:0] su[1:0] 11010` |
| `vlda.3d.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_3D_UPS_4x_dmx_lda_ups_x2d_upsSign0` | `ptr[2:0] x mod[1:0] 110 dst[2:0] su[1:0] 011110` |
| `vlda.3d.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_3D_UPS_4x_dmx_lda_ups_x2d_upsSign1` | `ptr[2:0] x mod[1:0] 110 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.ups.2x`, `vlda.ups.4x` `dst, su, upssign, [ptr, imm]`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.ups.2x $dst, $su, upssign0, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign0` | `ptr[2:0] imm[3:0] 01 dst[4:0] su[1:0] 0001` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign1` | `ptr[2:0] imm[3:0] 01 dst[4:0] su[1:0] 1001` |
| `vlda.ups.2x $dst, $su, upssign0, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign0` | `ptr[2:0] imm[3:0] 01 dst[3:0] su[1:0] 00110` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign1` | `ptr[2:0] imm[3:0] 01 dst[3:0] su[1:0] 10110` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign0` | `ptr[2:0] imm[3:0] 01 dst[3:0] su[1:0] 01010` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign1` | `ptr[2:0] imm[3:0] 01 dst[3:0] su[1:0] 11010` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr, #$imm]` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign0` | `ptr[2:0] imm[3:0] 01 dst[2:0] su[1:0] 011110` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr, #$imm]` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign1` | `ptr[2:0] imm[3:0] 01 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.ups.2x`, `vlda.ups.4x` `dst, su, upssign, [ptr, dj]`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.ups.2x $dst, $su, upssign0, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign0` | `ptr[2:0] dj[2:0] 000 dst[4:0] su[1:0] 0001` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign1` | `ptr[2:0] dj[2:0] 000 dst[4:0] su[1:0] 1001` |
| `vlda.ups.2x $dst, $su, upssign0, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign0` | `ptr[2:0] dj[2:0] 000 dst[3:0] su[1:0] 00110` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign1` | `ptr[2:0] dj[2:0] 000 dst[3:0] su[1:0] 10110` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign0` | `ptr[2:0] dj[2:0] 000 dst[3:0] su[1:0] 01010` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign1` | `ptr[2:0] dj[2:0] 000 dst[3:0] su[1:0] 11010` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr, $dj]` | `dm0`-`dm4` | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign0` | `ptr[2:0] dj[2:0] 000 dst[2:0] su[1:0] 011110` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr, $dj]` | `dm0`-`dm4` | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign1` | `ptr[2:0] dj[2:0] 000 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.ups.2x`, `vlda.ups.4x` `dst, su, upssign, [ptr], imm`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.ups.2x $dst, $su, upssign0, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign0` | `ptr[2:0] imm[3:0] 11 dst[4:0] su[1:0] 0001` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign1` | `ptr[2:0] imm[3:0] 11 dst[4:0] su[1:0] 1001` |
| `vlda.ups.2x $dst, $su, upssign0, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign0` | `ptr[2:0] imm[3:0] 11 dst[3:0] su[1:0] 00110` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign1` | `ptr[2:0] imm[3:0] 11 dst[3:0] su[1:0] 10110` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign0` | `ptr[2:0] imm[3:0] 11 dst[3:0] su[1:0] 01010` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign1` | `ptr[2:0] imm[3:0] 11 dst[3:0] su[1:0] 11010` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr], #$imm` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign0` | `ptr[2:0] imm[3:0] 11 dst[2:0] su[1:0] 011110` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr], #$imm` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign1` | `ptr[2:0] imm[3:0] 11 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.ups.2x`, `vlda.ups.4x` `dst, su, upssign, [ptr], mod`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign0` | `ptr[2:0] mod[2:0] 010 dst[4:0] su[1:0] 0001` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign1` | `ptr[2:0] mod[2:0] 010 dst[4:0] su[1:0] 1001` |
| `vlda.ups.2x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign0` | `ptr[2:0] mod[2:0] 010 dst[3:0] su[1:0] 00110` |
| `vlda.ups.2x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign1` | `ptr[2:0] mod[2:0] 010 dst[3:0] su[1:0] 10110` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign0` | `ptr[2:0] mod[2:0] 010 dst[3:0] su[1:0] 01010` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign1` | `ptr[2:0] mod[2:0] 010 dst[3:0] su[1:0] 11010` |
| `vlda.ups.4x $dst, $su, upssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign0` | `ptr[2:0] mod[2:0] 010 dst[2:0] su[1:0] 011110` |
| `vlda.ups.4x $dst, $su, upssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign1` | `ptr[2:0] mod[2:0] 010 dst[2:0] su[1:0] 111110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 9 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `su` | read | `s0`-`s3` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `crSat` | read | always | 7 |
| `crUPSMode` | read | always | 8 |
| `upssign0` or `upssign1` | read | always | 7 |
| `srUPS_of` | bits are set, none is cleared | always | 9 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### Conflicts

Of `vlda.2d*`, `vlda.3d*` and the forms `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign0`, `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign1`, `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign0`, `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign1`, `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign0`, `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign1`, `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign0`, `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign1`, `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign0`, `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign1`, `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign0`, `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign1`, `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign0`, `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign1`, `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign0`, `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign1` of `vlda.ups.2x`, `vlda.ups.4x`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 2 cycles later | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | this one |
| 6 cycles later | `vups*` | this one |
| 7 cycles later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

Of the forms `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign0`, `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign1`, `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign0`, `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign1`, `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign0`, `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign1`, `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign0`, `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign1`, `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign0`, `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign1`, `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign0`, `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign1`, `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign0`, `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign1`, `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign0`, `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign1` of `vlda.ups.2x`, `vlda.ups.4x`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 2 cycles later | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | this one |
| 6 cycles later | `vups*` | this one |
| 7 cycles later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

<!-- end table -->
