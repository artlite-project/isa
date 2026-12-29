---
title: Scalar shifts
mnemonics: [ashl, lshl]
defs: [ASHL, LSHL]
summary: Shifts a 32-bit register left or right by a signed amount from a register; ashl keeps the sign on a right shift.
group: Scalar arithmetic
control: {}
status: {}
api: ["<<", ">>"]
see_also: [logic, count-bits, extend]
---
## Description

One instruction shifts both ways: a non-negative amount shifts left, a negative amount shifts right by its magnitude.
`lshl` fills a right shift with zeros, `ashl` with copies of bit 31. A left shift is the same for both.

The amount is the whole 32-bit register, but it does not saturate: its sign (bit 31) is the direction, and only the low
5 bits of its magnitude are the distance.

## Operation

    # u32(x), s32(x): the 32 bits of x read as an unsigned, as a signed number
    n = s32(s1)
    k = |n| & 31
    if n >= 0:  d0 = (s0 << k) mod 2**32
    else:       d0 = lshl: u32(s0) >> k        ashl: s32(s0) >> k

## Corner cases

| amount | result |
|---|---|
| 0, 32, -32, 64, -64, ... | s0 unchanged |
| 33 | left by 1 |
| -33 | right by 1 |
| 63 / -63 | left / right by 31 |
| 0x80000000 (-2**31) | s0 unchanged |
| 0x80000001 | right by 31 |
| 0x7FFFFFFF | left by 31 |

The distance is at most 31, so no amount shifts every bit out: a shift by 32 or more places in C-like code needs a `sel`.
The distance of a negative amount is not its low 5 bits: -1 shifts right by 1, not by 31. No flag is written.

## Timing

The value and the amount are read in cycle 1.

## Notes

There is no separate right shift. Peano compiles `x >> n` to `sub` (0 - n) and then `lshl` / `ashl`, and a right shift by a
constant to a `mova` of the negated constant; the immediate form of the shift does not exist.

A distance that a program computes modulo 32 for x86 or RISC-V cannot be used as it is: there an amount of -1 means 31, here
it means one place to the right. The wrap at 32 helps in one case, a rotation. For `n` from 0 to 31, `(x << n) | (x >> (32 -
n))` is `lshl a, x, n`, `add t, n, #-32`, `lshl b, x, t`, `or d, a, b`: for `n` = 0 both shifts leave `x` unchanged. Peano
emits masks and subtractions for the same C expression. The two shifts of two *different* words (a funnel shift) still need
a case for `n` = 0.

The direction is bit 31 of the amount register and no operand of its own, as AM027 has it ([differences](../differences.md#am027)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/shift.svg)

### `ashl`, `lshl`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `ashl $d0, $s0, $s1` | `ASHL` | `s0[4:0] d0[4:0] s1[4:0] 11101` |
| `lshl $d0, $s0, $s1` | `LSHL` | `s0[4:0] d0[4:0] s1[4:0] 11011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
