---
title: Scalar absolute value
mnemonics: [abs]
defs: [ABS]
summary: The absolute value of a signed 32-bit register; srCarry takes the input's sign.
group: Scalar arithmetic
control: {}
status: {srCarry: "bit 31 of the input (1 when the input is negative); written every time, not sticky"}
api: ["abs", "__builtin_abs"]
see_also: [compare, select]
---
## Description

`abs` negates its operand when it is negative. The result wraps: there is no saturation. `srCarry` records whether the
input was negative.

## Operation

    a = s32(s0)                   # the 32 bits read as a signed number
    d0 = |a| mod 2**32
    srCarry = 1 if a < 0 else 0

## Corner cases

`abs` of -2**31 is 0x80000000, which is -2**31 again when read as signed and 2**31 when read as unsigned (the division
routines use it that way). `srCarry` is then 1.

## Timing

The source is read in cycle 1. A `mov` to `srCarry` in the same bundle is lost: the flag that `abs` writes stays.

## Notes

An `abs` between two instructions of a carry chain destroys the carry.

`sbc d, r, r` (the same register twice) right after `abs` turns the flag into a mask, all ones for a negative input: with
it, `(x ^ mask) - mask` gives the sign back to a result computed from the magnitude.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/abs.svg)

### `abs`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `abs $d0, $s0` | `ABS` | `s0[4:0] d0[4:0] 1000100000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `srCarry` | written | always | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
