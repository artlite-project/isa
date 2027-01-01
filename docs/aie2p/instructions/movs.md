---
title: Move into an address register from the store unit
mnemonics: [movs]
defs: [MOVS]
summary: Copies a general or address register into an address register, in the st slot.
group: Moves and constants
control: {}
status: {}
api: []
see_also: [mov, padd]
---
## Description

`movs` is the move of the store unit's slot: it sets up pointers, modifiers and the registers of 2D and 3D addressing while
the other slots load and compute. The source is a general register or an address register (p, m, dn, dj, dc), the destination
an address register. It has no immediate form: a constant in this slot has to come from another register.

## Operation

    dst = src mod 2**20                # the low 20 bits

## Corner cases

A 32-bit source loses its upper 12 bits. In `m` and `dj` bit 19 is the sign, whatever register the value comes from.

## Timing

The destination is written in cycle 1. The ports of the destination differ by file ([write ports](../core/hazards.md#write-ports)):

* `m`, `dn`, `dj`: `movs` shares the write port of the file with loads, `mov`, `movxm` and `mova`. Of two results from different bundles that land in
  one cycle, that of the later instruction is written, even if they are for different registers of the file; the other register keeps its old value.
  Two or three results of one bundle are ORed. The OR goes to the register of the mv or long slot, else to that of `movs`.
* `p`, `dc`: `movs` has a port of its own. Its result is ORed with any other one that lands in the same register in the same cycle, a load included.

A general register as the source comes over the read port of the `st` slot's `r` operand, which the second source of `add.nc` and the data of an `st.s8` or
`st.s16` use too. All readers that meet there get the register of the instruction issued last ([read ports](../core/hazards.md#read-ports)). In one bundle with
`add.nc`, `movs` gets `add.nc`'s second source. A `movs` 6 bundles after an `st.s8` or `st.s16` makes that store write the register of the `movs`.

A `p`, `m`, `dn`, `dj` or `dc` register as the source does not come over the read bus that `mov`, `st`, stream writes and register jumps share.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/movs.svg)

### `movs`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `movs $dst, $src` | `MOVS` | `dst[5:0] src[6:0] 0010110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `p0`-`p7`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7` | 1 |
| `src` | read | `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7` | 1 |

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the address registers](../core/hazards.md#write-ports-of-the-address-registers): `m`, `dn`, `dj` | `dst` | 1 | in the same bundle; 6 cycles before |
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `src` | 1 | in the same bundle; 6 cycles before |

<!-- end table -->
