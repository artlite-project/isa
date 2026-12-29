---
title: Accumulator clear
mnemonics: [vclr]
defs: [VCLR]
summary: Writes zeros into a 2048-bit accumulator register.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["aie::zeros", "broadcast_zero_to_v64acc32", "broadcast_zero_to_v32acc64"]
see_also: [vmov-acc, vmac]
---
## Description

`vclr` sets all 2048 bits of an accumulator register `dm0..dm4` to zero. It reads no register and takes no configuration word.

## Operation

    dst = 0

## Notes

A multiply-accumulate loop does not need it: with the zero_acc bit of its configuration word set, the first [`vmac`](vmac.md) starts from
zero.

`vclr` does not raise the core event `vector`, which the other instructions of its slot raise, `vmov.d` and `nopv` excepted
([events](../core/events.md)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vclr.svg)

### `vclr`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vclr $dst` | `VCLR` | `xxxxx dst[2:0] 111xxxxxxx011101x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
