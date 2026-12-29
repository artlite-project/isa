---
title: Vector bitwise and, or
mnemonics: [vband, vbor]
defs: [VBAND, VBOR]
summary: The bitwise AND or OR of two 512-bit vectors.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::bit_and", "aie::bit_or", "band", "bor", "&", "|"]
see_also: [vbneg]
---
## Description

`vband` and `vbor` combine two vector registers bit by bit. No lane structure and no control register takes part, `crSat` included.

## Operation

    d = s1 & s2          # vbor: s1 | s2

## Notes

- There is no vector exclusive or. `(a | b) - (a & b)` gives it in three instructions. Every bit of `a & b` is also in `a | b`, so no
  lane of the subtraction borrows, and `vsub` of any lane width will do. Peano compiles the `^` operator on vectors to this.
- Peano's `bxor` intrinsic, which `aie::bit_xor` calls, takes five instructions for the same result: it is written as
  `(a & ~b) | (~a & b)`, with two `vbneg_ltz`, two `vband` and a `vbor`.
- An exclusive or that flips only the top bit of each lane is a single [`vadd`](vadd.md).
- The inverse of all bits is [`vbneg_ltz`](vbneg.md).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vbitwise.svg)

### `vband`, `vbor`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vband $d, $s1, $s2` | `VBAND` | `d[3:0] s1[3:0] s2[3:0] 0101011011` |
| `vbor $d, $s1, $s2` | `VBOR` | `d[3:0] s1[3:0] s2[3:0] 1101011011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
