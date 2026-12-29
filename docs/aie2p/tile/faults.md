---
title: Faults
summary: What a bad load, store, register access, control packet, lock release or host access does, what it stops, and which events and flags it leaves in the tile.
---

A core that makes a wrong access gets no exception. It goes on, the dispatch ends as it would without the fault, and only an event and sticky flags in
the tile say afterwards that something happened. The kernel log says nothing: no event of a core leaves a message there, nor do
[`done`](../instructions/done.md) and [`event.error`](../instructions/event.md).

Two kinds of fault are not silent:

- Some make a core or a port wait for ever, and with it the dispatch ([what makes a dispatch hang](#what-makes-a-dispatch-hang)).
- A read by the *host* at an address that nothing answers can cost the dispatch or halt the NPU's firmware ([host accesses](host-access.md)). No access
  made by a *core* ever hung the NPU.

## Faults and their flags

The events and flags are those of a core tile. An event without a module in front belongs to the core module.

| fault | what it does | events | other flag |
|---|---|---|---|
| load or store outside of 0x40000..0x7FFFF, as through a null pointer | [the access is made](#loads-and-stores-at-wrong-addresses), in one of the four data memories | `DM_ADDRESS_OUT_OF_RANGE` (60) | |
| the same, into a neighbour that does not exist | a store writes nothing, a load returns bytes of an earlier load | 60 and `DM_ACCESS_TO_UNAVAILABLE` (66) | |
| `lda.tm`, `st.tm` at an address without a register | a load returns 0, a store writes nothing | `PROCESSOR_BUS_ERROR` (72) | `Core_Processor_Bus` bit 2 |
| write to a [privileged register](registers.md#privileged-registers) | the write is lost | none | none |
| control packet to an address without a register | a write does nothing, a read answers 0 with packet type 7 | `CONTROL_PKT_ERROR` (57) | handler status bit 2 |
| control packet that meets an instruction fetch of its program memory bank | the access is lost | `PM_REG_ACCESS_FAILURE` (55), 57 | handler status bit 2 |
| control write packet that ends too early | the control port waits for the missing words | 57 | handler status bit 3 |
| access of the host at an address without a register | a write does nothing; [a read](host-access.md) depends on the column | `AXI_MM_SLAVE_ERROR` (58; memtile 138, shim 64) | |
| access of the host that meets an instruction fetch of its program memory bank | a write does nothing; [a read](host-access.md) depends on the column | 55, 58 | |
| `acq` or `rel` of a lock whose memory module does not exist | **the core waits for ever** | `LOCK_ACCESS_TO_UNAVAILABLE` (67) | |
| release that takes a lock out of 0..63 | [the lock is broken](#broken-locks) | memory module `LOCK_ERROR` (101) | `Locks_Overflow`, `Locks_Underflow` |
| store to a line that a [watchpoint](#watchpoints) guards | the store is made | memory module `WATCHPOINT_0` (16) | |

Two of these stop something at once: a lock instruction on a lock that does not exist stops its core, and a bad read of the host in columns 0 to 3 stops
the dispatch or the firmware. Two make something wait later: a broken lock the next lock instruction on it, and a packet that ends too early the control
port. All others stop neither the core nor the dispatch.

Other error events of the tile, such as those of ECC, of the DMA and of the stream switch's parity, were not provoked. A program can mark a fault of its
own with [`event.error` or `event.warning`](../instructions/event.md), which stop nothing either.

## Reading and clearing the flags

All these flags stay until they are cleared, so clear them before the run that is to be examined. A 1 written to a bit clears it, in every register of
this table.

| flags | where |
|---|---|
| event status, core module | 0x34200 to 0x3420C: event n is bit n mod 32 of the word at 0x34200 + 4 (n / 32) |
| event status, memory module | 0x14200 to 0x1420C, numbered the same way |
| event status, memtile and shim | from 0x94200 and from 0x34200; `AXI_MM_SLAVE_ERROR` is bit 10 of 0x94210 (memtile) and bit 0 of 0x34208 (shim) |
| processor bus error | `Core_Processor_Bus` (0x32038) bit 2; write 5 to clear it and keep the bus on |
| control port errors | `Tile_Control_Packet_Handler_Status` (0x3FF30; memtile 0xB0F30) |
| broken locks | `Locks_Overflow` (0x1F120), `Locks_Underflow` (0x1F128), one bit per lock |

Every fault of the table with an event of the core module also sets the group events `GROUP_ERRORS_0` (46) and `GROUP_ERRORS_1` (47), bits 14 and 15 of
0x34204; only for event 67, the lock that does not exist, this was not looked at. If neither is set, the core had none of the others. If one is set, look at the single events: by the
[register map](registers-core.md), the groups also have the [events of the arithmetic flags](../core/events.md#events-of-the-flags) as members (48 to 53,
such as a saturation or a float result of 0), and `Event_Group_Errors0_Enable` (0x34510) and `Event_Group_Errors1_Enable` (0x34514) choose the members.
The faults of the memory module (locks, watchpoints) are not in these groups.

The event numbers are listed for the [core module](events-core.md), the [memory module](events-memory.md), the [memtile](events-memtile.md) and the
[shim](events-shim.md). A host that reads the flags with the driver's register read has to take care of the address: a wrong one can
[halt the firmware](host-access.md).

## Loads and stores at wrong addresses

A load or store outside of 0x40000..0x7FFFF is made in one of the four data memories, the one that [address bits 17:0
name](../core/memory.md#addresses-outside-the-data-memories), *and* it raises event 60. **A store through a null pointer therefore overwrites the south
neighbour's data memory from byte 0 on**, and only the event in the writing core's tile says so.

![Three addresses, bit by bit. Bits 17:16 choose the data memory, bits 15:0 the byte, and event 60 is raised unless bits 19:18 are 01. 0x00000 is byte 0 of the south memory, with event 60. 0x5A010 is byte 0xA010 of the west memory, without an event. 0xB0020 is byte 0x0020 of the own memory, with event 60.](../figures/faults-address-bits.svg)

Where the addressed neighbour does not exist, as for a core of row 2 the one to its south, a store writes nothing, a load returns bytes of some earlier
load, and event 66 is raised in addition to event 60.

No address of a load or store hangs a core.

## Tile register accesses

[`lda.tm`](../instructions/lda-tm.md) and [`st.tm`](../instructions/st-tm.md) reach the [tile's registers](registers.md) over the processor bus.

- An access that no register answers returns 0 or writes nothing, sets bit 2 of `Core_Processor_Bus` (0x32038, `SLVERR_On_Access`) and raises event 72.
  The core goes on. The bit is sticky. Writing 1 to it clears it: the value 5 clears it and keeps the bus on.
- A pointer into data memory is such an address: the access is a harmless bus error.
- A write to a [privileged register](registers.md) is not an error. It is lost with no event and no flag, whether it comes from `st.tm`, from a control
  packet or from a transaction of the host.
- While the bus is on, no address hangs the core. Single accesses were tried at every address. Whether every sequence of failing accesses stays harmless
  is not known.
- **While the bus is off, the core stops at the instruction.** Bit 0 of `Core_Processor_Bus` is 0 in a new hardware context, and the core cannot
  set it over the bus that is off. When the host switches the bus on, the access is made and the core goes on with the right result. A core reset ends the wait, too.

## Control packets

The control port of a core tile raises event 57 on every error of its own, and its handler status register (0x3FF30) says which one: bit 0 or 1 for a wrong
parity, 2 for an access that nothing answers, 3 for a packet of a wrong length. [Errors of control packets](control-packets.md#errors) says what becomes of
the packet in each case.

After a wrong parity or an access without an answer the port goes on. **A write packet that ends too early leaves the control port waiting**: it takes the
words of the next packets as the missing data. A core reset or a new dispatch does not end this state; a new hardware context does.

## Accesses of the host

Every bad access of the host that the firmware survives sets the event `AXI_MM_SLAVE_ERROR` in its tile: 58 in a core tile, 138 in the memtile, 64 in
the shim. This was checked for writes in columns 1 and 5 and for reads in column 5. An access of program memory that meets an instruction fetch also sets
event 55. The control port's handler status stays 0.

In columns 4 to 7 a bad read returns 0 to the host without an error. The event is then the only sign: a host that clears it before a read can tell a 0 that
a register holds from the 0 of an access that nothing answered. In columns 0 to 3 a bad read is no silent fault: it loses the dispatch or halts the
firmware until a reboot ([host accesses](host-access.md#what-a-bad-access-does)).

## Broken locks

A release whose sum leaves the range 0..63 breaks the lock. Every later lock instruction on it waits, until a 1 is written to its bit in
`Locks_Overflow` (0x1F120, the sum was above 63) or `Locks_Underflow` (0x1F128, below 0). The host can write it. The tile's core can write it too, by
`st.tm` or by a control packet, but not while it waits at the lock itself. The two registers also tell a debugger which lock it was. A release past 63
raises the event `LOCK_ERROR` (101); a release below 0 was not checked for it. More on [locks](../core/locks.md#broken-locks).

## Watchpoints

A watchpoint turns a store that should not happen, below a stack or past a buffer, into an event. `WatchPoint0` (0x14100) of the memory module guards one
line of 32 bytes of its data memory:

| bits | meaning |
|---|---|
| 31:24 | which accesses, from bit 31 down: read, write, AXI, DMA, from the east, north, west, south |
| 23:16 | byte strobes |
| 10:0 | the address of the line, divided by 32 |

A store of the tile's core to the guarded line raises `WATCHPOINT_0` (16) in the memory module and stops nothing. This was tried with the write bit, all
four directions and all byte strobes set (0x4FFF in bits 31:16). Reads, the AXI and DMA bits and the second register, `WatchPoint1` (0x14104), were not
tried.

## What makes a dispatch hang

A core waits at a [lock](../core/locks.md), a stream or the [cascade](../core/streams.md#waiting) for as long as it takes, also if nobody will ever serve
it. Besides a program that waits for something that nobody sends, these faults lead to a wait without an end:

| cause | what waits |
|---|---|
| a broken lock | every later lock instruction on it |
| a lock id whose memory module does not exist | the core, at its `acq` or `rel` |
| the processor bus is off | the core, at its `lda.tm` or `st.tm` |
| a control write packet that ends too early | the control port: it swallows the packets that follow |
| slot 0 of the shim's `TileControl` slave port (register 0x3F200) is overwritten | every later sync of the transaction: this slot routes the task-complete tokens to the firmware |

A dispatch that does not end is given up by the driver 4.7 to 6.4 s after its start (state 8, `TIMEOUT`). After the overwritten slot the next dispatch
works again. A waiting control port needs a new hardware context, and a broken lock a new context or its repair. What the host can still repair before the
driver gives up is on [host accesses](host-access.md#while-a-dispatch-hangs).

## Finding where a hung core stands

[`Core_Status`](../core/control-flow.md#what-core_status-says) (0x32004) has a bit for each kind of wait: for a memory bank, a lock, a stream, the cascade
and the processor bus. For a lock, [locks](../core/locks.md#finding-why-a-core-hangs-at-a-lock) has the steps from there on.

The path that led to the wait comes from the [execution trace](trace.md#a-hung-core), without a change to the program:

1. Before the run, route the core's trace port to a DMA channel or a shim that writes into a memory that nothing else uses, and set up an execution trace
   that starts with the program.
2. When a core hangs, for instance at a lock that nobody releases, write the number of the trace's stop event (a user event) to `Event_Generate`
   (0x34008) from outside, before the driver gives up.
3. The trace unit then writes the rest of the trace and a stop frame with the program counter at which the core stands (a few bundles past the
   instruction that waits).

The trace gives the path up to the wait, except the branches of the last, partly filled word.
