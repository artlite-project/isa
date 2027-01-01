---
title: Locks
summary: "The lock unit: values, how long a core waits, what it loads and stores meanwhile, the order between masters, close lock instructions and broken locks."
---

A lock is a counter from 0 to 63 with a hardware test-and-change. [`acq`](../instructions/acq.md) waits until the lock allows a change and applies it,
[`rel`](../instructions/rel.md) adds to it. Each memory module has 16 locks, which the cores next to it and the tile's DMA share.

A program has to know three things that the instructions alone do not show:

- A core that has to wait at an `acq` stops only at the fourth bundle after it ([below](#what-goes-on-while-a-core-waits-for-a-lock)).
- Lock instructions on the locks of one memory module need three bundles between them ([below](#two-lock-instructions-close-together)).
- A release that takes a lock out of 0..63 breaks it ([below](#broken-locks)).

## Lock ids

A core reaches the locks of four memory modules. The lock id is an immediate or comes from a register, of which only the low 6 bits count.

| id | memory module |
|---|---|
| 0..15 | of the south neighbour |
| 16..31 | of the west neighbour |
| 32..47 | of the north neighbour |
| 48..63 | the core's own |

At the edge of the array, or where the neighbour is not a core tile, the module does not exist. An `acq` or a `rel` with such an id waits for ever. It
raises the core events `LOCK_ACCESS_TO_UNAVAILABLE` (67) and `LOCK_STALL` (26), besides the event of its request (44 or 45).

`acq` and `rel` do not reach the locks of the memtile or of the shim. A control packet does ([below](#trying-a-lock-without-waiting)).

## Values and changes

The second operand is a register. Its low 7 bits are a signed *change* from -64 to 63.

    acq id, s:    change < 0:   wait until value >= -change;  value += change      # acquire_greater_equal(id, -change)
                  change >= 0:  wait until value == change;   value stays          # acquire_equal(id, change)

    rel id, s:    value += change                                                  # waits for no value; a sum outside 0..63 breaks the lock

`acq id, -1` takes one of a number of permits and `rel id, 1` gives one back. A change of -64 asks for a value of 64, which no lock has.

`acq.cond` and `rel.cond` run only if bit 0 of `r26` is set. They only read `r26`, and there is no success flag. An `acq.cond` whose condition is on
waits until it is served. One whose condition is off does nothing and raises no event.

A lock instruction changes no register of the core.

## Timing

A lock instruction costs its bundle and **one stall cycle, also when the lock is free**. The stall comes between the third and the fourth bundle that
follow it. An `acq.cond` or `rel.cond` whose condition is off costs only its bundle.

With the issue cycle of the lock instruction as cycle 1:

| cycle | what happens |
|---|---|
| 2 | the core event of the request rises: `INSTR_LOCK_ACQUIRE_REQ` (44) or `INSTR_LOCK_RELEASE_REQ` (45) |
| 5 | the lock grants or releases, if nothing holds it up. Loads and stores of the same bundle use the memory in this cycle |
| from 5 | `LOCK_STALL` (26) is active: for one cycle if the lock is free, else as long as the core waits |

Lock instructions on the locks of one memory module can follow each other every four bundles, which take five cycles with the stall. The lock unit
answers a core every other cycle: two releases one bundle apart are answered 2 cycles apart.

The stall of a lock instruction and that of a bank conflict can run at the same time. A conflict in the bundle of a lock instruction, or in one of the
three bundles before it, hides that instruction's stall cycle. A conflict during a long wait costs only the cycles
[by which it outlasts the wait](timing.md#a-bank-conflict-during-a-wait). A wait for a stream or cascade word does the same:
[the core has one hold](timing.md#stalls) for all of them.

The core's events do not show when a lock serves a request. The [events of the memory module](../tile/events-memory.md) do: the lock's acquire or
release event comes in cycle 5 of an instruction that is served at once. For an `acq` that waits, it comes one or two cycles after the event of the
release that lets it go on. A profile has to subtract one cycle of `LOCK_STALL` for each lock instruction before it calls the rest a wait
([counting](events.md#counting)).

## What goes on while a core waits for a lock

An `acq` that cannot be served does not stop the core at once. **The core stops at the fourth bundle after the `acq`.** The three bundles in between
are issued, and what they send to memory arrives there, four cycles after its bundle. The results that are on their way to registers stand still with
the core.

| access | when it uses the memory |
|---|---|
| a load 1 to 3 bundles after the `acq` | before the core has the lock: it reads what the memory held before the release that ends the wait |
| `st` (of a mask register too), `vst`, `vst.128`, `vst.pack`, `vst.conv.bf16`, `rel` 1 to 3 bundles after it | before the core has the lock |
| any load or store from the fourth bundle on | after the release |
| `vst.srs` 1 bundle after it | before the core has the lock |
| `vst.srs` 2 or 3 bundles after it | after the wait |
| `vst.push`, `vst.flush` 1 or 2 bundles after it | before the core has the lock |
| `vst.push`, `vst.flush` 3 bundles after it; those with a conversion 1 to 3 | after the wait |
| `st.s8`, `st.s16` from 2 bundles before the `acq` to 3 after it | they may read the word before the wait and write it back after it |
| `lda.tm`, `st.tm` 1 or 2 bundles after it | they use their register before the core has the lock |
| `lda.tm`, `st.tm` 3 bundles after it | they use it after the wait |

A part-word store that reads before the wait and writes after it undoes what another core or a DMA wrote to the same 32-bit word in between.

An `st.tm` 1 or 2 bundles behind the `acq` can end the core's own wait: it gives the lock its value or [repairs it](#broken-locks). One 3 bundles behind it
cannot, and the core waits for ever.

**The loads and stores that a lock protects therefore belong four bundles or more after the `acq`.** The delay that Peano keeps after an acquire
(`getCoreResumeCycleAfterLock`) does this.

![An acq issued in cycle 1 at a lock that is not free. The three bundles after it issue in cycles 2 to 4 and their memory accesses arrive in cycles 6 to 8, while the core stands from cycle 5 on. The lock refuses in cycles 5 and 8. A rel that another core issues in cycle 6 changes the lock in cycle 10, the lock grants in cycle 11, and the fourth bundle issues in cycle 12, 6 cycles after the rel; its memory access comes in cycle 16.](../figures/lock-wait.svg)

## A release and the stores around it

Whoever waits for a lock needs some cycles to go on after the `rel`, more than a word or vector store needs to reach memory. So a store may even stand
behind the `rel` and still be seen by the waiting side. The table has the last place at which a store is seen in every case, counted in bundles from the
`rel`:

| store | a waiting core sees it | the tile's waiting DMA sees it |
|---|---|---|
| `st` (of a mask register too), `vst`, `vst.128`, `vst.pack`, `vst.conv.bf16` | up to 4 bundles **after** the `rel` | up to 3 bundles **after** it |
| `vst.push`, `vst.flush` | up to 3 after | up to 2 after |
| `vst.srs` | up to 2 after | up to 1 after |
| `vst.push`, `vst.flush` with a conversion | up to 1 after | in the bundle of the `rel` |
| `st.s8`, `st.s16` | 2 bundles **before** it | 3 bundles **before** it |

The rows of `st` and `st.s8` are measured, with a load in the first bundle that the waiting core issues after the wait. The other rows follow from the
cycle in which each store writes. The `rel` stalls its core for one cycle, and this also delays the write of a part-word store that is on its way. An `st.s8`
1 bundle before the `rel` would therefore write in the cycle of that load, and only one 2 bundles before it is in time.

![A rel issued in cycle 1 and the core that it wakes after 6 cycles. The first bundle of that core issues in cycle 7 and loads in cycle 11. An st 4 bundles after the rel and an st.s8 2 bundles before it both write in cycle 10, just before that load. The stall cycle of the rel lies between its third and fourth following bundle.](../figures/lock-release.svg)

**Every store but `st.s8` and `st.s16` may share the bundle of the `rel`.** The last part-word store has to stand at least 2 bundles before a `rel` that
wakes a core and at least 3 bundles before one that wakes the DMA.

## How fast a waiting core wakes

**The first bundle that was held back issues 6 or 7 cycles after the bundle of the `rel`.** A core that waits asks the lock again every 3 cycles, and
the time depends on when its next request comes:

| next request of the waiting core | cycles to wake |
|---|---|
| in the cycle in which the lock is released | 6: the release goes first, the request is answered one cycle later and sees the new value |
| 1 cycle later | 6 |
| 2 cycles later | 7 |

Two cores that wake each other through locks make a round trip in 12 to 14 cycles plus their bundles. 12 and 13 are each about four times as frequent
as 14.

## Several masters at one lock

The masters of a lock are the four cores that reach its memory module and the tile's four DMA channels. A lock answers one request a cycle. When several
ask in the same cycle:

1. releases go before acquires;
2. among requests of one kind, the first master in the lock's *priority list* is answered;
3. after every answer the last master of that list moves to its front.

A master that was not answered takes part in the next cycle as if its request had come then. An `acq` in the cycle of a `rel` therefore sees the
released value. A `rel` that has to let others go first changes the lock that many cycles later, and its core stalls that much longer. Nothing
starves: a waiting core asks again every 3 cycles, and the lists turn.

Each lock has two priority lists, one that moves with its releases and one that moves with its acquires, refused acquires included. In a new hardware
context both lists of every lock start in this order:

| place | master | its ids for this module |
|---|---|---|
| 1 | the core south of the tile | 32..47 |
| 2 | the tile's own core | 48..63 |
| 3 | the core north of the tile | 0..15 |
| 4 | the core east of the tile | 16..31 |
| 5 | DMA S2MM 0 | |
| 6 | DMA S2MM 1 | |
| 7 | DMA MM2S 0 | |
| 8 | DMA MM2S 1 | |
| 9 | no request was seen at this place; it is possibly the host's | |

![The nine places of a priority list after 0 to 9 answers. It starts as south core, own core, north core, east core, S2MM 0, S2MM 1, MM2S 0, MM2S 1 and the place at which nobody was seen. With each answer the last one moves to the front, and after nine answers the list is as at the start.](../figures/locks-priority.svg)

After one answer the order is place 9, then 1 to 8. A list therefore has 9 states and a lock 81, and which of two masters goes first depends on how many
requests of the kind the lock has answered since the context started, refused acquires included. A core reset moves neither list.

The places of the DMA channels are inferred from the order in which the cores were answered while the DMA used the lock. The releases of the channels
tell the four places apart.

A DMA channel that uses one lock for its buffer descriptors asks for the acquire of the next descriptor before the release of the one before has been
answered. The acquire can overtake the release, and up to 2 acquires were seen ahead. The lock therefore does not see a channel's requests in the
order of its descriptors ([DMA](../tile/dma.md#locks)).

## Two lock instructions close together

**Leave at least three bundles between two lock instructions** (`acq`, `acq.cond`, `rel`, `rel.cond`) whose locks are in one memory module, also if the
locks are different and the order does not matter. Closer ones disturb each other, and a core can pass an acquire without having the lock.

Lock instructions on locks of two different modules, say one of 48..63 and one of 0..15, need no distance. The core has a separate *sender* for each
of the four modules, and the fourth bundle after a lock instruction waits only for that instruction's sender. The stall cycles of the two overlap: in
consecutive bundles they cost one stall cycle together.

Peano reserves one resource (`LCKREQ`) for four cycles for every lock instruction. Two locks of one module need this. But Peano does not look at which
locks they are, so it keeps the distance also where the hardware needs none
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

For two lock instructions on one module's locks, 1 to 3 bundles apart, with nothing else using the locks:

| the first one | what happens |
|---|---|
| can be served | It is done, and the core goes on whether the second can be served or not. If the second is on the same lock and 1 or 2 bundles later, it is lost |
| has to wait | The kind and the change of the second are applied to the locks of both, where the values allow it. The core goes on as soon as one of the two is served |

So `acq A, -1; acq B, -1` in consecutive bundles, with A = 0 and B = 1, takes B and goes on without A. `acq A, -1; rel B, 1` with A = 0 adds 1 to B *and
to A* and goes on. (The numbers stand for registers with these values.) A request that is left behind unanswered can still take its lock later, when the
lock allows it.

### The rules of a sender

These rules give the behaviour for any number of lock instructions, cycle by cycle. For simplicity they count requests and answers 4 cycles early: a
lock instruction that is served at once has its answer in its own issue cycle, not in cycle 5. All requests are shifted alike, so the issue cycles of
the bundles and the order at the locks come out right.

- A lock instruction puts up a request for its lock, unless that lock was served to this sender less than 3 cycles ago. Then the instruction is lost.
- One register holds the *kind* (acquire or release) and the change of all requests of a sender that have no answer yet. The newest instruction sets
  it, also for a request that is already on its way.
- All requests that are up go out together, each to its lock, at the earliest 2 cycles after the sender's last answer.
- The first cycle that brings an answer ends the send. A grant takes all requests of the sender down, the refused ones and those without an answer
  too. If there are only refusals, all go out again 3 cycles later, also those that another master kept from being answered.
- The sender's wait flag is set 2 cycles after a lock instruction and cleared 5 cycles after a grant. If both fall into one cycle, it is cleared. The
  fourth bundle after a lock instruction looks at the flag of that instruction's sender and is not issued while it is set.

## Broken locks

A `rel` whose sum leaves 0..63 breaks the lock. The value wraps modulo 64, and every later `acq` and `rel` of the lock waits, `rel id, 0` included. A
new value that the host writes to the lock does not help, and neither does a core reset. Other locks are not affected. A program with a wrong release
count therefore hangs at the *next* use of the lock, not at the release.

The memory module says which lock it is and in which direction it broke:

| register | bit i set |
|---|---|
| `Locks_Overflow` (0x1F120) | the sum of lock i went above 63 |
| `Locks_Underflow` (0x1F128) | the sum of lock i went below 0 |

A release past 63 also raises the memory module's event `LOCK_ERROR` (101).

A 1 written to the lock's bit repairs the lock, and a request that waits for it is then served. The host can write it. So can the tile's own core, by
[`st.tm`](../instructions/st-tm.md) or by a [control packet](../tile/control-packets.md) to its own tile, but only before it stops at the lock: the last
`st.tm` that does it stands [2 bundles behind the `acq`](#what-goes-on-while-a-core-waits-for-a-lock). A new hardware context starts without broken locks.

## A wait that a core reset does not end

A core that waits at an `acq` keeps its request at the lock across a core reset, and the request is served when the lock allows it. The next program,
and the host, lose that change of the lock without any sign. A host that restarts cores has to let such requests be served first, for example by giving
the lock a value that allows them.

A later lock instruction of the core on a lock of the same module gives the old request its own kind and change, so a `rel` then releases the old lock
too. The old request ends when it is granted itself, or when another one that went out [together with it](#the-rules-of-a-sender) is granted. A lock
instruction on another module's locks changes nothing about it.

While a core waits, bits 6 to 9 of `Core_Status` (0x32004) say which module it waits for: south, west, north or its own. After a reset these bits are 0,
although the request is still there.

## Trying a lock without waiting

No instruction tries a lock and returns. A [control packet](../tile/control-packets.md#locks) does: a read of `LOCK_REQUEST` performs the request and
answers 1 if it was done and 0 if it was refused. A core can send one to its own tile, to its memtile or to its shim.

    address of LOCK_REQUEST = base | lock << 10 | acquire << 9 | (change & 0x7F) << 2
    base: 0x40000 in a core tile and in the shim, 0xD0000 in the memtile

On the core's own tile the try takes 23 cycles from the first word sent to the answer. Only the first word of a packet performs a request. A write to
`LOCK_REQUEST` is an error of the control port.

The lock *values*, at 0x1F000 + 16 i for lock i, can be read and written. A core does that over its processor bus with `lda.tm` and `st.tm`. A control
packet reads a value only as its first word, and 0 otherwise. `LOCK_REQUEST` is not reachable over the processor bus: a read returns 0, makes no request
and is flagged as a bus error ([processor bus](../tile/registers.md#the-processor-bus)).

With such a try a core can wait until its own write to host memory has arrived. It writes through the shim's DMA channel S2MM 1, whose buffer descriptor
releases a shim lock when it is done, and tries that lock until it gets it. The lock is released after the data is visible to the shim's reads
([a fence](../tile/host-memory.md#a-fence)).

Cores that only have to wait for each other need no lock at all: one `done` on each core and an event broadcast make a
[barrier](../tile/events.md#a-barrier-of-all-cores).

## Finding why a core hangs at a lock

1. `Core_Status` (0x32004) of the core: bits 6 to 9 name the module it waits for.
2. `Locks_Overflow` and `Locks_Underflow` of that module: a set bit means a broken lock.
3. The lock's value at 0x1F000 + 16 i, and the change that the program asked for. An id of a module that does not exist waits for ever, and raises core
   event 67.
4. The program: two lock instructions on one module less than four bundles apart can lose a release or change the wrong lock.
5. The program before: a core that was reset while it waited leaves a request behind, which takes the lock later.
