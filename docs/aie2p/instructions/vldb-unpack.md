---
title: Vector load with unpack (double the lane width on the way in)
mnemonics: [vldb.unpack, vldb.2d.unpack, vldb.3d.unpack]
defs: ["VLDB_(2D_|3D_)?UNPACK_.*"]
summary: Loads 32 or 64 bytes and sign- or zero-extends every lane to twice its width (4 to 8 bits or 8 to 16 bits).
group: Vector loads
control: {crUnpackSize: "lanes of 4 to 8 bits (0) or of 8 to 16 bits (1)", unpackSign0: "sign-extend (1) or zero-extend (0), for the forms that name unpacksign0", unpackSign1: "the same, for the forms that name unpacksign1"}
status: {}
api: ["aie::load_v", "unpack", "__builtin_aie2p_unpack_I512_I16_I8", "__builtin_aie2p_unpack_I1024_I16_I8"]
see_also: [vunpack, vst-pack, vld, vld-2d-3d]
---
## Description

A vector load and a `vunpack` in one instruction, in the `ldb` slot. Memory and the destination are afterwards those of the two instructions. Only
the time differs.

| memory | destination | `crUnpackSize` 0 | `crUnpackSize` 1 |
|---|---|---|---|
| 32 bytes | `x` (512 bits) | 64 x 4 to 8 bits | 32 x 8 to 16 bits |
| 64 bytes | `y` (1024) | 128 x 4 to 8 bits | 64 x 8 to 16 bits |

Addressing is that of the plain vector loads: `[ptr, dj]`, `[ptr, #imm]`, `[ptr], mod`, `[ptr], #imm`
([vld](vld.md)), and the 2D and 3D post-modify forms ([vld-2d-3d](vld-2d-3d.md)). There is no `[sp, #imm]` form.
`#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    data = load(address, size)
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vldb.2d, vldb.3d
    n = 8 if crUnpackSize else 4                 # memory lane
    is_signed = unpackSign<k>                    # k: 0 or 1, as the form names it
    for each lane:
        v = signed(data[i], n) if is_signed else unsigned(data[i], n)
        dst[i] = v mod 2**(2n)

## Control and status

As in [vunpack](vunpack.md): every value fits, so there is no rounding, no saturation and no flag, and `crSat` has no effect.

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer loads the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.
- With 4-bit lanes, lane 0 is the low nibble of the first byte.

## Timing

Only the address is read at the start. `crUnpackSize` and the sign register are read in cycle 7, when the data has arrived: a
`mov` into one of them issued up to 5 bundles *after* the load still applies to it, so code that restores a mode has to wait for
that long. The cycles are those of llvm-aie's TableGen.

## Notes

- Peano forms this instruction from a load and an `unpack` of the loaded value.
- The unpacked register can be read 7 cycles after issue, as after a plain `vldb`. A `vldb` followed by a `vunpack` takes one cycle
  more, the `ldb` slot of a second bundle, and a register for the packed data.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vldb-unpack.svg)

### `vldb.2d.unpack`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.2d.unpack $dst, unpacksign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_2D_UNPACK_dmw_ldb_unpack_unpackSign0` | `ptr[2:0] mod[2:0] 100 dst[3:0] 0010` |
| `vldb.2d.unpack $dst, unpacksign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_2D_UNPACK_dmw_ldb_unpack_unpackSign1` | `ptr[2:0] mod[2:0] 100 dst[3:0] 1010` |
| `vldb.2d.unpack $dst, unpacksign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_2D_UNPACK_dmx_ldb_unpack_unpackSign0` | `ptr[2:0] mod[2:0] 100 dst[2:0] x0011` |
| `vldb.2d.unpack $dst, unpacksign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_2D_UNPACK_dmx_ldb_unpack_unpackSign1` | `ptr[2:0] mod[2:0] 100 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vldb.3d.unpack`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.3d.unpack $dst, unpacksign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_3D_UNPACK_dmw_ldb_unpack_unpackSign0` | `ptr[2:0] x mod[1:0] 110 dst[3:0] 0010` |
| `vldb.3d.unpack $dst, unpacksign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_3D_UNPACK_dmw_ldb_unpack_unpackSign1` | `ptr[2:0] x mod[1:0] 110 dst[3:0] 1010` |
| `vldb.3d.unpack $dst, unpacksign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_3D_UNPACK_dmx_ldb_unpack_unpackSign0` | `ptr[2:0] x mod[1:0] 110 dst[2:0] x0011` |
| `vldb.3d.unpack $dst, unpacksign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_3D_UNPACK_dmx_ldb_unpack_unpackSign1` | `ptr[2:0] x mod[1:0] 110 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vldb.unpack` `dst, unpacksign, [ptr, imm]`

Slot `ldb`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vldb.unpack $dst, unpacksign0, [$ptr, #$imm]` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VLDB_UNPACK_dmw_ldb_unpack_idx_imm_unpackSign0` | `ptr[2:0] imm[3:0] 01 dst[3:0] 0010` |
| `vldb.unpack $dst, unpacksign1, [$ptr, #$imm]` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VLDB_UNPACK_dmw_ldb_unpack_idx_imm_unpackSign1` | `ptr[2:0] imm[3:0] 01 dst[3:0] 1010` |
| `vldb.unpack $dst, unpacksign0, [$ptr, #$imm]` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VLDB_UNPACK_dmx_ldb_unpack_idx_imm_unpackSign0` | `ptr[2:0] imm[3:0] 01 dst[2:0] x0011` |
| `vldb.unpack $dst, unpacksign1, [$ptr, #$imm]` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VLDB_UNPACK_dmx_ldb_unpack_idx_imm_unpackSign1` | `ptr[2:0] imm[3:0] 01 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vldb.unpack` `dst, unpacksign, [ptr, dj]`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.unpack $dst, unpacksign0, [$ptr, $dj]` | `x0`-`x11` | 32 | `VLDB_UNPACK_dmw_ldb_unpack_idx_unpackSign0` | `ptr[2:0] dj[2:0] 000 dst[3:0] 0010` |
| `vldb.unpack $dst, unpacksign1, [$ptr, $dj]` | `x0`-`x11` | 32 | `VLDB_UNPACK_dmw_ldb_unpack_idx_unpackSign1` | `ptr[2:0] dj[2:0] 000 dst[3:0] 1010` |
| `vldb.unpack $dst, unpacksign0, [$ptr, $dj]` | `y0`-`y5` | 64 | `VLDB_UNPACK_dmx_ldb_unpack_idx_unpackSign0` | `ptr[2:0] dj[2:0] 000 dst[2:0] x0011` |
| `vldb.unpack $dst, unpacksign1, [$ptr, $dj]` | `y0`-`y5` | 64 | `VLDB_UNPACK_dmx_ldb_unpack_idx_unpackSign1` | `ptr[2:0] dj[2:0] 000 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vldb.unpack` `dst, unpacksign, [ptr], imm`

Slot `ldb`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vldb.unpack $dst, unpacksign0, [$ptr], #$imm` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_imm_unpackSign0` | `ptr[2:0] imm[3:0] 11 dst[3:0] 0010` |
| `vldb.unpack $dst, unpacksign1, [$ptr], #$imm` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_imm_unpackSign1` | `ptr[2:0] imm[3:0] 11 dst[3:0] 1010` |
| `vldb.unpack $dst, unpacksign0, [$ptr], #$imm` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_imm_unpackSign0` | `ptr[2:0] imm[3:0] 11 dst[2:0] x0011` |
| `vldb.unpack $dst, unpacksign1, [$ptr], #$imm` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_imm_unpackSign1` | `ptr[2:0] imm[3:0] 11 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vldb.unpack` `dst, unpacksign, [ptr], mod`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.unpack $dst, unpacksign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_unpackSign0` | `ptr[2:0] mod[2:0] 010 dst[3:0] 0010` |
| `vldb.unpack $dst, unpacksign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_unpackSign1` | `ptr[2:0] mod[2:0] 010 dst[3:0] 1010` |
| `vldb.unpack $dst, unpacksign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_unpackSign0` | `ptr[2:0] mod[2:0] 010 dst[2:0] x0011` |
| `vldb.unpack $dst, unpacksign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_unpackSign1` | `ptr[2:0] mod[2:0] 010 dst[2:0] x1011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `ldb` slot | `dst` | 7 | 1 cycle before |

<!-- end table -->
