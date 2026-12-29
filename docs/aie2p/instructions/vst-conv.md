---
title: Vector store with fp32 to bf16 conversion
mnemonics: [vst.conv.bf16.fp32, vst.2d.conv.bf16.fp32, vst.3d.conv.bf16.fp32]
defs: ["VST_(2D_|3D_)?CONV_bf16_fp32_.*"]
summary: Rounds the 16 or 32 fp32 lanes of an accumulator to bf16 and stores them.
group: Vector stores
control: {crRnd: "the rounding mode, 0..15", crF2FMask: "which of the five flags reach srF2FFlags"}
status: {srF2FFlags: "sticky: 1 zero result, 2 infinite result, 4 NaN input, 8 non-zero input gave zero, 16 finite input gave infinity"}
api: ["aie::store_v", "to_v16bfloat16", "to_v32bfloat16", "__builtin_aie2p_v16accfloat_to_v16bf16", "__builtin_aie2p_v32accfloat_to_v32bf16"]
see_also: [vconv-bf16-fp32, vlda-conv, vst, vst-2d-3d]
---
## Description

A `vconv.bf16.fp32` and a vector store in one instruction: a `bm` register gives 32 bytes, a `cm` register 64. Addressing
is that of the plain vector stores: `[ptr, dj]`, `[ptr, #imm]`, `[ptr], mod`, `[ptr], #imm` ([vst](vst.md)), and the 2D and 3D
post-modify forms ([vst-2d-3d](vst-2d-3d.md)). There is no `[sp, #imm]` form.
`#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

Memory and flags are afterwards those of the conversion followed by the store. Only the time differs.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    for each lane:
        sign, mag = src.u32[k] >> 31, src.u32[k] & 0x7fffffff
        nan = mag > 0x7f800000
        q, rest = mag >> 16, mag & 0xffff
        if nan: r = 0x7f80 | max(q & 0x7f, 1)
        else:   r = q + round_up(q, rest, 0x8000, sign, crRnd)
        data.u16[k] = sign << 15 | r
        srF2FFlags |= crF2FMask & (1 * (r == 0) | 2 * (r == 0x7f80) | 4 * nan | 8 * (r == 0 and mag != 0)
                                   | 16 * (r == 0x7f80 and mag < 0x7f800000))
    store(address, data)                         # size bytes
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vst.2d, vst.3d

    def round_up(q, rest, half, sign, mode):     # 1 if the magnitude q goes up, else 0
        if rest == 0: return 0
        if mode >= 8 and rest != half: return rest > half
        return [sign, not sign, 0, 1, q odd, q even, q odd, q even][mode & 7]

## Control and status

As in [vconv.bf16.fp32](vconv-bf16-fp32.md), with the 16 modes of [rounding](../core/arithmetic.md#rounding): for every 32-bit input and every mode the stored value is that of the
register form. The mask selects flags and does not change the data; the flags of all lanes are ORed into `srF2FFlags`. A flag that the mask lets
through also raises a core event: 1 the event 51, 2 the event 53, 4 the event 52, 16 the event 50, and 8 none. A flag that the mask holds back raises
no event ([events](../core/events.md#events-of-the-flags)).

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer writes the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.
- Denormals are kept, a NaN keeps its sign and top 7 payload bits (1 if those are 0), and a finite value overflows to infinity only
  if the rounding mode takes it up.

## Timing

The source, `crRnd` and `crF2FMask` are read in the first cycle. The flags can be read 2 bundles later; a `mov` into `srF2FFlags`
from the next bundle on replaces them. The cycles of all operands are those of llvm-aie's TableGen.

The store writes memory in cycle 5, as a plain `vst`, and behaves like one ([vst](vst.md#timing),
[order](../core/memory.md#order-of-loads-and-stores)):

- A load or store to the same address is in order from the next bundle on.
- A `vst.conv` issued 6 bundles after an `st.s8` or `st.s16` is lost, at any address, and the word of the part-word store lands at its address. To the
  same word it is in order from 7 bundles on ([st-part](st-part.md)).
- One issued in the three bundles behind an `acq` writes before the core has the lock
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).
- One in the third or fourth bundle behind `done` is still written ([done](../core/control-flow.md#ending-a-program-done)).

## Notes

- Peano forms this instruction from a conversion and a store of its result, if no control register write between them
  forbids it. That saves the vector register, the `st` slot of one bundle (`vconv.bf16.fp32` and `vst` both need it) and 2 cycles.
- A block floating point conversion issued one bundle before it does not disturb it, although both read `crRnd` in the same cycle and llvm-aie's
  TableGen therefore forbids the pair.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-conv.svg)

### `vst.2d.conv.bf16.fp32`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.2d.conv.bf16.fp32 $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_2D_CONV_bf16_fp32_dmw_sts_srs_bf` | `ptr[2:0] mod[2:0] 100 src[4:0] 100101` |
| `vst.2d.conv.bf16.fp32 $src, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_2D_CONV_bf16_fp32_dmx_sts_srs_bf` | `ptr[2:0] mod[2:0] 100 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.3d.conv.bf16.fp32`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.3d.conv.bf16.fp32 $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_3D_CONV_bf16_fp32_dmw_sts_srs_bf` | `ptr[2:0] x mod[1:0] 110 src[4:0] 100101` |
| `vst.3d.conv.bf16.fp32 $src, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_3D_CONV_bf16_fp32_dmx_sts_srs_bf` | `ptr[2:0] x mod[1:0] 110 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.conv.bf16.fp32` `src, [ptr, dj]`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.conv.bf16.fp32 $src, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 100101` |
| `vst.conv.bf16.fp32 $src, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_idx` | `ptr[2:0] dj[2:0] 000 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.conv.bf16.fp32` `src, [ptr, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.conv.bf16.fp32 $src, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 100101` |
| `vst.conv.bf16.fp32 $src, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_idx_imm` | `ptr[2:0] imm[3:0] 01 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.conv.bf16.fp32` `src, [ptr], mod`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.conv.bf16.fp32 $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 100101` |
| `vst.conv.bf16.fp32 $src, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.conv.bf16.fp32` `src, [ptr], imm`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.conv.bf16.fp32 $src, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 100101` |
| `vst.conv.bf16.fp32 $src, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[3:0] 1000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Memory: writes data memory in cycle 5, 32 or 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |

<!-- end table -->
