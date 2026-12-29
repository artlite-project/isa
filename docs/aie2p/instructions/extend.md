---
title: Scalar sign and zero extension
mnemonics: [extend.s8, extend.s16, extend.u8, extend.u16]
defs: ["EXTEND_(s|u)(8|16)"]
summary: Widens the low 8 or 16 bits of a register to 32 bits, with sign or with zeros.
group: Scalar arithmetic
control: {}
status: {}
api: ["(int8_t)", "(int16_t)", "(uint8_t)", "(uint16_t)"]
see_also: [shift, logic]
---
## Description

The low byte or halfword of the source is kept and the upper bits are filled with its top bit (`.s`) or with zeros
(`.u`). The upper bits of the source do not matter. No flag is written: `srCarry` keeps its value.

## Operation

    w = 8 or 16
    v = s0 & (2**w - 1)
    d0 = v                                        # .u8, .u16
    d0 = v - 2**w if v >> (w - 1) else v          # .s8, .s16   (as 32 bits)

## Timing

The source is read in cycle 1.

## Notes

Peano compiles `x & 255` and `x & 65535` to `extend.u8` and `extend.u16`, which needs no register for the mask.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/extend.svg)

### `extend.s16`, `extend.s8`, `extend.u16`, `extend.u8`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `extend.s16 $d0, $s0` | `EXTEND_s16` | `s0[4:0] d0[4:0] 0011100000` |
| `extend.s8 $d0, $s0` | `EXTEND_s8` | `s0[4:0] d0[4:0] 0010100000` |
| `extend.u16 $d0, $s0` | `EXTEND_u16` | `s0[4:0] d0[4:0] 0101100000` |
| `extend.u8 $d0, $s0` | `EXTEND_u8` | `s0[4:0] d0[4:0] 0100100000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
