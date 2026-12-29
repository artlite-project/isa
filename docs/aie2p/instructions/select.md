---
title: Scalar select
mnemonics: [sel.eqz, sel.nez]
defs: [SEL_EQZ, SEL_NEZ]
summary: Copies one of two registers, chosen by whether r27 is zero.
group: Scalar arithmetic
control: {}
status: {}
api: ["?:"]
see_also: [compare]
---
## Description

`sel.eqz` takes the first source when `r27` is 0 and the second otherwise; `sel.nez` takes the first source when `r27`
is not 0. The condition register is always `r27`, and the whole register is tested. No flag is written: `srCarry` keeps its value.

## Operation

    sel.eqz: d0 = s0 if r27 == 0 else s1
    sel.nez: d0 = s0 if r27 != 0 else s1

## Timing

`r27` and both sources are read in cycle 1.

## Notes

The two differ only in which source comes first, so each is the other with the sources swapped. Because `r27` is fixed, a
comparison that feeds a select writes `r27`, or a `mov` brings its value there.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/select.svg)

### `sel.eqz`, `sel.nez`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `sel.eqz $d0, $s0, $s1, r27` | `SEL_EQZ` | `s0[4:0] d0[4:0] s1[4:0] 00100` |
| `sel.nez $d0, $s0, $s1, r27` | `SEL_NEZ` | `s0[4:0] d0[4:0] s1[4:0] 10100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |
| `s2` | read | `r27` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
