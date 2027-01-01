---
title: Streams and cascade
summary: "The core's stream ports and its cascade: what they hold, where a core waits, how long a word takes, and what stays in a link."
---

Besides its data memory a core has two links that bring words in and two that take words out. Their instructions wait: a core that asks for a word that is
not there stops until it comes, and a core that sends into a full link stops until there is room. Only the `.nb` forms of the stream moves do not wait.

| link | width | instructions |
|---|---|---|
| stream input | 32 bits and TLAST | [`mov dst, ss`, `mov.nb dst, ss`](../instructions/stream-read.md) |
| stream output | 32 bits and TLAST | [`mov ms, src`](../instructions/stream-write.md), [`mov.ph`](../instructions/mov-packet-header.md), [`mov.cph`](../instructions/mov-control-header.md) |
| cascade input | 512 bits | [`vmov dst, scd`](../instructions/vmov-scd.md), [`vmov` into a part of an accumulator](../instructions/vmov-scd-acc.md), and the *cascade accumulator instructions*: [`vadd`, `vsub`](../instructions/vadd-cascade.md), [`vaddmac`, `vaddmsc`](../instructions/vaddmac-cascade.md) with `scd` |
| cascade output | 512 bits | [`vmov mcd, src`](../instructions/vmov-mcd.md) |

Each link passes one word per cycle.

Cycles are counted as in [notation](../notation.md#time): the issue cycle of an instruction is its cycle 1. The stream moves and the cascade `vmov` were
not run beside every other instruction to look for [conflicts](hazards.md). What was tried are results that land in the same cycle, and sequences of moves
over one link.

## Stream ports

The tile's stream switch decides where the output goes and what arrives at the input: another core, a DMA channel, a
[control port](../tile/control-packets.md), or the core's own output. The last case, a *loopback*, runs through a FIFO of the switch.

Each port has a number and a register: 0x3F100 + 4 i for the *slave port* i, through which a stream enters the switch, 0x3F000 + 4 i for the *master port* i,
through which one leaves it. In a circuit-switched route, the low bits of a master port's register hold the number of the slave port that it takes from.
[Control packets](../tile/control-packets.md#a-cores-own-tile) and [DMA](../tile/dma.md#a-core-programs-its-own-dma) have examples.

![The ports of a core tile's stream switch with their register numbers i. Slave ports, into the switch, with registers at 0x3F100 + 4 i: core 0, DMA 1 and 2, control port 3, FIFO 4, south 5 to 10, west 11 to 14, north 15 to 18, east 19 to 22, core trace 23, memory trace 24. Master ports, out of it, with registers at 0x3F000 + 4 i: core 0, DMA 1 and 2, control port 3, FIFO 4, south 5 to 8, west 9 to 12, north 13 to 18, east 19 to 22.](../figures/stream-switch.svg)

### Words, TLAST and pairs

Each word carries TLAST, the end-of-packet bit of AXI4-Stream. A reader gets it in bit 0 of `srSS0`. Packet-switched routes end a packet at it.

The switch moves double words of 64 bits, and the output port pairs the core's 32-bit words for it. **A word without TLAST waits in the port until a second
word follows.** The header words that `mov.ph` and `mov.cph` send without TLAST wait in the same way. Until then a blocking read at the other end waits, and
a `.nb` read fails. A word with TLAST that has no partner travels alone and takes a whole double word. So a message has an even number of words or ends with
TLAST.

A header word is an ordinary stream word that the core builds: `mov.ph` for packet-switched routes, `mov.cph` for a
[control port](../tile/control-packets.md), which executes it as a register access of its tile.

### Reading without waiting

`mov.nb dst, ss` says in bit 1 of `srSS0` whether it got a word. A read that fails still writes `dst`. It returns the word that was last at the head of the
input port, and that word's TLAST in bit 0 of `srSS0`. A core reset does not clear this last word. In a new hardware context it is random, and different in
each core.

### What a loopback holds

A loopback behaves like four queues in a row:

| stage | holds |
|---|---|
| output port | 3 words |
| pairing register | 2 words, or 1 word with TLAST |
| stream switch | 31 double words |
| input port | 4 words; it takes a double word only when all of it fits |

A word with TLAST and no partner costs a whole double word. When nobody reads, the loopback therefore takes 71 words without TLAST, or 39 words that all have
TLAST, and the next write waits.

![A loopback as four queues from mov ms to mov from ss: 3 words in the output port, 2 words in the pairing register, 31 double words in the stream switch, 4 words in the input port. A core reset empties all but the middle 27 double words of the stream switch.](../figures/streams-loopback.svg)

How much a stream route between two cores holds, and how long a word takes on it, is not measured.

## Cascade

The cascade is a 512-bit link from a core to one neighbour. It carries a vector register or a quarter of a 2048-bit accumulator, bit for bit, in order.

The instructions do not name the neighbour. The tile register `Accumulator_Control` (0x36060) does: bit 0 takes the input from the north (0) or the west
(1), and bit 1 sends the output to the south (0) or the east (1). Its reset value is 0. The direction changes neither the result nor the timing of an
instruction.

**A link holds two words** between the two cores, in both directions. A sender gets two words ahead of its receiver, and the next send waits: while the
receiver has run 0, 1 or 3 receives, 2, 3 or 5 sends complete. AMD's manuals give [another number](../differences.md#am027).

**At the edge of the array there is no link and no room for a word.** The first send of a core of the lowest row to the south, or of a core of the last
column to the east, waits for ever, as does a receive from outside of the array.

Two control registers switch the ends off. With `crMCDEn` = 0 a send does nothing. With `crSCDEn` = 0 a receive takes no word and gets zeros. Neither waits
then. Both registers are 1 after a core reset.

## Waiting

A core that waits for a link stands still as a whole. A load that is on its way lands the same number of bundles later as without the wait. Only the
[accesses to memory](#loads-and-stores-during-a-wait) that are on their way go on.

### Where the core stops

An instruction takes or gives its word at the end of a fixed cycle, and that is where the core stops if there is no word or no room. A read takes its word
late, so the bundles right behind it are still issued, each once:

| instruction | takes or gives its word at the end of | without a word or without room the core stops |
|---|---|---|
| `mov dst, ss` | cycle 6 | after 5 more bundles, before the sixth |
| `vmov` from `scd` | cycle 5 | after 4 more bundles, before the fifth |
| cascade accumulator instruction | cycle 2 | after 1 more bundle, before the second |
| `mov ms`, `mov.ph`, `mov.cph` | cycle 1 | before the next bundle |
| `vmov mcd` | cycle 1 | before the next bundle |

* A stream write among the 5 bundles behind a read can send the very word that the read waits for, over a loopback.
* The cycle counter that is read in the bundle of a write or a send does not show the wait of that write.
* A cascade accumulator instruction or a `vmov dm, scd, r31` with an `r31` of 4 or more takes no word and does not wait. Neither does any receive with
  `crSCDEn` = 0.

llvm-aie's instruction tables do not say [where a core waits](../differences.md#llvm-aie-what-the-machine-description-misses).

### Loads and stores during a wait

**A wait does not hold back an access that is on its way to memory, and it does hold back one that is not yet.** An instruction that uses the memory in cycle
`c` sends its access off `c - 5` bundles behind its own. If the core has issued that bundle before it stops, the access arrives, however long the wait is.
Loads, `st` and `vst` have `c` = 5, so every one that the core issues arrives. The later stores need more bundles. This is the last bundle, counted from
the instruction that waits (0: in its bundle, negative: in front of it), whose access still arrives during the wait:

| access | `c` | `mov dst, ss` | `vmov` from `scd` | cascade accumulator instruction | `mov ms`, `vmov mcd` | [`acq`](locks.md#what-goes-on-while-a-core-waits-for-a-lock) |
|---|---|---|---|---|---|---|
| loads, `st`, `vst` | 5 | 5 | 4 | 1 | 0 | 3 |
| `vst.push`, `vst.flush` | 6 | 4 | 3 | 0 | -1 | 2 |
| the tile's register of [`lda.tm`](../instructions/lda-tm.md#timing), [`st.tm`](../instructions/st-tm.md#timing) | - | 4 | 3 | 0 | -1 | 2 |
| `vst.srs` | 7 | 3 | 2 | -1 | -2 | 1 |
| `vst.push`, `vst.flush` with a conversion | 8 | 2 | 1 | -2 | -3 | 0 |
| the write of `st.s8`, `st.s16` | 11 | -1 | -2 | -5 | -6 | -3 |

The accesses arrive one bundle's per cycle. If they [meet at a bank](timing.md#a-bank-conflict-during-a-wait), those behind them come later, and the core
goes on no earlier than the conflict ends.

Three things follow for cores that use a stream or the cascade as a signal:

* **A load behind the instruction that waits for the signal can read memory before the signal has come.** Put it behind the last bundle that is issued: 6
  bundles behind a `mov dst, ss`, 5 behind a `vmov` from `scd`, 2 behind a cascade accumulator instruction.
* A store in front of a write or a send that waits can stay in the core until the wait ends, although it comes first in the program.
* `st.s8` and `st.s16` read their word in cycle 5 and write it in cycle 11. If the wait comes in between, they undo what another core or a DMA wrote to the
  same 32-bit word during the wait.

### When a word goes and when it comes

Several things can hold a core before one bundle: words that are due to go out or to come in, a [bank conflict](memory.md#stall-cycles), a [lock](locks.md#timing). Two
rules say when the words move, whatever the mix:

* **A word that goes out goes in the first cycle in which its link has room.** It does not wait for anything else that holds the core: a send behind a receive that
  waits for ever still goes out.
* **Words that come in are taken only when the core goes on,** all of them in the last cycle of the stall. Until then each keeps its place in its link, also when it is
  there and only another word, a lock or a bank is missing. A place in a cascade link is free only after that cycle. A `.nb` read looks for its word at that
  time too, and can find one that came during the stall.

What follows from them:

| due before the same bundle | happens with | what follows |
|---|---|---|
| a word in and a word out | a stream write 5 bundles behind a `mov dst, ss`, a cascade send 4 behind a `vmov` from `scd` | while the word that goes out has no room, nothing is taken in. A `mov ms` into a full loopback waits for ever if the read that would make room is not 6 bundles ahead of it |
| a stream word and a cascade word, both in | a `vmov` from `scd` 1 bundle behind a `mov dst, ss` | while the core waits for the stream, the cascade word stays in the link, and the core that sends finds no room |
| a word in, and a bank conflict or a lock instruction | these 2 bundles behind a `mov dst, ss`, right behind a `vmov` from `scd`, or 2 in front of a cascade accumulator instruction | the word is taken when the conflict is over or the lock is granted. The distances are the same for both, because a lock instruction holds the core where the accesses of its bundle use the memory, 4 cycles later |

A chain of cores that all receive and send therefore runs slower than the free places in its links allow.

A route can also be blocked far away from the core. A core that writes the [host's memory](../tile/host-memory.md#writing) over its stream stops while a write
waits for its address translation, 1,300 to 13,500 cycles for the first write.

### Seeing a wait

[`Core_Status`](control-flow.md#what-core_status-says) has a bit for each of the four waits. The [core events](events.md#events-that-instructions-raise) 24
(stream) and 25 (cascade) are active in each cycle of a wait. The events of the accesses count two different things: 40 and 41 (stream get and put) count
**tries**, also a `.nb` access that fails and a read that waits for ever, while 42 and 43 (cascade get and put) count **words**.

## Times

### Through a loopback

A `.nb` read finds a word if it is issued 8 cycles or more after the write that completes the pair, or after the write of a word with TLAST. A
stall between the read and its cycle 6 delays the take, so a read that is issued earlier can find the word too. A blocking read
in the bundle right behind that write waits 7 cycles.

### From core to core over the cascade

A send puts its word into the link at the end of its cycle 1. A receiver can take it one cycle later, not earlier:

| receiver | takes its word at the end of | does not wait if issued | first use of the word |
|---|---|---|---|
| `vmov` from `scd` | cycle 5 | 3 cycles before the send, or later | 7 cycles after the `vmov`, so 4 cycles after the send |
| cascade accumulator instruction | cycle 2 | in the cycle of the send, or later | in the instruction itself |

A place in the link is free for the next send 1 cycle after its word was taken. Receives of both kinds can be issued in every bundle while words are waiting.

![A vmov mcd sends a cascade word in cycle 4 and the receiving core takes it in cycle 5, in two cases. A vmov from scd issued 3 cycles before the send takes it in its own cycle 5, and a vst 7 bundles behind that vmov stores the new value. A vadd with scd issued in the cycle of the send takes it in its own cycle 2 and gives its result in its cycle 6.](../figures/cascade-word.svg)

### A chain of cores

In a chain in which each core receives with `vmov` and sends the word on unchanged, a word takes 4 cycles per core, from the send of one core to the send of
the next. The `vmov` is issued 3 cycles before the send of the core before it, and the core's own send 7 cycles after the `vmov`.

A core that receives and sends in every bundle passes one word per cycle on. The send of a word has to be issued 7 bundles or more behind the `vmov` that
receives it. A send 5 or 6 bundles behind sends the old contents of the register.

## One cascade word for two instructions

A cascade accumulator instruction takes its word at the end of its cycle 2, a `vmov` from `scd` at the end of its cycle 5. This holds for the integer, bf16
and block floating point forms alike. So an accumulator instruction overtakes a `vmov` that is issued shortly before it, and at a distance of 3 bundles both
take their word in the same cycle:

| the `vmov` is issued | the `vmov` gets | the accumulator instruction gets |
|---|---|---|
| 4 bundles or more before the accumulator instruction | the first word | the second word |
| 3 bundles before | **the first word** | **the first word**: only one word is taken |
| 2 bundles or 1 before, in the same bundle, or later | the second word | the first word |

The distance of 3 is the only way to use a cascade word twice. It works for `vmov x`, `vmov.0 dm` and `vmov dm, scd, r31`, with words already waiting and on
an empty link.

A stall does not change which word an instruction gets, because it stops the whole pipeline. This was tried at the distances 2, 3 and 4, with two colliding
loads anywhere from 7 bundles before the `vmov` to 8 bundles behind it.

**When the word is shared, the `r31` of the accumulator instruction decides for both.** It names a quarter of a 2048-bit value. The word goes into that
quarter, the rest is zero, and the `vmov` gets as many of the first bytes of this value as its destination has:

| shared by | gets |
|---|---|
| `vmov x`, `vmov bm` | the word if the index is 0, zeros with 1, 2 and 3 |
| `vmov.0 cm`, `vmov.1 cm` | the word in the half that the index names (0 or 1), whatever the 0 or 1 of the mnemonic says; zeros with 2 and 3 |
| `vmov.0 dm` to `vmov.3 dm`, `vmov dm, scd, r31` | the word in the quarter that the index of the accumulator instruction names, whatever its own number or `r31` says |

With an index above 3 neither instruction takes a word, and both get zeros.

## What stays in a link

| | after a core reset | in a new hardware context |
|---|---|---|
| the core's stream ports | empty, also of a word that waited for its partner | empty |
| stream switch | the 2 double words next to each port are gone, the rest stays | empty |
| the last word, which a failed `.nb` read returns | stays | random |
| cascade | empty | empty |

In a loopback the 27 double words in the middle survive a core reset. **A program that leaves words in a stream spoils the next program.** The mistake hides
while the words are few: up to 6 words with TLAST, or up to 9 without, leave no trace in a loopback after a core reset.

So a program should end each message with TLAST and read every word that is sent to it. If the program before it may have been cut off, it should first
drain its input with `.nb` reads. The value of a `.nb` read counts only if bit 1 of `srSS0` is set.
