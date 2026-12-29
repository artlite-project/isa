---
title: Scalar register move
mnemonics: [mov]
defs: [MOV_alu_mv_mv_mv_scl, "MOV_alu_mv_mv_mv_e_mv_.*"]
summary: Copies a scalar, address, control, status or exponent register into another, cutting or extending it to the destination's width.
group: Moves and constants
control: {}
status: {}
api: [get_coreid, "__builtin_aie2p_get_coreid"]
see_also: [mov-imm, movs, movx-cr, mov-delayed, mov-cntr]
---
## Description

`mov` copies one scalar register into another. The registers have different widths, so the move also converts. The source is first read as a 32-bit
number, in which each narrow register is extended by its own rule. The destination then keeps as many low bits as it has.

| register | bits | read as 32 bits |
|---|---|---|
| r0-r31, lc, el0-el11, eh0-eh11 | 32 | as written |
| p0-p7, dn0-dn7, dc0-dc7, lr, ls, le, sp, core_id | 20 | zero-extended |
| m0-m7, dj0-dj7 | 20 | sign-extended |
| s0-s3 | 6 | zero-extended |
| crSat, srSS0 | 2 | zero-extended |
| crRnd | 4 | zero-extended |
| crFPMask, crF2IMask, crF2FMask, crF2BMask, srFPFlags, srF2IFlags, srF2FFlags, srF2BFlags | 5 | zero-extended |
| crFPNlfMask, crFPCnvFx2FlMask, crFPCnvFl2FxMask, srFPNlf, srFPCnvFx2Fl, srFPCnvFl2Fx | 8 | zero-extended |
| every other control or status register | 1 | zero-extended |

`core_id` can only be read. It is `column << 16 | row` of the tile on which the core runs; the core tiles are in rows 2 to 5.

The exponent registers (`el`, `eh`) move among themselves and to and from the general registers only. No source and no
destination has a side effect: reading a status register does not clear it.

## Operation

    v = extend32(src)                 # zero- or sign-extended by the source's width
    dst = v mod 2**width(dst)

## Control and status

A move into a status register replaces its value: writing 0 clears a sticky flag, writing 1 sets it. A move into a control
register changes how later instructions compute. No move sets a flag of its own or raises a core event. A `mov` to `srCarry` in the bundle of an
instruction that writes `srCarry` is lost.

## Corner cases

- A move from `m` or `dj` to a wider register brings the sign along: `mov r0, m0` with m0 = -64 gives 0xffffffc0, `mov p0,
  m0` gives 0xfffc0.
- A move from `p`, `dn`, `dc` or `sp` to `m` or `dj` keeps the 20 bits, so bit 19 becomes the sign.
- `sp` keeps all of its 20 bits: a value that is not a multiple of 4 or 16 is kept as written.
- `ls` and `le` keep 20 bits, `lc` keeps 32.
- A `mov` from a `p`, `m`, `dn`, `dj`, `dc` or `sp` register shares one read bus with the other instructions of its bundle that read such a register
  as data: a scalar `st`, a stream write (`mov ms, src`), and the target of `j p`, `jl p` and `jnzd`. If their registers are of different files, each
  of them gets the bitwise OR of these registers. If two are of one file, both get the `mov`'s source, so an `st` of one `dj` register beside a `mov`
  of another stores the `mov`'s source. A register jump therefore must not share a bundle with a `mov` of one of these registers, unless the `mov`'s
  source is the jump's pointer itself ([j](j.md#another-read-of-an-address-register-in-the-bundle)).

## Timing

The value is written in cycle 1; the exponent forms write in cycle 2.

Two results can land in one register in the same cycle: from two instructions of one bundle, or from a slow and a fast one. This gives no error. What
the register then holds ([two results for one register](../core/hazards.md#two-results-for-one-register)):

| register | what it holds |
|---|---|
| `r` | the result of the highest [rank](../core/hazards.md#the-r-registers): a load that lands with a `mov` stays. A result of the alu slot and one of the mv or long slot: the bitwise OR. Two of the mv or long slot: the one issued last |
| `p`, `m`, `dn`, `dj`, `dc` | of two results of loads, `mova`, `mov`, `movxm` (and `movs` for `m`, `dn`, `dj`) from different bundles the later one, so a `mov` can drop a load; two of one bundle: the bitwise OR. A pointer or counter step (and `movs` for `p` and `dc`) is ORed with everything |

Two results for *different* registers disturb each other if they come over one write port ([write ports](../core/hazards.md#write-ports)). The result
issued last is written, and the other register keeps its old value.

- For an `r` destination, `mov` shares its port with `add.nc`, `vextract`, `vlt`, `vge`, `veqz`, `movxm` and `mov.dN`. A compare such as `vmax_lt`,
  which writes its flags to a fixed register, can land in the same cycle as a `mov` without a conflict.
- For `p`, `m`, `dn`, `dj` and `dc` there is one port per file for loads, `mova`, `mov` and `movxm` (and `movs` for `m`, `dn`, `dj`). Two or three
  results of one bundle are ORed, and the OR goes to the register of the mv or long slot, else of the st slot, else of the lda slot.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov.svg)

### `mov` `dst, src`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov $dst, $src` | `MOV_alu_mv_mv_mv_scl` | `dst[6:0] src[6:0] 00000111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvSclDst](../operands.md#mmvscldst) | 1 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

- Peano's builtins: `__builtin_aie2p_get_coreid`, `__builtin_aie2p_get_ctrl_reg`, `__builtin_aie2p_get_status_reg`, `__builtin_aie2p_set_ctrl_reg`, `__builtin_aie2p_set_status_reg`.

### `mov` `dst, src` (`MOV_alu_mv_mv_mv_e_mv_eh_to_eh` .. `MOV_alu_mv_mv_mv_e_mv_el_to_el`)

Slot `mv`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `mov $dst, $src` | `eh0`-`eh11` | `eh0`-`eh11` | `MOV_alu_mv_mv_mv_e_mv_eh_to_eh` | `dst[3:0] 10 src[3:0] 100011100111` |
| `mov $dst, $src` | `el0`-`el11` | `eh0`-`eh11` | `MOV_alu_mv_mv_mv_e_mv_eh_to_el` | `dst[3:0] 00 src[3:0] 100011100111` |
| `mov $dst, $src` | `eh0`-`eh11` | `el0`-`el11` | `MOV_alu_mv_mv_mv_e_mv_el_to_eh` | `dst[3:0] 10 src[3:0] 000011100111` |
| `mov $dst, $src` | `el0`-`el11` | `el0`-`el11` | `MOV_alu_mv_mv_mv_e_mv_el_to_el` | `dst[3:0] 00 src[3:0] 000011100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2, MV network |
| `src` | read | see above | 1, MV network |

### `mov` `dst, src` (`MOV_alu_mv_mv_mv_e_mv_eh_to_r`, `MOV_alu_mv_mv_mv_e_mv_el_to_r`)

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `mov $dst, $src` | `eh0`-`eh11` | `MOV_alu_mv_mv_mv_e_mv_eh_to_r` | `dst[4:0] 1 src[3:0] 100011100111` |
| `mov $dst, $src` | `el0`-`el11` | `MOV_alu_mv_mv_mv_e_mv_el_to_r` | `dst[4:0] 1 src[3:0] 000011100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 2 |
| `src` | read | see above | 1, MV network |

### `mov` `dst, src` (`MOV_alu_mv_mv_mv_e_mv_r_to_eh`, `MOV_alu_mv_mv_mv_e_mv_r_to_el`)

Slot `mv`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `mov $dst, $src` | `eh0`-`eh11` | `MOV_alu_mv_mv_mv_e_mv_r_to_eh` | `dst[3:0] 10 src[4:0] 10011100111` |
| `mov $dst, $src` | `el0`-`el11` | `MOV_alu_mv_mv_mv_e_mv_r_to_el` | `dst[3:0] 00 src[4:0] 10011100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2, MV network |
| `src` | read | `r0`-`r31` | 1 |

### Conflicts

Of the form `MOV_alu_mv_mv_mv_scl` of `mov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6`, some forms of `lda`, `lda.2d`, `lda.3d` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, `mova`, `movs`, some forms of `j`, `jl`, `mov`, `mov.nb`, `movx`, `st`, `st.2d`, `st.3d` | both |

Of the forms `MOV_alu_mv_mv_mv_e_mv_eh_to_eh`, `MOV_alu_mv_mv_mv_e_mv_eh_to_el`, `MOV_alu_mv_mv_mv_e_mv_el_to_eh`, `MOV_alu_mv_mv_mv_e_mv_el_to_el`, `MOV_alu_mv_mv_mv_e_mv_r_to_eh`, `MOV_alu_mv_mv_mv_e_mv_r_to_el` of `mov`: none, with any instruction up to 8 cycles before or after.

Of the forms `MOV_alu_mv_mv_mv_e_mv_eh_to_r`, `MOV_alu_mv_mv_mv_e_mv_el_to_r` of `mov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `mov.d6` | the other |
| 4 cycles before | `mov.d5` | the other |
| 3 cycles before | `mov.d4` | the other |
| 2 cycles before | `mov.d3` | the other |
| 1 cycle before | `mov.d2` | the other |
| 1 cycle later | `add.nc`, `movxm`, some forms of `mov` | this one |

<!-- end table -->
