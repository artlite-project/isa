---
title: Load and store FIFOs
summary: "What fill, pop, push and flush share: a stream's registers and byte counts, when memory is used, how to read and write streams, the flags, and the traps."
---

The FIFOs give a core streams of vectors at any byte address. A load stream reads whole 64-byte lines and hands out 64 to 88 bytes at a time. The store
stream collects 64 to 72 bytes at a time and writes whole lines. The instructions are [vld-fill](../instructions/vld-fill.md),
[vld-pop](../instructions/vld-pop.md), [vldb-fillx](../instructions/vldb-fillx.md), [vst-push](../instructions/vst-push.md),
[vst-push-conv](../instructions/vst-push-conv.md) and [vst-flush](../instructions/vst-flush.md); their pages have the exact operation of each. This page
has what they share, and how to put them together.

## The registers of a stream

| stream | FIFO | pointer | position register | instructions |
|---|---|---|---|---|
| load 0 | `lf0`, 128 bytes | `p0` | `r24` | `vlda.fill`, `vlda.pop`, `vldb.fill`, `vldb.pop`, `vldb.fillx`, `vldb.popx` |
| load 1 | `lf1`, 128 bytes | `p1` | `r25` | the same |
| store | `sf`, 128 bytes | `p2` | `r26` | `vst.push`, `vst.flush` |

The halves of `lf0` and `lf1` are the registers `lfl` and `lfh`, those of `sf` are `sfl` and `sfh` ([registers](../registers.md#fifo-registers)). One bit of
a load instruction chooses all three registers of a load stream. Either load slot can use either stream, and `vlda` on one and `vldb` on the other fit in
one bundle. The register `lfe` (512 bits) serves [overlapping windows](#overlapping-windows).

Besides these instructions, only `vmov`, `vlda` and `vst` of 512 bits access the FIFO registers. A core reset keeps them, so a program finds what the
one before left.

The register field of these `vlda` and `vst` has room for one code more than there are FIFO registers. With that code, 7, the instruction still runs and moves
its pointer and counters, but the load writes no register and the store writes 64 zero bytes. The `sp`-relative forms were not run with it
([undefined register codes](undocumented.md#undefined-register-codes)).

## Load streams

Byte 0 of the FIFO is the next byte of the stream, and the pointer is its address. The low 8 bits of the position register are the *count* of valid bytes in
the FIFO: 0 to 191, or -64 to -1 (the values 192 to 255) after an underflow, which is a pop that takes more bytes than there are. From the first load on,
pointer + count is 64-byte aligned: it is the address of the line that is loaded next.

![A stream that starts at 0x70028. The fill puts the last 24 bytes of line 0x70000 into lf0. Each 512-bit pop appends the next 64-byte line, hands out the first 64 bytes, which are outlined, and keeps the other 24 at the start of lf0; p0 advances by 64 and r24 stays 24.](../figures/fifo-load.svg)

### When a fill or pop loads

A [fill](../instructions/vld-fill.md) appends the next 64-byte line, a [pop](../instructions/vld-pop.md) takes `n` bytes out and loads at most one line on the
way. Both load only if there is room:

| instruction, in either load slot | `n`, bytes | loads a line if the count is |
|---|---|---|
| `fill.512` | none | 0 to 64 |
| `pop.512` | 64 | 0 to 128 |
| `pop.544` | 68 | 0 to 132 |
| `pop.576` | 72 | 0 to 136 |
| `pop.640` | 80 | 0 to 144 |
| `pop.704` | 88 | 0 to 152 |

A fill or pop that does not load writes zeros where the line would have gone. It makes no memory request, so it cannot conflict on a
[bank](memory.md#banks-and-stalls).

To start a stream, set the pointer and write 0 to the position register. A position register that is 0 in all 32 bits marks the start: the first load then
drops the bytes of its line that lie below the pointer. A count of 0 with other bits set does not do that. The 1D, 2D and 3D forms of a pop take their
bytes, move the pointer to another place and leave the position register at 0, so the next access starts a new stream there.

### Reading a stream

A stream of 512-bit elements needs one fill at its start and nothing else. Without it the first pop underflows at every unaligned start:

    mov p0, start ; mov r24, #0
    vlda.fill.512 [p0, lf0, r24]
    loop:  vlda.pop.512 x, [p0, lf0, r24]

A wider pop takes more than the 64 bytes that it loads, so the FIFO loses `n` - 64 bytes with each pop, and a further fill is needed now and then. After the
fill at the start, the loop needs one fill for every `k` pops:

    mov p0, start ; mov r24, #0
    vlda.fill.512 [p0, lf0, r24]
    loop:  vlda.fill.512 [p0, lf0, r24]         # one fill,
           vlda.pop.576 ex, [p0, lf0, r24]      # then k pops

| element | `n` - 64 | `k`, at most | the first pop after only one fill underflows when the start's `address & 63` is above |
|---|---|---|---|
| 544 bits | 4 | 16 | 60 |
| 576 bits | 8 | 8 | 56 |
| 640 bits | 16 | 4 | 48 |
| 704 bits | 24 | 2 | 40 |

The last column is 128 - `n`: one fill brings 64 bytes minus the offset, the pop loads 64 more, and it needs `n`. This loop does two fills before its first
pop, which give right data at every offset. A fill before every pop is right as well, because a fill without room loads nothing. Strided elements, where each
pop starts a new stream, take `fill; pop` for 512 bits and `fill; fill; pop` for wider ones.

![The bytes in lf0 after each instruction of a stream of 576-bit pops with one fill per eight pops. From a 64-byte boundary: 64 after the first fill, 128 after the second, then 8 fewer per pop down to 64. From byte 63 of a line: 1, then 65, then down to 1 after the eighth pop, before the next fill.](../figures/fifo-load-level.svg)

A stream reads ahead: its loads touch up to 192 - `n` bytes past the last byte used, which is 124 bytes for 544-bit pops. A stream of 512-bit pops with its
single fill reads at most 64 bytes past it. A buffer at the end of a memory therefore needs that much room behind it, or the loop has to stop loading early.

### Overlapping windows

[`vldb.fillx` and `vldb.popx`](../instructions/vldb-fillx.md) serve windows of 64, 68 or 72 bytes whose starts are 8 to 36 bytes apart. The register `lfe` keeps
the bytes from the next window's start on, so a window of 64 bytes costs one load and a wider one two. These two instructions always load from memory.

## The store stream

The pointer `p2` is the address of the next byte of the stream, and `-r26` is the number of bytes that wait in the FIFO. Byte 0 of the FIFO belongs to
byte 0 of the line that holds `p2 + r26`.

A **push** appends 64, 68 or 72 bytes. That always completes a line of 64 bytes, and the push writes this line. A **flush** writes up to 64 of the waiting bytes, rounded up to
a multiple of 4. If 64 or more are waiting, what is beyond the 64 moves down in the FIFO. If fewer are waiting, they stay in their places and `r26` becomes
0; the next push then continues at offset `p2 & 63`, right behind them. So a flush can stand anywhere in a stream. The converting forms
([vst-push-conv](../instructions/vst-push-conv.md)) share the FIFO, `p2` and `r26` with the plain ones.

- An `r26` that is 0 in all 32 bits marks the start of a stream: the push takes its position in the line from the pointer, and leaves the bytes of the line
  below it unwritten. With any other `r26` the position is `-r26`, in the low 9 bits.
- An `r26` of 1 to 3 does not occur in a stream. With it, a `vst.push.512` writes no memory.
- Every push and flush [uses the banks](memory.md#when-an-access-uses-its-bank) of its line, also when it writes nothing.

![A stream that starts at 0x70028. The push of x0 writes its first 24 bytes to the end of line 0x70000 and keeps 40 in sf. The push of x1 writes these 40 and the first 24 of x1 as line 0x70040 and keeps 40. The flush writes them to line 0x70080. What goes to memory is outlined. r26 is -40, -40 and 0; memory then holds x0 and x1 one behind the other from 0x70028 on.](../figures/fifo-store.svg)

### Writing a stream

    mov p2, start ; mov r26, #0
    loop:   vst.push.512 x, [p2, sf, r26]
    end:    vst.flush.512 [p2, sf, r26]

A push of block floating point takes 68 or 72 bytes but writes at most one line, so the waiting bytes grow by 4 or 8 with each push. A flush is needed at
least after every 8th push of 576 bits or every 16th of 544 bits, and two at the end:

    loop:   vst.push.576 ex, [p2, sf, r26]        # 8 times
            vst.flush.512 [p2, sf, r26]
    end:    vst.flush.512 [p2, sf, r26]
            vst.flush.512 [p2, sf, r26]

![The bytes that wait in sf after each instruction of a stream of 576-bit pushes with a flush after every eighth push. From a 64-byte boundary: 8 more per push up to 64, and 0 after the flush. From byte 60 of a line: 68 up to 124, just below the FIFO's 128, and 60 after the flush.](../figures/fifo-store-level.svg)

With these periods, streams of 128 vectors are right from all 16 start offsets that are a multiple of 4, in memory and when they are read back. With one
flush every 9 pushes of 576 bits or every 17 of 544 bits, 22 of the 32 streams are wrong. Pushes and flushes may follow each other in consecutive bundles.
The same periods hold for the converting forms, whose flush is `vst.flush.512.conv`.

### Start address and alignment

An output stream has to start at a multiple of 4. One that starts at a pointer `p` with `p & 3` not 0 lands `p & 3` bytes early, and the flush at the end of
such a block floating point stream also writes zeros into the 4 bytes behind it. If the number of waiting bytes is not a multiple of 4, a flush overwrites the
last ones with zeros; pushes never leave such a number.

### Seeking flushes

The 1D, 2D and 3D forms of a flush write at most 64 bytes, set `r26` to 0 and move the pointer to another place. If more bytes are waiting, the rest is lost.
This happens after a single 576-bit push at offset 60 of a line: 68 bytes are waiting, and the seeking flush drops the last 4 of them. A plain flush between
the push and the seeking flush writes them. One push for each seeking flush is safe at every other offset that is a multiple of 4, and at all of them for
544 bits.

## Flags and events

| flag | set by | behaviour |
|---|---|---|
| `srFifo_uf` | a pop that takes more bytes than the FIFO holds | sticky: only a write to the register clears it. Fills, `popx` and `fillx` leave it unchanged |
| `srFifo_of` | a push that leaves more than 128 bytes in the FIFO | not sticky: every push writes it (1 or 0), every flush clears it |

Both can be read 2 cycles after the instruction (llvm-aie has 3 for `srFifo_uf` of all 40 pops:
[differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

`srFifo_of` read after a loop does not prove that the stream was complete, because a later push or flush has overwritten the bit of an earlier push. When it is
set, `r26` has wrapped and the next push drops data.

Fills and pops raise the [load event](events.md) (38) only when they read memory. Core event 70 (sparsity overflow) is raised by a pop that raises `srFifo_uf` and
by a push that raises `srFifo_of`. A multiplication that raises `srSparse_of` (a group of a compressed operand has too many elements) raises it as well.

## Timing

Cycles as in [notation](../notation.md#time).

| | pointer, position register, counters | FIFO read and written | memory | data | flag |
|---|---|---|---|---|---|
| fill, pop, `fillx`, `popx` | cycle 1 | cycle 7 | read in cycle 5 | result of cycle 8, one later than a plain load | `srFifo_uf` of a pop: result of cycle 2 |
| push, flush | cycle 1 | cycle 2 | written in cycle 6 | read in cycle 1 | `srFifo_of`: result of cycle 2 |
| converting push and flush | cycle 1 | cycle 4 | written in cycle 8 | read in cycle 1 | `srFifo_of`: result of cycle 2 |

The cycles of fills, pops, pushes and flushes are those of llvm-aie's instruction tables, except that of `srFifo_uf`. Fills and pops of one FIFO may follow
each other in every cycle, although each needs the FIFO that the one before leaves.

The order of a push or flush against plain loads and stores of the same address is on [data memory](memory.md#order-of-loads-and-stores). A plain store issued
shortly behind a push or flush can destroy it, and vice versa: [stores that meet](memory.md#stores-that-meet-in-the-store-pipeline).

### Plain and converting pushes

A plain push or flush issued 1 or 2 bundles after a converting one reads the FIFO as it was before the converting one, and corrupts the stream. Every other
order of two pushes or flushes, plain or converting, is right at any distance: a converting one may follow a plain one in the next bundle, and so may two of
one kind. A stream of converting pushes therefore uses the converting flush `vst.flush.512.conv`.

### Two loads of one bundle on one FIFO

Both instructions see the FIFO as it was before the bundle, and both data registers are right. Afterwards the FIFO holds what the `lda` slot's instruction
leaves, and the pointer and the position register hold the bitwise OR of the two results. So this is usable only when both do the same, for example two
512-bit pops that read one vector into two registers.

## The FIFO registers' ports

`vlda`, `vst` and `vmov` of `lfl`, `lfh`, `lfe`, `sfl` and `sfh` share ports with the fill, pop, push and flush instructions. Two instructions that need one
port in the same cycle do not stall: wrong data or a lost write is the only sign. [Hazards](hazards.md) explains such conflicts in general.

### Writes

The FIFO registers have two write ports. One takes the results of the `ldb` slot in `lfl` and `lfh`. The other is shared by everything else, the `ldb` slot's
results in `lfe` included. The shared port has one data bus, and five banks behind it: `lfl0` and `lfl1` are in one, `lfh0` and `lfh1` in one, and `lfe`,
`sfl` and `sfh` in one each.

Results that land on the shared port in the same cycle:

- Loads and moves into FIFO registers use the data bus. If two of them meet, both registers get the data of the one issued later. Fills, pops, pushes and
  flushes bring their own data.
- A bank writes only one register, that of the instruction issued last. For example, a `vmov lfl1` issued 5 bundles after a `vlda.pop` of stream 0 takes the
  bank, and the pop does not write `lfl0`. The same happens to a `vlda.fill`, but not to `vldb.pop` and `vldb.fill`, which use the other port.
- If both name the same register, the one issued last stays: a `vmov` into `lfe` issued 5 bundles after a `vldb.fillx` or `vldb.popx`, or a push or flush
  issued later than a load of `sfl` or `sfh`. Two results of one bundle are ORed, for example a `vlda` of `lfe` beside a `vldb.fillx` or `vldb.popx`.

If the two ports write the same `lfl` or `lfh` register in one cycle, the result of the `lda` slot stays.

### Reads

`vmov`, `vst`, and the `vlda.pop` and `vlda.fill` instructions share one read port of the FIFO registers.

- **A `vmov` from one FIFO register and a plain `vst` of another in one bundle**: both get the bitwise OR of the two registers, and so does a
  [`vmov.bus`](../instructions/vmov.md#the-vector-read-bus) behind them. If the registers are in one bank
  (`lfl0` and `lfl1`, or `lfh0` and `lfh1`), both get the register of the `vmov`.
- **A `vlda.pop` or `vlda.fill`, and 6 bundles later a `vst` of, or a `vmov` from, a half of the other stream's FIFO**: the pop or fill works on that half in
  place of the same half of its own FIFO. Its data and the FIFO that it leaves are wrong. The `vst` or `vmov` is right.

Accesses to `lfe`, `sfl` and `sfh` do not disturb pops and fills, and `vldb.pop` and `vldb.fill` are not affected. A scheduler has to keep these pairs apart
itself, because llvm-aie's instruction tables do not describe this port
([differences](../differences.md#llvm-aie-what-the-machine-description-misses)).

## Libraries

The streams of the AIE API (the `aie::` classes) do not follow these rules in every case ([differences](../differences.md#aie-api)):

- `aie::block_vector_input_buffer_stream` does one fill at the start and one before each strided pop. With elements of `n` = 68 or 72 bytes, a stream that
  starts more than 128 - `n` bytes behind a 64-byte boundary returns wrong elements. A second fill makes it right.
- Its strided output (`push_seek`, `push_seek_byte`) is one push and one seeking flush, and loses the last 4 bytes of a 72-byte block at offset 60 of a
  line. `push_seek` steps by whole blocks, so it reaches this offset only in a buffer that starts at an odd multiple of 4; `push_seek_byte` can reach it in any
  buffer. A plain flush before the seeking one avoids the loss.
- Its dense block floating point output is right but flushes after every push, which takes 2 bundles with an `st` instruction per vector. One flush every 8
  pushes of 576 bits, or every 16 of 544 bits, takes 1.125 or 1.0625.
- `aie::make_unaligned_vector_output_buffer_stream` of 512-bit integer vectors does not compile for AIE2P.

A loop over wide elements can be unrolled by `k` with a single fill, which leaves the slots of the other `k` - 1 fills free for loads of other data. This
needs a number of pops that is known at compile time, or a counter.
