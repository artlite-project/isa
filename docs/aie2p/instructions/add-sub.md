---
title: Scalar add and subtract, with and without carry
mnemonics: [add, adc, sub, sbc]
defs: [ADD_alu_r_rr, ADC, SUB, SBC]
summary: Adds or subtracts two 32-bit registers and writes the carry or the borrow to srCarry.
group: Scalar arithmetic
control: {}
status: {srCarry: "the carry out of bit 31 (add, adc) or the borrow (sub, sbc: 1 if the exact difference of the unsigned operands, less srCarry for sbc, is negative); written by every form, not sticky"}
api: ["+", "-"]
see_also: [add-immediate, compare]
---
## Description

`add` and `sub` compute the 32-bit sum or difference of two general registers; `adc` and `sbc` also add or subtract
`srCarry`, so that a chain of them works on wider integers: `add` on the low words, then `adc` on the next ones. The four
forms wrap; nothing saturates.

`srCarry` is a borrow after a subtraction, as on x86, not an inverted carry as on Arm. `adc` and `sbc` are the only scalar arithmetic
instructions that read it.

## Operation

    a, b = s0, s1                  # read as unsigned numbers
    add:  t = a + b                adc:  t = a + b + srCarry
    sub:  t = a - b                sbc:  t = a - b - srCarry
    d0 = t mod 2**32
    srCarry = bit 32 of t          # for sub and sbc: 1 when t < 0

## Timing

Both sources and `srCarry` are read in cycle 1. The new `srCarry` is ready for an `adc` or `sbc` in the next bundle. A `mov` to `srCarry` in the
bundle of an addition or a subtraction is lost: the instruction reads the old carry and its own new one stays.

If a result of another instruction lands in `d0`'s register in the same cycle, the two disturb each other
([two results for one register](../core/hazards.md#two-results-for-one-register)):

* A result of the mv slot (`add` and `mov` in one bundle, or `vextract` one bundle before the `add`) is ORed with the sum.
* A slower instruction of the alu slot wins: `mul r8` followed by `add r8` in the next bundle leaves the product in `r8`. The `add` still writes its
  `srCarry`. A load and a `mova` win over the `add` too.

## Notes

The form with an immediate, `add r, r, #imm`, has [a page of its own](add-immediate.md).

`srCarry` can be turned into a mask: `sbc d, r, r` (the same register twice) gives `-srCarry`, 0 or all ones, and leaves
`srCarry` as it was. After `sub` this is the mask of an unsigned "less than", after `abs` the mask of a negative input.
`adc d, r, r` shifts left by one and brings `srCarry` in at the bottom, so `add lo, lo, lo` and `adc hi, hi, hi` double a
64-bit number.

Peano has no pattern for `adc` or `sbc` and no intrinsic: a 64-bit addition in C compiles to `add`, `ltu`, `add`, `add`,
which recovers the carry with a comparison, where `add` and `adc` would be two instructions
([differences](../differences.md#peano-slower-code-than-the-instructions-allow)). `adc` and `sbc` are for assembly.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/add-sub.svg)

### `add`, `sub`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `add $d0, $s0, $s1` | `ADD_alu_r_rr` | `s0[4:0] d0[4:0] s1[4:0] 00001` |
| `sub $d0, $s0, $s1` | `SUB` | `s0[4:0] d0[4:0] s1[4:0] 00011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |
| `srCarry` | written | always | 1 |

### `adc`, `sbc`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `adc $d0, $s0, $s1` | `ADC` | `s0[4:0] d0[4:0] s1[4:0] 00101` |
| `sbc $d0, $s0, $s1` | `SBC` | `s0[4:0] d0[4:0] s1[4:0] 00111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |
| `srCarry` | read | always | 1 |
| `srCarry` | written | always | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
