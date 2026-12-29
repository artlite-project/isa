---
title: Scalar store with 3D post-modify
mnemonics: [st.3d, st.3d.s8, st.3d.s16]
defs: ["ST_3D_.*"]
summary: Stores a scalar, mask, byte or halfword and advances the pointer by the 3D rule.
group: Scalar loads and stores
control: {}
status: {}
api: [add_3d_ptr]
see_also: [st-scalar, st-part, st-2d, padd-3d]
---
## Description

The store of `st` (`st.s8`, `st.s16`) at the pointer, followed by the pointer step of `padda.3d` with the register sets
`dk` and `k + 4`. The byte and halfword forms sit in the lda slot and are read-modify-writes.

## Operation

    # size: 1 (.s8), 2 (.s16), 16 (q0-q3), 4 (every other register)
    address = ptr & ~(size - 1)
    mem[address : address + size] = the low size bytes of src
                                       # 20-bit registers as 32 bits: m, dj sign-extended, p, dn, dc, lr zero-extended
    if dck < dnk:    ptr += djk;  dck += 1       # as padda.3d, j = k + 4: dc, dn unsigned, dj, m signed
    elif dcj < dnj:  ptr += djj;  dck = 0;  dcj += 1
    else:            ptr += mk;   dck = 0;  dcj = 0
    ptr = ptr mod 2**20

## Corner cases

- A stored register that the step changes is stored with its old value.
- The modifier of the upper set, `m(k+4)`, plays no part.
- A stored `p`, `m`, `dn`, `dj` or `dc` register comes over a read bus that a `mov` or `mov.dN` from such a register, or a `j p`, `jl p` or `jnzd`, in
  the same bundle also uses. With registers of different files, the word stored is the bitwise OR of them. With two of one file, it is the `mov`'s
  source or the jump's pointer ([the rule](j.md#another-read-of-an-address-register-in-the-bundle)).

## Timing

The word and mask forms read their source register when they issue, the byte and halfword forms 6 cycles later. The new pointer and
the new counts are results of cycle 1. The order with other accesses is that of [`st`](st-scalar.md#timing) for the word and mask forms, and that of
[`st.s8`](st-part.md#timing) for the byte and halfword forms.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/st-3d.svg)

### `st.3d`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `st.3d $src, [$ptr], $mod` | [mSclSt](../operands.md#msclst) | 4 | `ST_3D_dms_sts` | `ptr[2:0] x mod[1:0] 110 src[6:0] 0011` |
| `st.3d $src, [$ptr], $mod` | `q0`-`q3` | 16 | `ST_3D_dmv_sts_q` | `ptr[2:0] x mod[1:0] 110 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st.3d.s16`, `st.3d.s8`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `st.3d.s16 $src, [$ptr], $mod` | 2 | `ST_3D_s16` | `ptr[2:0] x mod[1:0] 110 src[4:0] 101110` |
| `st.3d.s8 $src, [$ptr], $mod` | 1 | `ST_3D_s8` | `ptr[2:0] x mod[1:0] 110 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### Conflicts

Of `st.3d`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |
| in the same bundle | `jnzd`, `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6`, some forms of `j`, `jl`, `mov` | both |
| in the same bundle | some forms of `add.nc` | this one |

Of `st.3d.s16`, `st.3d.s8`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 2 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 1 cycle before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 1 cycle later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 2 cycles later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 3 cycles later | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | both |
| 3 cycles later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 4 cycles later | `vst.2d.srs*`, `vst.3d.srs*`, `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576`, `vst.srs*` | both |
| 4 cycles later | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | this one |
| 5 cycles later | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | both |
| 6 cycles later | `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `st`, `st.2d`, `st.3d` | both |
| 6 cycles later | `mov.cph*`, `mov.ph*`, `movs`, `st.tm*`, some forms of `add.nc`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | this one |

<!-- end table -->
