---
title: Vector load with bf16 to fp32 conversion
mnemonics: [vlda.conv.fp32.bf16, vlda.2d.conv.fp32.bf16, vlda.3d.conv.fp32.bf16]
defs: ["VLDA_(2D_|3D_)?CONV_fp32_bf16_.*"]
summary: Loads 16 or 32 bf16 values into the fp32 lanes of an accumulator.
group: Vector loads
control: {}
status: {}
api: ["ups_to_v16accfloat", "ups_to_v32accfloat", "__builtin_aie2p_v16bf16_to_v16accfloat", "__builtin_aie2p_v32bf16_to_v32accfloat"]
see_also: [vconv-fp32-bf16, vst-conv, vld, vld-2d-3d]
---
## Description

A vector load and a `vconv.fp32.bf16` in one instruction: 32 bytes of bf16 fill a `bm` register (16 fp32 lanes), 64 bytes
a `cm` register (32 lanes). Addressing is that of the plain vector loads: `[ptr, dj]`, `[ptr, #imm]`,
`[ptr], mod`, `[ptr], #imm` ([vld](vld.md)), and the 2D and 3D post-modify forms ([vld-2d-3d](vld-2d-3d.md)). There is no
`[sp, #imm]` form. `#imm` is a multiple of the access size (32 or 64 bytes), from -8 to 7 times that size.

Registers, memory and flags are afterwards those of the load followed by the conversion. Only the time differs.

## Operation

    size = 32 or 64                              # by the form
    address = (ptr + dj, ptr + imm, or ptr) & 0xFFFFF & ~(size - 1)
    data = load(address, size)
    post-modify:  ptr = (ptr + mod or imm) & 0xFFFFF         # mod: an m register, signed; both in bytes
    2D, 3D:       ptr and the counters step as in vlda.2d, vlda.3d
    for k in range(size // 2):
        dst.u32[k] = data.u16[k] << 16

The conversion is exact: bf16 is the upper half of fp32, so denormals, infinities and NaN payloads pass unchanged.

## Corner cases

- The low 5 (32-byte forms) or 6 (64-byte forms) address bits are ignored: an unaligned pointer loads the aligned block around
  it, without an error. The post-modified pointer keeps its low bits.

## Timing

The address is read in the first cycle. The conversion costs no time: the accumulator can be read 7 cycles after issue, as after a plain `vlda`,
while a `vlda` followed by a `vconv.fp32.bf16` takes 9. The cycles of all operands are those of llvm-aie's TableGen.

## Notes

- Peano forms this instruction from a load and a conversion of the loaded value. That saves the vector register, the `mv` slot of the conversion and
  2 cycles.
- No control register is read and no status flag is written.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vlda-conv.svg)

### `vlda.2d.conv.fp32.bf16`

Slot `lda`.

| assembly | `op` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.2d.conv.fp32.bf16 $op, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_2D_CONV_fp32_bf16_dmw_lda_ups_bf` | `ptr[2:0] mod[2:0] 100 op[4:0] 010011` |
| `vlda.2d.conv.fp32.bf16 $op, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_2D_CONV_fp32_bf16_dmx_lda_ups_bf` | `ptr[2:0] mod[2:0] 100 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vlda.3d.conv.fp32.bf16`

Slot `lda`.

| assembly | `op` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.3d.conv.fp32.bf16 $op, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_3D_CONV_fp32_bf16_dmw_lda_ups_bf` | `ptr[2:0] x mod[1:0] 110 op[4:0] 010011` |
| `vlda.3d.conv.fp32.bf16 $op, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_3D_CONV_fp32_bf16_dmx_lda_ups_bf` | `ptr[2:0] x mod[1:0] 110 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vlda.conv.fp32.bf16` `op, [ptr, dj]`

Slot `lda`.

| assembly | `op` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.conv.fp32.bf16 $op, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx` | `ptr[2:0] dj[2:0] 000 op[4:0] 010011` |
| `vlda.conv.fp32.bf16 $op, [$ptr, $dj]` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx` | `ptr[2:0] dj[2:0] 000 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vlda.conv.fp32.bf16` `op, [ptr, imm]`

Slot `lda`.

| assembly | `op` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.conv.fp32.bf16 $op, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx_imm` | `ptr[2:0] imm[3:0] 01 op[4:0] 010011` |
| `vlda.conv.fp32.bf16 $op, [$ptr, #$imm]` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx_imm` | `ptr[2:0] imm[3:0] 01 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vlda.conv.fp32.bf16` `op, [ptr], mod`

Slot `lda`.

| assembly | `op` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.conv.fp32.bf16 $op, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 32 | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm` | `ptr[2:0] mod[2:0] 010 op[4:0] 010011` |
| `vlda.conv.fp32.bf16 $op, [$ptr], $mod` | `cml0`-`cml4`, `cmh0`-`cmh4` | 64 | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm` | `ptr[2:0] mod[2:0] 010 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### `vlda.conv.fp32.bf16` `op, [ptr], imm`

Slot `lda`.

| assembly | `op` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.conv.fp32.bf16 $op, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -256 to 224, multiples of 32 | 32 | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 op[4:0] 010011` |
| `vlda.conv.fp32.bf16 $op, [$ptr], #$imm` | `cml0`-`cml4`, `cmh0`-`cmh4` | -512 to 448, multiples of 64 | 64 | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 op[3:0] 1010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `op` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 32 or 64 bytes.
- Events: `load`.

### Conflicts

Of `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16` and the forms `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm`, `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm`, `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm_imm`, `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm_imm` of `vlda.conv.fp32.bf16`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

Of the forms `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx`, `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx`, `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx_imm`, `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx_imm` of `vlda.conv.fp32.bf16`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

<!-- end table -->
