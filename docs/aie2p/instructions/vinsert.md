---
title: Insert a scalar into a vector lane
mnemonics: [vinsert.8, vinsert.16, vinsert.32, vinsert.64]
defs: ["VINSERT_.*"]
summary: Copies a vector and replaces one element with a scalar register's value.
group: Moves and permutations of vectors
control: {r29: "the element index of the register form"}
status: {}
api: ["aie::vector::set", "insert", "upd_elem", "__builtin_aie2p_vinsert_bf32_bf512", "__builtin_aie2p_vinsert_bf64_bf512", "__builtin_aie2p_vinsert32_accfloat"]
see_also: [vextract, vpush, vbcst]
---
## Description

`vinsert.W dst, s1, idx, src` writes `s1` to `dst` with element `idx` replaced by the low `W` bits of `src` (a register pair for
64 bits, the even register low). The index is `r29`, or the constant 0 (`#0`).

## Operation

    n = 512 // W
    dst = s1
    dst.lane_W[idx % n] = src[W-1:0]          # idx: r29 or 0

## Corner cases

The index in `r29` wraps modulo the number of elements and counts as unsigned. The destination may be the vector source, and `src` may be
`r29`. The upper bits of `src` are ignored in the 8- and 16-bit forms. 0 is the only constant index.

## Notes

`vinsert` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vinsert.svg)

### `vinsert.16`, `vinsert.32`, `vinsert.64`, `vinsert.8` `dst, s1, 0, src`

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vinsert.16 $dst, $s1, #0, $src` | `r0`-`r31` | `VINSERT_16_mIdxImm0` | `dst[3:0] s1[3:0] 0 src[4:0] 01001011` |
| `vinsert.32 $dst, $s1, #0, $src` | `r0`-`r31` | `VINSERT_32_mIdxImm0` | `dst[3:0] s1[3:0] 0 src[4:0] 10001011` |
| `vinsert.64 $dst, $s1, #0, $src` | [eL](../operands.md#el) | `VINSERT_64_mIdxImm0` | `dst[3:0] s1[3:0] 0 src[3:0] x11001011` |
| `vinsert.8 $dst, $s1, #0, $src` | `r0`-`r31` | `VINSERT_8_mIdxImm0` | `dst[3:0] s1[3:0] 0 src[4:0] 00001011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `src` | read | see above | 1 |

### `vinsert.16`, `vinsert.32`, `vinsert.64`, `vinsert.8` `dst, s1, r29, src`

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vinsert.16 $dst, $s1, r29, $src` | `r0`-`r31` | `VINSERT_16_mR29_insert` | `dst[3:0] s1[3:0] 1 src[4:0] 01001011` |
| `vinsert.32 $dst, $s1, r29, $src` | `r0`-`r31` | `VINSERT_32_mR29_insert` | `dst[3:0] s1[3:0] 1 src[4:0] 10001011` |
| `vinsert.64 $dst, $s1, r29, $src` | [eL](../operands.md#el) | `VINSERT_64_mR29_insert` | `dst[3:0] s1[3:0] 1 src[3:0] x11001011` |
| `vinsert.8 $dst, $s1, r29, $src` | `r0`-`r31` | `VINSERT_8_mR29_insert` | `dst[3:0] s1[3:0] 1 src[4:0] 00001011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | `r29` | 1 |
| `src` | read | see above | 1 |

- Peano's builtins: `__builtin_aie2p_vinsert32_accfloat`, `__builtin_aie2p_vinsert_bf32_bf512`, `__builtin_aie2p_vinsert_bf64_bf512`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
