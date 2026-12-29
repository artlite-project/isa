---
title: Scalar bitwise logic
mnemonics: [and, or, xor]
defs: [AND, OR, XOR]
summary: Bitwise AND, OR or XOR of two 32-bit registers.
group: Scalar arithmetic
control: {}
status: {}
api: ["&", "|", "^"]
see_also: [shift]
---
## Description

The three operations combine two general registers bit by bit. They write no status flag and leave `srCarry` as it is.

## Operation

    d0 = s0 & s1        # or: s0 | s1, xor: s0 ^ s1

## Timing

Both sources are read in cycle 1.

## Notes

There is no `not`; `xor` with a register that holds -1 does it. `or d, s, s` copies a register in the alu slot. Peano uses it when the mv slot is
taken.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/logic.svg)

### `and`, `or`, `xor`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `and $d0, $s0, $s1` | `AND` | `s0[4:0] d0[4:0] s1[4:0] 01001` |
| `or $d0, $s0, $s1` | `OR` | `s0[4:0] d0[4:0] s1[4:0] 01011` |
| `xor $d0, $s0, $s1` | `XOR` | `s0[4:0] d0[4:0] s1[4:0] 01101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
