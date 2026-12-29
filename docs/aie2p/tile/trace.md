---
title: Trace
summary: "The trace units of a tile: their modes and frames, how to set them up, and the execution trace that gives the address of every bundle that ran."
---

The core module and the memory module of a tile each have a **trace unit**. It watches the events of its module and writes what it sees as packets on a
stream, while the program runs unchanged.

The core module's unit has four modes. The unit of the memory module has only the event-time mode.

| mode | name | what is recorded |
|---|---|---|
| 0 | event-time | which of eight chosen [events](events.md) are active, cycle by cycle |
| 1 | event-PC | the program counter with each of the events |
| 2 | execution | what is needed to rebuild [the path of the program](#the-execution-trace) |
| 3 | no name | mode 1 with the start and stop frames of mode 2 |

The manuals of the generation after this core, AM027 and AM029, list only modes 0 and 1. Those of the generation before it describe the execution mode
too. On this core it works ([differences](../differences.md#am029-am025-and-am020)).

## Setting up a trace

| register | core module | memory module | contents |
|---|---|---|---|
| `Trace_Control0` | 0x340D0 | 0x140D0 | bits 22:16 start event, bits 30:24 stop event; bits 1:0 the mode (core module) |
| `Trace_Control1` | 0x340D4 | 0x140D4 | bits 4:0 the packet's stream id, bits 14:12 its packet type |
| `Trace_Event0` | 0x340E0 | 0x140E0 | the events of slots 0 to 3, slot 0 in bits 6:0, one slot per byte |
| `Trace_Event1` | 0x340E4 | 0x140E4 | the events of slots 4 to 7 |
| `Trace_Status` | 0x340D8 | 0x140D8 | bits 9:8 state, bits 2:0 mode |

The packets enter the tile's stream switch at the trace unit's own slave port (0x3F15C for the core module, 0x3F160 for the memory module; packet slots
at 0x3F370 and 0x3F380). The route leads to a DMA channel that writes them to a memory: one of the tile's own S2MM channels, or a shim's for the host's
memory. A tile can so record itself into its own data memory, without any other tile ([example](#example-a-tile-that-records-itself)).

A trace starts and stops at events:

* The program raises a user event by writing its number to `Event_Generate` (0x34008, see [tile events](events.md#raising-and-reading-events)).
* **A program is traced without a change** with program counter events. `PC_Event0` to `PC_Event3` (0x32020 + 4 n) hold an address in bits 13:0, and bit 31
  switches the event on. When the bundle at that address runs, they raise the events `PC_0` to `PC_3` (16 to 19).

### Example: a tile that records itself

An execution trace of a program from address 0 to address `end`, written to 0xA000 to 0xBFFF of the tile's own data memory by S2MM 0 with descriptor 15:

| register | value | effect |
|---|---|---|
| `PC_Event1` (0x32024) | 0x80000000 | `PC_1` (17) at address 0 |
| `PC_Event0` (0x32020) | 0x80000000 + `end` | `PC_0` (16) at `end` |
| `Trace_Control1` (0x340D4) | 1 | the packets get stream id 1 |
| `Trace_Control0` (0x340D0) | 0x10110002 | stop at event 16, start at event 17, mode 2 |
| 0x3F15C | 0xC0000000 | the core trace's slave port: on, packet-switched |
| 0x3F370 | 0x011F0100 | its slot 0: takes id 1, arbiter 0 |
| 0x3F004 | 0xC0000008 | the master port to S2MM 0: on, packet-switched, takes arbiter 0 |
| 0x1D1E0 to 0x1D1F4 | 0x0A000800, 0, 0, 0, 0, 0x02000000 | descriptor 15: 2,048 words at 0xA000, valid |
| 0x1DE04 | 15 | starts S2MM 0 with descriptor 15 |

The transaction that starts the program writes these registers. The program must not use the memory of the trace, nor S2MM 0. Afterwards S2MM 0 still waits
for more packets, so it has to be reset before its next use, and a route that used the master port 0x3F004 before has to be put back.

## Packets

A trace packet is 32 bytes: the stream header word and **7 words of trace**. The bytes of the trace follow each other from the most significant byte of a
word to the least significant one.

## The event-time mode

A frame says which of the eight events are active in one cycle, and how many cycles with none of them came before it, its *distance*. A frame of distance *d*
is *d* + 1 cycles after the frame before it, or *d* cycles after the start. In the table, *e* is the number of one event slot, *m* a mask of the eight slots
and *d* the distance. A frame can be longer than a word, so read the trace as a string of bytes.

| frame, from the top bit | bytes | meaning |
|---|---|---|
| `F0` or `F4`, then 7 bytes | 8 | start, with the value of the module's timer |
| `0eee dddd` | 1 | event *e*, distance of 4 bits |
| `100eee dd` `dddddddd` | 2 | event *e*, 10 bits |
| `101eee dd`, 2 more bytes | 3 | event *e*, 18 bits |
| `1100mmmm` `mmmmdddd` | 2 | events *m* (lowest bit: slot 0), distance of 4 bits |
| `110100mm` `mmmmmmdd` `dddddddd` | 3 | events *m*, 10 bits |
| `110101mm` `mmmmmmdd`, 2 more bytes | 4 | events *m*, 18 bits |
| `1110nnnn` | 1 | the last frame again, *n* times, each *d* + 1 cycles after the one before |
| `110110nn` `nnnnnnnn` | 2 | the same, *n* of 10 bits |
| `110111xx`, 3 more bytes | 4 | stop |
| `FE` | 1 | filler |

The order of the bits in *m* is that of mlir-aie's trace parser. According to the same parser, `FF` marks that the 18-bit distance has wrapped, so it stands
for 2^18 cycles.

![The frames of the event-time trace, bit by bit and with their lengths to scale: start with a timer of 56 bits; one event e with a distance d of 4, 10 or 18 bits; a mask m of eight events with a distance of 4, 10 or 18 bits; the last frame again, with a count n of 4 or 10 bits; stop, 32 bits; filler, 8 bits.](../figures/trace-event-time-frames.svg)

An example, sixteen cycles with three events and the frames that record them:

![Sixteen cycles from the start at timer value T with three events, and below them the frames that record them. Event 1 at T+2 has the distance 2, events 0 and 2 together at T+5 the mask 00000101 and the distance 2, event 1 at T+6 the distance 0, a repeat frame with 3 stands for T+7 to T+9, and event 2 at T+13 has the distance 3.](../figures/trace-event-time-example.svg)

The two modules of a tile have timers of their own. To put their two traces on one time axis, read both [timers](events.md#counters-and-timers) in the
program.

In which cycle of an instruction its event is active is listed on [events of instructions](../core/events.md#when-a-trace-shows-an-event). A trace, like a
[performance counter](../core/events.md#counting), shows cycles in which an event is active, not instructions.

## The event-PC mode

The frames of mode 1 are known only from mlir-aie's trace parser. A frame has 32 bits: `110001`, the mask of the eight slots (8 bits), 4 bits that it has only
seen as 0, and the program counter (14 bits). The start frame has `F1` or `F5` in place of `F0` or `F4`; repeats, stop and fillers are those of the
event-time mode.

## The execution trace

In mode 2 the unit writes **only what the program's code does not tell**. With the trace and the machine code, the address of every bundle that ran can
be rebuilt, delay slots and [hardware loops](../core/control-flow.md#zero-overhead-loops) included. For each of 44 compiled programs, the path rebuilt in
this way agreed in every bundle with that of a simulation of the same program on the same data, up to the [last word of the trace](#the-end-of-a-trace).

### Frames

The trace is a sequence of 32-bit words, and a frame does not cross the end of a word. The first frame of a word is in its most significant bits.

| frame | bits | meaning |
|---|---|---|
| `F2` + 24 bits | 32 | start, with the program counter (0 when the start event is the bundle at address 0) |
| `000t` | 4 | a `jz`, `jnz` or `jnzd`: *t* = 1 means taken |
| `0010` | 4 | filler inside a word |
| `10` + 14 bits | 16 | the target of `j p`, `jl p` or `ret` |
| `01` + 30 bits | 32 | the value that `lc` gets from a register |
| `1110nnnn` | 8 | the last word again, *n* times (the rest of the word is `FE`) |
| `110110nn nnnnnnnn` | 16 | the same, *n* of 10 bits |
| `DC` + 24 bits | 32 | stop, with the program counter, a few bundles after that of the stop event |
| `FF` | 8 | the unit was set up again while a trace ran |
| `FE` | 8 | filler |

![The frames of the execution trace, bit by bit and with their lengths to scale: start and stop with a program counter of 24 bits, a conditional jump in 4 bits of which the last says taken, the target of a register jump or return in 14 bits, a value of lc in 30 bits, the last word again with a count of 4 or 10 bits, a filler of 4 bits and one of 8, and the mark that the unit was set up again.](../figures/trace-execution-frames.svg)

For example, the word 0x11108120 holds five frames: `0001`, `0001`, `0001`, `0000` and `10` + 14 bits. The program took three conditional jumps, did not take
the next one, and then jumped to 0x120 through a register or with `ret`. A word 0xE3FEFEFE after it says that all of this happened three more times.

![Two words of an execution trace, cut into their frames. 0x11108120: three conditional jumps taken, one not taken, and a jump to 0x120. 0xE3FEFEFE: the word above three more times, then three fillers.](../figures/trace-execution-example.svg)

### What the code has to supply

* Direct jumps leave nothing in the trace, and neither does an `lc` set by an immediate.
* A taken `jnzd` does not show its target. The pointer that holds it has to be followed through the code.

So a tool walks the code from the bundle that started the trace. At a direct jump it follows the code. At a conditional jump it takes the next `000t` frame,
at an indirect jump the next target, and at a write of `lc` from a register the next value.

### Size

A program of 781 bundles leaves 28 bytes of trace, which is one packet. A loop with one branch per 8 bundles costs 4 bits per 8 cycles, and the repeat
frames shorten that further. **The execution trace can stay on for a whole dispatch.**

### The end of a trace

A word leaves the unit when it is full:

* **At a stop, the last word is lost if it is not full**: up to seven branches, or one jump target and three branches. Eight branches before the stop
  push that word out. So a program that has to be traced to its end runs eight conditional jumps, taken or not, before it stops the trace.
* A trace that never stops keeps its last packet, up to 28 bytes, in the unit, and **the next run gets it**. Stop every trace.

## A hung core

The execution trace also tells how a core got to the place where it hangs. The trace's stop event has to be a user event. While the core waits, for instance
at a lock that nobody releases, **one register write from outside** closes the trace: the number of that event, written to `Event_Generate` (0x34008). The
unit then writes the rest of the trace and a stop frame with the program counter at which the core stands.

That program counter is a few bundles past the instruction that waits: it read 0x110 for a lock acquire at 0xFC. The trace gives the path up to the wait,
except for the branches of the last word if it is not full. The program is not changed.

The trace has to be set up before the run. It needs a route from the core's trace port, and a DMA channel or a shim that takes it into a memory that nobody
else uses.
[Faults](faults.md#finding-where-a-hung-core-stands) puts the steps in order.
