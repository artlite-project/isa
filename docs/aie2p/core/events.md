---
title: Events of instructions
summary: "Which instruction and which flag raises which core event, in which cycle a trace shows it, and what a counter on it counts."
---

The core module has 128 events. They are the inputs of the traces, the performance counters and the event broadcasts
([tile events](../tile/events.md), [trace](../tile/trace.md)). This page says which of them instructions raise. The numbers and names of all 128 are
in the [table of the core module's events](../tile/events-core.md).

## Events that instructions raise

| event | name | raised by |
|---|---|---|
| 23 | `MEMORY_STALL` | each cycle in which the core waits for a memory bank |
| 24 | `STREAM_STALL` | each cycle in which a stream read or write waits |
| 25 | `CASCADE_STALL` | each cycle in which a cascade receive or send waits |
| 26 | `LOCK_STALL` | `acq` and `rel`: one cycle also when the lock is free, else each cycle of the wait |
| 33, 34 | `INSTR_EVENT_0`, `_1` | `event #0`, `event #1` |
| 35 | `INSTR_CALL` | `jl` |
| 36 | `INSTR_RETURN` | `ret` |
| 37 | `INSTR_VECTOR` | [vector instructions](#the-vector-event) |
| 38 | `INSTR_LOAD` | every load of the `lda` and `ldb` slots; `vlda.pop`, `vldb.pop`, `vlda.fill` and `vldb.fill` only when they read memory; `lda.tm`; `st.s8`, `st.s16` |
| 39 | `INSTR_STORE` | every store, every `vst.push` and `vst.flush`; `st.tm` |
| 40 | `INSTR_STREAM_GET` | a stream read, once, whether it finds a word or not |
| 41 | `INSTR_STREAM_PUT` | a stream write, once, whether there is room or not |
| 42 | `INSTR_CASCADE_GET` | a cascade receive, when it takes its word |
| 43 | `INSTR_CASCADE_PUT` | a cascade send, when it gives its word |
| 44 | `INSTR_LOCK_ACQUIRE_REQ` | `acq`, once, when the core makes its request |
| 45 | `INSTR_LOCK_RELEASE_REQ` | `rel`, once, when the core makes its request |
| 48 to 53, 70 | arithmetic and FIFO events | [the flags](#events-of-the-flags) |
| 68 | `INSTR_WARNING` | `event.warning` |
| 69 | `INSTR_ERROR` | `event.error` |

Notes on single rows:

- A `vldb.4x` with its lanes in the core's own memory raises `MEMORY_STALL` once if lanes 0 and 2, or lanes 1 and 3, lie in one 16 KB region, and not
  at all otherwise ([table lookups](memory.md#table-lookups)).
- `st.s8` and `st.s16` raise the load and the store event in all forms: they read the word, change it and write it back.
- `lda.tm` raises event 38 and `st.tm` event 39, once, in all 12 forms. An `lda.tm` that no register answers raises event 38 too, and event 72 two
  cycles later.
- A `.nb` stream read that finds no word, and a read that waits for ever, raise `INSTR_STREAM_GET`. A `.nb` write without room raises
  `INSTR_STREAM_PUT`.
- A cascade receive or send does not raise 42 or 43 while it waits.
- Events 44 and 45 say nothing about the answer. An `acq` that waits raises 44 once at its start and not again when it is served, and one that is
  never served raises it too. The answer shows as an event of the [memory module](locks.md#timing).
- `acq` and `rel` of a lock whose memory module does not exist raise `LOCK_ACCESS_TO_UNAVAILABLE` (67), besides 44 or 45 and `LOCK_STALL` for as long
  as the core waits, which is for ever.
- `acq.cond` and `rel.cond` whose condition is off raise none of these events.

### The vector event

`INSTR_VECTOR` (37) is raised by

- every instruction of the `vec` slot except `vclr` and `vmov.d` (and `nopv`);
- those instructions of the `mv` slot that calculate lane by lane: `vadd`, `vsub`, `vsel`, `vaddsub`, `vabs_gtz`, `vneg_gtz`, `vbneg_ltz`, `veqz`,
  `vge`, `vlt`, `vmax_lt`, `vmin_ge`, `vmaxdiff_lt`, `vsub_lt`, `vsub_ge`, `vband`, `vbor`.

Other moves, shuffles, packs and conversions of vectors do not raise it.

## Instructions that raise none

These raise none of the events 23 to 26, 33 to 45, 48 to 53 and 67 to 70:

- scalar arithmetic, register moves and immediates, except `event` and the scalar instructions with float flags (`inv`, `sqrt`, `invsqrt`,
  `mov .flt2fx`). `mov .fx2flt` has flags but raises no event;
- `padda` and the other pointer updates;
- `vmov`, `vshift`, `vshuffle`, `vbcst`, `vextract`, `vinsert`, `vpush`, `vpack`, `vunpack` and `nop`;
- `j`, `jz`, `jnz` and `jnzd`, taken or not: only `jl` and `ret` count as program flow;
- `done`. The core module's events `ACTIVE` (28) and `DISABLED` (29) show the state of the core and are not in this list.

## Events of the flags

An instruction that sets a status flag can also raise a core event. The flags of the float units raise it only if they pass their mask register: with a
mask of 0 there is no event. The masks are all ones after a reset, so by default every event below is on.
[Arithmetic](arithmetic.md#status-flags) has the meaning of the flags. The numbers in the last five columns are bits of the status register, so bit 4 is
the value 16.

| status register (its mask) | set by | `FP_HUGE` 50 | `INT_FP_0` 51 | `FP_INVALID` 52 | `FP_INF` 53 | bits with no event |
|---|---|---|---|---|---|---|
| `srFPFlags` (`crFPMask`) | float multiplications and additions of vectors | 4 overflow | 0 zero | 2 NaN | 1 infinity | 3 |
| `srF2FFlags` (`crF2FMask`) | conversion fp32 to bf16 | 4 overflow | 0 zero | 2 NaN | 1 infinity | 3 |
| `srF2IFlags` (`crF2IMask`) | `vfloor` | 4 saturated | 0 zero | 2 NaN | 1, which `vfloor` never sets | 3 |
| `srF2BFlags` (`crF2BMask`) | conversions to block floating point | 4, the only one | | | | |
| `srFPNlf` (`crFPNlfMask`) | `inv`, `sqrt`, `invsqrt` | | 3 underflow | 2 invalid input | 7 division by zero | 0, 1, 5 |
| `srFPCnvFl2Fx` (`crFPCnvFl2FxMask`) | float to fixed point, scalar | 6 saturated | | 2 NaN | | 0, 5 |
| `srFPCnvFx2Fl` (`crFPCnvFx2FlMask`) | fixed point to float, scalar | | | | | 0, 5 |

The other flags have no mask register:

| flag | set when | event |
|---|---|---|
| `srSRS_of` | a value does not fit in `vsrs` or a store with that conversion | 48 `SRS_OVERFLOW` |
| `srUPS_of` | a value does not fit in `vups` or a load with that conversion | 49 `UPS_OVERFLOW` |
| `srSparse_of` | a group of a compressed operand of a multiplication has too many elements | 70 `SPARSITY_OVERFLOW` |
| `srFifo_uf` | a pop finds too few bytes in the FIFO (`vldb.popx` never sets it) | 70 `SPARSITY_OVERFLOW` |
| `srFifo_of` | a push leaves more than 128 bytes in the FIFO | 70 `SPARSITY_OVERFLOW` |

`srCarry`, `srSS0` and `srMS0` raise no event.

**A flag that is already set raises its event again.** The event belongs to the instruction, not to the change of the register: an instruction raises the same
events whether the flags are 0 or 1 before it. A counter on the event therefore counts every cycle in which an instruction raises the flag, without anybody
clearing the register, and a flag that stays set raises nothing by itself.

## Events of faulty accesses

Most wrong accesses only raise an event and leave a flag, and the program goes on. What each of them does, what it stops and which flags it leaves is on
[faults](../tile/faults.md#faults-and-their-flags).

| event | name | raised when |
|---|---|---|
| 55 | `PM_REG_ACCESS_FAILURE` | an access of a control packet or of the host to program memory meets an instruction fetch of the same bank (with 57 or 58) |
| 57 | `CONTROL_PKT_ERROR` | any error of the [control port](../tile/control-packets.md): no register at the address, a packet that ends before its last word, ... |
| 58 | `AXI_MM_SLAVE_ERROR` | an access of the host that no register answers (memtile: event 138, shim: 64) |
| 60 | `DM_ADDRESS_OUT_OF_RANGE` | a plain load or store outside of 0x40000..0x7FFFF, for example through a null pointer. The access is still made, in aliased data memory |
| 66 | `DM_ACCESS_TO_UNAVAILABLE` | as 60, into a neighbour memory that does not exist |
| 67 | `LOCK_ACCESS_TO_UNAVAILABLE` | `acq` or `rel` of a lock whose memory module does not exist |
| 72 | `PROCESSOR_BUS_ERROR` | `lda.tm` or `st.tm` of an address without a register |

Each of these errors also raises the group events `GROUP_ERRORS_0` (46) and `GROUP_ERRORS_1` (47). If neither is set, the core had none of them. If one
is set, it need not be a fault: arithmetic flags can be members of the groups too ([reading the flags](../tile/faults.md#reading-and-clearing-the-flags)).

## Events that stand for a group

A group event is active in each cycle in which one of its members is. An enable register chooses the members.

| event | members | enable register, its reset value |
|---|---|---|
| 22 `GROUP_STALL` | bits 0 to 3: the stalls 23 to 26; bit 4: 27; bit 5: `ACTIVE` (28); bit 6: `DISABLED` (29); bit 7: 31; bit 8: 30 | 0x34508, 0x1FF |
| 32 `GROUP_PROGRAM_FLOW` | bits 0 to 12: the events 33 to 45 | 0x3450C, 0x1FFF |
| 46 `GROUP_ERRORS_0`, 47 `GROUP_ERRORS_1` | the events 48 to 72 | 0x34510, 0x34514 |

* **With its reset value `GROUP_STALL` is active in every cycle,** because a core is always either active or disabled. Write 0xF to 0x34508 first: then 22
  counts the cycles in which the core waits for a bank, a stream, the cascade or a lock. Members 27, 30 and 31 are taken from the register's description;
  they were not measured.
* `GROUP_PROGRAM_FLOW` comes with every load, store and vector instruction too, not only with `jl` and `ret`. A `j` raises none of its members. Members
  of one bundle whose [cycles](#when-a-trace-shows-an-event) differ count as two: a bundle with a vector instruction and a load gives 2.

## Counting

**A performance counter on an event counts the cycles in which the event is active, not instructions.** Two loads in one bundle count as one
`INSTR_LOAD`. An instruction of the `vec` slot with a `vband` beside it counts as one `INSTR_VECTOR`.

Several events count more, or less, than their names say:

| event | what the count means |
|---|---|
| 37 vector | It counts the lane arithmetic of the `mv` slot too. It misses the vector moves, shuffles, packs and conversions of the other slots |
| 38 load | It includes `st.s8`, `st.s16` and `lda.tm` |
| 40 stream get, 41 stream put | They count tries, not words. A read that finds nothing counts, and so does a write without room |
| 42 cascade get, 43 cascade put | They count words |
| 26 lock stall | Every lock instruction gives one cycle, also if nobody else uses the lock |
| 70 sparsity overflow | It also counts the underflow and the overflow of the FIFOs |

**The stalls of a core can overlap.** A bank conflict [during a wait](timing.md#a-bank-conflict-during-a-wait) raises 23 in each of its cycles, beside the
24, 25 or 26 of the wait, so the sum of the four counts can be more than the time that the core lost. 24 ends when the word is there, also if a conflict
still holds the core. To count each lost cycle once, count [22 with the members 0xF](#events-that-stand-for-a-group).

Subtract the number of `acq` and `rel` from the lock stall count before you call the rest a wait. Where two lock instructions on different memory
modules are less than four bundles apart, their stall cycles overlap and count once ([locks](locks.md#two-lock-instructions-close-together)).

## When a trace shows an event

A trace shows an event in a fixed cycle of the instruction that raises it. With the issue cycle of that instruction as cycle 1:

| event of | cycle |
|---|---|
| `event #0`, `#1`, `event.warning`, `event.error`; calls, returns; vector instructions | 1 |
| loads, those of `vlda.fill`, `vldb.fill`, `vlda.pop` and `vldb.pop` too, `lda.tm`, `st.tm`; stream writes; cascade sends; the requests of `acq` and `rel`; the access to a lock that does not exist (67) | 2 |
| stream reads; a cascade receive that finds its word | 6 |
| an arithmetic flag | the cycle of the flag's result, one before the first in which an instruction can read the flag |

An event of cycle c has the time that `mov l, cntr` in the same bundle reads, plus c - 1. `cntr` is the timer of the core module: it counts from the
timer's last reset, not from the start of the program ([mov from cntr](../instructions/mov-cntr.md)).

![The cycle of an instruction in which each of its events shows. Cycle 1: user events, calls and returns, vector instructions. Cycle 2: loads, st and vst, stream writes, cascade sends, lock requests. The store event comes in cycle 3 for vst.flush, 4 for vst.srs, 5 for vst.push with a conversion and 8 for st.s8. Cycle 5: a lock request is served, and a memory stall or lock stall begins. Cycle 6: stream reads, cascade receives, and the start of a cascade stall.](../figures/events-cycles.svg)

The rule for the flags is measured for `inv`, `sqrt`, `mov .flt2fx`, `vadd.f`, `vmac.f`, the conversion from fp32, `vfloor`, `vsrs`, `vst.srs` (cycle 4),
`vups` (3), `vlda.ups` (9), and for event 70: `vmul` with a compressed operand, pops that find too few bytes and pushes that leave too many (all 2).

The **store event** shows 3 cycles before the store uses the memory:

| store | cycle of `INSTR_STORE` |
|---|---|
| `st`, `vst`, `vst.pack`, `vst.conv.bf16` | 2 |
| `vst.flush` | 3 |
| `vst.srs` | 4 |
| `vst.push` with a conversion | 5 |
| `st.s8` (its load event shows in cycle 2) | 8 |

A **stall event** shows in the cycles in which the core stands:

| stall | from cycle |
|---|---|
| a load and a store at one memory bank | 5 |
| the lanes of one `vldb.4x` with each other (one case measured) | 2 |
| a lock instruction | 5 |
| a cascade receive without a word | 6 |

When a lock *serves* a request shows only in the events of the memory module: in cycle 5 of an `acq` or `rel` that is served at once, and for an `acq`
that waits, one cycle after the event of the release that lets it go on.

## What events can do

An event can do more than be counted or traced:

- It can [stop a core and start it again](../tile/events.md#stopping-and-starting-a-core), for example after a [`done`](../instructions/done.md).
- It can be [broadcast](../tile/events.md#broadcasts) over the array, which takes 2 cycles per row and 4 per column. A
  [barrier of all cores](../tile/events.md#a-barrier-of-all-cores) is made of this and one `done` on each core.
- Program counter events, raised at an address of the program, start and stop a [trace](../tile/trace.md#setting-up-a-trace) of an unchanged program.

`event.error` neither stops the core nor leaves a message in the kernel log ([control flow](control-flow.md#events-and-errors)).
