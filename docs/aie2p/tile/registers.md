---
title: The tile's address map
summary: "How the core, control packets and the host reach the registers and memories of a tile, what answers where, and which writes are ignored."
---

Every register, memory and lock of a tile has an *offset* in the tile's address map. All pages about the tile name a register with this offset, and count
time in cycles of the core. The maps list every register with its offset, access and fields: [core module](registers-core.md),
[memory module](registers-memory.md), [memtile](registers-memtile.md), [shim](registers-shim.md) and [shim DMA, locks and NoC](registers-noc.md). They
print the names in capitals: `Core_Status` in the text is `CORE_STATUS` there.

There are three ways into the map:

| way | used by | reaches | an access that no register answers |
|---|---|---|---|
| [the processor bus](#the-processor-bus) | the core, with `lda.tm` and `st.tm` | registers of its own tile | reads 0, writes nothing, sets an error bit |
| [control packets](control-packets.md) | whoever can send on a route to the tile: a core, a DMA channel | the whole map, also of other tiles | a write does nothing, a read answers 0 with packet type 7 |
| [the host](host-access.md) | transactions and the driver, through the NPU's firmware | the same map as a control packet | a bus error: a write does nothing, a read can cost the dispatch or halt the firmware |

![The address map of a core tile as eight areas, from data memory at offset 0x00000 to clock, reset and isolation at 0x60000. The core's processor bus, with lda.tm and st.tm at address 0x80000 + offset, reaches three of them: the memory module at 0x10000, the core module and stream switch at 0x31500, and clock, reset and isolation. Control packets, through the control port TileControl, and the firmware, for the host, reach the whole map.](../figures/tile-ways.svg)

## The areas of a core tile

| offset | contents | on the processor bus |
|---|---|---|
| 0x00000 to 0x0FFFF | data memory, 64 KB | no |
| 0x10000 to 0x1FFFF | registers of the memory module: counters, events, trace, DMA, lock values (0x1F000 + 16 i for lock i) | yes |
| 0x20000 to 0x23FFF | [program memory](program-memory.md), 16 KB | no |
| 0x24000 | program memory's error injection | no |
| 0x30000 to 0x314BF | the core's register file | no |
| 0x31500 to 0x3FFFF | the core module's counters, core control and status, events, trace and timer, the stream switch | yes |
| 0x40000 to 0x43FFF | `LOCK_REQUEST`: a read performs a [lock](../core/locks.md) request | no |
| 0x60000 to 0x60020 | clock, reset and isolation of the tile's modules | yes |

Of the 723 documented registers of a core tile, 458 answer on the processor bus: all of those in the areas marked "yes". A few of them are
[privileged](#privileged-registers) and ignore writes.

## The processor bus

`lda.tm` ([page](../instructions/lda-tm.md)) and `st.tm` ([page](../instructions/st-tm.md)) reach the registers of the core's own tile at the address
**0x80000 + offset**. All 20 bits of the offset are decoded, and the address has to be a multiple of 4.

### The bus has to be on

Bit 0 of `Core_Processor_Bus` (0x32038) switches the bus. It is 0 in a new hardware context. While it is 0, **a core stops at an `lda.tm` or `st.tm`**.
It goes on with the right result as soon as the host switches the bus on; a core reset ends the wait too. So a transaction has to set the bit before a core
uses these instructions.

### Accesses that no register answers

With the bus on, no address of an `lda.tm` or `st.tm` hangs the core. An access that no register answers:

* returns 0 to an `lda.tm`; an `st.tm` writes nothing,
* sets bit 2 of `Core_Processor_Bus` (`SLVERR_On_Access`). The bit is sticky, and writing 1 clears it: the value 5 clears it and leaves the bus on,
* raises core event 72 (`PROCESSOR_BUS_ERROR`),
* takes the same time as an access that is answered.

This is so for a pointer below 0x80000 (one into data memory, say), for a pointer that is not a multiple of 4 and for every offset without a register.
The core goes on. A program can therefore try an address, and read the error bit to tell a register that holds 0 from one that does not exist.

The processor bus does not reach data memory, program memory, program memory's error injection or the core's register file: these accesses are errors of
this kind. `LOCK_REQUEST` is one too, so a read there returns 0 and makes no request. The *values* of the locks can be read and written.

The bus decodes registers by the 16-byte line. The unused words of a line that holds a register read 0 without an error. A core tile has 178 such words.

### Time

An `lda.tm` reads the register 2 cycles after a read of the [cycle counter](../instructions/mov-cntr.md) (`mov l, cntr`) in the same bundle would, and
later if the core [stands before the next bundle](../instructions/lda-tm.md#timing).

An `st.tm` never stalls the core. An `lda.tm` stalls it only when it meets a register read of the host in the same tile, for 1 or 2 cycles. While the host
polls a register of a tile, this happens to 1 or 2 of 100 `lda.tm` of that tile's core, and such a load reads
[after an `st.tm` of its own bundle](../instructions/lda-tm.md#corner-cases) instead of before it. On cores whose tile the host does not poll it happened to none of
3.8 million.

## A core and its own tile

The tile is open to its core: over the processor bus a core reads and rewrites its stream switch, the buffer descriptors and task queues of its own DMA
and the values of its locks, and can so [start transfers of its own](dma.md#a-core-programs-its-own-dma). The flags of a
[broken lock](../core/locks.md#broken-locks) are such registers too, so a core can repair a lock of its tile.

What the processor bus does not reach, a core reaches with [control packets](control-packets.md#what-a-packet-reaches) to its own tile: its data and
program memory, its own register file and `LOCK_REQUEST`.

## Words without a register

Control packets and the host see the same map. As on the processor bus, a word without a register reads 0 if its 16-byte line holds a register. An access of
a line without any register is an error: a control packet's write does nothing and its read answers 0 with packet type 7, and the host's access gets a
[bus error](host-access.md#what-a-bad-access-does).

The control port records its errors in the sticky bits of its handler's [status register](control-packets.md#errors), 0x3FF30 in a core tile.

## Privileged registers

A few registers **ignore writes without an error**: no flag and no event shows that the value did not change.

| register | tile | `st.tm` | control packets | transactions | the driver's register write |
|---|---|---|---|---|---|
| `Memory_Control` (0x16010, 0x36070) | core | ignored | ignored | ignored | not tried |
| `Module_Clock_Control` (0x60000) | core | ignored | ignored | ignored | not tried |
| `ME_AXIMM_Config` (0x1E020) | shim | the processor bus does not reach the shim | ignored | ignored | ignored |

`Module_Reset_Control` (0x60010) of a core tile answers a write without an error too, but only the value that it has, 0, was written to it. Whether another
value takes effect is not known. The maps mark more registers of the memtile and of the shim as privileged; writes to these were not tried.

`ME_AXIMM_Config` reads 0 in the shim of column 0 and 0xC in the shims of all other columns.

`Tile_Control` (0x60020), which isolates a tile from its neighbours, is not privileged: it takes writes.

## No hidden registers

The maps are complete: no register was found beside the documented ones.

* Core tile: all 109,871 undocumented words of the offsets 0x10000 to 0x7FFFF were read with `lda.tm`, and 109,693 of them were written with `st.tm`.
  Every 16-byte line that answers holds a documented register.
* Memtile and shim: 28,670 16-byte lines of a memtile and 64,511 of a shim were read by control packets, one word each. 245 lines of the memtile and 140
  of the shim answer. All of them are documented, and no documented one is missing. `LOCK_REQUEST` and the FIFOs were left out, because a read changes
  their state.

In particular no register or memory holds the tables of [`vtanh`](../instructions/vtanh.md) or [`vexp2`](../instructions/vexp2.md) where a program or the
host could read them.

The core's own state that no instruction names, such as the fetch counter and the program counter's loop count, is on
[Registers](../registers.md#state-that-no-instruction-names).
