---
title: Host memory from a core
summary: "How a core reads and writes the host's memory on its own, through the shim's DMA, with latency, rate, a fence, and the limit of the task queue."
---

A core can read and write the host's memory at addresses that it computes, in the middle of its program. It sends [control packets](control-packets.md)
to the shim that write the address into a buffer descriptor of the shim's DMA and push that descriptor into a task queue. No firmware takes part, and no
operation of the transaction once the program runs.

The core reaches the host memory that is **mapped for its own hardware context**, not any address of the host. The addresses are those that the NPU uses for
the buffer, so the host has to tell the program where a buffer starts.

The numbers on this page are core cycles, measured on a Strix Halo. Latency and rate depend on the machine's memory system.

## What is set up beforehand

The program's transaction prepares once:

* the stream routes, from the core's stream output to the shim's `TileControl` and to S2MM 1, and from the shim's MM2S 0 back to the core
  ([how a route to the shim has to run](control-packets.md#memtile-and-shim)),
* the shim's buffer descriptors: length, lock actions, and the upper bits of the address. The registers of descriptor n start at 0x1D000 + 32 n
  ([map](registers-noc.md)).

At run time the core writes only the second word of a descriptor, at 0x1D004 + 32 n, which holds bits 31:2 of the address. Bits 47:32 are in the third word,
so all addresses lie in the 4 GiB window that the third word names.

![The eight words of a buffer descriptor of the shim's DMA, bit by bit: the length in the first; bits 31:2 of the address in the second; bits 47:32 of the address and the packet header's fields in the third; steps, wraps and the attributes of the memory access in the fourth to sixth; the iteration in the seventh; the next descriptor, the valid bit 25 and the locks to release and acquire in the eighth.](../figures/descriptor-shim.svg)

The core starts a transfer by writing the descriptor's number n into a task queue:

| queue | register | direction |
|---|---|---|
| S2MM 1 | 0x1D20C | stream to host memory |
| MM2S 0 | 0x1D214 | host memory to stream |

**Leave slot 0 of the shim's `TileControl` slave port (0x3F200) alone.** It routes the task-complete tokens to the firmware. Packets from `TileControl`
into the array take slot 1. A program that overwrites slot 0 [ends in a timeout](control-packets.md#memtile-and-shim).

## Reading

A read takes two control packets to the shim:

| packet | words on the core's stream output, TLAST on the last |
|---|---|
| the address | stream header; control header (write 1 word at 0x1D004 + 32 n); the address |
| the push | stream header; control header (write 1 word at 0x1D214); n |

The data then arrives on the core's stream input, and the core takes it with [stream reads](../instructions/stream-read.md).

![A core reads the host's memory. Its first control packet writes the address into word 0x1D004 + 32 n of the shim's descriptor n through TileControl, its second writes n into the queue of MM2S 0 at 0x1D214. MM2S 0 then takes the data from the host's memory and sends it through the memtile to the core.](../figures/host-memory-read.svg)

### Latency

In a chain of dependent reads of random 64-byte lines, **the median time from the first word sent to the first data word is 390 to 450 cycles** in a 1 MB buffer and 870 to 930 in one of 64 MB. All 512
reads of the chain were right. Latencies and rates on this page are examples from one machine: they depend on the buffer's page size, on the clocks and on
what else uses the memory.

Some reads take 2,000 to 5,000 cycles: about one per page when the buffer is on 2 MB pages, and about 1 in 6 for a 1 MB buffer on 4 KB pages. These are
probably the reads that miss in the address translation.

### Rate

With 5 reads in flight, one running and 4 in the queue, over several runs:

| size of one read | bytes per cycle |
|---|---|
| 64 B | 0.23 to 0.66 |
| 256 B | 0.95 to 2.09 |
| 1 KB | 3.15 to 3.62 |

The core's stream brings at most 4 bytes a cycle.

## Writing

A write takes three packets, all on the core's one stream output:

| packet | stream id | words, TLAST on the last |
|---|---|---|
| the address | 0 | stream header; control header (write 1 word at 0x1D004 + 32 n); the address |
| the push | 0 | stream header; control header (write 1 word at 0x1D20C); n |
| the data | 1 | stream header; the data words |

The shim's switch splits them by stream id, in the packet slots of the port on which they arrive (North 1 in the tested route): id 0 goes to `TileControl`,
and id 1 goes to South 3, with the header dropped. South 3 leads to S2MM 1, which the field `SOUTH3` of the shim's `DEMUX_CONFIG` (0x1F004) has to select
(value 1).

![A core writes the host's memory with three packets on one stream. Two control packets with stream id 0 go to the shim's TileControl: one writes the address into descriptor n, one writes n into the queue of S2MM 1 at 0x1D20C. The third packet, with id 1, carries the data through the port South 3 to S2MM 1 and into the host's memory.](../figures/host-memory-write.svg)

Writes of 64 bytes at random lines of a 1 MB or 64 MB host buffer were right in 256 of 256 cases, and nothing else in the buffer changed. A write took 64
cycles: 23 stream words (16 of data and 7 around them) together with the loads that fetch them, in a loop that was not tuned.

The stream gives back pressure: a write that waits for its address translation stops the core. The first write waited 1,300 to 13,500 cycles.

### The task queue drops pushes

A [task queue of the shim DMA](dma.md#task-queues-and-tokens) holds 4 pushes and **drops the next one without a stall**. A channel that waits for data takes
about 7 tasks out of its queue ahead of time, so 11 pushes in a row are accepted. A core can overrun it although it
sends everything on one stream. The channel's status register (0x1D224 for S2MM 1) gives the number of tasks in the queue in bits 22:20, and bit 18 says
that a push was dropped.

Data packets wait in the stream's buffers for their task. With one data word per packet the stream holds more packets than the queue holds tasks: a push
is lost, and **from then on every packet lands at the address of its successor**. Only 13 of 256 such writes were right. With 4 words or more per packet,
256 of 256 were right, with 8 buffer descriptors in rotation.

So a core that writes fewer than 4 words at a time has to pace itself: it reads the status register by control packet and keeps the queue from filling.

## A fence

A core's write is not in memory when the core has sent it. A read of the same place right after it can return the old contents.

The fence needs no firmware:

1. The core writes a block through S2MM 1. The buffer descriptor releases a shim [lock](../core/locks.md) when it is done.
2. The core [tries that lock](control-packets.md#locks) with control packets until it gets it.
3. Now it reads. The lock is released after the write is visible to the shim's reads.

![A fence, with time running down. The core sends a write to the shim's DMA and tries the shim lock, which is refused. The DMA writes the host's memory and then releases the lock. The next try takes the lock, 233 to 292 cycles after the last word of the write, and the first word of the read that follows, already the new data, arrives about 400 cycles later.](../figures/host-memory-fence.svg)

With the lock, 0 reads returned old data in 13,000 rounds with blocks of 1, 16, 64 and 256 words, each round reading the end of its block back. Without
it:

| block | rounds of 1,000 that read old data |
|---|---|
| 256 words | 1,000 |
| 16 words | 0 |
| 1 and 64 words | 4 to 1,000, depending on the run |

A program that happens to work without the fence at one size is therefore no evidence that it may leave it out.

233 to 292 cycles pass from the last word sent to the lock taken, and about 400 more to the first word read back: **0.35 us at 1.8 GHz for write, fence and
read**.

## Calling the host in the middle of a program

With reads and writes a core can ask the host for something and go on with the answer:

1. The core writes a word of host memory.
2. A host thread polls that word. It has to flush the cache line before each look (`clflush`), because **the NPU does not snoop the CPU's caches**, and it
   flushes its reply out after writing it.
3. The host writes the reply into another cache line.
4. The core polls that line, with reads that it pushes itself.

No lock, no transaction operation and no firmware takes part. 200 of 200 replies were right. The median time for call and reply was 1,940 cycles in one run
and 2,043 in another; one call in ten took less than 1,692 cycles, one in ten more than 2,299, and the longest took 3,761. A call needs about 5 reads of the
reply line.

## What else a core reaches this way

The same packets reach the registers and memories of the core's own tile and of its memtile ([control packets](control-packets.md)), among them its own
[program memory](program-memory.md). A core can also program the [DMA of its own tile](dma.md#a-core-programs-its-own-dma).
