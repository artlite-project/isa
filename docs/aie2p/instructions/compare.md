---
title: Scalar comparisons
mnemonics: [eq, ne, lt, ltu, ge, geu, eqz, nez]
defs: [EQ, NE, LT, LTU, GE, GEU, EQZ, NEZ]
summary: Compares two 32-bit registers, or one with zero, and writes 1 or 0 to a register.
group: Scalar arithmetic
control: {}
status: {}
api: ["==", "!=", "<", ">=", ">", "<="]
see_also: [select, add-sub]
---
## Description

The result of a comparison is a number in a general register: 1 for true, 0 for false, with all other bits 0. There are no
condition flags: a branch or a `sel` tests a register. `lt` and `ge` compare signed values, `ltu` and `geu` unsigned
ones; `eqz` and `nez` compare one register with 0.

## Operation

    # u32(x), s32(x): the 32 bits of x read as an unsigned, as a signed number
    eq:  d0 = s0 == s1              ne:  d0 = s0 != s1
    lt:  d0 = s32(s0) <  s32(s1)    ltu: d0 = u32(s0) <  u32(s1)
    ge:  d0 = s32(s0) >= s32(s1)    geu: d0 = u32(s0) >= u32(s1)
    eqz: d0 = s0 == 0               nez: d0 = s0 != 0

## Timing

Both sources are read in cycle 1.

## Notes

`>` and `<=` are `lt` and `ge` with the operands swapped. `srCarry` is not written, so a comparison can stand between
the two halves of a carry chain; `ltu` of a sum and one addend recovers a carry, which is how Peano adds 64-bit numbers.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/compare.svg)

### `eq`, `ge`, `geu`, `lt`, `ltu`, `ne`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `eq $d0, $s0, $s1` | `EQ` | `s0[4:0] d0[4:0] s1[4:0] 01111` |
| `ne $d0, $s0, $s1` | `NE` | `s0[4:0] d0[4:0] s1[4:0] 10001` |
| `lt $d0, $s0, $s1` | `LT` | `s0[4:0] d0[4:0] s1[4:0] 10101` |
| `ltu $d0, $s0, $s1` | `LTU` | `s0[4:0] d0[4:0] s1[4:0] 11001` |
| `ge $d0, $s0, $s1` | `GE` | `s0[4:0] d0[4:0] s1[4:0] 10011` |
| `geu $d0, $s0, $s1` | `GEU` | `s0[4:0] d0[4:0] s1[4:0] 10111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### `eqz`, `nez`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `eqz $d0, $s0` | `EQZ` | `s0[4:0] d0[4:0] 0110100000` |
| `nez $d0, $s0` | `NEZ` | `s0[4:0] d0[4:0] 0111100000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
