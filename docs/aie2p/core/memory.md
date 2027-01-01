---
title: Data memory
summary: "Addresses and alignment, the eight banks and their stalls, who is served first, the order of loads and stores, and the stores that destroy each other."
---

A core reads and writes data memory through three slots: loads in `lda` and `ldb`, stores in `st`, and byte and halfword stores in `lda`. Nothing
checks one access against another. A load that is issued too early reads old bytes, and two stores can destroy each other, without a stall or a flag.
The core stalls only when two requests want the same [bank](#banks-and-stalls), or the same neighbour's memory, in one cycle.

Cycles are counted as in [notation](../notation.md#time): the issue cycle of an instruction is its cycle 1, and `d` is the number of cycles from the issue
of one instruction to the issue of a later one.

## Addresses

### The four data memories

Each core tile has 64 KB of data memory. A core sees its own and three of its neighbours':

| address | data memory of |
|---|---|
| `0x40000` .. `0x4FFFF` | the south neighbour |
| `0x50000` .. `0x5FFFF` | the west neighbour |
| `0x60000` .. `0x6FFFF` | the north neighbour |
| `0x70000` .. `0x7FFFF` | the core's own tile |

![A tile and its four neighbours, each with a data memory and a core. Arrows go from the own core to the data memories of the south neighbour (0x40000), the west neighbour (0x50000), the north neighbour (0x60000) and its own tile (0x70000); none goes to the east neighbour's.](../figures/memory-neighbours.svg)

A load from a neighbour's memory returns its data in the same cycle as a load from the core's own memory, and costs no stall by itself. A core has one
port for loads per neighbour, so two loads of one bundle into the *same* neighbour's memory cost a stall cycle, also when they use different
[banks](#the-eight-banks). Stores do not need this port: a load and a store of one bundle into the same neighbour's memory cost a stall cycle only if they
use one bank, as in the own memory. One access to a neighbour's memory and one to the own memory in a bundle cost nothing.

A core reset keeps the data memory. A new hardware context clears it, and then runs the array's start program
([what a program finds](../registers.md#what-a-program-finds)).

### Size and alignment

Pointers have 20 bits and wrap. A load or store ignores the address bits below its access size: there is no trap and no rotation, and an unaligned
pointer accesses the aligned block around it. Pointer and offset are added first, and the sum is aligned. A post-modified pointer keeps its low bits,
because the step starts from the pointer as it is. `sp` keeps all 20 bits too.

| access | bytes | address bits ignored |
|---|---|---|
| [`st.s8`](../instructions/st-part.md), [`lda.s8`, `lda.u8`](../instructions/lda-ext.md) | 1 | none |
| `st.s16`, `lda.s16`, `lda.u16` | 2 | 0 |
| scalar registers ([`lda`](../instructions/lda-scalar.md), [`st`](../instructions/st-scalar.md)) | 4 | 1..0 |
| mask registers, `vld.128`, `vst.128` | 16 | 3..0 |
| `w` registers ([`vld`](../instructions/vld.md), [`vst`](../instructions/vst.md)) | 32 | 4..0 |
| `x` registers, accumulators, FIFO registers | 64 | 5..0 |

The memory access of a converting load or store (`vlda.ups`, `vldb.unpack`, `vlda.conv`, `vst.srs`, `vst.pack`, `vst.conv`) is the register's width
divided by the lane ratio, 32 or 64 bytes, and is aligned like a plain access of that size. Accesses at any byte address go through the
[FIFOs](fifos.md).

The 2D and 3D address forms step a pointer by rules of their own ([`padd.2d`](../instructions/padd-2d.md)). Their counters count up from 0. One 2D or 3D
register set can serve all three address units in one bundle: every pointer takes the same branch, and the counters step once.

### Addresses outside the data memories

A plain load or store outside of `0x40000` .. `0x7FFFF` is still made, in one of the four data memories, and stops nothing. Loads and stores of 1 to 64
bytes and [`vldb.4x`](../instructions/vldb-4x.md) use address bits 17:0 only: bits 17:16 choose the memory (0 south, 1 west, 2 north, 3 own) and bits 15:0
the byte. So a store through a null pointer writes byte 0 of the south neighbour's data memory.

The neighbour that these bits choose may not exist: a core of row 2 has no core to its south, a core of column 0 none to its west. Then a store writes
nothing, and a load returns bytes of some earlier load, of any width and possibly of an earlier program. Which load it was is not known.

Each such access leaves an event flag of its own: core event 60 (`DM_ADDRESS_OUT_OF_RANGE`), and also 66 (`DM_ACCESS_TO_UNAVAILABLE`) if the neighbour does
not exist. [Faults](../tile/faults.md#loads-and-stores-at-wrong-addresses) says how to read them, and a [watchpoint](../tile/faults.md#watchpoints) catches
a store that goes to a wrong place inside the range.

No address of a load or store hangs a core. Neither does an address of `lda.tm` or `st.tm` while the [processor bus](../tile/registers.md) is on.

![The core's 20-bit addresses in steps of 64 KB. Loads and stores: 0x40000 to 0x7FFFF are the south, west, north and own data memory; all other addresses reach the same four in the same order and raise event 60. lda.tm and st.tm: a bus error below 0x80000; above it 0x80000 plus the register's offset, where only the areas from 0x90000 (memory module), 0xB0000 (core module) and 0xE0000 (clock and reset) hold registers that answer.](../figures/memory-addresses.svg)

The FIFO loads and stores (fill, pop, push, flush) do the same: their pointer's bits 17:0 name the memory and the byte, and each access outside of
`0x40000` .. `0x7FFFF` raises event 60.

## Banks and stalls

### The eight banks

The 64 KB are eight banks of 8 KB, each 32 bytes wide. Address bits 15:14 (the 16 KB region) and address bit 5 select the bank:

    bank = 2 * address[15:14] + address[5]

![The 64 KB of the own data memory, from 0x70000 on, as four regions of 16 KB. Each region has two banks side by side that hold its 32-byte pieces in turns: bank 0 has 0x70000, 0x70040, 0x70080 and so on, bank 1 has 0x70020, 0x70060, 0x700A0; a row of 64 bytes covers both banks of its region.](../figures/memory-banks.svg)

An access uses every bank that its bytes touch: an access of up to 32 bytes uses one bank, a 64-byte access both banks of its region. A bank serves one
access per cycle. The requesters of a core are its `lda` slot (below: A), its `ldb` slot (B) and its `st` slot (S).

### When an access uses its bank

| access | the bank is used in cycle |
|---|---|
| loads | 5 |
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | 5 |
| `vst.push`, `vst.flush` | 6 |
| `vst.srs` | 7 |
| `vst.push.conv`, `vst.flush.conv` | 8 |
| `st.s8`, `st.s16` | 5 (they read the word) and 11 (they write it) |

Two accesses meet when they use a bank in the same cycle, which need not be the case for two instructions of one bundle: a `vst.push` meets a load of the
next bundle, a `vst.srs` a load two bundles later. A trace shows the event of a store [3 cycles earlier](events.md#when-a-trace-shows-an-event) than the
cycle in which it writes.

The FIFO instructions do not all use memory every time:

- A fill or pop uses a bank only if it loads a line. With enough data in the FIFO it makes no request and cannot conflict
  ([when a fill or pop loads](fifos.md#when-a-fill-or-pop-loads)).
- [`vldb.fillx` and `vldb.popx`](../instructions/vldb-fillx.md) always load.
- Every push and every flush of the store FIFO uses the banks of its line, also when it writes nothing, as the flush of an empty FIFO does.

### Stall cycles

When a bank has more than one request of the core in a cycle, the whole core waits until all of them are served. The wait is one cycle less than the number
of requests at the bank that has the most. Two loads of one bundle that use the same bank cost one stall cycle, and both are right. Two 64-byte loads
collide when they are in the same 16 KB region. A load in `lda`, one in `ldb` and a store that meet in one bank cost two cycles.

![Five bundles with the banks that their accesses use. Two 32-byte loads at 0x70000 and 0x70020 use banks 0 and 1: no stall. At 0x74000 and 0x74040 both use bank 2: 1 stall cycle. Two 64-byte loads at 0x70000 and 0x78000 use banks 0, 1 and 4, 5: no stall. At 0x78000 and 0x78040 both use banks 4 and 5: 1 stall cycle. Two loads and a store in bank 7: 2 stall cycles.](../figures/memory-bank-conflicts.svg)

- A bank conflict's stall delays everything in the core alike: also the register results and the accesses that are on their way to memory. In a wait for a lock or a
  link the accesses [go on](timing.md#stalls).
- While the core waits for a lock, a stream or the cascade, a conflict [costs only the cycles that it lasts longer](timing.md#a-bank-conflict-during-a-wait).
- Core event 23 (memory stall) is raised in each cycle in which the core waits for a bank ([events](events.md)).
- A load uses its bank in cycle 5, so two reads of the cycle counter (`mov l, cntr`) show the stall of a load in bundle `i` as a gap between bundles
  `i + 3` and `i + 4`, if the core does not wait for something else at that time.

### Accesses to several banks

A 64-byte load makes two requests, one at each bank of its region. A `vldb.4x` uses 1 to 4 banks through both load ports and makes one request for each
port and bank. Each request waits at its own bank, and is not repeated once it has been served. The core goes on when all requests of the cycle are served.
The eight banks therefore arbitrate independently, and a stalled core does not hold the banks that have already served it.

Not measured: stores of neighbour cores that use several banks, and FIFO loads and flushes beside accesses of neighbours.

### Table lookups

[`vldb.4x`](../instructions/vldb-4x.md) uses both load ports: lanes 0 and 1 of the four that it looks up go through port A, lanes 2 and 3 through port B.
Each lane uses one bank: the even lanes the first half of their 64-byte line, the odd lanes the second. So lanes 0 and 1 never disturb each other, and
the lookup costs one stall cycle if

- lanes 0 and 2, or lanes 1 and 3, are in one 16 KB region. This is why the two copies of a lookup table belong in two regions.
- both load ports go to the memory of the same neighbour, whatever the regions.

A neighbour core or a DMA channel that is served first at one of the lookup's banks costs it a cycle there, by the same
[turns](#neighbours-dma-and-control-packets) as for a plain load. Accesses to banks that the lookup does not use cost it nothing. With its lanes in the
core's own memory, a lookup that conflicts with itself raises the memory stall event once, and one that does not conflict raises none.

A load of the `lda` slot, or the read of a byte or halfword store, in the bundle of a `vldb.4x` makes no memory request of its own. It gets the lines that
the lookup reads, at its own low six address bits: bytes 0..31 of a line come from the line of lane 0 (`.hi` forms: lane 4), bytes 32..63 from the line of
lane 1 (lane 5). The load is therefore wrong unless it wants these lines; the lookup is right. A byte or halfword store writes the word that it got this
way, with its own byte or halfword in it, to its own address, so the neighbouring bytes can end up wrong.

## The order of the core's slots at a bank

Each bank has an arbiter for the core's three slots (A `lda`, B `ldb`, S `st`). It has three states, each with a fixed priority order:

| state | priority | if a load in `lda` meets a store in `st` | if a load in `ldb` meets a store in `st` |
|---|---|---|---|
| 0 | A B S | load first | load first |
| 1 | S A B | store first | store first |
| 2 | B S A | store first | load first |

The arbiter moves to the next state (0, 1, 2, 0, ...) with every access of this core that it serves, whether anybody competed or not. When two or three
requests wait at a bank, the first is chosen in the old state and the next one in the new state. Idle cycles do not move the arbiter, and neither do the
accesses of a neighbour core or the writes of the DMA.

A [new hardware context](../registers.md#what-a-program-finds) starts every bank in state 0. Neither a core reset nor a new program resets it, so the state
of a bank is the number of the core's accesses to it since the context started, modulo 3. The accesses of the context's start program count too: one byte
store, which uses its bank twice, leaves state 2 in its bank.

**A program cannot know which of a load and a store that meet is served first.** The order is deterministic, but it depends on every access of this core that
the bank has served since the context started. A bundle whose load and store meet in one bank can give another result each time it runs; the results repeat
with the arbiter's three states.

![Six bundles in a row, each with a load in the lda slot and a store in the st slot at one address, starting in arbiter state 0. The bank serves lda, st; st, lda; st, lda, and then the same again, so the load reads the old value in bundles 1 and 4 and the new one in bundles 2, 3, 5 and 6.](../figures/memory-bank-order.svg)

## Neighbours, DMA and control packets

A bank also serves the neighbour cores, the tile's DMA channels and the control packets. Its arbitration has two levels; what AM027 says about it is on
[differences](../differences.md#am027).

### Two levels of arbitration

The upper level chooses between five groups of requesters:

| group | members |
|---|---|
| core | the tile's own core |
| sides | the two cores that see this memory as their south or as their north neighbour's |
| west | the core that sees it as its west neighbour's |
| dma | DMA channels `MM2S 0`, `MM2S 1` and `S2MM 0` |
| axi | DMA channel `S2MM 1` and the AXI side, that is control packets |

![Who uses a tile's data memory, by arbiter group. From the own tile: the core (group core), the DMA channels MM2S 0, MM2S 1 and S2MM 0 (group dma), and S2MM 1 with the control packets (group axi). From other tiles: the north neighbour's core as south and the south neighbour's core as north (group sides), and the east neighbour's core (group west).](../figures/memory-bank-users.svg)

The priority of the groups changes with a wheel of five places. The wheel turns by one place with every access that the bank serves, whoever makes it:

| place | first to last |
|---|---|
| 0 | core, dma, sides, west, axi |
| 1 | dma, core, west, sides, axi |
| 2 | axi, then the other four as in place 0, 1, 3 or 4: one of these orders in each full turn of the wheel, in this sequence |
| 3 | sides, west, core, dma, axi |
| 4 | west, sides, dma, core, axi |

The upper level therefore repeats after 20 accesses. The lower level chooses inside the group. It is a priority order with a few states, which moves to the
next state only with an access of that group:

| group | states | who is first |
|---|---|---|
| core | 3 | the slots A, B, S as [above](#the-order-of-the-cores-slots-at-a-bank) |
| sides | 3 | south in states 0 and 1, north in state 2 |
| dma | 3 | `MM2S 0`, `MM2S 1` or `S2MM 0`, one in each state; the other two follow in this cyclic order |
| axi | 4 | `S2MM 1` in states 0 and 3, AXI in states 1 and 2 |

"South" is the core that sees the memory as its south neighbour's, "north" the one that sees it as its north neighbour's. For a core that has a bank to
itself, the arbiter has 3 states that matter; with all requesters it has 2,160.

In a bank that the start program of a new hardware context has not used, the first program finds the wheel at place 3 of its second turn, and the sides group
in the state with north first. The second turn is the one in which place 2 has the order of place 1. A core reset leaves both where they are, so a second
program finds the bank as the first one left it. In which state a new context starts the dma and axi groups, and whether a core reset keeps it, is not measured.

![The 20 steps of a bank's arbiter as columns, four turns of five places, each with the groups core, dma, sides, west and axi from first to last. Place 2 has axi first and then the order of place 0, 1, 3 or 4, one per turn. A new context starts at place 3 of turn 2. Below, the order inside each group, state by state: core 3 states, sides 3, west 1, dma 3, axi 4. The start state is marked for core (lda first) and for sides (north first).](../figures/memory-bank-arbiter.svg)

### Neighbour cores

Two cores that use one bank in every cycle each get half of the cycles. The exception is the pair of cores that see the memory as their south and as their
north neighbour's: the first gets two of three cycles, the second one of three. Cores that use different 16 KB regions of one data memory do not disturb
each other.

### DMA and control packets

A DMA access to data memory is one line of up to 32 bytes: a buffer descriptor makes one access for each 32-byte line that it touches
([DMA](../tile/dma.md)). A core that uses a bank in every cycle loses one cycle to each DMA access to that bank.

| who uses the bank | result |
|---|---|
| one DMA channel, any of the four, with a 2 KB descriptor whose lines all lie in this bank; the core idle | 7.97 bytes a cycle (the stream brings or takes 8) |
| the same on `MM2S 0`, `MM2S 1` or `S2MM 0`, and the core loads the bank in every cycle | 7.97 bytes a cycle |
| the same on `S2MM 1`, and the core loads the bank in every cycle | 6.4 bytes a cycle: one access in 5 cycles |
| control packets, and a core that uses the bank in every cycle | the packets are served 5, 10, 15, ... accesses apart |
| `MM2S 0` and `MM2S 1`, while both always ask | they take turns 2 : 1, channel 0 first |

`S2MM 1` is slower than the other three channels because it shares the weakest group with the control packets.

When a request reaches the bank:

- A channel whose descriptors are 2 words long asks for the bank again 2 cycles after its access. When a channel with longer descriptors asks for its next
  line is not known to the cycle.
- A [control packet](../tile/control-packets.md)'s write of one word asks for the bank 5 cycles after the switch has passed the data word to the control port
  (event `PORT_TLAST_0` on that port), but not earlier than 7 cycles after the control header (`PORT_RUNNING_0`). If the two words come in a row, that is
  6 cycles after the data word.

Control packets that [load code](../tile/program-memory.md#loading-code-into-a-running-core) are read from data memory by the DMA, and these reads take
their bank like any other DMA access. The packets therefore belong in a bank that the running loop does not use.

How the host's own accesses compete for a data memory bank is not measured.

## Order of loads and stores

There is no interlock on memory: a load that is issued too early after a store reads the old bytes. If B is issued `d` bundles after A and both access the
same address, they happen in program order from these distances on. A stall or a wait between A and B changes nothing.

| A | then B | in order from `d` = |
|---|---|---|
| any load | any store of the `st` slot | 1 |
| any load | `st.s8`, `st.s16` | 0 |
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | any load or store | 1 |
| `vst.push`, `vst.flush` | any load or store | 2 |
| `vst.srs` (2x, 4x) | any load or store | 3 |
| `vst.push.conv`, `vst.flush.conv` | any load or store | 4 |
| `st.s8`, `st.s16` | any load | 7 |
| `st.s8`, `st.s16` | a store of the `st` slot to the same word | [see below](#byte-and-halfword-stores) |

One cycle below these distances (where they are 1 or more) the two accesses use memory in the same cycle. Then:

- A load and a store are served in the order that the [bank's arbiter](#the-order-of-the-cores-slots-at-a-bank) has at that moment, so either order is
  possible. A 64-byte load uses two banks with two arbiters and can return one half from before the store and the other from after it. The read of a
  byte or halfword store counts as a load here.
- Two stores share one write port, and [one of them is lost](#stores-that-meet-in-the-store-pipeline).

So a store may not share the bundle of a load that has to read the bytes before it. A short test that always shows the load first proves nothing: in
another state of the arbiter the store is first.

At still smaller distances the accesses happen in the wrong order. A plain store issued one cycle after a `vst.srs` to the same address is written first, and
the older data, that of the `vst.srs`, stays in memory.

## Byte and halfword stores

`st.s8` and `st.s16` write whole words: they read the 32-bit word in cycle 5, the cycle in which loads read, and write it back in cycle 11
([st-part](../instructions/st-part.md) has the operation and what each violation does). They raise both the load and the store [event](events.md).
Two properties make them dangerous:

- Nothing protects the word between the read and the write. Any other store to it in between is undone, also when it touches other bytes of the word, and
  also when another core or a DMA makes it.
- The address waits in one register that all byte and halfword stores share, and every later one overwrites it in its cycle 8.

With `d` cycles from the byte or halfword store to the second access:

| second access | both are right from `d` = |
|---|---|
| a load of a byte that the store writes | 7 (at `d` = 6 it can still read the old value) |
| `st.s8`, `st.s16` that writes all bytes that the first one writes (the same width at the same place, or a halfword over a byte) | 1 |
| `st.s8`, `st.s16` to other bytes of the same word, or an `st.s8` over part of an `st.s16` | 7 |
| `st.s8`, `st.s16` to another word | 4 |
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` to the same word | 7 |
| `vst.srs` to the same word | 5 |
| `vst.push`, `vst.flush` to the same word | 6 |
| `vst.push.conv`, `vst.flush.conv` to the same word | 5 |
| a load of another word | 0, except a `vldb.4x`, which must not share the bundle ([table lookups](#table-lookups)) |
| a store of the `st` slot to another word | every `d` but [one or two values](#a-byte-or-halfword-store-and-a-store-of-the-st-slot) |

## Stores that meet in the store pipeline

A core has one write port to memory, and its stores reach it in different cycles. The address of every store but the plain ones also passes a second stage on
the way, called the *late address stage* here. Two stores that are in the write port or in the late address stage in the same cycle destroy each other,
**whatever their addresses**. Nothing stalls and no flag is set.

Which stores meet is a matter of bundles: at the distances below they meet wherever a bank conflict or a wait for a lock, a stream or the cascade falls
between them, and at others no wait makes them meet.

| store | address in the late address stage in cycle | writes in cycle |
|---|---|---|
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | does not pass it | 5 |
| `vst.push`, `vst.flush` | 4 | 6 |
| `vst.srs` | 4 | 7 |
| `vst.push.conv`, `vst.flush.conv` | 4 | 8 |
| `st.s8`, `st.s16` | 8 | 11 |

### One write in a cycle

**The port makes one write in a cycle, with one address, one width and one data.** Every instruction that is there in that cycle has its part in it, and each part
has a rule of its own:

| part of the write | what it is when several meet |
|---|---|
| address | that of the store or `st.tm` issued last, with the low bits below the width cleared |
| width | the smallest of the stores |
| data, if the width is 4 bytes | the word of the `st`, `st.tm`, `st.s8` or `st.s16` issued last. These words have a path of their own |
| data, if the width is 16 bytes or more | the first bytes of the vector issued last, of a store or a `vmov` to `mcd` |
| which bytes are written | all of the width. In a write of 64 bytes: those that the last push or flush among the stores lets through, also when that one is lost |
| banks | those of the address; if one of the stores has 64 bytes, both of its region |

An `st.tm` and a `vmov` to `mcd` write no memory, but they are in the table because they use the same lines: an `st.tm` is an `st` whose write goes to the tile, and its
address and its word come the way of an `st`'s; the vector of a `vmov` to `mcd` comes the way of a `vst`'s.

The store that is issued last is therefore right, unless a narrower one meets it or, for 64 bytes, a push or flush that leaves bytes out. The others are lost, but
their registers (pointer, FIFO, `r26`, flags) change as always. The next three sections say which instructions can meet, and what the table gives for them.

### Two stores of the st slot

Two to four stores of the `st` slot can write in the same cycle. An earlier, slower store meets a later, faster one that is issued `d` cycles behind it:

| earlier store | is lost to a later `st`, `vst`, `vst.pack` or `vst.conv.bf16` at `d` = | to a later push or flush at `d` = | to a later `vst.srs` at `d` = |
|---|---|---|---|
| `vst.push`, `vst.flush` | 1 | | |
| `vst.srs` | 2 | 1 | |
| `vst.push.conv`, `vst.flush.conv` | 3 | 2 | 1 |

Three or four stores meet in the same way, for example a `vst.push.conv`, a `vst.srs`, a `vst.push` and a `vst` in four bundles in a row.

![A vst.push.conv, a vst.srs, a vst.push and a vst issued in cycles 1, 2, 3 and 4 all write in cycle 8. The vst, issued last, is stored; the other three are lost.](../figures/stores-meet.svg)

- The store issued last is done. One of up to 32 bytes is done in full, since no lost store is narrower.
- A surviving 64-byte store that meets a lost `vst.srs` of 32 bytes has that width. It writes the first 32 bytes of its data at its own address, in which bit 5 then
  counts. For a push or flush this address is `p2 + r26` with its low five bits cleared, and all 32 bytes are written, also those that the instruction alone would
  leave out.
- A `vst` or `vst.srs` of 64 bytes that meets a lost push or flush writes only those bytes of its line that the push or flush would have written in its own: of a flush
  the words up to the end of the stream, of a push that starts a stream (`r26` = 0) those from byte `p2 & 60` on.

### A late store and an st.tm or a vmov to mcd

An `st.tm` and a `vmov` to `mcd` leave the `st` slot in the same place as an `st`, in cycle 5. A store that writes memory in that cycle gets their part of
[the one write](#one-write-in-a-cycle). They themselves, issued last, are done as alone.

| the store, issued before them | by | beside an `st.tm` | beside a `vmov` to `mcd` |
|---|---|---|---|
| `vst.push`, `vst.flush` | 1 | is written at the address of the `st.tm` | writes the vector of the `vmov` |
| `vst.srs` | 2 | the same | the same |
| `vst.push.conv`, `vst.flush.conv` | 3 | the same | the same |
| `st.s8`, `st.s16` | 6 | the word of the `st.tm` is written at the address of the `st.tm` | is not disturbed: its word has another path |

- **The address of an `st.tm`** is read as an address of data memory. The registers of the core module (0xB0000 + ...) are then addresses of the own memory, those
  of the memory module (0x90000 + ...) addresses of the western neighbour's: a `vst.srs` 2 bundles before an `st.tm` to 0xB1524 writes 32 bytes at 0x1520 of the
  own memory, and before one to the lock value at 0x9F0F0, 32 bytes at 0xF0E0 of the western neighbour's.
- **A byte or halfword store** leaves nothing but its width, 4 bytes: 6 bundles before an `st.tm r5` to 0xB1524, all of `r5` is written at 0x1524 too. The word that
  the byte store read, and its byte, are lost.
- An `lda.tm` in the bundle of the `st.tm` does not change that address. The [OR of their two addresses](../instructions/lda-tm.md#corner-cases) is on the lines to the
  tile's registers only: the register at the OR is written, and the store goes to the address of the `st.tm` itself.
- **The vector of a `vmov` to `mcd`** is taken also with `crMCDEn` = 0, when nothing is sent.

### A byte or halfword store and a store of the st slot

`d` is counted from the `st.s8` or `st.s16` to the store of the `st` slot:

| the other store | meets it in the late address stage at `d` = | writes in the same cycle at `d` = |
|---|---|---|
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | | 6 |
| `vst.push`, `vst.flush` | 4 | 5 |
| `vst.srs` | 4 | 4 |
| `vst.push.conv`, `vst.flush.conv` | 4 | 3 |

- **In the late address stage**, the byte or halfword store takes the other store's address, and writes its word there in its cycle 11. The register that the
  byte and halfword stores share keeps the right address, so a second one in flight is not affected.
- **In the write cycle**, a 32-bit store wins: its word is the later one. Of a wider store (16, 32 or 64 bytes) only the address is left, since the byte or halfword
  store is the narrower one: 4 bytes are written there, with address bits 1:0 cleared, and they are the word of the byte or halfword store.

Two byte or halfword stores to different words need 4 cycles between them. 1 to 3 cycles apart, the first one writes its word to the second one's address,
where the second one's own write follows.

## Stores around locks and `done`

- A wait for a lock stops the core only at the fourth bundle after the `acq`, so loads and stores in the bundles between them can happen
  [before the core has the lock](locks.md#what-goes-on-while-a-core-waits-for-a-lock).
- A core or DMA channel that a `rel` wakes does not see a store that is [issued too late](locks.md#a-release-and-the-stores-around-it): most stores may
  follow the `rel` by a few bundles, but `st.s8` and `st.s16` have to stand before it.
- A `vst.srs` behind [`done`](control-flow.md#ending-a-program-done), and an `st.s8` or `st.s16` close to it, can be lost.
- A stall at a bank and one at a lock can [hide each other](locks.md#timing).

## What a program and a compiler should do

- **Order.** A store after a load of the same bytes has to use its bank at least 1 cycle after the load. Peano does this: the distance that llvm-aie's
  `getMemoryLatency` asks for is the last memory cycle of the first access, minus the first memory cycle of the second, plus 1.
- **Stores.** llvm-aie's instruction tables forbid all distances at which stores lose or corrupt each other (the units `PART_WORD_STORE`, `DM_ADS` and
  `AGUS__PE2_DM_AD`). Hand-written code and other code generators have to keep these distances themselves.
- **Byte and halfword stores.** llvm-aie's instruction tables keep every memory access 7 cycles away from an `st.s8` or `st.s16`
  ([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)). The hardware needs this only for accesses to the same word. At other
  addresses, loads need no distance (only a `vldb.4x` must not share the bundle), byte and halfword stores need 4 cycles, and stores of the `st` slot only
  have to avoid `d` = 6 (`st.tm` too; `vst.srs`: 4; `vst.push`, `vst.flush`: 4 and 5; with a conversion: 3 and 4).
- **Stalls.** Put data that is used in one cycle into different banks. In one data memory, two accesses of up to 32 bytes that differ in address bit 5 or in
  bits 15:14 do not conflict; two 64-byte accesses must be in different 16 KB regions. Keep the two copies of a lookup table in two regions.
