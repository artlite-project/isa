---
title: Count leading zeros, leading sign bits and set bits
mnemonics: [clz, clb, popcount]
defs: [CLZ, CLB, POPCOUNT]
summary: Counts a register's leading zeros, its leading bits equal to the sign, or its 1 bits.
group: Scalar arithmetic
control: {}
status: {}
api: ["__builtin_clz", "clb", "__builtin_aie2p_clb", "__builtin_popcount", "population_count"]
see_also: [shift, abs]
---
## Description

`clz` counts the 0 bits above the highest 1. `clb` counts the bits from bit 31 down that are equal to bit 31, bit 31
itself included: the leading ones of a negative number, the leading zeros of a non-negative one. `popcount` counts the 1
bits. No flag is written: `srCarry` keeps its value.

## Operation

    clz:      d0 = 32 - bit_length(s0)      # s0 unsigned; bit_length(0) = 0
    clb:      d0 = clz(~s0 if s0 & 0x80000000 else s0)
    popcount: d0 = number of 1 bits of s0

## Corner cases

| s0 | clz | clb | popcount |
|---|---|---|---|
| 0 | 32 | 32 | 0 |
| 0xFFFFFFFF | 0 | 32 | 32 |
| 0x80000000 | 0 | 1 | 1 |
| 0x7FFFFFFF | 1 | 1 | 31 |

`clb` is from 1 to 32. The number of redundant sign bits (`__builtin_clrsb`) is `clb - 1`.

## Timing

The source is read in cycle 1.

## Notes

In Peano's `aie2p_scalar.h` only `clb(int)` is the `clb` instruction: `clb(unsigned)` is `__builtin_clz`, so the type of
the argument picks the instruction. `__builtin_clrsb` compiles to `ashl`, `xor`, `clz`, `add -1` although `clb` and one
`add` give it ([differences](../differences.md#peano-slower-code-than-the-instructions-allow)).

There is no count of trailing zeros. `popcount(~x & (x - 1))` gives it for every `x`, 32 for 0 included; Peano uses it for
`__builtin_ctz`, with a `sel` for 0 that changes nothing.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/count-bits.svg)

### `clb`, `clz`, `popcount`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `clz $d0, $s0` | `CLZ` | `s0[4:0] d0[4:0] 0001100000` |
| `clb $d0, $s0` | `CLB` | `s0[4:0] d0[4:0] 0000100000` |
| `popcount $d0, $s0` | `POPCOUNT` | `s0[4:0] d0[4:0] 1001100000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |

- Peano's builtins: `__builtin_aie2p_clb`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
