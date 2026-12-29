---
title: No operation
mnemonics: [nop, nopa, nopb, nopm, nops, nopv, nopx, nopxm]
defs: ["NOP(A|B|M|S|V|X|XM)?"]
summary: Fills a bundle or one of its slots and does nothing.
group: Control flow and synchronization
control: {}
status: {}
api: []
see_also: [j, done]
---
## Description

`nop` is a bundle of 2 bytes that does nothing. The other names are what a bundle's empty slots hold when a bundle has at
least one other instruction: `nopa` and `nopb` (lda and ldb), `nops` (st), `nopm` (mv), `nopv` (vec), `nopx`
(alu) and `nopxm` (the long slot, in place of alu and mv). None of them changes a register or memory.

## Operation

    nothing

## Control and status

A `nop` raises none of the core events that instructions raise. `nopv`, `vclr` and `vmov.d` are the only instructions of the vec slot that do not
raise the vector event (37).

## Corner cases

* A bundle of only `nop` has 2 bytes. A longer bundle that does nothing holds a slot `nop` in every slot of its format, such as
  the 16-byte `nopa; nopb; nops; nopxm; nopv`, or a harmless instruction such as `mov r9, r9`. Compilers use them to align
  targets and loop ends without an extra cycle.
* The all-zero halfword is a `nop`, so zero-filled program memory runs as `nop`s.

## Timing

One cycle per bundle.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/nop.svg)

### `nop`

Slot `nop`.

| assembly | definition | encoding |
|---|---|---|
| `nop` | `NOP` | `0` |

### `nopa`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `nopa` | `NOPA` | `xxxxxxxxxx1011001111` |

### `nopb`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `nopb` | `NOPB` | `xxxxxxx000000x100` |

### `nopm`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `nopm` | `NOPM` | `xxxxxxxxx1101001010111` |

### `nops`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `nops` | `NOPS` | `xxxxxxxxxx1010110110` |

### `nopv`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `nopv` | `NOPV` | `xxxxxxxxxxxxxxx00001110000` |

### `nopx`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `nopx` | `NOPX` | `xxxxx000xxxx00000000` |

### `nopxm`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `nopxm` | `NOPXM` | `xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx000` |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
