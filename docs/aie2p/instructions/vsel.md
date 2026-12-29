---
title: Vector select by a mask
mnemonics: [vsel.8, vsel.16, vsel.32, vsel.sz3]
defs: ["VSEL_(8|16|32|sz3)"]
summary: Takes each lane from one of two vectors, as the bit of a mask register says.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::select", "sel", "__builtin_aie2p_vsel8", "__builtin_aie2p_vsel16", "__builtin_aie2p_vsel32"]
see_also: [vshuffle, vshift]
---
## Description

Lane `i` of the result is lane `i` of `s2` where bit `i` of the mask `sel` is 1, and lane `i` of `s1` where it is 0. For the 64
lanes of `vsel.8` the mask is a register pair (`r1:r0` to `r31:r30`, the even register for lanes 0..31). For the 32 lanes of `vsel.16` and the 16
lanes of `vsel.32` it is one of `r16` to `r31`. [Compares](vlt.md), [`veqz`](veqz.md) and [`vmax_lt`](vmax.md) write such masks.

`vsel.sz3` is the form with 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do
not have it. It returns `s1`; `s2` and the four bits that hold the mask register's number in the other forms have no effect. Such forms are
[undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).

## Operation

    for i in range(512 // w):              # w = 8, 16, 32
        d[i] = s2[i] if sel >> i & 1 else s1[i]

    # vsel.sz3: no sel
    d = s1

## Corner cases

`vsel.32` uses bits 15..0 of the mask register and ignores the upper half. Any two or all three vector operands may be the
same register.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vsel.svg)

### `vsel.16`, `vsel.32`, `vsel.8`

Slot `mv`.

| assembly | `sel` | definition | encoding |
|---|---|---|---|
| `vsel.16 $d, $s1, $s2, $sel` | `r16`-`r31` | `VSEL_16` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 010001` |
| `vsel.32 $d, $s1, $s2, $sel` | `r16`-`r31` | `VSEL_32` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 000001` |
| `vsel.8 $d, $s1, $s2, $sel` | [eL](../operands.md#el) | `VSEL_8` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 100001` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `sel` | read | see above | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vsel16`, `__builtin_aie2p_vsel32`, `__builtin_aie2p_vsel8`.

### `vsel.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vsel.sz3 $d, $s1, $s2` | `VSEL_sz3` | `d[3:0] s1[3:0] s2[3:0] xxxx110001` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network, without effect |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
