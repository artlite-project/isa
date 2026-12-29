---
title: Move an immediate into a register
mnemonics: [mov, mova, movx, movxm]
defs: [MOV_alu_mv_mv_mv_cg, MOVA, MOVX_alu_cg, MOVXM]
summary: Writes a sign-extended constant of 11 or 32 bits into a scalar register.
group: Moves and constants
control: {}
status: {}
api: []
see_also: [mov, movx-cr, add-nc]
---
## Description

Four encodings of "register = constant", one in each slot group, so that a bundle can set a register next to other work:

| instruction | slot | constant | destinations |
|---|---|---|---|
| `mova` | lda | 11 bits, -1024 to 1023 | r, p, m, dn, dj, dc, lc |
| `movx` | alu | 11 bits | r, lc |
| `mov` | mv | 11 bits | every register in the table on the page of `mov` except el, eh and core_id |
| `movxm` | long | 32 bits | the same as `mov` |

## Operation

    v = sign_extend(imm)
    dst = v mod 2**width(dst)          # the widths are on the page of mov

## Control and status

Writing a status register replaces its value, so a constant 0 clears a sticky flag.

## Corner cases

- A negative constant in a `p`, `dn` or `dc` register is its 20-bit two's complement: `mova p0, #-1` gives 0xfffff.
- A narrow destination keeps only the low bits: `movxm crSat, #7` leaves 3.
- In the wider registers the constant arrives sign-extended: `mova lc, #-1` and `mov r0, #-1` give 0xffffffff.

## Timing

The value is written in cycle 1: the next bundle reads it. Two writes of one register in the same cycle depend on the ports
([write ports](../core/hazards.md#write-ports)):

* `r`: `mova` uses the port of the loads and of the multiplier and wins over their results. `mov` and `movxm` share the other port with the results
  of the mv and long slots: of two in one cycle, also into different registers, the one issued last is written. A `movx`, or another result of the
  alu slot, that lands in the same register as one of the mv or long slot is ORed with it.
* `p`, `m`, `dn`, `dj`, `dc`: `mova`, `mov`, `movxm` and loads (`movs` too, for `m`, `dn` and `dj`) share one write port per register file. Of two
  results in one cycle that were issued in different bundles, the later one is written, also when they go to different registers of the file. Two or
  three results of one bundle are ORed, and the OR goes to the register of the mv or long slot, else of the st slot, else of the lda slot; the others
  keep their old values. Pointer and counter steps, and `movs` into `p` and `dc`, have ports of their own and are ORed with the constant.

A constant move raises no core event.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-imm.svg)

### `mov`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov $dst, #$i` | `MOV_alu_mv_mv_mv_cg` | `dst[6:0] i[10:0] 0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvSclDstCg](../operands.md#mmvscldstcg) | 1 |
| `i` | read | -1024 to 1023 | - |

- Peano's builtins: `__builtin_aie2p_set_ctrl_reg`.

### `mova`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `mova $dst, #$i` | `MOVA` | `i[10:0] dst[6:0] 00` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mLdaCg](../operands.md#mldacg) | 1 |
| `i` | read | -1024 to 1023 | - |

### `movx`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `movx $dst, #$i` | `MOVX_alu_cg` | `i[10:6] dst[5:0] i[5:0] 010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31`, `lc` | 1 |
| `i` | read | -1024 to 1023 | - |

### `movxm`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `movxm $dst, #$i` | `MOVXM` | `i[31:12] dst[6:0] i[11:0] 001` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvSclDstCg](../operands.md#mmvscldstcg) | 1 |
| `i` | read | -2147483648 to 2147483647 | - |

### Conflicts

Of `mov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6`, some forms of `lda`, `lda.2d`, `lda.3d` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |
| in the same bundle | `mova`, `movs`, some forms of `movx` | both |

Of `mova`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 3 cycles before | `inv`, `invsqrt`, `sqrt` | the other |
| 1 cycle before | `mac`, `msc`, `mul`, some forms of `mov` | the other |
| in the same bundle | `add.nc`, `movs`, `movxm`, some forms of `mov` | both |

Of `movx`: none, with any instruction up to 8 cycles before or after.

Of `movxm`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6`, some forms of `lda`, `lda.2d`, `lda.3d` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |
| in the same bundle | `mova`, `movs` | both |

<!-- end table -->
