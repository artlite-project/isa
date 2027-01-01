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

`s1` comes over the read port of the `r` operand of the `st` slot: the data of an `st r`, `st.tm`, `movs r` or stream write of the same bundle, the `id` of a
`mov.ph` or `mov.cph`, and the data of an `st.s8` or `st.s16` issued 6 bundles before. If they name different registers, the sum is right, and the other
instruction gets `s1` in place of its own register ([read ports](../core/hazards.md#read-ports)). The assembler accepts such bundles.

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

Of `add.nc` `dst, s0, s1`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the r registers](../core/hazards.md#write-ports-of-the-r-registers): `mv` and `lng` slots | `dst` | 1 | 1 to 6 cycles before |
| [Write ports of the address registers](../core/hazards.md#write-ports-of-the-address-registers) | `dst` | 1 | in the same bundle; 6 cycles before |
| [Write ports of the sign registers](../core/hazards.md#write-ports-of-the-sign-registers) | `dst` | 1 | in the same bundle |
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `s1` | 1 | in the same bundle; 6 cycles before |

Of `add.nc` `dst, s0, imm`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the r registers](../core/hazards.md#write-ports-of-the-r-registers): `mv` and `lng` slots | `dst` | 1 | 1 to 6 cycles before |
| [Write ports of the address registers](../core/hazards.md#write-ports-of-the-address-registers) | `dst` | 1 | in the same bundle; 6 cycles before |
| [Write ports of the sign registers](../core/hazards.md#write-ports-of-the-sign-registers) | `dst` | 1 | in the same bundle |

<!-- end table -->
