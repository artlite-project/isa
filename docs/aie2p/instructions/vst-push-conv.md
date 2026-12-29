---
title: Block floating point into the vector store FIFO
mnemonics: [vst.push.544.conv.bfp16ebs16.ebs8, vst.push.544.conv.bfp16ebs16.fp32, vst.push.576.conv.bfp16ebs8.fp32, vst.flush.512.conv, vst.flush.512.conv.2d, vst.flush.512.conv.3d]
defs: ["VST_PUSH_(544|576)_CONV_.*", "VST_FLUSH_512_CONV_.*"]
summary: Converts 64 lanes to block floating point and appends the 68 or 72 bytes to an unaligned stream in memory; the matching flush writes what is left.
group: Loads and stores through a FIFO
control: {crRnd: "the rounding mode of the mantissas", crF2BMask: "which flags reach srF2BFlags (only bit 4 is ever raised)"}
status: {srF2BFlags: "sticky: 16 when a block's exponent is 255 or more", srFifo_of: "not sticky: a push writes 1 if it moves the FIFO and leaves more than 128 bytes in it, else 0; a flush writes 0"}
api: ["__builtin_aie2p_fifo_st_push_576_bfp16", "__builtin_aie2p_fifo_st_push_544_bfp16", "__builtin_aie2p_fifo_st_flush_conv", "__builtin_aie2p_fifo_st_flush_conv_1d_byte", "__builtin_aie2p_fifo_st_flush_conv_2d_byte", "__builtin_aie2p_fifo_st_flush_conv_3d_byte", "fifo_st_push", "fifo_st_flush_conv", "aie::block_vector_output_buffer_stream"]
see_also: [vconv-bfp-fp32, vconv-bfp16ebs16-ebs8, vst-push, vst-flush, vld-pop]
---
## Description

`vst.push.576.conv` and `vst.push.544.conv` are a block floating point conversion and a FIFO push in one instruction. The
FIFO (`sfl`, `sfh`: 128 bytes), its position register `r26` and the pointer `p2` are those of the plain pushes
([vst-push](vst-push.md)): `p2` is the address of the stream's next byte, `r26` is minus the number of bytes that wait in the
FIFO, and FIFO byte 0 belongs to byte 0 of the line that holds `p2 + r26`. The data is what the conversion instruction gives,
laid out block by block:

| instruction | source | conversion | bytes of one block | pushed |
|---|---|---|---|---|
| `vst.push.576.conv.bfp16ebs8.fp32` | `dm` (64 fp32) | [vconv.bfp16ebs8.fp32](vconv-bfp-fp32.md) | exponent, 8 mantissas | 72 |
| `vst.push.544.conv.bfp16ebs16.fp32` | `dm` (64 fp32) | [vconv.bfp16ebs16.fp32](vconv-bfp-fp32.md) | exponent, 16 mantissas | 68 |
| `vst.push.544.conv.bfp16ebs16.ebs8` | `ex` (bfp16ebs8) | [vconv.bfp16ebs16.ebs8](vconv-bfp16ebs16-ebs8.md) | exponent, 16 mantissas | 68 |

`vst.flush.512.conv` leaves the same registers and memory as `vst.flush.512` ([vst-flush](vst-flush.md)), but uses the FIFO and the memory two cycles
later, as these pushes do. So it can follow one of them in the next bundle, which a plain flush cannot. The first form writes the bytes that wait in
the FIFO and leaves the pointer. The 1D (`[p2, sf, r26, m]`), 2D and 3D forms, the *seeking* flushes, write them, set `r26` to 0 and step the pointer
by the modifier or by the 2D or 3D rule.

## Operation

    # vst.push.<bits>.conv
    m, e = conversion(src)                       # the table's instruction: its x (64 mantissas) and e (8 bytes). It rounds by
                                                 # crRnd; an exponent >= 255: srF2BFlags |= 16 & crF2BMask
    B = 8 (576) or 16 (544)                      # values of a block
    data = []
    for b in range(64 // B):
        data += [e[b * B // 8]] + m[b * B : (b + 1) * B]
    n = len(data)                                # 72 or 68

    if r26 == 0 (all 32 bits):  count = p2 & 63                       # a stream starts
    else:                       count = (-r26) mod 512, read as -256..255
    buffer = FIFO, then zeros
    q = (count mod 256) & ~3
    buffer[q : q + 88] = data, then 88 - n zeros
    left = count + n - 64
    line = (p2 + r26) & 0xFFFFF & ~63
    first = (p2 & 63) & ~3 if r26 == 0 else 0
    take = 0 <= left <= 191
    if take or (r26 & 0x1FF) not in (1, 2, 3):
        mem[line + first : line + 64] = buffer[first : 64]
    if take:  FIFO = buffer[64:192];  r26 = -left, wrapped to -128..127;  srFifo_of = left > 128
    else:     FIFO = buffer[0:128];   r26 = 0;                            srFifo_of = 0
    p2 = (p2 + n) & 0xFFFFF

    # vst.flush.512.conv
    count = (-r26) mod 512, read as -256..255
    buffer = FIFO, then zeros
    q = (count mod 256) & ~3
    buffer[q : q + 88] = 0
    line = (p2 + r26) & 0xFFFFF & ~63
    k = min(((-r26) mod 512 + 3) & 0x1FC, 64)    # the waiting bytes, rounded up to 4
    mem[line : line + k] = buffer[0 : k]
    if count >= 64:  FIFO = buffer[64:192];  r26 = 64 - count, wrapped to -128..127
    else:            FIFO = buffer[0:128];   r26 = 0
    srFifo_of = 0
    1D:      p2 = (p2 + mod) & 0xFFFFF;  r26 = 0                 # mod: an m register, signed, in bytes
    2D, 3D:  p2 and the counters step as in padda.2d, padda.3d;  r26 = 0

### Writing and reading a stream

Every push writes at most one line of 64 bytes and takes 68 or 72, so the bytes that wait grow by 4 or 8 per push, and a
flush has to drain a line before the FIFO's 128 bytes are full:

    r26 = 0;  p2 = start                         # a multiple of 4
    for k in range(blocks):
        vst.push.576.conv.bfp16ebs8.fp32 dm0, [p2, sf, r26]
        if k % 8 == 7:                           # 544: k % 16 == 15.  A flush after every push is right as well
            vst.flush.512.conv [p2, sf, r26]
    vst.flush.512.conv [p2, sf, r26]             # twice: more than 64 bytes can be waiting
    vst.flush.512.conv [p2, sf, r26]             # writes nothing when r26 is 0

All of these may be in consecutive bundles. A flush less often than every 8th push of 576 bits (16th of 544) loses data from
some start addresses. After a flush that emptied the FIFO, `r26` is 0 and the next push continues at `p2`.

Reading the stream back with the pop forms ([vld-pop](vld-pop.md)), from the same address:

    r24 = 0;  p0 = start
    vlda.fill.512 [p0, lf0, r24]
    for k in range(blocks):
        if k % 8 == 0:                           # 544: k % 16 == 0
            vlda.fill.512 [p0, lf0, r24]
        vlda.pop.576 ex0, [p0, lf0, r24]         # ex0: x = the mantissas, e = the exponent bytes

With `bfp16ebs16` each popped exponent fills its two bytes of `e`, as the conversion writes them. With 128 blocks both loops are right from all
16 start offsets in a line that are multiples of 4.

## Control and status

- `crRnd` and `crF2BMask` act as in the conversion instructions; the only flag is 16, an exponent of 255 or more. If the mask lets it through, it also
  raises core event 50 (fp huge); if the mask holds it back, there is no event ([events](../core/events.md#events-of-the-flags)).
- `srFifo_of` is not sticky: every push and flush writes it. When it is 1, `r26` has wrapped to 65..127 and the
  stream is lost. A push that does not move the FIFO, as from a count outside the stream's range, writes 0. Read after a loop, the bit does not
  show that the stream was complete. A push that sets it also raises core event 70 (sparsity overflow).
- `crSat` has no effect.

## Corner cases

- The address that the store sends out is `p2 + r26` with its low 6 bits. They count when it collides with another store
  ([memory](../core/memory.md#stores-that-meet-in-the-store-pipeline)).
- A stream that starts at an address that is not a multiple of 4 is written from the address rounded down to one, and the
  flush at its end writes zeros into the 4 bytes after the data. From a multiple of 4 on, nothing outside the stream changes.
- A 1D, 2D or 3D flush writes at most 64 bytes and then sets `r26` to 0: bytes beyond those are lost. One 576-bit push at line
  offset 60 leaves 68 bytes waiting, so the seeking flush right after it drops the last 4 bytes of the 72; a plain
  `vst.flush.512.conv` before the seeking one writes them. Every other multiple of 4 is safe with one push per seek, and so are
  all of them for 544 bits.
- A block with an infinity, a NaN or an exponent overflow is pushed like any other: the mantissas that the conversion makes of it, with the exponent
  byte 255, which the multiplications read as a NaN ([vmac.f](vmac-bfp.md)). `srF2BFlags` gets the flag 16.

## Timing

| | read | written: visible to an instruction issued from |
|---|---|---|
| `p2`, `r26`, the modifier | cycle 1 | 1 bundle later |
| source | cycle 1 | |
| `crRnd` | cycle 2 | |
| `crF2BMask` | cycle 3 | |
| `sfl`, `sfh` | cycle 4 (plain forms: 2) | 4 bundles later for a move or store (plain forms: 2) |
| `srFifo_of` | | 2 bundles later |
| `srF2BFlags` | | 3 bundles later |
| memory | | 4 bundles later (plain forms: 2) |

- A `mov` or `movx` into `crRnd` in the push's own bundle already applies to it, and one from the next bundle on does not. For
  `crF2BMask` both are one bundle later.
- A `mov` into `srF2BFlags` issued 2 bundles after the push or later replaces the flag; after an earlier one the flag still arrives.
- **A plain `vst.push` or `vst.flush` issued 1 or 2 bundles after a `.conv` form reads the FIFO as it was before that one**, and corrupts
  the stream; from the third bundle on it is right. `.conv` forms may follow each other, and may follow a plain form, in consecutive
  bundles.
- The cycles of all operands are those of llvm-aie's TableGen. A push or flush raises core event 39 (store) and uses the memory banks of its
  line in every case.

The address passes the late address stage in cycle 4 and the store writes memory in cycle 8, three cycles later than a `vst`
([order](../core/memory.md#order-of-loads-and-stores), [stores that meet](../core/memory.md#stores-that-meet-in-the-store-pipeline)):

- A load or store of the same bytes is in order from 4 bundles on. A load 1 or 2 bundles after the push returns old bytes; one 3 bundles after it
  meets the write and returns old bytes, new ones, or 32 bytes of each.
- Two stores that write in one cycle collide, whatever their addresses. A plain store (`st`, `vst`, `vst.pack`, `vst.conv`) issued 3 bundles
  after a push or flush, a plain push or flush 2 bundles after it, or a `vst.srs` 1 bundle after it, makes it lose its line.
- A `.conv` form collides with a part-word store (`st.s8`, `st.s16`) before it at two distances, whatever the addresses, and the word of the
  part-word store always lands at the address of the `.conv` form. 3 bundles behind, that word is all that is written, and the line is lost. 4
  bundles behind, the line is written over the word, and is right. To the same word a `.conv` form is in order from 5 bundles on
  ([st-part](st-part.md)).
- A push or flush issued 1 to 3 bundles behind an `acq` reaches memory after the wait for the lock
  ([locks](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).

## Notes

- Peano forms the push from a conversion and a `fifo_st_push` of its result, if no access to `crRnd` or `srF2BFlags` between
  them forbids it. It then turns the `vst.flush.512` that continues the same stream into `vst.flush.512.conv`, so source code can
  use `fifo_st_flush` throughout.
- The AIE API's `push` of a block vector is a push and a flush, its `push_seek` a push and a 1D, 2D or 3D flush. With `push_seek`, vectors of 64
  `bfp16ebs8` values stay at multiples of 8 if the buffer starts at one, which avoids the seeking flush's loss; `push_seek_byte` can step to offset
  60.
- Against `vconv` followed by `vst.push`, the one instruction saves the `ex` register, the `st` slot of one bundle and 2 cycles: the data
  can be loaded 4 cycles after the push, instead of 6 after the `vconv`.
- The AIE API flushes after every push of a dense stream. Pushes and flushes share the `st` slot, so this takes the slot in 2 bundles per vector. With
  one flush every 8 pushes of 576 bits it is 1.125 bundles, with one every 16 of 544 bits 1.0625.
- llvm-aie's TableGen lists `p2` as an output of `vst.flush.512.conv [p2, sf, r26]`; `p2` does not change.
- A `vst.push.544.conv.bfp16ebs16.ebs8` does not disturb a `vsrs`, a `vconv.bf16.fp32` or one of their stores one bundle later, although both read
  `crRnd` in the same cycle and llvm-aie's TableGen therefore forbids the pair.
- The pushes use the converter of the [vconv](vconv-bfp-fp32.md) instructions. `vconv.bfp16ebs16.ebs8` with the undefined source codes 12 to 15
  reads not a register but the result of the last block floating point conversion, those of the pushes included
  ([vconv-bfp16ebs16-ebs8](vconv-bfp16ebs16-ebs8.md)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-push-conv.svg)

### `vst.push.544.conv.bfp16ebs16.ebs8`, `vst.push.544.conv.bfp16ebs16.fp32`, `vst.push.576.conv.bfp16ebs8.fp32`

Slot `st`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vst.push.544.conv.bfp16ebs16.ebs8 $src, [p2, sf, r26]` | `ex0`-`ex11` | `VST_PUSH_544_CONV_bfp16ebs16_ebs8` | `101101xxx src[3:0] 0000110` |
| `vst.push.544.conv.bfp16ebs16.fp32 $src, [p2, sf, r26]` | `dm0`-`dm4` | `VST_PUSH_544_CONV_bfp16ebs16_fp32` | `101110xxx src[2:0] x0000110` |
| `vst.push.576.conv.bfp16ebs8.fp32 $src, [p2, sf, r26]` | `dm0`-`dm4` | `VST_PUSH_576_CONV_bfp16ebs8_fp32` | `101100xxx src[2:0] x0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 4 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 4 |
| `src` | read | see above | 1 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `crF2BMask` | read | always | 3 |
| `crRnd` | read | always | 2 |
| `srF2BFlags` | bits are set, none is cleared | always | 3 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 8, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.

### `vst.flush.512.conv.2d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.conv.2d [p2, sf, r26, $mod]` | `VST_FLUSH_512_CONV_2D` | `011 mod[2:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 4 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `fifo_reg` | read | `sf` | 4 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 8, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_2d_byte`.

### `vst.flush.512.conv.3d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.conv.3d [p2, sf, r26, $mod]` | `VST_FLUSH_512_CONV_3D` | `1010 mod[1:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 4 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `fifo_reg` | read | `sf` | 4 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 8, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_conv_3d_byte`.

### `vst.flush.512.conv` `[p2, sf, r26, mod]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.conv [p2, sf, r26, $mod]` | `VST_FLUSH_512_CONV_fifo_1d_flush` | `111 mod[2:0] xxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 4 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1 |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 4 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 8, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_conv_1d_byte`.

### `vst.flush.512.conv` `[p2, sf, r26]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vst.flush.512.conv [p2, sf, r26]` | `VST_FLUSH_512_CONV_normal_flush` | `001xxxxxxxxxx0000110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `fifo_reg_out` | written | `sf`, the register of `fifo_reg` | 4 |
| `ptr_out` | written | `p2`, the register of `ptr` | 1, without effect |
| `avail_out` | written | `r26`, the register of `avail` | 1 |
| `fifo_reg` | read | `sf` | 4 |
| `ptr` | read | `p2` | 1 |
| `avail` | read | `r26` | 1 |
| `srFifo_of` | written | always | 2 |

- Memory: writes data memory in cycle 8, 64 bytes.
- Events: `store`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_st_flush_conv`.

### Conflicts

Of `vst.push*`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vunpack` | the other |
| 4 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 3 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | the other |
| 1 cycle later | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` | this one |
| 3 cycles later | `st`, `st.2d`, `st.3d`, `st.tm*`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `vmov` | this one |

Of `vst.flush*`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 4 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| 3 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | both |
| 1 cycle later | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` | this one |
| 3 cycles later | `st`, `st.2d`, `st.3d`, `st.tm*`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack`, some forms of `vmov` | this one |

<!-- end table -->
