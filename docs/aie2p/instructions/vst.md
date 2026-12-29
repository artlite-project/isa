---
title: Vector store
mnemonics: [vst, vst.128]
defs: ["VST(_128)?(_(dmv|dmw|dmx)_sts(_(w|x|bm|fifohl))?)?_(idx|idx_imm|pstm_nrm|pstm_nrm_imm|spill)"]
summary: Stores 128, 256 or 512 bits of a vector, accumulator or FIFO register; the address bits below the access size are ignored.
group: Vector stores
control: {}
status: {}
api: [aie::store_v, aie::begin_vector, aie::store_unaligned_v]
see_also: [vst-2d-3d, vld, vst-push, st-scalar, st-part]
---
## Description

| form | bits | source |
|---|---|---|
| `vst.128` | 128 | the low half of a `w` register |
| `vst` | 256 | a `w` register |
| `vst` | 512 | an `x` register, a quarter of an accumulator (`bmll`, `bmlh`, `bmhl`, `bmhh`) or a FIFO register (`lfl`, `lfh`, `lfe`, `sfl`, `sfh`) |

## Operation

    address = ptr + dj, ptr + imm, ptr (post-modify) or sp + imm, as for vld
    address = address mod 2**20 & ~(size - 1)                      # size: 16, 32 or 64 bytes
    mem[address : address + size] = the low size bytes of src
    if post-modify: ptr = (ptr + step) mod 2**20

## Corner cases

- Bits 0..3, 0..4 or 0..5 of the address are ignored (16, 32, 64 bytes): an unaligned pointer writes the aligned block
  around it, without an error. Unaligned streams go through [vst-push](vst-push.md).
- The post-modified pointer advances from the pointer as it is.
- The field for the FIFO register has 3 bits and 7 registers. With code 7, which no assembler names, the `vst` runs, moves its pointer (and
  counters) and stores 64 zero bytes. The `sp`-relative form was not tried with it.
- A `vst` of an `x` or `w` register reads it through a port that the index of `vldb.4x` and the source of `vunpack` use too
  ([hazards](../core/hazards.md#the-x-registers)). In one bundle, a `vst` and a `vldb.4x` are both right only if the index is the stored `w` register
  or the lower half of the stored `x` register. A `vunpack` issued 6 bundles before a `vst` of an `x` register reads its source in the same cycle and
  gets the stored data in its place; behind a `vst` of a `wl` register, which reads no upper half, the upper half of the source stays right
  ([vunpack](vunpack.md)).
- The FIFO registers have one read port for `vst` and `vmov`. When a `vst` of one shares the bundle with a `vmov` from another, both get
  the bitwise OR of the two registers; with the same half of the two load FIFOs (`lfl0` and `lfl1`, or `lfh0` and `lfh1`) both get
  the register of the `vmov`. llvm-aie's TableGen reserves nothing for these 42 pairs of forms. `vlda.pop` and `vlda.fill` use the same port 6 bundles
  after their issue ([vld-pop](vld-pop.md#a-vst-or-vmov-of-the-other-streams-fifo)).

## Timing

The source is read in the first cycle. A store raises core event 39 (store).

`st`, `vst`, `vst.pack` and `vst.conv` write memory in cycle 5, and a load or store to the same address is in order from the next bundle on. A store
issued in a later bundle than a load does not change what the load gets; in the same bundle either can come first.

The other stores of the `st` slot write later: `vst.push` and `vst.flush` in cycle 6, `vst.srs` in cycle 7, pushes and flushes with a conversion in
cycle 8. All of them write through one port ([memory](../core/memory.md#stores-that-meet-in-the-store-pipeline)):

- A faster store issued after a slower one to the same address can land first, and then the data of the slower, older one stays. A `vst` one bundle
  behind a `vst.srs` does this.
- **Two stores that reach memory in the same cycle collide, whatever their addresses**, for example a `vst` issued 2 bundles after a `vst.srs`.
  The one issued last is done and the earlier ones are lost, although their pointer, FIFO and flags change as always. The `vst` that survives may
  then write only a part of its bytes.

`st.s8` and `st.s16`, the part-word stores, write in cycle 11. A `vst` issued 6 bundles after one writes in the same cycle, whatever the addresses:
only the 4 bytes of the part-word store are written, at the address of the `vst` with bits 1:0 cleared, and the data of the `vst` is lost. To the
same word a `vst` is in order from 7 bundles on ([st-part](st-part.md)).

A `vst` or `vst.128` issued in the three bundles behind an `acq` writes before the core has the lock
([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)). In the third or fourth bundle behind `done` it is still written
([done](../core/control-flow.md#ending-a-program-done)).

## Notes

- To store at any byte address, `aie::store_unaligned_v` loads the aligned blocks around it, replaces the bytes with `vshift`
  and `vsel` and stores them back, so it also rewrites the neighbouring bytes with their old values.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst.svg)

### `vst`, `vst.128` `src, [ptr, dj]`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.128 $src, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VST_128_dmv_sts_w_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 011100` |
| `vst $src, [$ptr, $dj]` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VST_dmw_sts_w_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 010101` |
| `vst $src, [$ptr, $dj]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VST_dmx_sts_bm_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 001101` |
| `vst $src, [$ptr, $dj]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VST_dmx_sts_fifohl_idx` | `ptr[2:0] dj[2:0] 000 src[2:0] 01010110` |
| `vst $src, [$ptr, $dj]` | `x0`-`x11` | 64 | `VST_dmx_sts_x_idx` | `ptr[2:0] dj[2:0] 000 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### `vst`, `vst.128` `src, [ptr, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.128 $src, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VST_128_dmv_sts_w_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 011100` |
| `vst $src, [$ptr, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VST_dmw_sts_w_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 010101` |
| `vst $src, [$ptr, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_bm_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 001101` |
| `vst $src, [$ptr, #$imm]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_fifohl_idx_imm` | `ptr[2:0] imm[3:0] 01 src[2:0] 01010110` |
| `vst $src, [$ptr, #$imm]` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_x_idx_imm` | `ptr[2:0] imm[3:0] 01 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### `vst`, `vst.128` `src, [ptr], mod`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.128 $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VST_128_dmv_sts_w_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 011100` |
| `vst $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VST_dmw_sts_w_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 010101` |
| `vst $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VST_dmx_sts_bm_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 001101` |
| `vst $src, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VST_dmx_sts_fifohl_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[2:0] 01010110` |
| `vst $src, [$ptr], $mod` | `x0`-`x11` | 64 | `VST_dmx_sts_x_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### `vst`, `vst.128` `src, [ptr], imm`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.128 $src, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -128 to 112, multiples of 16 | 16 | `VST_128_dmv_sts_w_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 011100` |
| `vst $src, [$ptr], #$imm` | `wh0`-`wh11`, `wl0`-`wl11` | -256 to 224, multiples of 32 | 32 | `VST_dmw_sts_w_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 010101` |
| `vst $src, [$ptr], #$imm` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_bm_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 001101` |
| `vst $src, [$ptr], #$imm` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_fifohl_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[2:0] 01010110` |
| `vst $src, [$ptr], #$imm` | `x0`-`x11` | -512 to 448, multiples of 64 | 64 | `VST_dmx_sts_x_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | see above | - |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### `vst`, `vst.128` `src, [sp, imm]`

Slot `st`.

| assembly | `src` | `imm` | bytes | definition | encoding |
|---|---|---|---|---|---|
| `vst.128 $src, [sp, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -8192 to -16, multiples of 16 | 16 | `VST_128_dmv_sts_w_spill` | `imm[8:0] src[4:0] 111100` |
| `vst $src, [sp, #$imm]` | `wh0`-`wh11`, `wl0`-`wl11` | -16384 to -32, multiples of 32 | 32 | `VST_dmw_sts_w_spill` | `imm[8:0] src[4:0] 110101` |
| `vst $src, [sp, #$imm]` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | -32768 to -64, multiples of 64 | 64 | `VST_dmx_sts_bm_spill` | `imm[8:0] src[4:0] 101101` |
| `vst $src, [sp, #$imm]` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | -32768 to -64, multiples of 64 | 64 | `VST_dmx_sts_fifohl_spill` | `imm[8:0] src[2:0] 11010110` |
| `vst $src, [sp, #$imm]` | `x0`-`x11` | -32768 to -64, multiples of 64 | 64 | `VST_dmx_sts_x_spill` | `imm[8:0] src[3:0] 1100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `imm` | read | see above | - |
| `sp` | read | always | 1 |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 6 cycles before | `vlda.fill.512`, `vlda.pop*`, `vunpack` | the other |
| 3 cycles before | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` | the other |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 2 cycles before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| 1 cycle before | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*`, some forms of `vmov` | both |

<!-- end table -->
