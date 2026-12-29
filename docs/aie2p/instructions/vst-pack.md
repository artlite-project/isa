---
title: Vector store with pack (halve the lane width on the way out)
mnemonics: [vst.pack, vst.2d.pack, vst.3d.pack]
defs: ["VST_(2D_|3D_)?PACK_.*"]
summary: Narrows every lane of a vector to half its width (16 to 8 bits or 8 to 4 bits) and stores the 32 or 64 bytes.
group: Vector stores
control: {crPackSize: "lanes of 8 to 4 bits (0) or of 16 to 8 bits (1)", crSat: "wrap or saturate, differently for signed and unsigned lanes", packSign0: "signed (1) or unsigned (0) lanes, for the forms that name packsign0", packSign1: "the same, for the forms that name packsign1"}
status: {}
api: ["aie::store_v", "pack", "__builtin_aie2p_pack_I512_I8_I16", "__builtin_aie2p_pack_I1024_I8_I16"]
see_also: [vpack, vldb-unpack, vst, vst-2d-3d]
---
## Description

A `vpack` and a vector store in one instruction. Memory is afterwards what the two instructions would leave under the same control registers. Only the
time differs.

| source | memory | `crPackSize` 0 | `crPackSize` 1 |
|---|---|---|---|
| `x` (512 bits) | 32 bytes | 64 x 8 to 4 bits | 32 x 16 to 8 bits |
| `y` (1024) | 64 bytes | 128 x 8 to 4 bits | 64 x 16 to 8 bits |

Addressing is that of the plain vector stores: `[ptr, dj]`, `[ptr, #imm]`, `[ptr], mod`, `[ptr], #imm`
([vst](vst.md)), and the 2D and 3D post-modify forms ([vst-2d-3d](vst-2d-3d.md)). There is no `[sp, #imm]` form.
`#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    n = 8 if crPackSize else 4                   # memory lane
    is_signed = packSign<k>                      # k: 0 or 1, as the form names it
    lo = -2**(n-1) + (1 if crSat == 3 else 0) if is_signed else 0
    hi = 2**(n-1) - 1 if is_signed else 2**n - 1
    saturate = crSat in (1, 3) if is_signed else crSat != 0
    for each lane:
        v = signed(src[i], 2n) if is_signed else unsigned(src[i], 2n)
        if saturate: v = min(max(v, lo), hi)
        data[i] = v mod 2**n
    store(address, data)                         # size bytes
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vst.2d, vst.3d

## Control and status

As in [vpack](vpack.md): with signed lanes `crSat` 1 clamps to the full range, 3 to the symmetric one, 0 and 2 cut; with unsigned lanes
1, 2 and 3 clamp. The value 2, which AMD's UG1079 does not list, thus turns saturation off for a signed pack and on for an unsigned one. No
status flag is written.

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer writes the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.
- With the sign register 0 the source is read as unsigned too: a lane with the top bit set saturates to the maximum, not to 0.
- With 4-bit results, lane 0 is the low nibble of the first byte.

## Timing

The source and the control registers are read in the first cycle: a `mov` that changes a mode for the next instruction can share
the store's bundle. The cycles of all operands are those of llvm-aie's TableGen.

The store writes memory in cycle 5, as a plain `vst`, and behaves like one ([vst](vst.md#timing),
[order](../core/memory.md#order-of-loads-and-stores)):

- A load or store to the same address is in order from the next bundle on.
- A `vst.pack` issued 6 bundles after an `st.s8` or `st.s16` is lost, at any address, and the word of the part-word store lands at its address. To the
  same word it is in order from 7 bundles on ([st-part](st-part.md)).
- One issued in the three bundles behind an `acq` writes before the core has the lock
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).
- One in the third or fourth bundle behind `done` is still written ([done](../core/control-flow.md#ending-a-program-done)).

## Notes

- Peano forms this instruction from a `pack` and a store of its result. That saves the vector register, the `st` slot of one bundle (`vpack` and
  `vst` both need it) and 2 cycles.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-pack.svg)

### `vst.2d.pack`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.2d.pack $src, packsign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_2D_PACK_dmw_sts_pack_packSign0` | `ptr[2:0] mod[2:0] 100 src[3:0] 0000101` |
| `vst.2d.pack $src, packsign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_2D_PACK_dmw_sts_pack_packSign1` | `ptr[2:0] mod[2:0] 100 src[3:0] 1000101` |
| `vst.2d.pack $src, packsign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_2D_PACK_dmx_sts_pack_packSign0` | `ptr[2:0] mod[2:0] 100 src[2:0] x0011101` |
| `vst.2d.pack $src, packsign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_2D_PACK_dmx_sts_pack_packSign1` | `ptr[2:0] mod[2:0] 100 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### `vst.3d.pack`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.3d.pack $src, packsign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_3D_PACK_dmw_sts_pack_packSign0` | `ptr[2:0] x mod[1:0] 110 src[3:0] 0000101` |
| `vst.3d.pack $src, packsign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_3D_PACK_dmw_sts_pack_packSign1` | `ptr[2:0] x mod[1:0] 110 src[3:0] 1000101` |
| `vst.3d.pack $src, packsign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_3D_PACK_dmx_sts_pack_packSign0` | `ptr[2:0] x mod[1:0] 110 src[2:0] x0011101` |
| `vst.3d.pack $src, packsign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_3D_PACK_dmx_sts_pack_packSign1` | `ptr[2:0] x mod[1:0] 110 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### `vst.pack` `src, packsign, [ptr, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.pack $src, packsign0, [$ptr, #$imm]` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VST_PACK_dmw_sts_pack_idx_imm_packSign0` | `ptr[2:0] imm[3:0] 01 src[3:0] 0000101` |
| `vst.pack $src, packsign1, [$ptr, #$imm]` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VST_PACK_dmw_sts_pack_idx_imm_packSign1` | `ptr[2:0] imm[3:0] 01 src[3:0] 1000101` |
| `vst.pack $src, packsign0, [$ptr, #$imm]` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VST_PACK_dmx_sts_pack_idx_imm_packSign0` | `ptr[2:0] imm[3:0] 01 src[2:0] x0011101` |
| `vst.pack $src, packsign1, [$ptr, #$imm]` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VST_PACK_dmx_sts_pack_idx_imm_packSign1` | `ptr[2:0] imm[3:0] 01 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### `vst.pack` `src, packsign, [ptr, dj]`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.pack $src, packsign0, [$ptr, $dj]` | `x0`-`x11` | 32 | `VST_PACK_dmw_sts_pack_idx_packSign0` | `ptr[2:0] dj[2:0] 000 src[3:0] 0000101` |
| `vst.pack $src, packsign1, [$ptr, $dj]` | `x0`-`x11` | 32 | `VST_PACK_dmw_sts_pack_idx_packSign1` | `ptr[2:0] dj[2:0] 000 src[3:0] 1000101` |
| `vst.pack $src, packsign0, [$ptr, $dj]` | `y0`-`y5` | 64 | `VST_PACK_dmx_sts_pack_idx_packSign0` | `ptr[2:0] dj[2:0] 000 src[2:0] x0011101` |
| `vst.pack $src, packsign1, [$ptr, $dj]` | `y0`-`y5` | 64 | `VST_PACK_dmx_sts_pack_idx_packSign1` | `ptr[2:0] dj[2:0] 000 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### `vst.pack` `src, packsign, [ptr], imm`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.pack $src, packsign0, [$ptr], #$imm` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign0` | `ptr[2:0] imm[3:0] 11 src[3:0] 0000101` |
| `vst.pack $src, packsign1, [$ptr], #$imm` | `x0`-`x11` | -256 to 224, multiples of 32 | 32 | `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign1` | `ptr[2:0] imm[3:0] 11 src[3:0] 1000101` |
| `vst.pack $src, packsign0, [$ptr], #$imm` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign0` | `ptr[2:0] imm[3:0] 11 src[2:0] x0011101` |
| `vst.pack $src, packsign1, [$ptr], #$imm` | `y0`-`y5` | -512 to 448, multiples of 64 | 64 | `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign1` | `ptr[2:0] imm[3:0] 11 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### `vst.pack` `src, packsign, [ptr], mod`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.pack $src, packsign0, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_PACK_dmw_sts_pack_pstm_nrm_packSign0` | `ptr[2:0] mod[2:0] 010 src[3:0] 0000101` |
| `vst.pack $src, packsign1, [$ptr], $mod` | `x0`-`x11` | 32 | `VST_PACK_dmw_sts_pack_pstm_nrm_packSign1` | `ptr[2:0] mod[2:0] 010 src[3:0] 1000101` |
| `vst.pack $src, packsign0, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_PACK_dmx_sts_pack_pstm_nrm_packSign0` | `ptr[2:0] mod[2:0] 010 src[2:0] x0011101` |
| `vst.pack $src, packsign1, [$ptr], $mod` | `y0`-`y5` | 64 | `VST_PACK_dmx_sts_pack_pstm_nrm_packSign1` | `ptr[2:0] mod[2:0] 010 src[2:0] x1011101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`.

### Conflicts

Of `vst.2d.pack` and the forms `VST_PACK_dmw_sts_pack_idx_packSign0`, `VST_PACK_dmw_sts_pack_idx_packSign1`, `VST_PACK_dmx_sts_pack_idx_packSign0`, `VST_PACK_dmx_sts_pack_idx_packSign1`, `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign0`, `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign1`, `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign0`, `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign1`, `VST_PACK_dmw_sts_pack_pstm_nrm_packSign0`, `VST_PACK_dmw_sts_pack_pstm_nrm_packSign1`, `VST_PACK_dmx_sts_pack_pstm_nrm_packSign0`, `VST_PACK_dmx_sts_pack_pstm_nrm_packSign1` of `vst.pack`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 6 cycles before | `vunpack` | the other |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | both |

Of `vst.3d.pack` and the forms `VST_PACK_dmw_sts_pack_idx_imm_packSign0`, `VST_PACK_dmw_sts_pack_idx_imm_packSign1`, `VST_PACK_dmx_sts_pack_idx_imm_packSign0`, `VST_PACK_dmx_sts_pack_idx_imm_packSign1` of `vst.pack`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 6 cycles before | `vunpack` | the other |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |
| in the same bundle | `vldb.4x16.lo`, `vldb.4x32.hi`, `vldb.4x64*` | both |
| in the same bundle | `vldb.4x16.hi`, `vldb.4x32.lo` | the other |

<!-- end table -->
