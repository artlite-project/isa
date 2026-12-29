---
title: Division step
mnemonics: [divs]
defs: [DIVS]
summary: One step of restoring division; 32 of them divide two unsigned 32-bit numbers.
group: Scalar arithmetic
control: {}
status: {}
api: ["__builtin_aie2p_divstep", "/", "%"]
see_also: [abs, compare, select]
---
## Description

`divs d0, r31, s0, s1` produces one quotient bit. It works on a pair: the partial remainder in `s0` and, in `r31`, the
dividend bits not yet used with the quotient bits found so far below them. The pair shifts left by one bit, and the
divisor `s1` is subtracted from the new remainder if it fits; the bit that says whether it did enters `r31` from the
right. `d0` gets the new remainder and `r31` the shifted word.

There is no divide instruction. After 32 steps that start from a remainder of 0, `r31` holds the quotient and `d0` the
remainder.

## Operation

    t = ((s0 << 1) | (r31 >> 31)) mod 2**32        # the bit shifted out of s0 is lost
    q = 1 if t >= s1 else 0                        # unsigned
    rem = t - s1 if q else t
    low = ((r31 << 1) | q) mod 2**32
    d0 = rem;  r31 = low                           # if d0 is r31: r31 = rem | low

The unsigned division built from it (`a / b`, `a % b`):

    r31 = a; rem = 0
    repeat 32: divs rem, r31, rem, b
    quotient = r31; remainder = rem

The signed one divides the magnitudes and puts the signs back:

    r31 = abs(a); rem = 0; 32 steps with abs(b)
    quotient  = -r31 if (a < 0) != (b < 0) else r31        # xor, lt 0, sub from 0, sel.nez
    remainder = -rem if a < 0 else rem

## Control and status

No control register changes the step, and no flag is read or written. The `abs` in the signed sequences overwrites
`srCarry`.

## Corner cases

* The step compares 32 bits only. Nothing is lost as long as the shifted remainder fits: in a division that starts from
  remainder 0 it always does, for divisors above 2**31 too, because the remainder is below 2**i after `i` steps. A step from
  a remainder of 2**31 or more loses its top bit.
* The same 32 steps divide 64 bits by 32: `r31` = low word, `s0` of the first step = high word. With high < divisor <= 2**31
  the quotient and the remainder are exact; a larger divisor can lose bits.
* A dividend known to be below 2**n needs only `n` steps: `r31 = a << (32 - n)`, remainder 0. `r31` then holds the quotient
  and `d0` the remainder.
* Division by 0 does not trap: each step subtracts 0, so the unsigned sequence gives a quotient of 0xFFFFFFFF and the
  dividend as remainder. The signed one gives -1 for `a >= 0` and 1 for `a < 0`, and the remainder `a`.
* -2**31 / -1 gives -2**31 with remainder 0.
* The encoding allows `d0` = `r31`, and Peano's assembler accepts it without a warning. `r31` then holds the bitwise OR of the two results. The two
  results need two registers, so a register allocator must not choose this.
* `s0`, `s1` and `d0` may be the same register in any combination, `r31` as a source included: all inputs are read first.

## Timing

All sources are read in cycle 1. The quotient word in `r31` behaves like an alu-slot result: a write of `r31` by the mv slot that lands in the same
cycle is ORed with it ([the `r` registers](../core/hazards.md#the-r-registers)). This is also why `d0` = `r31` gives an OR.

## Notes

Peano compiles `/` and `%` to calls of `__udivsi3`, `__umodsi3`, `__divsi3` and `__modsi3`, also with a constant divisor
(`x / 7` signed, `x % 7`, and a signed `x % 8`). Exceptions are an unsigned `x / 7`, which becomes a call of `__muldi3` and
shifts, and divisions by powers of two, which become shifts. Each of the four routines is 32 `divs` in a row (the last ones in
the delay slots of the return) with no early exit, so its time does not depend on the operands. They equal C's division on all
operands tested. In a kernel loop the call keeps the loop from being pipelined; the steps written inline with
`__builtin_aie2p_divstep`, as many as the dividend has bits, avoid it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/divs.svg)

### `divs`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `divs $d0, r31, $s0, $s1` | `DIVS` | `s0[4:0] d0[4:0] s1[4:0] 11000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `sd_out` | written | `r31`, the register of `sd` | 1 |
| `sd` | read | `r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

- Peano's builtins: `__builtin_aie2p_divstep`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
