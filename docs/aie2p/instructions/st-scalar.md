---
title: Scalar and mask register store
mnemonics: [st]
defs: ["ST_(dms_sts|dmv_sts_q)_.*"]
summary: Stores a 32-bit scalar, address or exponent register, or a 128-bit mask register, over the store unit.
group: Scalar loads and stores
control: {}
status: {}
api: ["*"]
see_also: [st-part, st-2d, st-3d, lda-scalar, padd]
---
## Description

`st` writes an `r`, `p`, `m`, `dn`, `dj`, `dc`, `el`, `eh` or `lr` register as a 32-bit word, or a mask register `q0` to `q3` as 16 bytes. The address
forms and the constants are those of [`lda`](lda-scalar.md), the `sp` form included.

## Operation

    address = (base + offset) mod 2**20
    address = address & ~(size - 1)            # size: 4 for a scalar, 16 for q
    mem[address : address + size] = extend32(src)   or   src
    if post-modify: ptr = (ptr + step) mod 2**20

`extend32`: a register narrower than 32 bits is written as `mov` reads it: p, dn, dc and lr zero-extended from 20 bits, m and dj
sign-extended.

## Corner cases

- The address bits below the access size are ignored: the store goes to the aligned word, and the bytes around it keep
  their values.
- A post-modified pointer keeps its low bits.
- An address outside of 0x40000..0x7FFFF writes a data memory all the same, because only bits 17:0 count: a store through a null pointer writes the
  south neighbour's memory at byte 0. It raises core event 60 (DM_ADDRESS_OUT_OF_RANGE). Where the neighbour does not exist, nothing is written
  and event 66 (DM_ACCESS_TO_UNAVAILABLE) is raised too ([data memory](../core/memory.md#addresses-outside-the-data-memories)).
- A stored register that the same instruction updates (the pointer) is stored with its old value.
- The 7-bit source field takes codes that no assembler names: 11, 27, 43, 59, 75, 91, 107 and 123 are second names of `p0` to `p7`, every other one
  stores 0.
- A stored `p`, `m`, `dn`, `dj` or `dc` register comes over a read bus that a `mov` or `mov.dN` from such a register, or a `j p`, `jl p` or `jnzd`, in
  the same bundle also uses. With registers of different files, the word stored is the bitwise OR of them. With two of one file, it is the `mov`'s
  source or the jump's pointer ([the rule](j.md#another-read-of-an-address-register-in-the-bundle)). A register jump and an `st` of one of these
  registers therefore do not belong in one bundle, unless the stored register is the jump's pointer itself.
- A stored `r` register comes over the read port that also serves the second source of `add.nc`. With both in one bundle the store writes `add.nc`'s
  register.
- `st.s8` and `st.s16` use the same port six cycles after their issue. An `st` of an `r` register six bundles after one of them makes it store that
  register.
- Every `st` raises the core event of a store (39).

## Timing

`st` reads its source register when it issues and writes memory in cycle 5.

### Order with accesses to the same address

* A load issued one cycle or more after an `st` reads the stored value, and a store issued one cycle or more after it overwrites that value.
* An `st` issued one cycle or more after a load does not disturb it. In one bundle with a load of the same bytes either can come first
  ([lda](lda-scalar.md#order-with-stores-to-the-same-address)).
* In the three bundles after an `acq`, an `st` reaches memory before the core has the lock ([acq](acq.md)). A core that waits for a `rel` of this core
  sees an `st` issued up to 4 bundles after the `rel`, a waiting DMA one up to 3 bundles after it ([rel](rel.md)).
* An `st` up to four bundles after `done` is still written ([done](done.md)).

### Stores that meet, at any address

* An `st` issued 1 bundle after a `vst.push` or `vst.flush`, 2 bundles after a `vst.srs`, or 3 bundles after a push or flush with a conversion makes
  the earlier store lose its data, whatever the addresses ([two stores](../core/memory.md#two-stores-of-the-st-slot)).
* An `st` issued 6 bundles after an `st.s8` or `st.s16` makes that store lose its value. An `st` of the same word up to 5 bundles after it is undone
  ([st.s8](st-part.md#timing)).
* An `st` does not use the late address stage of the FIFO and converting stores, so it changes no address of theirs
  ([stores that meet](../core/memory.md#stores-that-meet-in-the-store-pipeline)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/st-scalar.svg)

### `st` `src, [ptr, dj]`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `st $src, [$ptr, $dj]` | [mSclSt](../operands.md#msclst) | 4 | `ST_dms_sts_idx` | `ptr[2:0] dj[2:0] 000 src[6:0] 0011` |
| `st $src, [$ptr, $dj]` | `q0`-`q3` | 16 | `ST_dmv_sts_q_idx` | `ptr[2:0] dj[2:0] 000 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st` `src, [ptr, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `st $src, [$ptr, #$imm]` | [mSclSt](../operands.md#msclst) | -32 to 28, multiples of 4 | 4 | `ST_dms_sts_idx_imm` | `ptr[2:0] imm[3:0] 01 src[6:0] 0011` |
| `st $src, [$ptr, #$imm]` | `q0`-`q3` | -128 to 112, multiples of 16 | 16 | `ST_dmv_sts_q_idx_imm` | `ptr[2:0] imm[3:0] 01 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st` `src, [ptr], mod`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `st $src, [$ptr], $mod` | [mSclSt](../operands.md#msclst) | 4 | `ST_dms_sts_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[6:0] 0011` |
| `st $src, [$ptr], $mod` | `q0`-`q3` | 16 | `ST_dmv_sts_q_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st` `src, [ptr], imm`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `st $src, [$ptr], #$imm` | [mSclSt](../operands.md#msclst) | -32 to 28, multiples of 4 | 4 | `ST_dms_sts_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[6:0] 0011` |
| `st $src, [$ptr], #$imm` | `q0`-`q3` | -128 to 112, multiples of 16 | 16 | `ST_dmv_sts_q_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st` `src, [sp, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `st $src, [sp, #$imm]` | [mSclSt](../operands.md#msclst) | -2048 to -4, multiples of 4 | 4 | `ST_dms_sts_spill` | `imm[8:0] src[6:0] 1011` |
| `st $src, [sp, #$imm]` | `q0`-`q3` | -8192 to -16, multiples of 16 | 16 | `ST_dmv_sts_q_spill` | `imm[8:0] src[1:0] 100110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `imm` | read | see above | - |
| `sp` | read | always | 1 |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |
| in the same bundle | `jnzd`, `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6`, some forms of `j`, `jl`, `mov` | both |
| in the same bundle | some forms of `add.nc` | this one |

<!-- end table -->
