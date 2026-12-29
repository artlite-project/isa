---
title: Accumulator register copy
mnemonics: [vmov.d]
defs: [VMOV_D]
summary: Copies a 2048-bit accumulator register.
group: Moves and permutations of vectors
control: {}
status: {}
api: []
see_also: [vclr, vadd-acc]
---
## Description

`vmov.d` copies all 2048 bits of one accumulator register `dm0..dm4` into another, in the multiplier's slot (`vec`).

## Operation

    dst = acc1

## Notes

The bits are copied as they are. There is no configuration word, and no lane width, rounding or saturation is involved.

The [`vmov`](vmov.md) of the `mv` slot copies half an accumulator (`cml`, `cmh`) or a quarter (`bmll` .. `bmhh`), and other instructions can
read its result after 2 cycles. If it reads an accumulator 3 bundles after a `vadd`, `vsub`, `vaddmac` or `vaddmsc`, it
[gives that instruction a wrong second accumulator](vadd-acc.md#timing). `vmov.d` has no such conflict, neither way: its source is the
first accumulator input of the `vec` slot.

`vmov.d` does not raise the core event `vector`, which the other instructions of its slot raise, `vclr` and `nopv` excepted
([events](../core/events.md)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmov-acc.svg)

### `vmov.d`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vmov.d $dst, $acc1` | `VMOV_D` | `xxxxx dst[2:0] acc1[2:0] xxxxxxx011101x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
