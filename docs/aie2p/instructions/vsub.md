---
title: Vector integer subtract
mnemonics: [vsub.8, vsub.16, vsub.32]
defs: ["VSUB_(8|16|32)"]
summary: Subtracts the second vector from the first lane by lane, wrapping at the lane width.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::sub", "sub"]
see_also: [vadd, vaddsub, vsub-lt, vmaxdiff, veqz]
---
## Description

`vsub.8`, `vsub.16` and `vsub.32` compute `s1 - s2` on the 64 bytes, 32 halfwords or 16 words of two vector registers, modulo
the lane width.

## Operation

    for i in range(512 // w):              # w = 8, 16, 32
        d[i] = (s1[i] - s2[i]) mod 2**w

## Corner cases

Nothing saturates, whatever `crSat` holds. A lane of the difference is 0 exactly when the two lanes are equal.

## Notes

- There is no instruction that compares two vectors for equality. Peano builds `a == b` as `vsub` followed by [`veqz`](veqz.md).
- On bf16 vectors `vsub.16` and `veqz.16` give an equality in two instructions, where Peano's `le & ge` takes three. The two differ only for
  NaNs with equal bits ([compare](vlt.md#notes)).
- [`vsub_lt` and `vsub_ge`](vsub-lt.md) give the same difference together with a comparison mask.
- The lane size field of the encoding has 2 bits and three values in use. With the fourth value, 3, `vsub` does nothing, while `vsub_lt`
  subtracts halfwords (`vsub_lt.sz3`). Such codes are
  [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vsub.svg)

### `vsub.16`, `vsub.32`, `vsub.8`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vsub.16 $d, $s1, $s2` | `VSUB_16` | `d[3:0] s1[3:0] s2[3:0] 1011101011` |
| `vsub.32 $d, $s1, $s2` | `VSUB_32` | `d[3:0] s1[3:0] s2[3:0] 1101101011` |
| `vsub.8 $d, $s1, $s2` | `VSUB_8` | `d[3:0] s1[3:0] s2[3:0] 1001101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
