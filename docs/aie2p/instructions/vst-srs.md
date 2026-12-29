---
title: Vector store with shift, round and saturate (accumulator to memory)
mnemonics: [vst.srs.2x, vst.srs.4x, vst.2d.srs.2x, vst.2d.srs.4x, vst.3d.srs.2x, vst.3d.srs.4x]
defs: ["VST_(2D_|3D_)?SRS_.*"]
summary: Shifts every accumulator lane right, rounds it, narrows it to half (2x) or a quarter (4x) of its width and stores the 32 or 64 bytes.
group: Vector stores
control: {crSRSMode: "accumulator lanes of 32 bits (0) or 64 bits (1)", crRnd: "the rounding mode", crSat: "wrap (0), saturate (1) or saturate to the symmetric range (2, 3)", srsSign0: "signed (1) or unsigned (0) result, for the forms that name srssign0", srsSign1: "the same, for the forms that name srssign1"}
status: {srSRS_of: "set when a lane's value does not fit the result, with any crSat; sticky"}
api: ["aie::store_v", "accum.to_vector<T>(shift)", "lsrs", "ssrs", "ussrs", "__builtin_aie2p_I256_v16_acc32_srs", "__builtin_aie2p_I512_v32_acc64_srs"]
see_also: [vsrs, vlda-ups, vst, vst-2d-3d]
---
## Description

A `vsrs` and a vector store in one instruction: memory gets what `vsrs` with the same `s` register and the same control
state would give, in every control state. No vector register is written. Only the time differs.

| source | memory | `2x`, `crSRSMode` 0 | `2x`, `crSRSMode` 1 | `4x`, `crSRSMode` 0 | `4x`, `crSRSMode` 1 |
|---|---|---|---|---|---|
| `bm` (512 bits) | 32 bytes | 16 x acc32 to 16 bits | 8 x acc64 to 32 bits | | |
| `cm` (1024) | 64 bytes | 32 x acc32 to 16 bits | 16 x acc64 to 32 bits | | |
| `cm` (1024) | 32 bytes | | | 32 x acc32 to 8 bits | 16 x acc64 to 16 bits |
| `dm` (2048) | 64 bytes | | | 64 x acc32 to 8 bits | 32 x acc64 to 16 bits |

Addressing is that of the plain vector stores: `[ptr, dj]`, `[ptr, #imm]`, `[ptr], mod`, `[ptr], #imm`
([vst](vst.md)), and the 2D and 3D post-modify forms ([vst-2d-3d](vst-2d-3d.md)). There is no `[sp, #imm]` form.
`#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    A = 64 if crSRSMode else 32                  # accumulator lane
    n = A // 2 (2x) or A // 4 (4x)               # memory lane
    s = su & 63
    amount = s if s < 60 else s - 64             # -4..59; negative shifts left
    is_signed = srsSign<k>                       # k: 0 or 1, as the form names it
    hi = 2**(n-1) - 1 if is_signed else 2**n - 1
    lo = -2**(n-1) + (1 if crSat >= 2 else 0) if is_signed else 0
    for each lane: a = signed(src[i], A)
        if amount >= 0:  r = round(a, amount, crRnd);  f = floor(a / 2**amount)
        else:            r = f = a * 2**-amount  # exact, not truncated to A bits
        if r > hi or f < lo:  srSRS_of = 1
        if crSat != 0:        r = min(max(r, lo), hi)
        data[i] = r mod 2**n
    store(address, data)                         # size bytes
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vst.2d, vst.3d

    def round(a, k, rnd):                        # a / 2**k; the modes by name: vsrs
        q = floor(a / 2**k);  rest = a - q * 2**k
        if rest == 0: return q
        half = 2**(k-1)
        if rnd >= 8 and rest != half:  return q + (rest > half)
        up = [False, True, a < 0, a >= 0, q odd, q even, q odd, q even][rnd & 7]
        return q + up

## Control and status

As in [vsrs](vsrs.md), with the 16 modes of [rounding](../core/arithmetic.md#rounding): `crSat` 2 and 3 exclude the most negative value, and `srSRS_of`
compares the rounded value with the upper end of the range and the value before rounding with the lower end, with every
`crSat`. One lane out of range is enough, and only a write to `srSRS_of` clears it. A value that does not fit also raises core event 48 (srs
overflow), which no mask register holds back ([events](../core/events.md#events-of-the-flags)).

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer writes the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.

## Timing

The source, the shift and the control registers are read in the first cycle, as by `vsrs`: a `mov` that changes a mode for the
next instruction can share the store's bundle. `srSRS_of` can be read 4 bundles after the store, and a `mov` into it from 3
bundles after it on replaces the flag. The cycles of all operands are those of llvm-aie's TableGen.

The data reaches memory later than that of a plain `vst`: the address passes the late address stage in cycle 4 and the store writes in cycle 7
([order](../core/memory.md#order-of-loads-and-stores), [stores that meet](../core/memory.md#stores-that-meet-in-the-store-pipeline)).

- A load or store of the same bytes has to be issued at least 3 bundles later. A plain store issued in the next bundle lands first, so that the
  older data, that of the `vst.srs`, stays.
- **It is lost, whatever the addresses**, when a plain store (`st`, `vst`, `vst.pack`, `vst.conv`) is issued exactly 2 bundles after it, or a
  `vst.push` or `vst.flush` 1 bundle after it: they write in the same cycle.
- A `vst.srs` issued 4 bundles after an `st.s8` or `st.s16` is lost too, whatever the addresses, and the word of the part-word store lands at its
  address. To the same word it is in order from 5 bundles on ([st-part](st-part.md)).
- One issued 2 or 3 bundles behind an `acq` reaches memory after the wait for the lock, one issued 1 bundle behind it before
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).
- **One in the third or fourth bundle behind `done` is lost** ([done](../core/control-flow.md#ending-a-program-done)).

## Notes

- Peano forms this instruction from the intrinsic of a `vsrs` and a store of its result, if no control register write between
  them forbids it.
- `vsrs` and the stores share the `st` slot. A `vsrs` followed by a `vst` takes this slot in two bundles and a vector register, and its data can be
  loaded 5 cycles after the `vsrs` instead of 3.
- A block floating point conversion issued one bundle before it does not disturb it, although both read `crRnd` in the same cycle and llvm-aie's
  TableGen therefore forbids the pair.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-srs.svg)

### `vst.2d.srs.2x`, `vst.2d.srs.4x`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.2d.srs.2x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_2D_SRS_2x_dm_sts_srs_cm_srsSign0` | `ptr[2:0] mod[2:0] 100 src[3:0] 1 su[1:0] 0000` |
| `vst.2d.srs.2x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_2D_SRS_2x_dm_sts_srs_cm_srsSign1` | `ptr[2:0] mod[2:0] 100 src[3:0] 1 su[1:0] 1000` |
| `vst.2d.srs.2x $src, $su, srssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_2D_SRS_2x_dmw_sts_srs_bm_srsSign0` | `ptr[2:0] mod[2:0] 100 src[4:0] su[1:0] 0001` |
| `vst.2d.srs.2x $src, $su, srssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_2D_SRS_2x_dmw_sts_srs_bm_srsSign1` | `ptr[2:0] mod[2:0] 100 src[4:0] su[1:0] 1001` |
| `vst.2d.srs.4x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_2D_SRS_4x_dm_sts_srs_cm_srsSign0` | `ptr[2:0] mod[2:0] 100 src[3:0] 0 su[1:0] 0000` |
| `vst.2d.srs.4x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_2D_SRS_4x_dm_sts_srs_cm_srsSign1` | `ptr[2:0] mod[2:0] 100 src[3:0] 0 su[1:0] 1000` |
| `vst.2d.srs.4x $src, $su, srssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_2D_SRS_4x_dmx_sts_srs_dm_srsSign0` | `ptr[2:0] mod[2:0] 100 src[2:0] xx su[1:0] 0010` |
| `vst.2d.srs.4x $src, $su, srssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_2D_SRS_4x_dmx_sts_srs_dm_srsSign1` | `ptr[2:0] mod[2:0] 100 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.3d.srs.2x`, `vst.3d.srs.4x`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.3d.srs.2x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_3D_SRS_2x_dm_sts_srs_cm_srsSign0` | `ptr[2:0] x mod[1:0] 110 src[3:0] 1 su[1:0] 0000` |
| `vst.3d.srs.2x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_3D_SRS_2x_dm_sts_srs_cm_srsSign1` | `ptr[2:0] x mod[1:0] 110 src[3:0] 1 su[1:0] 1000` |
| `vst.3d.srs.2x $src, $su, srssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_3D_SRS_2x_dmw_sts_srs_bm_srsSign0` | `ptr[2:0] x mod[1:0] 110 src[4:0] su[1:0] 0001` |
| `vst.3d.srs.2x $src, $su, srssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_3D_SRS_2x_dmw_sts_srs_bm_srsSign1` | `ptr[2:0] x mod[1:0] 110 src[4:0] su[1:0] 1001` |
| `vst.3d.srs.4x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_3D_SRS_4x_dm_sts_srs_cm_srsSign0` | `ptr[2:0] x mod[1:0] 110 src[3:0] 0 su[1:0] 0000` |
| `vst.3d.srs.4x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_3D_SRS_4x_dm_sts_srs_cm_srsSign1` | `ptr[2:0] x mod[1:0] 110 src[3:0] 0 su[1:0] 1000` |
| `vst.3d.srs.4x $src, $su, srssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_3D_SRS_4x_dmx_sts_srs_dm_srsSign0` | `ptr[2:0] x mod[1:0] 110 src[2:0] xx su[1:0] 0010` |
| `vst.3d.srs.4x $src, $su, srssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_3D_SRS_4x_dmx_sts_srs_dm_srsSign1` | `ptr[2:0] x mod[1:0] 110 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.srs.2x`, `vst.srs.4x` `src, su, srssign, [ptr, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.srs.2x $src, $su, srssign0, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_2x_dm_sts_srs_cm_idx_imm_srsSign0` | `ptr[2:0] imm[3:0] 01 src[3:0] 1 su[1:0] 0000` |
| `vst.srs.2x $src, $su, srssign1, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_2x_dm_sts_srs_cm_idx_imm_srsSign1` | `ptr[2:0] imm[3:0] 01 src[3:0] 1 su[1:0] 1000` |
| `vst.srs.2x $src, $su, srssign0, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_2x_dmw_sts_srs_bm_idx_imm_srsSign0` | `ptr[2:0] imm[3:0] 01 src[4:0] su[1:0] 0001` |
| `vst.srs.2x $src, $su, srssign1, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_2x_dmw_sts_srs_bm_idx_imm_srsSign1` | `ptr[2:0] imm[3:0] 01 src[4:0] su[1:0] 1001` |
| `vst.srs.4x $src, $su, srssign0, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_4x_dm_sts_srs_cm_idx_imm_srsSign0` | `ptr[2:0] imm[3:0] 01 src[3:0] 0 su[1:0] 0000` |
| `vst.srs.4x $src, $su, srssign1, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_4x_dm_sts_srs_cm_idx_imm_srsSign1` | `ptr[2:0] imm[3:0] 01 src[3:0] 0 su[1:0] 1000` |
| `vst.srs.4x $src, $su, srssign0, [$ptr, #$imm]` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_4x_dmx_sts_srs_dm_idx_imm_srsSign0` | `ptr[2:0] imm[3:0] 01 src[2:0] xx su[1:0] 0010` |
| `vst.srs.4x $src, $su, srssign1, [$ptr, #$imm]` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_4x_dmx_sts_srs_dm_idx_imm_srsSign1` | `ptr[2:0] imm[3:0] 01 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.srs.2x`, `vst.srs.4x` `src, su, srssign, [ptr, dj]`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.srs.2x $src, $su, srssign0, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_SRS_2x_dm_sts_srs_cm_idx_srsSign0` | `ptr[2:0] dj[2:0] 000 src[3:0] 1 su[1:0] 0000` |
| `vst.srs.2x $src, $su, srssign1, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_SRS_2x_dm_sts_srs_cm_idx_srsSign1` | `ptr[2:0] dj[2:0] 000 src[3:0] 1 su[1:0] 1000` |
| `vst.srs.2x $src, $su, srssign0, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_SRS_2x_dmw_sts_srs_bm_idx_srsSign0` | `ptr[2:0] dj[2:0] 000 src[4:0] su[1:0] 0001` |
| `vst.srs.2x $src, $su, srssign1, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_SRS_2x_dmw_sts_srs_bm_idx_srsSign1` | `ptr[2:0] dj[2:0] 000 src[4:0] su[1:0] 1001` |
| `vst.srs.4x $src, $su, srssign0, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_SRS_4x_dm_sts_srs_cm_idx_srsSign0` | `ptr[2:0] dj[2:0] 000 src[3:0] 0 su[1:0] 0000` |
| `vst.srs.4x $src, $su, srssign1, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_SRS_4x_dm_sts_srs_cm_idx_srsSign1` | `ptr[2:0] dj[2:0] 000 src[3:0] 0 su[1:0] 1000` |
| `vst.srs.4x $src, $su, srssign0, [$ptr, $dj]` | `dm0`-`dm4` | 64 | `VST_SRS_4x_dmx_sts_srs_dm_idx_srsSign0` | `ptr[2:0] dj[2:0] 000 src[2:0] xx su[1:0] 0010` |
| `vst.srs.4x $src, $su, srssign1, [$ptr, $dj]` | `dm0`-`dm4` | 64 | `VST_SRS_4x_dmx_sts_srs_dm_idx_srsSign1` | `ptr[2:0] dj[2:0] 000 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.srs.2x`, `vst.srs.4x` `src, su, srssign, [ptr], imm`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.srs.2x $src, $su, srssign0, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_imm_srsSign0` | `ptr[2:0] imm[3:0] 11 src[3:0] 1 su[1:0] 0000` |
| `vst.srs.2x $src, $su, srssign1, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_imm_srsSign1` | `ptr[2:0] imm[3:0] 11 src[3:0] 1 su[1:0] 1000` |
| `vst.srs.2x $src, $su, srssign0, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_imm_srsSign0` | `ptr[2:0] imm[3:0] 11 src[4:0] su[1:0] 0001` |
| `vst.srs.2x $src, $su, srssign1, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_imm_srsSign1` | `ptr[2:0] imm[3:0] 11 src[4:0] su[1:0] 1001` |
| `vst.srs.4x $src, $su, srssign0, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_imm_srsSign0` | `ptr[2:0] imm[3:0] 11 src[3:0] 0 su[1:0] 0000` |
| `vst.srs.4x $src, $su, srssign1, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -256 to 224, multiples of 32 | 32 | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_imm_srsSign1` | `ptr[2:0] imm[3:0] 11 src[3:0] 0 su[1:0] 1000` |
| `vst.srs.4x $src, $su, srssign0, [$ptr], #$imm` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_imm_srsSign0` | `ptr[2:0] imm[3:0] 11 src[2:0] xx su[1:0] 0010` |
| `vst.srs.4x $src, $su, srssign1, [$ptr], #$imm` | `dm0`-`dm4` | -512 to 448, multiples of 64 | 64 | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_imm_srsSign1` | `ptr[2:0] imm[3:0] 11 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.srs.2x`, `vst.srs.4x` `src, su, srssign, [ptr], mod`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.srs.2x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_srsSign0` | `ptr[2:0] mod[2:0] 010 src[3:0] 1 su[1:0] 0000` |
| `vst.srs.2x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_srsSign1` | `ptr[2:0] mod[2:0] 010 src[3:0] 1 su[1:0] 1000` |
| `vst.srs.2x $src, $su, srssign0, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_srsSign0` | `ptr[2:0] mod[2:0] 010 src[4:0] su[1:0] 0001` |
| `vst.srs.2x $src, $su, srssign1, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_srsSign1` | `ptr[2:0] mod[2:0] 010 src[4:0] su[1:0] 1001` |
| `vst.srs.4x $src, $su, srssign0, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_srsSign0` | `ptr[2:0] mod[2:0] 010 src[3:0] 0 su[1:0] 0000` |
| `vst.srs.4x $src, $su, srssign1, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 32 | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_srsSign1` | `ptr[2:0] mod[2:0] 010 src[3:0] 0 su[1:0] 1000` |
| `vst.srs.4x $src, $su, srssign0, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_srsSign0` | `ptr[2:0] mod[2:0] 010 src[2:0] xx su[1:0] 0010` |
| `vst.srs.4x $src, $su, srssign1, [$ptr], $mod` | `dm0`-`dm4` | 64 | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_srsSign1` | `ptr[2:0] mod[2:0] 010 src[2:0] xx su[1:0] 1010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Memory: writes data memory in cycle 7, 64 or 32 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 4 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 1 cycle before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 1 cycle later | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | both |
| 2 cycles later | some forms of `vst`, `vst.2d`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack` | both |
| 2 cycles later | `st`, `st.2d`, `st.3d`, `st.tm*`, `vst.128`, `vst.2d.128`, `vst.3d.128`, some forms of `vmov`, `vst`, `vst.2d`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack` | this one |

<!-- end table -->
