---
title: FIFO push (unaligned vector store)
mnemonics: [vst.push.512, vst.push.544, vst.push.576]
defs: ["VST_PUSH_(512|544|576)"]
summary: Appends 64, 68 or 72 bytes to an unaligned output stream and stores the 64-byte line that became complete.
group: Loads and stores through a FIFO
control: {}
status: {srFifo_of: "written by every push: 1 if it moves the FIFO and leaves more than 128 bytes in it, else 0"}
api: [fifo_st_push, fifo_st_reset, aie::block_vector_output_buffer_stream]
see_also: [vst-flush, vld-pop, vst]
---
## Description

The store FIFO `sf` (128 bytes: `sfl` holds bytes 0..63, `sfh` bytes 64..127) collects an unaligned stream and writes it line
by line ([FIFOs](../core/fifos.md#the-store-stream)). Its state is

- the FIFO: byte 0 belongs to byte 0 of the line that holds `p2 + r26`;
- the pointer `p2`: the address of the next byte of the stream;
- the position register `r26`: minus the number of bytes that wait in the FIFO.

`vst.push.512` takes an `x` register, `vst.push.544` and `.576` an `ex` register (`x` and `e`), whose bytes they interleave: 4
blocks of 1 exponent and 16 data bytes, or 8 blocks of 1 exponent and 8 data bytes, as [vld-pop](vld-pop.md) takes them apart.

## Operation

    n = 64, 68 or 72
    512:   data = x
    544:   data = e[0], x[0:16], e[2], x[16:32], e[4], x[32:48], e[6], x[48:64]       # e[1], e[3], e[5], e[7] are not used
    576:   data = e[0], x[0:8], e[1], x[8:16], ..., e[7], x[56:64]
    if r26 == 0 (all 32 bits):   count = p2 & 63                        # a stream starts
    else:                        count = (-r26) mod 512, read as -256..255
    buffer = FIFO, then zeros
    q = (count mod 256) & ~3
    buffer[q : q + 88] = data, then 88 - n zeros
    left = count + n - 64
    take = 0 <= left <= 191
    line = (p2 + r26) & 0xFFFFF & ~63
    mem[line : line + 64] = buffer[0:64]          # except: see below
    if take:  FIFO = buffer[64:192];  r26 = signed8(-left);  srFifo_of = left > 128
    else:     FIFO = buffer[0:128];   r26 = 0;    srFifo_of = 0
    p2 = (p2 + n) mod 2**20
    # signed8(v): the low 8 bits of v, sign-extended to the 32 bits of r26

The write of the line is restricted in two cases:

- At the start of a stream (`r26 == 0`) the bytes below `(p2 & 63) & ~3` are not written.
- Nothing at all is written when the FIFO does not move and `r26 & 0x1FF` is 1, 2 or 3, a count of -1, -2 or -3. This happens to `vst.push.512` only:
  the longer pushes move the FIFO with these counts.

## Control and status

`srFifo_of` is not sticky: each push sets or clears it, and each flush clears it. When it is set, `r26` has wrapped to a positive value and the
next push drops data; read after a loop, it says nothing about earlier pushes. A push that sets it also raises core event 70 (sparsity overflow,
see [events](../core/events.md#events-of-the-flags)).

## Corner cases

- The address that the store sends out is `p2 + r26` with its low 6 bits. They count when it collides with another store
  ([memory](../core/memory.md#stores-that-meet-in-the-store-pipeline)).
- A push has a data path of its own into the FIFO: it does not use the bus of the loads and moves into FIFO registers ([vld](vld.md#corner-cases)).
- The write position ignores its low 2 bits: an output stream has to start at a multiple of 4. A stream that starts at `p2 & 3
  != 0` lands `p2 & 3` bytes early. `fifo_st_push` accepts pointers to bytes and 16-bit elements and does not check this.
- A push stores one line at most, so pushes of 68 or 72 bytes leave 4 or 8 more bytes waiting each time. Past 128 waiting
  bytes data is lost; flushes in between keep the FIFO below that.
- In a stream (0 to 128 bytes waiting) every push completes a line and stores it. A count outside `64 - n` .. `255 - n` stores
  the line without moving the FIFO and sets `r26` to 0.

## Timing

The source is read in cycle 1, `p2` and `r26` are read and written in cycle 1, and the FIFO is read and written in cycle 2. `srFifo_of` can be read 2
cycles after the push. Pushes may follow each other in every cycle. The cycles of all operands are those of llvm-aie's TableGen. A push raises core
event 39 (store) and uses the memory banks of its line in every case, also when it writes nothing.

The address passes the late address stage in cycle 4 and the store writes memory in cycle 6, one cycle later than a `vst`
([order](../core/memory.md#order-of-loads-and-stores), [stores that meet](../core/memory.md#stores-that-meet-in-the-store-pipeline)):

- A load or store to the same address is in order from 2 cycles later.
- Two stores that write in one cycle collide, whatever their addresses. **A plain store (`st`, `vst`, `vst.pack`, `vst.conv`) in the next bundle
  makes the push lose its line.** A push issued 1 bundle after a `vst.srs` makes that one lose its data.
- A part-word store (`st.s8`, `st.s16`) collides with a push behind it at two distances, whatever the addresses. 5 bundles behind, the push loses
  its line, and only the word of the part-word store is written, at the push's address. 4 bundles behind, that word is written over 4 bytes of the
  push's line. To the same word a push is in order from 6 bundles on ([st-part](st-part.md)).
- A plain push 1 or 2 bundles after a push or flush with a conversion reads the FIFO as it was before that one
  ([vst-push-conv](vst-push-conv.md#timing)).
- A push issued 3 bundles behind an `acq` reaches memory after the wait for the lock, one issued 1 or 2 bundles behind it before
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).

## Notes

To write a stream that starts at a multiple of 4, with the instructions back to back or spaced:

    mov p2, start ; mov r26, #0
    loop:   vst.push.512 x, [p2, sf, r26]
    end:    vst.flush.512 [p2, sf, r26]

    # 544 bits: a flush after every 16 pushes or fewer; 576 bits: after every 8 or fewer; two flushes at the end
    loop:   vst.push.576 ex, [p2, sf, r26] ... (8 times) ; vst.flush.512 [p2, sf, r26]
    end:    vst.flush.512 [p2, sf, r26] ; vst.flush.512 [p2, sf, r26]

A flush with fewer than 64 bytes waiting does not move the FIFO and sets `r26` to 0; the next push then starts at `p2 & 63`,
which is the number of waiting bytes, so the stream goes on.

In the AIE API ([differences](../differences.md#aie-api)):

- `block_vector_output_buffer_stream` flushes after every push.
- Its strided forms (`push_seek`, `push_seek_byte`) are one push and one seeking flush. They lose the last 4 bytes of a 72-byte block that starts at
  offset 60 of a line ([vst-flush](vst-flush.md#corner-cases)). `push_seek` steps by whole blocks, so it reaches this offset only in a buffer that
  starts at an odd multiple of 4; `push_seek_byte` can reach it in any buffer.
- `aie::make_unaligned_vector_output_buffer_stream` would push integer vectors, but it does not compile for 512-bit ones: `unroll_times` is not
  declared in the class that uses the FIFO.
- `aie::store_unaligned_v` does not use the FIFO ([vst](vst.md#notes)).

A push has ports of its own for `r26`. An instruction in its bundle that reads an `r` register does not disturb it, nor does a write of an `r`
register that lands together with the new `r26`. llvm-aie's TableGen forbids these pairs
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-push.svg)

### `vst.push.512`, `vst.push.544`, `vst.push.576`

Slot `st`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vst.push.512 $src, [p2, sf, r26]` | `x0`-`x11` | `VST_PUSH_512` | `100100xxx src[3:0] 0000110` |
| `vst.push.544 $src, [p2, sf, r26]` | `ex0`-`ex11` | `VST_PUSH_544` | `100101xxx src[3:0] 0000110` |
| `vst.push.576 $src, [p2, sf, r26]` | `ex0`-`ex11` | `VST_PUSH_576` | `100110xxx src[3:0] 0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 2 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 2 |
| `src` | read | see above | 1 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 6, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_push_512_bfp16`, `__builtin_aie2p_fifo_st_push_544_bfp16`, `__builtin_aie2p_fifo_st_push_576_bfp16`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vunpack` | the other |
| 5 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 4 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 1 cycle before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 1 cycle before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | the other |
| 1 cycle later | `st`, `st.2d`, `st.3d`, `st.tm*`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `vmov` | this one |

<!-- end table -->
