---
title: Byte and halfword load
mnemonics: [lda.s8, lda.u8, lda.s16, lda.u16]
defs: ["LDA_[su](8|16)_.*"]
summary: Loads a byte or a halfword into a general register, sign- or zero-extended to 32 bits.
group: Scalar loads and stores
control: {}
status: {}
api: ["*"]
see_also: [lda-scalar, lda-2d, lda-3d, st-part]
---
## Description

These loads read 1 or 2 bytes into a general register. The `s` forms extend the sign over the upper bits, the `u` forms fill them with zeros. The
address forms are those of [`lda`](lda-scalar.md) without the `sp` form. The constant of a byte access is -8 to 7, that of a halfword access -16 to 14
in steps of 2.

## Operation

    address = (base + offset) mod 2**20 & ~(size - 1)     # size: 1 or 2
    r = sign_extend or zero_extend(mem[address : address + size])
    if post-modify: ptr = (ptr + step) mod 2**20

## Corner cases

- A halfword load ignores bit 0 of the address.
- A post-modified pointer advances from the pointer as it is, not from the aligned address.
- Every form raises the core event of a load (38).
- In the bundle of a `vldb.4x` a load of the lda slot makes no memory request of its own and gets bytes of the lines that the lookup reads
  ([lda](lda-scalar.md)).

## Timing

The loaded value is a result of cycle 7, the new pointer of a post-modify one of cycle 1. The order with stores and the results that meet the loaded
value are those of an [`lda`](lda-scalar.md#timing) into an `r` register.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/lda-ext.svg)

### `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8` `dst, [ptr, dj]`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `lda.s16 $dst, [$ptr, $dj]` | 2 | `LDA_s16_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 100101` |
| `lda.s8 $dst, [$ptr, $dj]` | 1 | `LDA_s8_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 000101` |
| `lda.u16 $dst, [$ptr, $dj]` | 2 | `LDA_u16_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 110101` |
| `lda.u8 $dst, [$ptr, $dj]` | 1 | `LDA_u8_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 010101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5, 2 or 1 bytes.
- Events: `load`.

### `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8` `dst, [ptr, imm]`

Slot `lda`.

| assembly | `imm` | bytes | definition | encoding |
|---|---|---|---|---|
| `lda.s16 $dst, [$ptr, #$imm]` | -16 to 14, multiples of 2 | 2 | `LDA_s16_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 100101` |
| `lda.s8 $dst, [$ptr, #$imm]` | -8 to 7 | 1 | `LDA_s8_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 000101` |
| `lda.u16 $dst, [$ptr, #$imm]` | -16 to 14, multiples of 2 | 2 | `LDA_u16_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 110101` |
| `lda.u8 $dst, [$ptr, #$imm]` | -8 to 7 | 1 | `LDA_u8_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 010101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 2 or 1 bytes.
- Events: `load`.

### `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8` `dst, [ptr], mod`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `lda.s16 $dst, [$ptr], $mod` | 2 | `LDA_s16_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 100101` |
| `lda.s8 $dst, [$ptr], $mod` | 1 | `LDA_s8_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 000101` |
| `lda.u16 $dst, [$ptr], $mod` | 2 | `LDA_u16_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 110101` |
| `lda.u8 $dst, [$ptr], $mod` | 1 | `LDA_u8_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 010101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5, 2 or 1 bytes.
- Events: `load`.

### `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8` `dst, [ptr], imm`

Slot `lda`.

| assembly | `imm` | bytes | definition | encoding |
|---|---|---|---|---|
| `lda.s16 $dst, [$ptr], #$imm` | -16 to 14, multiples of 2 | 2 | `LDA_s16_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 100101` |
| `lda.s8 $dst, [$ptr], #$imm` | -8 to 7 | 1 | `LDA_s8_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 000101` |
| `lda.u16 $dst, [$ptr], #$imm` | -16 to 14, multiples of 2 | 2 | `LDA_u16_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 110101` |
| `lda.u8 $dst, [$ptr], #$imm` | -8 to 7 | 1 | `LDA_u8_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 010101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 2 or 1 bytes.
- Events: `load`.

### Conflicts

Of the forms `LDA_s16_idx`, `LDA_s8_idx`, `LDA_u16_idx`, `LDA_u8_idx`, `LDA_s16_idx_imm`, `LDA_s8_idx_imm`, `LDA_u16_idx_imm`, `LDA_u8_idx_imm` of `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `inv`, `invsqrt`, `sqrt` | this one |
| 5 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 6 cycles later | `mova` | this one |

Of the forms `LDA_s16_pstm_nrm`, `LDA_s8_pstm_nrm`, `LDA_u16_pstm_nrm`, `LDA_u8_pstm_nrm`, `LDA_s16_pstm_nrm_imm`, `LDA_s8_pstm_nrm_imm`, `LDA_u16_pstm_nrm_imm`, `LDA_u8_pstm_nrm_imm` of `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `inv`, `invsqrt`, `sqrt` | this one |
| 5 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 6 cycles later | `mova` | this one |

<!-- end table -->
