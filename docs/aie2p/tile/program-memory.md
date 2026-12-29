---
title: Program memory
summary: "The two banks of program memory, what happens to an access that meets an instruction fetch, and how code is loaded into a core that runs."
---

A core's program memory is 16 KB in **two banks of 8 KB**: the addresses 0x0000 to 0x1FFF and 0x2000 to 0x3FFF. In the tile's
[address map](registers.md) it starts at offset 0x20000.

The core's own loads and stores do not reach it, `lda.tm` and `st.tm` included. [Control packets](control-packets.md) reach it, from the core itself or
from elsewhere, and so does [the host](host-access.md). Both can do so while the core runs, under one rule: **the instruction fetch always wins its bank**.

## The instruction fetch

A fetch takes 16 bytes. Straight code of 2-byte [bundles](../bundles.md) therefore fetches every 8th cycle, and straight code of 16-byte bundles every
cycle. The fetch runs [up to four lines ahead](../core/control-flow.md#fetch-and-program-counter) of the bundle in issue, so code near the end of one bank
can already take its fetches from the other one.

A core that waits does not fetch: at a lock, at a stream, or after [`done`](../instructions/done.md). Control packets into the bank that holds its
program are then written.

When code runs over the address 0x2000, the fetch of the last line of the first bank, at 0x1FF0, already occupies the second bank.

## Control packets against the fetch

**An access of a control packet that meets a fetch of the same bank in the same cycle is lost.**

| access | when it meets a fetch |
|---|---|
| write | nothing is written |
| read | the response holds 0 and packet type 7 |

The loss sets the SLVERR bit in the control port's [status register](control-packets.md#errors) and raises the core events 55 (`PM_REG_ACCESS_FAILURE`)
and 57 (`CONTROL_PKT_ERROR`). Nothing stops, so a program that does not look at them runs on with the old code.

**The bank that is not being fetched from is never disturbed**, and an access to it costs the program nothing. With a program of 16-byte bundles, which
fetches in every cycle, all writes into the running bank are lost and none of those into the other one.

**A packet of fewer than 4 words uses the bank twice.** For a write of 1 to 3 words the two uses are 4 cycles apart, and the whole write is lost if either
of them meets a fetch. A write of 4 words uses the bank once. **So write code in whole 16-byte lines.**

![Code of 2-byte bundles in bank 0 is fetched in cycles 1 and 9. A write of 4 words to bank 0 is written in cycle 6 and lost in cycle 9. A write of 1 to 3 words uses the bank twice, 4 cycles apart: written in cycles 7 and 11, lost as a whole in cycles 5 and 9. A write of 4 words to bank 1 in cycle 9 is written.](../figures/program-memory-writes.svg)

## The host against the fetch

The fetch wins against [the host](host-access.md#program-memory-of-a-core-tile) too. A write of the host into the bank that a core runs from is lost, and
one into the other bank lands. A read that meets a fetch is answered with a bus error, **although its address is documented**. In columns 4 to 7 the host
then reads 0. In columns 0 to 3 such a read in a transaction costs the dispatch, and the driver's register read **halts the NPU's firmware until a reboot**.
So do not read the program memory of a running core with register reads.

The [coredump](host-access.md#the-coredump) that the driver takes at a hang is the safe way to a core's program. Of a core that still runs it holds **zeros
for the bank that is being fetched from**, so a disassembly can show a hole that is not in the program.

## Loading code into a running core

A core that runs code from one bank can have the other one rewritten, by itself or by others. The best rate at which control packets write program memory
is 1.45 bytes a cycle ([cost per packet](control-packets.md#packets-in-a-row)).

**Code loads behind a running computation.** In a test, the tile's DMA channel MM2S 1 sent 4 KB of code, packed in control packets, from data memory to the
tile's own control port and so into the other bank, while the core ran 16-byte bundles. The core's loop took 3,842 cycles with the load and 3,843 without
it, and the core then ran the new code.

The DMA's reads of the packets take their [data memory bank](../core/memory.md#dma-and-control-packets) like every other DMA access. So the packets belong in
a bank that the running loop does not use. A packet for one 16-byte line has 6 words, so 4 KB of code need 6 KB of data memory.

## Changing code ahead of the program

A core can overwrite code that it is about to run. In straight code of 2-byte bundles, the new bytes run when **at least 53 bundles lie between the bundle
that sends the packet's last word and the changed code**. Nearer code runs as it was.

A larger distance alone is not enough: at one distance in eight (60, 68, 76, ... bundles) the old bytes run, because there the write meets a fetch and is
lost. A program that patches itself therefore writes into the other bank, or lets the write happen while the core waits.
