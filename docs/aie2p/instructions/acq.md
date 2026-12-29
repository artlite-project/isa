---
title: Lock acquire
mnemonics: [acq, acq.cond]
defs: ["ACQ(_COND)?_mLockId_(imm|reg)"]
summary: Waits until a lock's value allows the change asked for, and applies it.
group: Control flow and synchronization
control: {r26: "acq.cond runs only if bit 0 is set"}
status: {}
api: ["acquire_equal", "acquire_greater_equal", "__builtin_aie2p_acquire", "__builtin_aie2p_acquire_cond"]
see_also: [rel, done]
---
## Description

A lock is a counter of 6 bits (0..63) with a hardware test-and-change. `acq id, s` waits until the lock allows the change that the register `s`
describes, then applies it. The core stalls meanwhile. The lock id is an immediate or a register. [Locks](../core/locks.md) has the lock unit: what
the core does while it waits, the order between masters, broken locks.

Ids 48..63 are the 16 locks of the core's own memory module, 0..15 those of the south neighbour's, 16..31 of the west neighbour's, 32..47 of the north
neighbour's. An id whose module does not exist (at the edge of the array, or a tile that is not a core tile) waits for ever, in a `rel` too. It raises
the core events 26 (lock stall), 67 (lock access to unavailable) and that of its request (44 or 45).

**Leave at least three bundles between two lock instructions** (`acq`, `acq.cond`, `rel`, `rel.cond`) whose locks are in one memory module, also if
the locks are different and the order does not matter. Closer ones disturb each other, and a core can pass an acquire without having the lock. Lock
instructions on the locks of two modules (say one of 48..63 and one of 0..15) need no distance and share one stall cycle ([two lock instructions close
together](../core/locks.md#two-lock-instructions-close-together)).

## Operation

    lock = id & 63;  if it is broken (see rel): wait until it is repaired
    change = signed value of the low 7 bits of s          # -64..63
    if change < 0:  wait until value >= -change;  value += change       # acquire_greater_equal(id, -change)
    else:           wait until value == change                          # acquire_equal(id, change); value unchanged

`acq.cond id, s, r26` does the same if bit 0 of `r26` is set and nothing otherwise. There is no success flag, and the instruction does not return
before it succeeds.

## Control and status

No register is written. `r26` is only read.

## Corner cases

* Only the low 7 bits of `s` count and only the low 6 bits of a register id (a lock id register of 112 is id 48).
* `s` = -64 waits for a value of at least 64, which no lock has. `s` = 0 waits for the value 0.
* A lock that a release has taken out of 0..63 blocks every later acquire, until a 1 is written to its bit in `Locks_Overflow` (0x1F120) or
  `Locks_Underflow` (0x1F128) ([broken locks](../core/locks.md#broken-locks)).
* A core that waits keeps its request at the lock even across a core reset, and the request takes effect when the lock allows it
  ([reset](../core/locks.md#a-wait-that-a-core-reset-does-not-end)).
* With the condition off, `acq.cond` raises none of the lock events.

## Timing

A lock instruction costs its bundle and **one stall cycle, also when the lock is free**. The stall comes after the third bundle that follows. An
`acq.cond` whose condition is off costs only its bundle. On the locks of one module one lock instruction goes every 4 bundles, which take 5 cycles
with the stall.

The lock unit grants or releases in cycle 5 of the instruction. Two core events show the instruction:

- Event 26 (lock stall) shows one cycle also for a free lock, else one for each cycle of the wait, from cycle 5 on. A profile has to subtract the
  number of `acq` and `rel` from this count before it calls the rest a wait ([counting](../core/events.md#counting)).
- Event 44 (acquire request; `rel`: 45) rises once, in cycle 2, also if the core then waits or is never served. It says nothing about the answer. The
  events of the memory module show when the lock serves an `acq` ([timing](../core/locks.md#timing)).

A core that waits issues its next bundle 6 or 7 cycles after the bundle of the other core's `rel`
([waking](../core/locks.md#how-fast-a-waiting-core-wakes)).

**The wait takes hold at the fourth bundle after the `acq`.** The three bundles before it are not held back, so the loads, `st` and `vst` stores and
releases in them happen before the core has the lock. What a lock protects belongs four bundles or more after the `acq`
([what goes on while a core waits](../core/locks.md#what-goes-on-while-a-core-waits-for-a-lock)).

## Notes

- No instruction tries a lock without waiting. A control packet that reads `LOCK_REQUEST` does
  ([trying a lock](../core/locks.md#trying-a-lock-without-waiting)).
- Peano keeps four cycles between two lock instructions (`LCKREQ`), and the delay after an acquire that the wait needs. Both are right, but it keeps
  the four cycles also between locks of two modules, which do not need them. It does not count the stall cycle of a lock instruction
  ([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)). Hand-written assembly and other schedulers have to keep these
  distances themselves.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/acq.svg)

### `acq.cond` `id, s1, r26`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `acq.cond #$id, $s1, r26` | `ACQ_COND_mLockId_imm` | `id[5:0] 0x11 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | 0 to 63 | - |
| `s1` | read | `r0`-`r31` | 1 |
| `s2` | read | `r26` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock acquire`.

### `acq.cond` `id, s1, r26` (`ACQ_COND_mLockId_reg`)

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `acq.cond $id, $s1, r26` | `ACQ_COND_mLockId_reg` | `id[4:0] x1x11 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |
| `s2` | read | `r26` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock acquire`.
- Peano's builtins: `__builtin_aie2p_acquire_cond`, `__builtin_aie2p_acquire_cond_ptr`.

### `acq` `id, s1`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `acq #$id, $s1` | `ACQ_mLockId_imm` | `id[5:0] 0x01 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | 0 to 63 | - |
| `s1` | read | `r0`-`r31` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock acquire`.

### `acq` `id, s1` (`ACQ_mLockId_reg`)

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `acq $id, $s1` | `ACQ_mLockId_reg` | `id[4:0] x1x01 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock acquire`.
- Peano's builtins: `__builtin_aie2p_acquire`, `__builtin_aie2p_acquire_ptr`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
