---
title: FIFO flush
mnemonics: [vst.flush.512, vst.flush.512.2d, vst.flush.512.3d]
defs: ["VST_FLUSH_512_(normal_flush|fifo_1d_flush|2D|3D)"]
summary: Writes the bytes waiting in the store FIFO to memory; the 1D, 2D and 3D forms then jump the output pointer.
group: Loads and stores through a FIFO
control: {}
status: {srFifo_of: "cleared by every flush"}
api: [fifo_st_flush, fifo_st_flush_1d_byte, fifo_st_flush_2d_byte, fifo_st_flush_3d_byte]
see_also: [vst-push, vld-pop, vst]
---
## Description

A flush stores up to 64 of the bytes that wait in the FIFO `sf` ([vst-push](vst-push.md)). If 64 or more wait, it moves the bytes beyond 64 down to
the FIFO's start and leaves their number, negated, in `r26`; otherwise it sets `r26` to 0. The plain form leaves the pointer. The 1D, 2D and 3D
forms, the *seeking* flushes, set `r26` to 0 in every case and step the pointer to the start of another stream.

## Operation

    count = (-r26) mod 512, read as -256..255
    buffer = FIFO, then zeros
    q = (count mod 256) & ~3
    buffer[q : q + 88] = 0
    line = (p2 + r26) & 0xFFFFF & ~63
    mem[line : line + m] = buffer[0:m],  m = min(((-r26) mod 512 + 3) & 0x1FC, 64)      # the waiting bytes, rounded up to 4
    if count >= 64:  FIFO = buffer[64:192];  r26 = signed8(64 - count)
    else:            FIFO = buffer[0:128];   r26 = 0
    srFifo_of = 0
    # signed8(v): the low 8 bits of v, sign-extended to the 32 bits of r26
    # pointer (modulo 2**20)
    [p2, sf, r26]        unchanged
    [p2, sf, r26, mj]    p2 += mj;       r26 = 0                   # 1D: the register m0..m7, signed
    .2d, .3d             p2 += the step of padda.2d / padda.3d with dk (counters updated);   r26 = 0

## Control and status

`srFifo_of` is not sticky: every push writes it and every flush clears it. Reading it after a loop therefore does not show that a stream was
complete, because a later push or flush has overwritten the bit of an earlier one.

## Corner cases

- The address that the store sends out is `p2 + r26` with its low 6 bits. They count when it collides with another store
  ([memory](../core/memory.md#stores-that-meet-in-the-store-pipeline)).
- A flush has a data path of its own into the FIFO: it does not use the bus of the loads and moves into FIFO registers ([vld](vld.md#corner-cases)).
- Pushes keep the number of waiting bytes a multiple of 4. Any other value of `r26` loses data: the zeros start at that number
  rounded down to 4, and the store is rounded up to 4.
- With nothing waiting (`r26 == 0`) nothing is written; the FIFO still gets 88 zeros at its start.
- The 1D, 2D and 3D forms write at most 64 bytes, set `r26` to 0 and lose what did not fit. One push and one seeking flush are complete at
  every start offset that is a multiple of 4 for 544 bits, and at all of them but 60 for 576 bits, where 68 of the 72 bytes arrive. A plain
  `vst.flush.512` between the push and the seeking flush writes all of them. The address of each element has to be a multiple of 4, like the start of
  any output stream ([vst-push](vst-push.md#corner-cases)).

## Timing

The modifier is read, and the pointer, `r26` and the counters are read and written, in cycle 1; the FIFO is read and written in cycle 2.
`srFifo_of` can be read 2 cycles after the flush. A flush may follow a push in the next cycle. The cycles of all operands are those of llvm-aie's
TableGen. A flush raises core event 39 (store) and uses the memory banks of its line in every case, also with nothing to store.

The address passes the late address stage in cycle 4 and the store writes memory in cycle 6, one cycle later than a `vst`
([order](../core/memory.md#order-of-loads-and-stores), [stores that meet](../core/memory.md#stores-that-meet-in-the-store-pipeline)):

- A load or store to the same address is in order from 2 cycles later.
- Two stores that write in one cycle collide, whatever their addresses. **A plain store (`st`, `vst`, `vst.pack`, `vst.conv`) in the next bundle
  makes the flush lose its line.** A flush issued 1 bundle after a `vst.srs` makes that one lose its data.
- A part-word store (`st.s8`, `st.s16`) collides with a flush behind it at two distances, whatever the addresses. 5 bundles behind, the flush loses
  its line, and only the word of the part-word store is written, at the flush's address. 4 bundles behind, that word is written over 4 bytes of the
  flush's line. To the same word a flush is in order from 6 bundles on ([st-part](st-part.md)).
- A plain flush 1 or 2 bundles after a push or flush with a conversion reads the FIFO as it was before that one
  ([vst-push-conv](vst-push-conv.md#timing)).
- A flush issued 3 bundles behind an `acq` reaches memory after the wait for the lock, one issued 1 or 2 bundles behind it before
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).

## Notes

The AIE API stores strided 576-bit blocks (`push_seek`, `push_seek_byte` of `aie::block_vector_output_buffer_stream`) with one push and one seeking
flush, so it loses the last 4 bytes of a block at offset 60 of a line. `push_seek` steps by whole blocks of 72 bytes and
stays at multiples of 8 in a buffer that starts at one; `push_seek_byte`, or a buffer at an odd multiple of 4, can reach offset 60.

A stream of block floating point pushes needs a flush at least every 8th push of 576 bits (16th of 544) and two at its end
([vst-push-conv](vst-push-conv.md#operation)).

A flush has ports of its own for `r26`. An instruction in its bundle that reads an `r` register does not disturb it, nor does a write of an `r`
register that lands together with the new `r26`. llvm-aie's TableGen forbids these pairs
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-flush.svg)

### `vst.flush.512.2d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.2d [p2, sf, r26, $mod]` | `VST_FLUSH_512_2D` | `010 mod[2:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 2 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `fifo_reg` | read | `sf` | 2 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 6, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_conv_2d_byte`.

### `vst.flush.512.3d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.3d [p2, sf, r26, $mod]` | `VST_FLUSH_512_3D` | `1000 mod[1:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 2 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `fifo_reg` | read | `sf` | 2 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 6, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_3d_byte`.

### `vst.flush.512` `[p2, sf, r26, mod]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512 [p2, sf, r26, $mod]` | `VST_FLUSH_512_fifo_1d_flush` | `110 mod[2:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 2 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 2 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 6, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_1d_byte`.

### `vst.flush.512` `[p2, sf, r26]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512 [p2, sf, r26]` | `VST_FLUSH_512_normal_flush` | `000xxxxxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 2 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1, without effect |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 2 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 6, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 4 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 1 cycle before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | both |
| 1 cycle before | some forms of `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x`, `vst.srs.2x`, `vst.srs.4x` | the other |
| 1 cycle later | `st`, `st.2d`, `st.3d`, `st.tm*`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `vmov` | this one |

<!-- end table -->
