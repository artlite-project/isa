---
title: Control flow
summary: "How a core moves through its program: fetch and program counter, jumps and their delay slots, calls, hardware loops, done, start and reset."
---

Two things change the path of a program: jumps, which take effect after five delay slots, and the zero-overhead loop, which is a set of three
registers and no instruction. `done` ends the program. Neither a taken jump nor a loop pass costs a cycle beyond the bundles that run. What one
instruction does is on its page; this page has the rules that they share.

## Fetch and program counter

Program addresses count bytes and have 20 bits. The program memory has 16 KB, so bits 14 and up of an address select no byte.

The *fetch unit* reads program memory ahead of execution in *windows* of 16 aligned bytes, at most one per cycle. Straight code of 16-byte bundles
needs a window every cycle, straight code of 2-byte bundles one every 8th cycle. Bundles are decoded from the stream of fetched windows, and a bundle
can lie in two of them. The fetch unit runs up to four windows ahead of the window that holds the last byte of the issuing bundle.

The core keeps two addresses:

| address | what it is | what depends on it |
|---|---|---|
| `fc`, the fetch counter | the address of the next window to fetch | the end test of a loop, and with it `lc` |
| `pc`, the program counter | the address of the issuing bundle; each bundle adds its size | the `lr` that `jl` writes |

No instruction reads either of them. The host reads them as `Core_FC` (0x30F10) and `Core_PC` (0x30F00). After a jump to an
[unaligned address](#targets), and in a loop with more than one bundle in its last window, the program counter is not the address of the bytes that run.

Straight code that runs past the last window of program memory goes on at the bytes of address 0, with the program counter at 0x4000.

A stall holds the fetch unit together with the core. A bank conflict or a wait at a lock, tried up to about a thousand cycles, therefore changes neither
the path nor which writes of `lc`, `ls` and `le` a loop sees.

![Fetch and issue around a jump to T in cycle 1, in code of 16-byte bundles; +n is the distance in bytes from the jump. The fetch is four windows ahead: it reads one more window in sequence in cycle 2 and the target's first window in cycle 3. The five delay slots issue in cycles 2 to 6 and the target in cycle 7.](../figures/jump.svg)

## Jumps

| instruction | target | taken | writes |
|---|---|---|---|
| [`j`](../instructions/j.md) | 20-bit immediate, or `p0`..`p7` | always | |
| [`jl`](../instructions/jl.md) | 20-bit immediate, or `p0`..`p7` | always | `lr` |
| [`jz`, `jnz`](../instructions/jcond.md) | 20-bit immediate | a register is 0, or is not 0 | |
| [`jnzd`](../instructions/jnzd.md) | `p0`..`p7` | the register `s0` is not 0 | `s0 - 1` to `d0`, `srCarry` |
| [`ret`](../instructions/ret.md) | `lr` | always | |

A jump changes no other register and no memory.

The five bundles that follow a jump, its *delay slots*, run whether the jump is taken or not. The sixth bundle is the target, or the next bundle in
sequence if the jump is not taken. A jump costs its own bundle and the five slots and nothing more, taken or not. Its price is therefore the slots
that a program cannot fill.

The target and the condition are read in the issue cycle of the jump. A write of the pointer, of `lr` or of the condition register in a delay slot
does not change the jump. A write before the jump counts after the writer's usual latency: one of a `mov` in the next bundle, one of an `lda` from the
seventh.

### Targets

A target is not rounded. The fetch starts at the 16-byte window that holds it, and the program counter takes all 20 bits. A jump to an address that is
not a multiple of 16 therefore runs the bytes from the start of the window, the bytes before the target included. The program counter is then ahead by
the low bits, and a later `jl` writes a wrong `lr`. Nothing reports this.

Every branch target and loop start in hand-written assembly needs `.p2align 4`.

### A jump in a delay slot

A jump may stand in a delay slot of another. Each of the two, if it is taken, takes effect after the five bundles that follow it in the order
executed. For a second jump in slot k of the first, that order is: the five slots of the first, k bundles at the first target, the second target.

A `jl` in slot 1 or 2 of a taken jump writes a wrong `lr` ([jl](../instructions/jl.md)).

### A register jump beside a move or a store

`j p`, `jl p` and `jnzd` take their target over the read bus that a `mov`, a scalar `st` and a stream write use for a `p`, `m`, `dn`, `dj`, `dc` or `sp`
register. In one bundle, the jump and the other instruction get the bitwise OR of their registers: `j p2; mov r0, m2` jumps to `p2 | m2` and writes
`p2 | m2` to `r0`. Peano's assembler accepts such bundles ([differences](../differences.md#llvm-aie-what-the-machine-description-misses)).

**A register jump must not share a bundle with such a move, store or stream write**, unless the register that is moved or stored is the jump's pointer
itself. [Hazards](hazards.md#address-registers-read-as-data) has the rules of the bus. `ret` does not use it.

## Calls and returns

`jl` is the call. It writes to `lr` the address of the bundle that follows its fifth delay slot, and `ret` jumps back there. Slots 1 to 3 still read the
old `lr`, slots 4 and 5 the new one. A write of `lr` in slot 1 or 2 is overwritten by the link, one in slot 3, 4 or 5 stays.

The link is taken from the program counter. It is therefore wrong where the program counter is wrong:

- after a jump to an unaligned address,
- after a zero-overhead loop with more than one bundle in its last window,
- for a `jl` in delay slot 1 or 2 of a taken jump.

`jl` raises the core event `call` (35) and `ret` the event `return` (36). The other jumps raise none ([events](events.md)).

## Zero-overhead loops

A [zero-overhead loop](../instructions/loops.md) is described by three registers: `ls`, the address of its first bundle, `le`, the address of the
**last 16-byte window** of its body, and `lc`, the number of passes. It costs no cycle per pass. After a core reset `lc` and `ls` are 0 and `le` is
0xFFFFF, which matches no fetch.

The fetch unit runs the loop, not the program counter. It compares the address of each window that it fetches, all 20 bits of it, with `le`. When they
are equal and `lc` is not 1, it counts `lc` down and fetches at `ls` next. The program counter has a second copy of the count, `lci`, and returns to
`ls` on its own after the bundle at `le`. A write of `lc` sets both. No instruction reads `lci`; the host reads it as `Core_LCI` (0x30FC0).

Three things follow from this:

- **A window that is fetched counts, also if none of it runs.** After a jump the fetch goes on for up to five windows behind the one that holds the
  jump. With `lc` = 3 and a jump out of the loop in its first bundle, one pass runs and `lc` is 2 afterwards. A short loop can lose
  [several counts](../instructions/loops.md#corner-cases) this way.
- An instruction of the body that reads `lc` gets a value that is already counted down for the windows fetched ahead.
- `le` has to match the fetches exactly. With an aligned `ls` and an `le` that has a low bit set, no fetch matches, and the body runs once. Both
  should be multiples of 16.

### How early a loop has to be set up

A write of `lc`, `ls` or `le` counts for the windows fetched after it. In code of 16-byte bundles, the window of `le` has to lie at least 96 bytes
after the window that holds the writer's last byte. 80 bytes are enough if the bundle after the writer ends in the writer's window. For example, a
16-byte bundle at 0x100 that writes `lc` is in time for a loop with `le` = 0x160, but too late for one with `le` = 0x150. The loop does not see a
write that comes later.

llvm-aie keeps 7 bundles of 16 bytes between the set-up and the end of the loop, which is one or two bundles more than the hardware needs.

## Ending a program: done

[`done`](../instructions/done.md) stops the core. Four more bundles are issued after its own, then the core halts and `CORE_DONE` (bit 20) of
`Core_Status` (0x32004) is set. A jump that is pending still takes effect: the four bundles are the next four of the path.

Not everything that is issued in these bundles, or shortly before them, takes effect:

| issued | effect |
|---|---|
| `st` (of a mask register too), `vst`, `vst.128`, `vst.pack`, `vst.conv.bf16` before `done`, with it or in the four bundles after it | written |
| `st.s8`, `st.s16` two bundles before `done` or earlier | written |
| `st.s8`, `st.s16` in the bundle before `done`, with it or after it | **lost** |
| `vst.srs` before `done`, with it or in the first two bundles after it | written |
| `vst.srs` in the third or fourth bundle after `done` | **lost** |
| `vst.push`, `vst.flush` up to the third bundle after `done`; those with a conversion up to the first | written |
| `vst.push`, `vst.flush` later than that | **lost** |
| `rel`, a stream write, a cascade send in the four bundles after `done` | takes effect |

The lost stores are those that write late after their issue. A part-word store first reads the word that it changes, and `vst.srs`, pushes and flushes
reach memory 1 to 3 cycles later than a plain store.

`done` is also a way to wait. An [event can start the core again](../tile/events.md#stopping-and-starting-a-core), which goes on with the next bundle.
One `done` on each core makes a [barrier of all cores](../tile/events.md#a-barrier-of-all-cores), if at least 7 bundles lie between two `done`s of a
core.

## Events and errors

[`event`](../instructions/event.md) `#0`, `event #1`, `event.warning` and `event.error` change no register and no memory. They raise events for
traces and counters ([events](events.md)), and the event logic of the tile can act on them.

`event.error` does not stop the core. Neither `done` nor any of these events leaves a message in the kernel log. A program that wants to report a
failure has to write it to memory, or the host has to read the [event status](../tile/faults.md#reading-and-clearing-the-flags) of the tile.

## Start, stop and reset

The host starts another program on a core with a *core reset*: it sets and clears the reset bit (bit 1) of `Core_Control` (0x32000). Bit 0 of that
register enables the core. After a core reset `pc`, `fc`, `lc`, `ls`, `lci` and `lr` are 0 and `le` is 0xFFFFF.

A core reset keeps data memory, the data registers and most of the state that no instruction names, so the next program finds them. A new hardware
context starts all of it anew, except for three values in data paths, which are then random ([registers](../registers.md#what-a-program-finds)). A core
that is reset while it waits at a lock leaves [its request](locks.md#a-wait-that-a-core-reset-does-not-end) behind at the lock.

A core can also stop and go on in the middle of its program, with its state kept:

| what | effect |
|---|---|
| `done` | the core halts after four more bundles |
| the enable event of `Enable_Events` (0x32008, bits 6:0) | the core runs again one cycle after the event; after a `done` it goes on with the next bundle |
| the halt events of `Debug_Control1` (0x32014) | the core halts |
| the resume event of `Debug_Control1` | the core runs again two cycles after the event |

### What `Core_Status` says

`Core_Status` (0x32004) says why a core does not move. Its bits, by the [register map](../tile/registers-core.md):

| bits | what the core waits for |
|---|---|
| 2, 3, 4, 5 | a bank of the data memory of the south, west or north neighbour, or of its own (named `_E`) |
| 6, 7, 8, 9 | a lock of the south, west or north neighbour, or its own |
| 10, 12 | a word of the stream input, room in the stream output |
| 14, 15 | a word of the cascade input, room in the cascade output |
| 16 | the end of a debug halt |
| 20 | nothing: it ran `done` |
| 21 | the processor bus |

The done bit survives a core reset. A core that ran `done` and was then put in reset reads 0x100002, one that was put in reset while it looped or waited
at a lock reads 0x2.

## What a compiler or an assembly writer has to do

- Align every jump target, return address and loop start to 16 bytes.
- Keep moves, stores and stream writes of address registers out of the bundle of a register jump.
- Put no `jl` into delay slot 1 or 2 of another jump that can be taken.
- Set up a loop far enough from its end, and do not rely on `lc` after leaving a loop by a jump.
- Put the last `st.s8` or `st.s16` at least two bundles before `done`, and no other store that [comes too late](#ending-a-program-done) behind it.
