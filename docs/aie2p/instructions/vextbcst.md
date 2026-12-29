---
title: Broadcast a vector lane
mnemonics: [vextbcst.8, vextbcst.16, vextbcst.32, vextbcst.64, vextbcst.128]
defs: ["VEXTBCST_(8|16|32|64|128)_.*"]
summary: Repeats one element of a vector in every lane.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["broadcast_elem", "broadcast_elem_128", "__builtin_aie2p_vextract_broadcast_bf32_bf512", "__builtin_aie2p_vextract_broadcast128_I512"]
see_also: [vbcst, vextract, vextbcstshfl]
---
## Description

`vextbcst.W dst, s1, idx` copies element `idx` of `s1` to every element of `dst`. The element is 8, 16, 32, 64 or 128
bits wide; the index is a 6-bit immediate or a general register. For elements of up to 64 bits, `vextract` and `vbcst` do the same in
two instructions.

## Operation

    n = 512 // W                              # 64, 32, 16, 8, 4
    dst = [s1.lane_W[idx % n]] * n

## Corner cases

The index wraps modulo the number of elements, immediates included (`vextbcst.128 x, y, #5` takes element 1). A register
index counts as unsigned, so -1 takes the last element. The destination may be the source.

## Notes

Peano's `broadcast_elem(v32int16, i)` is `vextbcst.16`, but `broadcast_elem(v32bfloat16, i)` is `vextbcst.32`: it repeats the
pair of bf16 lanes `2i` and `2i + 1`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vextbcst.svg)

### `vextbcst.128`, `vextbcst.16`, `vextbcst.32`, `vextbcst.64`, `vextbcst.8` `dst, s1, idx`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vextbcst.128 $dst, $s1, #$idx` | `VEXTBCST_128_vec_extract_broadcast_imm` | `dst[3:0] s1[3:0] 100 idx[5:0] 11010` |
| `vextbcst.16 $dst, $s1, #$idx` | `VEXTBCST_16_vec_extract_broadcast_imm` | `dst[3:0] s1[3:0] 001 idx[5:0] 11010` |
| `vextbcst.32 $dst, $s1, #$idx` | `VEXTBCST_32_vec_extract_broadcast_imm` | `dst[3:0] s1[3:0] 010 idx[5:0] 11010` |
| `vextbcst.64 $dst, $s1, #$idx` | `VEXTBCST_64_vec_extract_broadcast_imm` | `dst[3:0] s1[3:0] 011 idx[5:0] 11010` |
| `vextbcst.8 $dst, $s1, #$idx` | `VEXTBCST_8_vec_extract_broadcast_imm` | `dst[3:0] s1[3:0] 000 idx[5:0] 11010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | 0 to 63 | - |

### `vextbcst.128`, `vextbcst.16`, `vextbcst.32`, `vextbcst.64`, `vextbcst.8` `dst, s1, idx` (`VEXTBCST_128_vec_extract_broadcast_r` .. `VEXTBCST_8_vec_extract_broadcast_r`)

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vextbcst.128 $dst, $s1, $idx` | `VEXTBCST_128_vec_extract_broadcast_r` | `dst[3:0] s1[3:0] 100 idx[4:0] 110011` |
| `vextbcst.16 $dst, $s1, $idx` | `VEXTBCST_16_vec_extract_broadcast_r` | `dst[3:0] s1[3:0] 001 idx[4:0] 110011` |
| `vextbcst.32 $dst, $s1, $idx` | `VEXTBCST_32_vec_extract_broadcast_r` | `dst[3:0] s1[3:0] 010 idx[4:0] 110011` |
| `vextbcst.64 $dst, $s1, $idx` | `VEXTBCST_64_vec_extract_broadcast_r` | `dst[3:0] s1[3:0] 011 idx[4:0] 110011` |
| `vextbcst.8 $dst, $s1, $idx` | `VEXTBCST_8_vec_extract_broadcast_r` | `dst[3:0] s1[3:0] 000 idx[4:0] 110011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | `r0`-`r31` | 1 |

- Peano's builtins: `__builtin_aie2p_vextract_broadcast128_I512`, `__builtin_aie2p_vextract_broadcast_bf32_bf512`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
