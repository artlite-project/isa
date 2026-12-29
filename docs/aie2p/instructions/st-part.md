---
title: Byte and halfword store
mnemonics: [st.s8, st.s16]
defs: ["ST_s(8|16)_.*"]
summary: Stores the low byte or halfword of a general register, as a read-modify-write in the load unit A.
group: Scalar loads and stores
control: {}
status: {}
api: ["*"]
see_also: [st-scalar, st-2d, st-3d, lda-ext]
---
## Description

These stores write the low 8 or 16 bits of a general register, and the neighbouring bytes keep their values. The core reads the 32-bit word that holds
the bytes, changes it and writes it back. The instruction therefore sits in the lda slot, not in the st slot, and a bundle can hold it together with a
32-bit or vector store. The address forms are those of [`lda.s8` and `lda.s16`](lda-ext.md).

## Operation

    address = (base + offset) mod 2**20 & ~(size - 1)     # size: 1 or 2
    mem[address : address + size] = r[8 * size - 1 : 0]
    if post-modify: ptr = (ptr + step) mod 2**20

## Corner cases

- A halfword store ignores bit 0 of the address.
- The upper bits of the register have no effect.
- A post-modified pointer advances from the pointer as it is, not from the aligned address.
- Every form raises both the core event of a load (38) and that of a store (39): it reads the word, changes it and writes it back.
- The source register comes over a read port that the data of `st r` and `movs r` and the second source of `add.nc` share. An `st r`, a `movs r` or an
  `add.nc` issued six bundles after the part-word store makes it store that instruction's register ([read ports](../core/hazards.md#read-ports)).

## Timing

The word is read in cycle 5, the cycle in which loads read, and written back in cycle 11. Both use the word's memory bank, so a part-word store can
meet other accesses, and cost stall cycles, twice. The source register is read 6 cycles after the issue, so an instruction issued up to 5 cycles later
can still change the value that is stored. Part-word stores sustain one per 4 cycles, because closer ones disturb each other.

### Distances to keep

Nothing protects the 6 cycles between the read and the write. An access issued after a part-word store has to keep these distances, in cycles:

| the later access | to the same word | to another word: not at |
|---|---|---|
| a load | 7 for the new value | - |
| a part-word store | 7, or any distance if it writes all bytes of the first one | 1, 2, 3 |
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | 7 | 6 |
| `vst.srs` | 5 | 4 |
| `vst.push`, `vst.flush` | 6 | 4, 5 |
| a push or flush with a conversion | 5 | 3, 4 |

A compiler has to keep every memory access that could matter this far away from a part-word store, and so does hand-written code. Peano's scheduling
tables reserve a resource for it, more than the hardware needs for accesses that do not overlap
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

### What goes wrong at shorter distances

With d the number of cycles from the part-word store to the second access:

| second access | what goes wrong | wrong for |
|---|---|---|
| a load of a byte that the store writes | it reads the old value | d = 0 to 6 (d = 6: old or new, by the bank's priority) |
| a byte or halfword store that writes all bytes of the first one (the same width at the same place, or a halfword over the byte) | nothing: in order | - |
| a byte or halfword store to the same 32-bit word that leaves bytes of the first one (other bytes, or a byte over half of a halfword) | the first store's bytes are lost | d = 1 to 6 (d = 6: by the bank's priority) |
| a byte or halfword store to another word | the first store's data go to the second one's address | d = 1 to 3 |
| a word, mask or vector store that covers the same word | the later store is undone in this word: the old bytes come back | d = 1 to 5 (`vst.srs`, push, flush: 0 to 3; push or flush with a conversion: 0 to 2); a plain store at d = 0: by the bank's priority. For the next distances see the rows below |
| a word store, anywhere | the part-word store is lost | d = 6 |
| a mask or vector store, anywhere | the later store is lost, the part-word store's word lands at its address | d = 6 (`vst.srs`: d = 4; push, flush: d = 5; with a conversion: d = 3) |
| a push or flush, anywhere | the part-word store's word lands at its address: over 4 bytes of a plain push or flush, under one with a conversion, which writes later and is right | d = 4 |

`vst.pack` and `vst.conv.bf16` behave like a plain `vst`.

![A byte store and an st to the same word 3 cycles later: the byte store read the word before the st wrote it, and writes the old bytes back over it](../figures/part-word-store-same-word.svg)

Loads of other words are not disturbed and do not disturb the store, with one exception, a `vldb.4x` in its bundle. The store then makes no read of
its own and gets its word from a line that the lookup reads, at its own low address bits: bytes 0 to 31 of a line from the line of lane 0 (`.hi`
forms: lane 4), bytes 32 to 63 from the line of lane 1 (lane 5). It writes that word back with its byte or halfword in it, to its own address. The
lookup is right.

### Around locks and `done`

* Around an `acq` that waits, the word may be read before the wait and written back after it, which undoes what another core or a DMA wrote to it in
  between. This holds for a part-word store from 2 bundles before the `acq` to 3 bundles after it ([acq](acq.md)).
* Before a `rel` whose waiter reads the data, it has to stay 2 bundles before the `rel` if a core waits, 3 if the tile's DMA does ([rel](rel.md)).
* In the bundle of `done`, in the one before it and in those after it, the store is lost ([done](done.md)).

### Inside the core

    cycle 5   word = mem32[address & ~3]                  # together with the loads of the same bundle
    cycle 8   R = (base + offset) mod 2**20               # not aligned; one register for all part-word stores
    cycle 11  at = R & 3 & ~(size - 1);  word[at : at + size] = data;  mem32[R & ~3] = word

The word and the data move along with the instruction, but its address waits in a single register `R`.

**Two part-word stores.** One that is issued 1 to 3 cycles after another overwrites `R` before the first one uses it. The first one's word, with its
data at the *second* one's byte position, goes to the second one's address, where the second one's own write follows. Mostly nothing of it remains,
and the first store just looks lost. If a third store has replaced `R` again by the time the second one writes (`st.s8 A; nop; st.s8 B; nop; st.s8
C`), the first one's word stays at the second one's address, with the neighbouring bytes of the first one's word. `R` holds the full address, with the
bits below the access size, so a halfword store at an odd address moves the byte of an earlier `st.s8` to that odd address.

![Two byte stores 3 cycles apart, where the second replaces the address of the first, and 4 cycles apart, where both are right](../figures/part-word-store-address.svg)

**A store with a late address.** In cycle 8 the address passes a stage that `vst.srs`, `vst.push` and `vst.flush` use in their cycle 4. If one of them
was issued 4 cycles after the part-word store, *its* address, not aligned, takes the place of `R` in the last line, for the position of the data too.
`R` itself keeps the part-word store's address, so a second part-word store in flight is not affected.

**A store that writes in the same cycle.** The write in cycle 11 uses the write port of the st slot. If a 32-bit store writes in that cycle, it wins
and the part-word store is dropped. A wider store supplies only its address: the merged word of the part-word store is written there (only bits 1:0 of
the address are cleared, it is not aligned to the store's size), and the wider store is lost.

![When a part-word store, an st or vst, and the FIFO and converting stores use the late address stage and the write port, at the distances at which they meet](../figures/part-word-store-conflicts.svg)

## Notes

LLVM's instruction tables (TableGen) list a pseudo register `pe2_ads` as read and written by these instructions; it stands
for `R`.

The write covers all 4 bytes of the word. What another core or a DMA writes to the word between the read and the write is undone. A neighbour's
store of the whole word that comes later covers the byte, one that comes earlier stays with the byte in it, and one in the 6 cycles between is lost.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/st-part.svg)

### `st.s16`, `st.s8` `src, [ptr, dj]`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `st.s16 $src, [$ptr, $dj]` | 2 | `ST_s16_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 101110` |
| `st.s8 $src, [$ptr, $dj]` | 1 | `ST_s8_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### `st.s16`, `st.s8` `src, [ptr, imm]`

Slot `lda`.

| assembly | `imm` | bytes | definition | encoding |
|---|---|---|---|---|
| `st.s16 $src, [$ptr, #$imm]` | -16 to 14, multiples of 2 | 2 | `ST_s16_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 101110` |
| `st.s8 $src, [$ptr, #$imm]` | -8 to 7 | 1 | `ST_s8_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### `st.s16`, `st.s8` `src, [ptr], mod`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `st.s16 $src, [$ptr], $mod` | 2 | `ST_s16_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 101110` |
| `st.s8 $src, [$ptr], $mod` | 1 | `ST_s8_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### `st.s16`, `st.s8` `src, [ptr], imm`

Slot `lda`.

| assembly | `imm` | bytes | definition | encoding |
|---|---|---|---|---|
| `st.s16 $src, [$ptr], #$imm` | -16 to 14, multiples of 2 | 2 | `ST_s16_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 101110` |
| `st.s8 $src, [$ptr], #$imm` | -8 to 7 | 1 | `ST_s8_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### Conflicts

Of the forms `ST_s16_idx`, `ST_s8_idx`, `ST_s16_idx_imm`, `ST_s8_idx_imm` of `st.s16`, `st.s8`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 2 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 1 cycle before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 1 cycle later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 2 cycles later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 3 cycles later | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | both |
| 3 cycles later | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | this one |
| 4 cycles later | `vst.2d.srs*`, `vst.3d.srs*`, `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576`, `vst.srs*` | both |
| 4 cycles later | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | this one |
| 5 cycles later | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | both |
| 6 cycles later | `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `st`, `st.2d`, `st.3d` | both |
| 6 cycles later | `mov.cph*`, `mov.ph*`, `movs`, `st.tm*`, some forms of `add.nc`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | this one |

Of the forms `ST_s16_pstm_nrm`, `ST_s8_pstm_nrm`, `ST_s16_pstm_nrm_imm`, `ST_s8_pstm_nrm_imm` of `st.s16`, `st.s8`:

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
