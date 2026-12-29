---
title: Vector load
mnemonics: [vlda, vlda.128, vldb, vldb.128]
defs: ["VLD[AB](_128)?(_(dmv|dmw|dmx)_(lda|ldb)(_(w|x|bm|fifohl))?)?_(idx|idx_imm|pstm_nrm|pstm_nrm_imm|spill)"]
summary: Loads 128, 256 or 512 bits into a vector, accumulator or FIFO register; the address bits below the access size are ignored.
group: Vector loads
control: {}
status: {}
api: [aie::load_v, aie::begin_vector, aie::load_unaligned_v]
see_also: [vld-2d-3d, vst, vld-pop, vldb-4x, lda-scalar, padd]
---
## Description

`vlda` uses the lda slot, `vldb` the ldb slot; a bundle can hold both. Only `vlda` reaches accumulators, FIFO registers and
the stack (`[sp, #imm]`).

| form | bits | destination |
|---|---|---|
| `vlda.128`, `vldb.128` | 128 | the low half of a 256-bit `w` register; the high half is zeroed |
| `vlda`, `vldb` | 256 | a `w` register |
| `vlda`, `vldb` | 512 | an `x` register |
| `vlda` | 512 | a quarter of an accumulator (`bmll`, `bmlh`, `bmhl`, `bmhh`) or a FIFO register (`lfl`, `lfh`, `lfe`, `sfl`, `sfh`) |

## Operation

    address = ptr + dj          # [ptr, dj]        dj0..dj7, signed
              ptr + imm         # [ptr, #imm]      imm: a multiple of size, from -8 to 7 times size
              ptr               # [ptr], mj        post-modify, step = the register m0..m7, signed
              ptr               # [ptr], #imm      post-modify, step = imm, the same range
              sp + imm          # [sp, #imm]       imm: a multiple of size, from -512 to -1 times size
    address = address mod 2**20 & ~(size - 1)                      # size: 16, 32 or 64 bytes
    dst = mem[address : address + size]                            # size 16: the upper 16 bytes of w become 0
    if post-modify:
        ptr = (ptr + step) mod 2**20

## Corner cases

- Bits 0..3, 0..4 or 0..5 of the address are ignored (16, 32, 64 bytes), also of an `sp`-relative one. An unaligned pointer
  loads the aligned block around it, without an error. Unaligned streams go through the FIFOs ([vld-pop](vld-pop.md)).
- The post-modified pointer advances from the pointer as it is, so its low bits survive.
- Only 20 address bits count: a sum of pointer and index wraps modulo 2^20.
- A load into a FIFO register does not touch that FIFO's position register.
- The field for the FIFO register has 3 bits and 7 registers. With code 7, which no assembler names, the `vlda` runs and moves its pointer (and
  counters), and no register gets the data. The `sp`-relative form was not tried with it.
- A load into a FIFO register and a `vmov` into one use the same data bus. When the two land in one cycle, both registers get the data of the later
  instruction ([FIFOs](../core/fifos.md#writes)).
- A `vlda` in the bundle of a `vldb.4x` makes no memory request of its own: it gets bytes of the lines that the lookup reads
  ([vldb-4x](vldb-4x.md#corner-cases)).

## Timing

The data is a result of cycle 7, from either slot: an instruction that reads the register in its issue cycle gets the new value when it is issued
7 cycles after the load or later. Issued earlier, it reads the old value, without a stall. Every load raises core event 38 (load), see
[events](../core/events.md#events-that-instructions-raise).

A later instruction whose result lands in the same cycle can spoil the load's result, although the two registers differ; the conflict tables below
list the pairs. For example, a `vsrs` issued 3 cycles after a `vlda x0` lands with it. With `vsrs x3`, which uses other banks of the register file
than `x0`, `x0` receives the value of `x3`; with `vsrs x2`, which uses the same banks, `x0` keeps its old value
([hazards](../core/hazards.md#vector-registers)).

## Notes

- There is no interlock between stores and loads: a load issued too early after a store to the same address can read the old
  bytes. It is in order from 1 cycle after a plain store on, 2 cycles after `vst.push` and `vst.flush`, 3 after `vst.srs`, 4 after a push or
  flush with a conversion, and 7 after `st.s8` and `st.s16`.
- The other way round, a store issued in a later bundle than the load does not change what the load gets. In the same bundle either can come first,
  and a 64-byte load can then return one half from before the store and the other half from after it
  ([memory](../core/memory.md#order-of-loads-and-stores)).
- Loads in the three bundles behind an `acq` happen before the core has the lock: what needs the lock is loaded in the fourth bundle or later
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).
- Two loads of one bundle that use the same memory bank cost a stall cycle, not a wrong result; so do two loads from the memory of one
  neighbouring core. [Memory](../core/memory.md#banks-and-stalls) says which addresses share a bank.
- For a load from any byte address, Peano's AIE API (`aie::load_unaligned_v`, `begin_unaligned_vector`) loads the two aligned
  blocks around it and joins them with `vshift`. A stream of unaligned vectors needs one load per vector through the FIFO
  ([vld-pop](vld-pop.md)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vld.svg)

### `vlda`, `vlda.128` `dst, [ptr, dj]`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.128 $dst, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDA_128_dmv_lda_w_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 000011` |
| `vlda $dst, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDA_dmw_lda_w_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 110011` |
| `vlda $dst, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VLDA_dmx_lda_bm_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 101011` |
| `vlda $dst, [$ptr, $dj]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VLDA_dmx_lda_fifohl_idx` | `ptr[2:0] dj[2:0] 000 dst[2:0] 00001111` |
| `vlda $dst, [$ptr, $dj]` | `x0`-`x11` | 64 | `VLDA_dmx_lda_x_idx` | `ptr[2:0] dj[2:0] 000 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vlda`, `vlda.128` `dst, [ptr, imm]`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.128 $dst, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VLDA_128_dmv_lda_w_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 000011` |
| `vlda $dst, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VLDA_dmw_lda_w_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 110011` |
| `vlda $dst, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_bm_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 101011` |
| `vlda $dst, [$ptr, #$imm]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_fifohl_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[2:0] 00001111` |
| `vlda $dst, [$ptr, #$imm]` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_x_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vlda`, `vlda.128` `dst, [ptr], mod`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDA_128_dmv_lda_w_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 000011` |
| `vlda $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDA_dmw_lda_w_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 110011` |
| `vlda $dst, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VLDA_dmx_lda_bm_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 101011` |
| `vlda $dst, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VLDA_dmx_lda_fifohl_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[2:0] 00001111` |
| `vlda $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDA_dmx_lda_x_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vlda`, `vlda.128` `dst, [ptr], imm`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.128 $dst, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VLDA_128_dmv_lda_w_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 000011` |
| `vlda $dst, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VLDA_dmw_lda_w_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 110011` |
| `vlda $dst, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_bm_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 101011` |
| `vlda $dst, [$ptr], #$imm` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_fifohl_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[2:0] 00001111` |
| `vlda $dst, [$ptr], #$imm` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VLDA_dmx_lda_x_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vlda`, `vlda.128` `dst, [sp, imm]`

Slot `lda`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vlda.128 $dst, [sp, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -8192 to -16, multiples of 16 | 16 | `VLDA_128_dmv_lda_w_spill` | `imm[8:0] dst[4:0] 100011` |
| `vlda $dst, [sp, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -16384 to -32, multiples of 32 | 32 | `VLDA_dmw_lda_w_spill` | `imm[8:0] dst[4:0] 001011` |
| `vlda $dst, [sp, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -32768 to -64, multiples of 64 | 64 | `VLDA_dmx_lda_bm_spill` | `imm[8:0] dst[4:0] 011011` |
| `vlda $dst, [sp, #$imm]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -32768 to -64, multiples of 64 | 64 | `VLDA_dmx_lda_fifohl_spill` | `imm[8:0] dst[2:0] 10001111` |
| `vlda $dst, [sp, #$imm]` | `x0`-`x11` | -32768 to -64, multiples of 64 | 64 | `VLDA_dmx_lda_x_spill` | `imm[8:0] dst[3:0] 1110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `imm` | read | see above | - |
| `sp` | read | always | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb`, `vldb.128` `dst, [ptr, dj]`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.128 $dst, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDB_128_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 000` |
| `vldb $dst, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDB_dmw_ldb_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 001` |
| `vldb $dst, [$ptr, $dj]` | `x0`-`x11` | 64 | `VLDB_dmx_ldb_x_idx` | `ptr[2:0] dj[2:0] 000 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb`, `vldb.128` `dst, [ptr, imm]`

Slot `ldb`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vldb.128 $dst, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VLDB_128_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 000` |
| `vldb $dst, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VLDB_dmw_ldb_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 001` |
| `vldb $dst, [$ptr, #$imm]` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VLDB_dmx_ldb_x_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb`, `vldb.128` `dst, [ptr], mod`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDB_128_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 000` |
| `vldb $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDB_dmw_ldb_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 001` |
| `vldb $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDB_dmx_ldb_x_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb`, `vldb.128` `dst, [ptr], imm`

Slot `ldb`.

| assembly | `dst` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vldb.128 $dst, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VLDB_128_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 000` |
| `vldb $dst, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VLDB_dmw_ldb_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 001` |
| `vldb $dst, [$ptr], #$imm` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VLDB_dmx_ldb_x_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### Conflicts

Of the forms `VLDA_128_dmv_lda_w_idx`, `VLDA_dmw_lda_w_idx`, `VLDA_dmx_lda_bm_idx`, `VLDA_dmx_lda_fifohl_idx`, `VLDA_dmx_lda_x_idx`, `VLDA_128_dmv_lda_w_idx_imm`, `VLDA_dmw_lda_w_idx_imm`, `VLDA_dmx_lda_bm_idx_imm`, `VLDA_dmx_lda_fifohl_idx_imm`, `VLDA_dmx_lda_x_idx_imm` of `vlda`, `vlda.128`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 1 cycle before | `vlda.pop*` | the other |
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.bf16.fp32`, `vconv.fp32.bf16`, `vfloor.s32.bf16`, `vmov.bus`, `vmov.zero`, `vpack`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

Of the forms `VLDA_128_dmv_lda_w_pstm_nrm`, `VLDA_dmw_lda_w_pstm_nrm`, `VLDA_dmx_lda_bm_pstm_nrm`, `VLDA_dmx_lda_fifohl_pstm_nrm`, `VLDA_dmx_lda_x_pstm_nrm`, `VLDA_128_dmv_lda_w_pstm_nrm_imm`, `VLDA_dmw_lda_w_pstm_nrm_imm`, `VLDA_dmx_lda_bm_pstm_nrm_imm`, `VLDA_dmx_lda_fifohl_pstm_nrm_imm`, `VLDA_dmx_lda_x_pstm_nrm_imm` of `vlda`, `vlda.128`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 1 cycle before | `vlda.pop*` | the other |
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.bf16.fp32`, `vconv.fp32.bf16`, `vfloor.s32.bf16`, `vmov.bus`, `vmov.zero`, `vpack`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

Of the forms `VLDA_128_dmv_lda_w_spill`, `VLDA_dmw_lda_w_spill`, `VLDA_dmx_lda_bm_spill`, `VLDA_dmx_lda_fifohl_spill`, `VLDA_dmx_lda_x_spill` of `vlda`, `vlda.128`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 1 cycle before | `vlda.pop*` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.bf16.fp32`, `vconv.fp32.bf16`, `vfloor.s32.bf16`, `vmov.bus`, `vmov.zero`, `vpack`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

Of `vldb*`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 1 cycle before | `vldb.pop*`, `vldb.popx.512` | the other |

<!-- end table -->
