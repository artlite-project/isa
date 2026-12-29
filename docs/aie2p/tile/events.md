---
title: Events, broadcasts and barriers
summary: "What a tile's events can do: cross the array, stop and start cores, make a barrier of all cores, and drive counters and traces."
---

Each module of a tile has its own numbered set of events. The core module has 128. They are the inputs of the [traces](trace.md), the performance
counters and the event broadcasts. Four tables list the numbers and names: [core module](events-core.md), [memory module](events-memory.md),
[memtile](events-memtile.md) and [shim](events-shim.md). Which instruction raises which core event is on
[events of instructions](../core/events.md).

## Raising and reading events

* The hardware raises most events: the core, the memory banks, locks, DMA channels, stream ports and faults do.
* A program raises `INSTR_EVENT_0` (33) and `INSTR_EVENT_1` (34) with [`event #0` and `event #1`](../instructions/event.md).
* A write of an event's number to `Event_Generate` (0x34008 in the core module, 0x14008 in the memory module) raises that event. The four user events,
  `USER_EVENT_0` to `USER_EVENT_3` (124 to 127), exist for this. The write can come from the host, from the core with `st.tm` or from a control packet.
* That an event has occurred stays visible in the sticky event status words ([where they are](faults.md#reading-and-clearing-the-flags)).

Most [faults](faults.md#faults-and-their-flags) of a core stop nothing: the event that such a fault raises is often the only sign of it.

The events of the memory module show among other things [when a lock serves a request](../core/events.md#when-a-trace-shows-an-event). Eight locks can be
watched at a time: the events `LOCK_SELn_ACQ_EQ`, `LOCK_SELn_ACQ_GE` and `LOCK_n_REL` are those of the lock that bits 19:16 of `Locks_Event_Selection_n`
(0x1F100 + 4 n) select.

## Broadcasts

A broadcast carries an event of one module to the whole array. The core module has 16 broadcast channels, with the registers `Event_Broadcast0` to
`Event_Broadcast15` (0x34010 + 4 n), and so has the memory module (0x14010 + 4 n). The register of a channel holds the number of the event to send. A
receiving module sees channel n as its event `BROADCAST_n`, which is number 107 + n in the core module and in the memory module.

* A broadcast reaches all core tiles, both modules of each.
* **The module that sends does not see its own broadcast.**
* Several modules can send on one channel. A receiver sees the channel active while any of the others sends.
* A broadcast takes **2 cycles per row and 4 cycles per column**. This comes from the spread of the times at which cores woke up.

The registers that block a broadcast in one direction (`Event_Broadcast_Block_*`) were not tried.

## Stopping and starting a core

[`done`](../instructions/done.md) stops the core after the four [bundles behind it](../core/control-flow.md#ending-a-program-done), which still run. Events
can start and stop a core too:

| register | field | the event |
|---|---|---|
| `Enable_Events` (0x32008) | bits 6:0 | starts the core |
| `Debug_Control1` (0x32014) | resume event, bits 6:0 | ends a debug halt |
| `Debug_Control1` (0x32014) | halt events, bits 22:16 and bits 30:24 | halts the core |

**The core runs again one cycle after the event.** Its state is kept, and after `done` it goes on with the next bundle that has not run yet. So `done` is a
way for a program to sleep until something happens, such as a broadcast from another tile or a performance counter that reaches its value.

## A barrier of all cores

**All 32 cores of the array can wait for each other with one `done` instruction each**, without a lock and without a tile in the middle.

Each core's tile is set up once:

| register | value | meaning |
|---|---|---|
| `Event_Broadcast5` (0x34024) | 28 | send `ACTIVE` on channel 5 |
| `Edge_Detection_Event_Control` (0x34408) | 0x670: event 112 in bits 6:0, bits 9 and 10 set | both edges of `BROADCAST_5` (112) raise `EDGE_DETECTION_EVENT_0` |
| `Enable_Events` (0x32008) | 13 | `EDGE_DETECTION_EVENT_0` starts the core |

Channel 5 is the one that was tested; the other channels are built alike.

From then on each `done` is a barrier. A core sees on channel 5 whether any *other* core is active:

* When the last core stops, the level falls in all other tiles, and their cores start.
* The last core saw the level fall before its own `done`, when it was the only one still running. It starts on the rising edge that the others make when
  they run again. This is why both edges are needed.

![Three cores at the barrier, and for each the level that says whether any other core is active. B is one row, C one column away from A, which stops last with a done in cycle 1 and four more bundles. The level falls at B in cycle 9 and at C in cycle 11, and each runs again 2 cycles later. A sees the level rise in cycle 14, after B runs again, and runs from cycle 16 on.](../figures/barrier.svg)

### Time

A level on a broadcast channel reaches another core 2 cycles later per row and 4 cycles later per column between the two. This is the *way* below. The edge
raises its event 1 cycle after the level has changed, and the core runs 1 cycle after the event.

* A core that sees the level fall issues its next bundle 8 cycles plus the way after the last `done` of the others.
* The core that stops last issues its next bundle 3 cycles plus the way after the first new bundle of the others.

For the whole array this makes 9 to 28 cycles until the first core goes on, and at most 47 until the farthest one does. Here the time is that between two
reads of the cycle counter: one in the bundle before the last `done`, one 7 bundles behind the `done` of the core that goes on, which is its third new
bundle.

### Work between two barriers

**At least 7 bundles have to lie between a core's `done` and its next one.** The four bundles that still run after the first `done` count among them. With 7
or more, all 32 cores finish. With 6 or fewer, the rising edge that follows the falling one ends some core's next wait. That core is then a barrier ahead of
the others, and the others hang. The bound is sharp: it was tried with 200 barriers in a row, 5 runs for each distance.

With random work on 32 cores, the shortest about 25 cycles, every core passed all of 64 barriers in each of 7 runs.

The barrier waits for the cores that are active. So it does not wait for a core that has not started yet, and a core that ends changes the level like one
that arrives. A program therefore has to give all cores time to start before the first barrier, and to keep them running after the last one, for instance in
a jump to itself. The tested programs did both.

## Counters and timers

The core module has four performance counters, the memory module two. A counter has a start event, a stop event, a reset event and an event value; when
it reaches the value it raises its own event, `PERF_CNT_n` (5 + n), which can for example start a core.

| what | core module | memory module |
|---|---|---|
| start and stop events | `Performance_Control0` (0x31500) for counters 0 and 1, `Performance_Control1` (0x31504) for 2 and 3 | `Performance_Control0` (0x11000) |
| reset events | `Performance_Control2` (0x31508) | `Performance_Control1` (0x11008) |
| counter values | 0x31520 + 4 n | 0x11020 + 4 n |
| event values | 0x31580 + 4 n | 0x11080 + 4 n |

A counter on an event [counts cycles, not instructions](../core/events.md#counting).

Each module also has a 64-bit timer: `Timer_Low` and `Timer_High` are at 0x340F8 and 0x340FC in the core module, at 0x140F8 and 0x140FC in the memory
module. A program reads the core module's timer with [`mov l, cntr`](../instructions/mov-cntr.md) and that of the memory module with `lda.tm`. Each timer
counts from its own last reset. So times of two tiles, or of the two modules of one tile, can be compared only when the offset between their timers is known,
for instance from an event that both see.

A transaction that resets the timers, or that enables the cores, reaches one tile after the other. The firmware makes the writes and runs on a clock of its
own, that of the NPU's fabric. So in cycles of the cores the distance of two writes depends on the ratio of the two clocks, which the power mode sets:

| power mode | clock of the array (MHz) | clock of the fabric (MHz) | cycles of the array between two register writes | a pause that happens now and then |
|---|---|---|---|---|
| balanced | 1267 | 975 | 100 | 2,590 |
| default, performance, turbo | 1810 | 1267 | 105 | 2,845 |
| powersaver | 800 | 400 | 124 | 3,984 |

Do not build such a distance into a program or a test as a constant. An event on a [broadcast](#broadcasts) channel starts cores at distances that do not
depend on the power mode: 2 cycles per row and 4 cycles per column.
