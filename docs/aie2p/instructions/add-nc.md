---
title: Add without carry, in the move slot
mnemonics: [add.nc]
defs: [ADD_NC_mv_add_rr, ADD_NC_mv_add_ri]
summary: Adds a register and a register or an 8-bit constant into any scalar or address register, without touching srCarry.
group: Scalar arithmetic
control: {}
status: {}
api: ["+"]
see_also: [add-sub, mov, padd]
---
## Description

`add.nc` is an adder of the mv slot. Unlike the `add` of the alu slot it leaves `srCarry` alone ("nc": no carry), and its
destination can be any register that `mov` writes except the exponent registers: a general register, a pointer, a
modifier, a loop register, `sp`, a control or status register. The operands are general registers; the constant is signed,
-128 to 127.

## Operation

    b = s1 if the register form else sign_extend(imm)
    dst = (s0 + b) mod 2**32 mod 2**width(dst)     # the widths are on the page of mov

## Corner cases

The sum wraps and nothing saturates. A 20-bit destination keeps the low 20 bits of it, so `add.nc p0, r0, #-4` computes an
address modulo 2**20.

`s1` comes over a read port that the data of an `st r` or `movs r` of the same bundle use too, and the data of an `st.s8` or `st.s16` issued 6 bundles
before. If they name different registers, the sum is right, and the store or `movs` gets `s1` in place of its own register
([read ports](../core/hazards.md#read-ports)). The assembler accepts such bundles.

## Timing

The sources are read in cycle 1. An `r` destination is written through the port that the mv slot and the long slot share: when two of their results
reach `r` registers in one cycle, also different ones, only the one issued last is written ([write ports](../core/hazards.md#write-ports)). `vextract`
followed by `add.nc` in the next bundle leaves the sum. A destination in the `p`, `m`, `dn`, `dj` or `dc` registers uses the one port of its file that
loads, `mov`, `movxm` and `mova` share.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/add-nc.svg)

### `add.nc` `dst, s0, s1`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `add.nc $dst, $s0, $s1` | `ADD_NC_mv_add_rr` | `dst[6:0] s0[4:0] s1[4:0] 01010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvSclDst](../operands.md#mmvscldst) | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### `add.nc` `dst, s0, imm`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `add.nc $dst, $s0, #$imm` | `ADD_NC_mv_add_ri` | `dst[6:0] s0[4:0] imm[7:0] 00` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvSclDst](../operands.md#mmvscldst) | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `imm` | read | -128 to 127 | - |

### Conflicts

Of the form `ADD_NC_mv_add_rr` of `add.nc`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8`, some forms of `lda`, `lda.2d`, `lda.3d` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |
| in the same bundle | `mova`, `movs`, some forms of `mov.cph`, `movx` | both |
| in the same bundle | `mov.cph.nb*`, `mov.cph.tlast`, `mov.ph*`, `mov.tlast`, `st.tm*`, some forms of `mov`, `mov.cph`, `mov.nb`, `st`, `st.2d`, `st.3d` | the other |

Of the form `ADD_NC_mv_add_ri` of `add.nc`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6`, some forms of `lda`, `lda.2d`, `lda.3d` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |
| in the same bundle | `mova`, `movs`, some forms of `movx` | both |

<!-- end table -->
