---
title: Move into a control register
mnemonics: [movx]
defs: [MOVX_mvx_cr_imm, MOVX_mvx_cr_r]
summary: Writes a general register or a 5-bit constant into one of the control registers, in the alu slot.
group: Moves and constants
control: {}
status: {}
api: ["aie::set_saturation", "aie::set_rounding"]
see_also: [mov, mov-imm]
---
## Description

`movx` sets a mode of the core: saturation, rounding, the signedness that vector instructions assume for their inputs, the
masks of the floating-point flags. The source is a constant from 0 to 31 or a general register.

The destinations are `crSat`, `crRnd`, `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask`, `crSRSMode`, `crUPSMode`, `crUnpackSize`, `crPackSize`, the
ten sign registers (`srsSign0`, `srsSign1`, and the same of `ups`, `pack`, `unpack` and `vadd`), `crSCDEn` and `crMCDEn`.
[Registers](../registers.md#control-and-status) says what they do. Status registers and the 8-bit masks are written with [`mov`](mov.md) or
[`movxm`](mov-imm.md).

## Operation

    cr = src mod 2**width(cr)

| destination | width in bits |
|---|---|
| `crSat` | 2 |
| `crRnd` | 4 |
| `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask` | 5 |
| every other one | 1 |

## Control and status

The written register is the only state that changes.

## Corner cases

The constant is unsigned. Bits above the register's width are dropped, without an error: `movx crRnd, #31` leaves 15.

## Timing

The value is written in cycle 1; [timing](../core/timing.md#when-a-control-register-is-read) has the cycle in which each instruction reads it. No
write of a control register has priority over another ([two results for one register](../core/hazards.md#two-results-for-one-register)):

* A `movx` and a `mov` of one bundle into the same register are ORed.
* The sign registers have one write port per pair (`srsSign0` / `srsSign1`, `upsSign0` / `upsSign1`, `packSign0` / `packSign1`, `unpackSign0` /
  `unpackSign1`, `vaddSign0` / `vaddSign1`). Of two results in one cycle for one pair the one issued last is written; two of one bundle are ORed into
  the register of the mv or long slot (a `mov`, not the `movx`).
* The other control registers share no port: results in two different ones in one cycle are both written.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/movx-cr.svg)

### `movx` `dst, src`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `movx $dst, #$src` | `MOVX_mvx_cr_imm` | `src[4:0] 011 dst[4:0] 0000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mCRm](../operands.md#mcrm) | 1 |
| `src` | read | 0 to 31 | - |

### `movx` `dst, src` (`MOVX_mvx_cr_r`)

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `movx $dst, $src` | `MOVX_mvx_cr_r` | `src[4:0] 111 dst[4:0] 0000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mCRm](../operands.md#mcrm) | 1 |
| `src` | read | `r0`-`r31` | 1 |

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the sign registers](../core/hazards.md#write-ports-of-the-sign-registers) | `dst` | 1 | in the same bundle |

<!-- end table -->
