---
title: Scalar and mask register load
mnemonics: [lda]
defs: ["LDA_(dms_lda|dmv_lda_q)_.*"]
summary: Loads 32 bits into a scalar, address or exponent register, or 128 bits into a mask register, over the load unit A.
group: Scalar loads and stores
control: {}
status: {}
api: ["*"]
see_also: [lda-ext, lda-2d, lda-3d, st-scalar, padd]
---
## Description

`lda` reads a 32-bit word of the core's data memory into an `r`, `p`, `m`, `dn`, `dj`, `dc`, `el`, `eh` or `lr` register, or 16 bytes into one of the
mask registers `q0` to `q3`. The loads and stores of this group share these address forms:

| assembly | address | pointer afterwards | offset or step |
|---|---|---|---|
| `[p, dj]` | p + dj | unchanged | a dj register, signed |
| `[p, #imm]` | p + imm | unchanged | word: -32 to 28 by 4; q: -128 to 112 by 16 |
| `[p], mk` | p | p + mk | a modifier register, signed |
| `[p], #imm` | p | p + imm | the ranges of `[p, #imm]` |
| `[sp, #imm]` | sp + imm | unchanged | word: -2048 to -4 by 4; q: -8192 to -16 by 16 |

## Operation

    address = (base + offset) mod 2**20
    address = address & ~(size - 1)            # size: 4 for a scalar, 16 for q
    v = mem[address : address + size]          # little endian
    if post-modify: ptr = (ptr + step) mod 2**20
    dst = v                                    # last: it wins if dst is ptr

## Corner cases

- The address bits below the access size are ignored: there is no trap and no rotation, an unaligned pointer reads the
  aligned word that contains it. The index, the offset and the pointer are added first and the sum is aligned.
- A post-modified pointer keeps its low bits: it advances from the pointer, not from the aligned address.
- **The data memory sees address bits 17:0 only**: bits 17:16 choose the south, west, north or own memory (0..3), bits 15:0 the byte. An address
  outside of 0x40000..0x7FFFF therefore accesses a data memory all the same and raises core event 60 (DM_ADDRESS_OUT_OF_RANGE). Where the chosen
  neighbour does not exist, the load returns bytes of some earlier load and event 66 (DM_ACCESS_TO_UNAVAILABLE) is raised too
  ([data memory](../core/memory.md#addresses-outside-the-data-memories)).
- In the bundle of a `vldb.4x`, a load of the lda slot makes no memory request of its own and gets its data from the lines that the lookup reads, at
  its own low 6 address bits: bytes 0 to 31 of a line from the line of lane 0 (`.hi` forms: lane 4), bytes 32 to 63 from the line of lane 1 (lane 5).
  The lookup is right.
- Every `lda` raises the core event of a load (38).
- A destination narrower than 32 bits keeps the low bits: p, dn, dc and lr 20 bits, m and dj 20 bits read sign-extended.
- `sp` itself is not rounded either: `[sp, #imm]` aligns the sum.
- The 7-bit destination field takes codes that no assembler names: 11, 27, 43, 59, 75, 91, 107 and 123 are second names of `p0` to `p7`, and 15, 23,
  31 .. 127 (every eighth) of `lr`. With every other one no register is written.

## Timing

The data are a result of cycle 7. The new pointer of a post-modify is a result of cycle 1, for the next bundle. If both go to one register, the
register holds the advanced pointer for the 6 cycles in between.

### Order with stores to the same address

A load sees the value of an earlier store if it is issued at least this many cycles later:

| the store | cycles |
|---|---|
| [`st`](st-scalar.md) or a plain [`vst`](vst.md) | 1 |
| `vst.push`, `vst.flush` | 2 |
| `vst.srs` | 3 |
| a push or flush with a conversion | 4 |
| [`st.s8`, `st.s16`](st-part.md) | 7 |

A store issued one cycle or more after the load does not change what the load reads.

**In one bundle with a store to the same address, the load returns the old or the new value.** Both want the same memory bank in the same cycle, so
one goes first and the core waits a cycle for the other. The rotating priority of the bank decides, and it moves on with every access of this core
that the bank serves. The outcome is therefore fixed by the core's earlier accesses to the bank, but a program cannot know it, because nothing resets
the priority when a program starts.

A load in one of the three bundles after an `acq` reads memory from before the release that ends the wait ([acq](acq.md)).

### Results that meet the loaded value

The loaded value shares its way into the register file with other results. If one of them lands in the same cycle, the load is lost, also when the two
registers differ ([write ports](../core/hazards.md#write-ports)). Its register keeps the old value; an `el` or `eh` can receive data of the other
result instead ([vector registers](../core/hazards.md#vector-registers)).

| the load goes to | a later instruction that writes | issued after the load |
|---|---|---|
| `r` | any `r`: `inv`, `sqrt`, `invsqrt` | 3 cycles |
| `r` | any `r`: `mul`, `mac`, `msc`, `mov .flt2fx`, `mov .fx2flt` | 5 cycles |
| `r` | any `r`: `mova` | 6 cycles |
| `p`, `m`, `dn`, `dj`, `dc` | a register of the same file: `mov`, `movxm`, `mova`, `add.nc`; `movs` only for `m`, `dn`, `dj` | 6 cycles |
| `el`, `eh` | `vconv.bfp16*` | 3 cycles |

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/lda-scalar.svg)

### `lda` `dst, [ptr, dj]`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `lda $dst, [$ptr, $dj]` | [mLdaScl](../operands.md#mldascl) | 4 | `LDA_dms_lda_idx` | `ptr[2:0] dj[2:0] 000 dst[6:0] 1101` |
| `lda $dst, [$ptr, $dj]` | `q0`-`q3` | 16 | `LDA_dmv_lda_q_idx` | `ptr[2:0] dj[2:0] 000 dst[1:0] 001001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5, 4 or 16 bytes.
- Events: `load`.

### `lda` `dst, [ptr, imm]`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `lda $dst, [$ptr, #$imm]` | [mLdaScl](../operands.md#mldascl) | -32 to 28, multiples of 4 | 4 | `LDA_dms_lda_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[6:0] 1101` |
| `lda $dst, [$ptr, #$imm]` | `q0`-`q3` | -128 to 112, multiples of 16 | 16 | `LDA_dmv_lda_q_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[1:0] 001001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 4 or 16 bytes.
- Events: `load`.

### `lda` `dst, [ptr], mod`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `lda $dst, [$ptr], $mod` | [mLdaScl](../operands.md#mldascl) | 4 | `LDA_dms_lda_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[6:0] 1101` |
| `lda $dst, [$ptr], $mod` | `q0`-`q3` | 16 | `LDA_dmv_lda_q_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[1:0] 001001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5, 4 or 16 bytes.
- Events: `load`.

### `lda` `dst, [ptr], imm`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `lda $dst, [$ptr], #$imm` | [mLdaScl](../operands.md#mldascl) | -32 to 28, multiples of 4 | 4 | `LDA_dms_lda_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[6:0] 1101` |
| `lda $dst, [$ptr], #$imm` | `q0`-`q3` | -128 to 112, multiples of 16 | 16 | `LDA_dmv_lda_q_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[1:0] 001001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 4 or 16 bytes.
- Events: `load`.

### `lda` `dst, [sp, imm]`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `lda $dst, [sp, #$imm]` | [mLdaScl](../operands.md#mldascl) | -2048 to -4, multiples of 4 | 4 | `LDA_dms_lda_spill` | `imm[8:0] dst[6:0] 0010` |
| `lda $dst, [sp, #$imm]` | `q0`-`q3` | -8192 to -16, multiples of 16 | 16 | `LDA_dmv_lda_q_spill` | `imm[8:0] dst[1:0] 101001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `imm` | read | see above | - |
| `sp` | read | always | 1 |

- Memory: reads data memory in cycle 5, 4 or 16 bytes.
- Events: `load`.

### Conflicts

Of `lda` `dst, [ptr, dj]`; `lda` `dst, [ptr, imm]`; `lda` `dst, [ptr], mod`; `lda` `dst, [ptr], imm`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): port to the memory | the access | 1 | in the same bundle |
| [Write ports of the r registers](../core/hazards.md#write-ports-of-the-r-registers): loads, `mova`, slow `alu` results | `dst` | 7 | 3, 5, 6 cycles later |
| [Write ports of the address registers](../core/hazards.md#write-ports-of-the-address-registers) | `dst` | 7 | 6 cycles later |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `el`, `eh`, `lda` and `st` slots | `dst` | 7 | 3 cycles later; 1 cycle before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `q`, `lda` and `st` slots | `dst` | 7 | 1 cycle before |

Of `lda` `dst, [sp, imm]`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): port to the memory | the access | 1 | in the same bundle |
| [Write ports of the r registers](../core/hazards.md#write-ports-of-the-r-registers): loads, `mova`, slow `alu` results | `dst` | 7 | 3, 5, 6 cycles later |
| [Write ports of the address registers](../core/hazards.md#write-ports-of-the-address-registers) | `dst` | 7 | 6 cycles later |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `el`, `eh`, `lda` and `st` slots | `dst` | 7 | 3 cycles later; 1 cycle before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `q`, `lda` and `st` slots | `dst` | 7 | 1 cycle before |

<!-- end table -->
