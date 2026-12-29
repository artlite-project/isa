---
title: Push a scalar into a vector
mnemonics: [vpush.lo.8, vpush.lo.16, vpush.lo.32, vpush.lo.64, vpush.hi.8, vpush.hi.16, vpush.hi.32, vpush.hi.64]
defs: ["VPUSH_.*"]
summary: Shifts a vector by one lane and puts a scalar in the lane that becomes free.
group: Moves and permutations of vectors
control: {}
status: {}
api: []
see_also: [vshift, vinsert, vbcst]
---
## Description

`vpush.lo.W d, s1, s2` moves every lane of the vector `s2` one position up, drops the top one and puts the scalar `s1` in lane 0.
`vpush.hi.W d, s1, s2` is the other direction: the lanes of the vector `s1` move one position down, lane 0 is dropped, and the scalar `s2`
goes into the top lane. The scalar is the first source of `lo` and the second source of `hi`. The 64-bit scalar is a register pair, the even
register low.

## Operation

    lo:  d = [s1[W-1:0]] + s2.lane_W[0 : n-1]        # n = 512 // W
    hi:  d = s1.lane_W[1 : n] + [s2[W-1:0]]

## Corner cases

The upper bits of the scalar are ignored in the 8- and 16-bit forms. The destination may be the vector source.

## Notes

- Peano builds a vector from scalars with `n` `vpush.hi`, one per lane, lane 0 first. It has no pattern that selects
  `vpush.lo`.
- `aie::vector::push`, which inserts at lane 0, compiles to `vbcst` and `vshift` with the shift amount in a register (62 for int16 x 32,
  60 for int32 x 16). `vpush.lo` alone does the same.
- `vpush.lo` leaves the repeated scalar on [the vector read bus](vmov.md#the-vector-read-bus), `vpush.hi` its vector source.
- `vpush` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vpush.svg)

### `vpush.hi.16`, `vpush.hi.32`, `vpush.hi.64`, `vpush.hi.8`

Slot `mv`.

| assembly | `s2` | definition | encoding |
|---|---|---|---|
| `vpush.hi.16 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_hi_16` | `d[3:0] s1[3:0] s2[4:0] 010111011` |
| `vpush.hi.32 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_hi_32` | `d[3:0] s1[3:0] s2[4:0] 100111011` |
| `vpush.hi.64 $d, $s1, $s2` | [eL](../operands.md#el) | `VPUSH_hi_64` | `d[3:0] s1[3:0] s2[3:0] x110111011` |
| `vpush.hi.8 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_hi_8` | `d[3:0] s1[3:0] s2[4:0] 000111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | see above | 1 |

### `vpush.lo.16`, `vpush.lo.32`, `vpush.lo.64`, `vpush.lo.8`

Slot `mv`.

| assembly | `s1` | definition | encoding |
|---|---|---|---|
| `vpush.lo.16 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_lo_16` | `d[3:0] s1[4:0] s2[3:0] 011111011` |
| `vpush.lo.32 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_lo_32` | `d[3:0] s1[4:0] s2[3:0] 101111011` |
| `vpush.lo.64 $d, $s1, $s2` | [eL](../operands.md#el) | `VPUSH_lo_64` | `d[3:0] s1[3:0] x s2[3:0] 111111011` |
| `vpush.lo.8 $d, $s1, $s2` | `r0`-`r31` | `VPUSH_lo_8` | `d[3:0] s1[4:0] s2[3:0] 001111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | see above | 1 |
| `s2` | read | `x0`-`x11` | 1, MV network |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
