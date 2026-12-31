---
title: Control packets
summary: "Packets on the streams that read and write a tile's registers and memories: their format, their routes, their errors and their cost."
---

Each tile has a *control port*, the port `TileControl` of its stream switch. It executes packets that arrive on a stream: a packet reads or writes 1 to 4
words of the [tile's address map](registers.md), and the port answers a read with a packet.

A core can send such packets itself. In its own tile it then reaches what its [processor bus](registers.md#the-processor-bus) does not: data memory, program
memory, the register file and `LOCK_REQUEST`. It also reaches its memtile and its shim and, through the shim's DMA, the part of the
[host's memory](host-memory.md) that is mapped for its context. It can read and write there, with a [fence](host-memory.md#a-fence) that needs no firmware.

## The packet

| word | contents |
|---|---|
| stream header | bits 4:0: stream id; 14:12: packet type; 20:16: row of the sender; 27:21: column of the sender; 31: odd parity |
| control header | bits 19:0: address; 21:20: number of words minus 1; 23:22: operation; 28:24: response id; 31: odd parity |
| data, for a write | 1 to 4 words |

*Odd parity* means that bit 31 is set so that the whole word has an odd number of ones. The core builds both headers with their parity:
[`mov.ph`](../instructions/mov-packet-header.md) the stream header, [`mov.cph`](../instructions/mov-control-header.md) the control header.

TLAST is on the last word of the packet: on the control header of a read, on the last data word of a write.

The address is an offset in the tile's [address map](registers.md). The port ignores its low two bits.

![The words of a control packet and of its response, bit by bit. Request: stream header (odd parity 31, sender's column 27:21, sender's row 20:16, type 14:12, stream id 4:0), control header (odd parity 31, response id 28:24, operation 23:22, words minus 1 in 21:20, address 19:0) and, for a write, one to four data words. Response: a stream header with the tile's column and row, the request's type or 7, and the response id in bits 4:0, then the data of a read.](../figures/control-packet.svg)

### Operations

| operation | effect |
|---|---|
| 0 | writes the data words |
| 1 | reads, and answers with the data. TLAST has to be on the control header |
| 2 | writes the data words, and answers with a header alone |
| 3 | does the same as operation 1; in a packet with data words it neither writes nor answers |

![For each operation of a control packet, the words of the request and those of the response, with TLAST marked. Operation 0: two headers and 1 to 4 data words, no response. Operation 1, and operation 3 without data: the two headers alone, answered with a header and 1 to 4 data words. Operation 2: headers and data, answered with a header alone. Operation 3 with data: nothing happens, no response.](../figures/control-packet-operations.svg)

### The response

A response is a stream header and the data, with TLAST on its last word. Its header holds:

| bits | contents |
|---|---|
| 4:0 | the response id of the request, now as the stream id of the response |
| 14:12 | the packet type of the request, or **7 after an error** |
| 20:16, 27:21 | row and column of the tile that answers |
| 31 | odd parity |

The other bits are 0.

## Routes

The packets travel over the stream switches. A route has to lead to the port, and for reads another one back.

### A core's own tile

Four registers of the core tile's switch make a circuit-switched route from the core to the port and back:

| register | value | effect |
|---|---|---|
| slave `AIE_CORE0` (0x3F100) | `0x80000000` | the core's stream output enters the switch |
| master `TILE_CTRL` (0x3F00C) | `0x80000000` | the control port takes from the core |
| slave `TILE_CTRL` (0x3F10C) | `0x80000000` | the responses enter the switch |
| master `AIE_CORE0` (0x3F000) | `0x80000003` | the core's stream input takes the responses |

Over this route a core tries a lock of its own tile as follows. `m4` = 0x40FFC is the address that requests lock 3 with a change of -1
([how it is made](../core/locks.md#trying-a-lock-without-waiting)), and `r3` holds the response id.

```
mov.ph         ms, r2, #0            // stream header: stream id from r2, packet type 0
mov.cph.tlast  ms, m4, #0, #1, r3    // control header: 1 word at m4, operation 1 (read)
mov            r14, ss               // the header of the response
mov            r15, ss               // 1: the lock is taken, 0: refused
```

### Memtile and shim

The control ports of the memtile and of the shim execute a core's packets too. **A route through a memtile keeps its channel**: the memtile joins its North
port n only with its South port n. So a packet for the shim has to leave the core tile on the channel on which it arrives at the shim. One route that works,
from the core tile in row 2, goes out on channel 1 and comes back on channel 2:

| | ports on the way |
|---|---|
| request | core, South 1 of the core tile, North 1 and South 1 of the memtile, North 1 of the shim, `TileControl` |
| response | `TileControl`, North 2 of the shim, South 2 and North 2 of the memtile, South 2 of the core tile, core |

![The route of a control packet from a core to the shim and back. The request leaves the core tile at South 1, passes the memtile from North 1 to South 1, and enters the shim at North 1, where it ends in TileControl. The response takes slot 1 of TileControl and goes over channel 2 back to the core. Slot 0 of TileControl leads to the firmware and carries the task-complete tokens.](../figures/control-packets-route.svg)

In the shim the port has a second user. The slave port `TileControl`, on which the responses enter the shim's switch, also brings the *task-complete tokens*
that tell the firmware that a DMA task has ended. The slots of the port separate the two by their stream id:

* **Slot 0 (0x3F200) routes the tokens to the firmware.** A program that overwrites it leaves every later sync of the transaction waiting. The dispatch then
  ends in the driver's hang detection (`TIMEOUT`, state 8), and the next dispatch works again.
* Slot 1 (0x3F204) is for the packets that `TileControl` sends into the array. Its id has to match the response id of the requests.

## What a packet reaches

| target | by control packet |
|---|---|
| data memory, lock values, registers | read and write |
| program memory | read and write; an access that meets an instruction fetch is lost, see [below](#program-memory) |
| register file of a running core | read; writes were not tried |
| `LOCK_REQUEST` | a read performs the request; a write is an error |
| [privileged registers](registers.md#privileged-registers) | read; **a write is ignored without an error**, in the shim too (tried with `ME_AXIMM_Config`, 0x1E020) |

### More than one word

**The words of a packet stay in the 16-byte line of its address.** The address wraps inside the line, for writes and for reads.

The data of a write is written when the last word that the control header announces has arrived.

Two kinds of register serve only the first word of a packet:

* `LOCK_REQUEST`: only the first word performs a request.
* The value of a lock (0x1F000 + 16 i): it reads 0 unless it is the packet's first word.

### Locks

A read of `LOCK_REQUEST` performs the request and returns 1 (done) or 0 (refused). It does not wait. So it gives a core **a lock try**, which no lock
instruction does, on the locks of its own tile, of its memtile and of its shim. The addresses and the cost are on
[locks](../core/locks.md#trying-a-lock-without-waiting), and an example is [above](#a-cores-own-tile).

### Program memory

An access of the control port to [program memory](program-memory.md#control-packets-against-the-fetch) is lost when it meets an instruction fetch of the same
8 KB bank in the same cycle. An access to the other bank is never lost and costs the running program nothing. A packet of fewer than 4 words uses its bank
twice, so code goes in whole 16-byte lines.

## Errors

An error of the control port sets a sticky bit in its handler's status register: 0x3FF30 in the core tile and in the shim, 0xB0F30 in the memtile. Writing 1
clears a bit. In a core tile every error also raises event 57 (`CONTROL_PKT_ERROR`) of the core module. No error stops the core or the dispatch.

| bit | error | what the port does |
|---|---|---|
| 0 | wrong parity of the stream header | drops the packet and goes on |
| 1 | wrong parity of the control header | drops the packet and goes on |
| 2 | SLVERR, an access that nothing answers: an address without a register, a write to `LOCK_REQUEST`, an access of program memory that is lost to a fetch | a write does nothing; a read answers 0 with packet type 7 |
| 3 | TLAST at a wrong place | [see below](#a-packet-of-the-wrong-length) |

An access of program memory that is lost to a fetch also raises event 55 (`PM_REG_ACCESS_FAILURE`).

The packet type in the response tells a failed read from a 0 in the register. For a request with response id 5 and packet type 0, a good response header ends
in `0x0005` and one after an error in `0x7005`.

### A packet of the wrong length

* **A write packet that ends before its last word leaves the port waiting.** It takes the words of the next packets as its data. Neither a core reset nor a
  new dispatch clears this. A new hardware context does.
* A write packet that ends with its control header writes nothing, and the port does not wait for data words.
* A read packet that goes on after its control header is not answered.
* The words of a write packet beyond the announced number are read as a new packet.

[Faults](faults.md#reading-and-clearing-the-flags) lists the flags that all kinds of errors leave behind.

## Cost

### Packets in a row

Cycles per write packet at the port of the core's own tile, when packets follow each other without a pause:

| target | 1 data word | 2 data words | 4 data words |
|---|---|---|---|
| registers | 5 | 6 | 8 |
| data memory | 7 | 8 | 10 |
| program memory | 12 | 13 | 11 |

So code is written to program memory at 1.45 bytes a cycle at best, with 4 words per packet.

### Data memory banks

A control packet's access competes for its data memory [bank](../core/memory.md#dma-and-control-packets) with everything else that uses the bank. Control
packets are in the weakest of the five groups between which a bank chooses, together with channel S2MM 1 of the [DMA](dma.md#sharing-a-bank-with-the-core).
Against a core that uses the bank in every cycle, they are served 5, 10, 15, ... accesses apart.

**A packet of the core to its own tile uses the bank in the same cycle as a load or store that the core issues 10 bundles behind the packet's last word,**
if the packet's words follow each other and the port is free. This holds for a write of one data word and for a read of one. A load 11 bundles behind the
last word or later reads what the packet wrote, one 9 bundles behind it or nearer the old word. At 10 the bank serves one after the other: the core's
access usually went first, and where the packet did, the core lost a cycle.