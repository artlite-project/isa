---
title: DMA
summary: "What a core can do with the tile's DMA, what a DMA transfer costs at the data memory, how it shares banks and locks, and how a task queue loses work."
---

The DMA of a tile moves data between memory and the stream switch. A *buffer descriptor* says which words. A *channel* runs the descriptors that are pushed
into its *task queue*: an MM2S channel reads memory into a stream, and an S2MM channel writes a stream into memory. A core tile has two channels of each kind,
a memtile six of each, a shim two of each.

This page holds what matters to a core: how it programs the DMA itself, and what the DMA does to the data memory and the locks that the core uses. The numbers
are those of the core tile's DMA unless the shim is named.

## A core programs its own DMA

Over the [processor bus](registers.md#the-processor-bus) (`lda.tm` and `st.tm`, address 0x80000 + offset) a core reads and writes the buffer descriptors and
task queues of its own tile, its stream switch and its locks. It can start transfers that no host program set up, such as a copy from its data memory to its
data memory. The host has to switch the bus [on](registers.md#the-bus-has-to-be-on) first.

These registers of the [memory module](registers-memory.md) are enough for a plain transfer:

| offset | register |
|---|---|
| 0x1D000 + 32 n | `DMA_BDn_0` to `DMA_BDn_5`, the six words of descriptor n. Word 0: length in 32-bit words (bits 13:0) and address in the tile's data memory, also in words (27:14). Word 5: bit 25 makes the descriptor valid |
| 0x1DE04, 0x1DE0C | task queue of S2MM 0, S2MM 1: writing the number of a descriptor starts it |
| 0x1DE14, 0x1DE1C | task queue of MM2S 0, MM2S 1 |
| 0x1DF00, 0x1DF04 | status of S2MM 0, S2MM 1 |
| 0x1DF10, 0x1DF14 | status of MM2S 0, MM2S 1 |

![The six words of a buffer descriptor of the core tile's DMA, bit by bit: address and length in the first; compression and the packet header's fields in the second; steps and wraps of the dimensions in the third and fourth; the iteration in the fifth; TLAST suppression, the next descriptor, the valid bit 25 and the locks to release and acquire in the sixth.](../figures/descriptor-core-tile.svg)

A copy with MM2S 0 and S2MM 0, which take each other's stream through the tile's switch:

1. Route the switch. The slave port `DMA_0`, where MM2S 0 enters, is enabled with 0x3F104 = `0x80000000`. The master port `DMA0`, which leads to S2MM 0, takes
   from it with 0x3F004 = `0x80000001`. Any other master port that takes from `DMA_0` has to be switched off first.
2. Write two descriptors, one with the source and one with the destination: words 0 and 5 as above, the other words 0.
3. Push the destination's number to 0x1DE04 and the source's number to 0x1DE14.
4. When the copy is done, put the old routes back.

The other fields of a descriptor are for compression, packet headers, steps through several dimensions, a chain of descriptors and locks. The
[register map](registers-memory.md) lists them, and [the one of the shim](registers-noc.md) those of a shim descriptor, which has eight words.

![A copy that a core starts. Step 1: it writes 0x80000000 to 0x3F104 and 0x80000001 to 0x3F004, which join slave port DMA_0 and master port DMA0 of the stream switch. Step 2: it writes the six words of two descriptors, at 0x1D000 + 32 n and 0x1D000 + 32 m. Step 3: it writes n to the queue of MM2S 0 at 0x1DE14 and m to that of S2MM 0 at 0x1DE04. The data then goes from the source in data memory through MM2S 0, the stream switch and S2MM 0 to the destination.](../figures/dma-copy.svg)

A core reaches the shim's DMA and the memtile's registers with [control packets](control-packets.md), and through the shim's DMA the
[host's memory](host-memory.md).

## Accesses to data memory

**A DMA access is one line of 32 bytes, or the part of it that the descriptor covers.** A descriptor makes one access for each line that it touches.

Inside a tile a stream moves 8 bytes a cycle, and each descriptor costs one cycle more: W words from an aligned address take ceil(W / 2) + 1 cycles. The 512
words of a 2 KB descriptor take 257 cycles.

When a tile copies from MM2S through its switch to S2MM, the write follows the read of the same data by 11 cycles for descriptors of up to 4 words, and by 13
cycles for a whole line.

## Sharing a bank with the core

A data memory bank serves one access a cycle, and the DMA competes with the cores for it. **A core that uses a bank in every cycle loses one cycle to each DMA
access to that bank.** [DMA and control packets](../core/memory.md#dma-and-control-packets) at a bank has the rates and the order in which the bank serves them.

The channels are not equal. Against a core that uses a bank in every cycle, MM2S 0, MM2S 1 and S2MM 0 lose nothing, while **S2MM 1 falls from 7.97 to 6.4 bytes
a cycle**: it is in the weakest group of the bank's [arbitration](../core/memory.md#two-levels-of-arbitration), together with the control packets. So if the
core works in one bank all the time, S2MM 1 is the channel for a stream that can stand the lower rate. A stream that brings no more than 6.4 bytes a cycle
should lose nothing there. This is inferred from the rates and was not run.

## Locks

A descriptor can acquire a [lock](../core/locks.md) before its transfer and release one after it. At a lock the four channels compete with the cores, each
with its own place in the lock's [priority lists](../core/locks.md#several-masters-at-one-lock). Two things differ from a core:

* **A channel asks early.** If its descriptors use one lock, it asks for the acquire of the next descriptor before the release of the one before has been
  answered. The acquire can overtake the release, and up to 2 acquires were seen ahead. So the order of a channel's lock requests is not the order of its
  descriptors.
* **A channel that waits goes on sooner than a core that waits.** It sees a word or vector store of the releasing core that is issued up to 3 bundles after the
  `rel`; a waiting core sees one up to 4 bundles after it. [A release and the stores around it](../core/locks.md#a-release-and-the-stores-around-it) has the
  other kinds of stores.

## Task queues and tokens

**The task queue of a shim channel holds 4 pushes and drops the next one without a stall.** The channel's status register shows it: bits 22:20 give the number
of tasks in the queue, and bit 18 says that a push was dropped.

| shim channel | status register |
|---|---|
| S2MM 0, S2MM 1 | 0x1D220, 0x1D224 |
| MM2S 0, MM2S 1 | 0x1D228, 0x1D22C |

A core that pushes tasks itself can overrun the queue although it sends everything on one stream. [Host memory](host-memory.md#the-task-queue-drops-pushes)
says when that happens and how to pace it. The queues of the core tile and of the memtile were not tried.

At the end of a task a shim channel sends a *task-complete token*, for which the firmware waits, if bit 31 of the push asked for one. A token that finds no
route is dropped, and a route that is put back later does not bring it back. The token carries the `CONTROLLER_ID` of the channel's control register (0x1D200 for S2MM 0, bits
15:8), so whoever writes this register, for example to end a pause of the channel, has to keep these bits. A dispatch whose token is lost or has the wrong id
[hangs](host-access.md#while-a-dispatch-hangs).

## Settings that need a reboot

**Never set AxQoS to 1 or 15 in a shim buffer descriptor** (bits 23:20 of word 5, 0x1D014 + 32 n). Both values can bring the NPU into a state that only a
reboot ends.
