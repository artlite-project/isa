---
title: Lock release
mnemonics: [rel, rel.cond]
defs: ["REL(_COND)?_mLockId_(imm|reg)"]
summary: Adds a signed value to a lock.
group: Control flow and synchronization
control: {r26: "rel.cond runs only if bit 0 is set"}
status: {}
api: ["release", "__builtin_aie2p_release", "__builtin_aie2p_release_cond"]
see_also: [acq, done]
---
## Description

`rel id, s` adds the signed value of the register `s` to a lock, which wakes the acquirers that the new value satisfies. It does not wait for a value.
Lock ids are those of [`acq`](acq.md); a `rel` of an id without a memory module waits for ever. [Locks](../core/locks.md) has the lock unit.

**Leave at least three bundles between two lock instructions** whose locks are in one memory module, also if the locks are different. On the locks of
two modules they need no distance ([two lock instructions close together](../core/locks.md#two-lock-instructions-close-together)).

## Operation

    change = signed value of the low 7 bits of s          # -64..63
    if the lock is broken: wait until it is repaired
    broken = value + change is outside 0..63
    value = (value + change) mod 64

`rel.cond id, s, r26` does this if bit 0 of `r26` is set and nothing otherwise. There is no success flag.

## Control and status

No register is written. `r26` is only read.

## Corner cases

* A release whose sum leaves 0..63 breaks the lock: from then on every `acq` and `rel` of that lock waits, `rel id, 0` included, even after the value
  is written again by the host and after a core reset. A program with a wrong release count therefore hangs at the next use of the lock, not at the
  release.
* The memory module names a broken lock: its bit is set in `Locks_Overflow` (0x1F120) if the sum was above 63, in `Locks_Underflow` (0x1F128) if it
  was below 0. A release past 63 also raises the memory module's event `LOCK_ERROR` (101). A debugger should read the two registers of a tile whose
  core hangs at a lock. A 1 written to the bit repairs the lock, by the host, or by the tile's core with `st.tm` or a control packet before it uses
  the lock again, and a request that waits is served then ([broken locks](../core/locks.md#broken-locks)).
* A negative change that stays in range is an ordinary release.
* A `rel` 1 or 2 bundles after another lock instruction on the same lock is lost if that one was served at once. A `rel` 1 to 3 bundles after an `acq`
  that waits is not lost. It is done at once and adds its change to the lock of the `acq` too (once if it is the same lock), and the core goes on
  without having the lock.
* With the condition off, `rel.cond` raises none of the lock events.

## Timing

One bundle and **one stall cycle, also when nothing else wants the lock**. The stall comes after the third bundle that follows; a `rel.cond` whose
condition is off costs only its bundle. The lock unit releases in cycle 5 of the `rel`. Event 45 (the request) rises once, in cycle 2, and event 26
(lock stall) shows the stall cycle. Two releases one bundle apart are answered 2 cycles apart: the lock unit answers a core every other cycle.

A lock answers one request a cycle. Releases of several masters in one cycle are done one after the other, before any acquire ([several
masters](../core/locks.md#several-masters-at-one-lock)). A `rel` that has to let n others go first changes the lock n cycles later and stalls its core
for n cycles more. A core that waits wakes 6 or 7 cycles after the `rel`.

Whoever waits for the lock needs longer to go on than most stores need to reach memory. **Every store except `st.s8` and `st.s16` may therefore share
the bundle of the `rel`.** A part-word store has to stand 2 bundles before a `rel` that wakes a core, 3
before one that wakes the tile's DMA. How late each store may be is in [a release and the stores around
it](../core/locks.md#a-release-and-the-stores-around-it).

## Notes

- A `rel` in the four bundles after `done` still takes effect.
- llvm-aie does not count the stall cycle of a lock instruction, and it keeps four cycles between any two of them, also on locks of two modules
  ([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/rel.svg)

### `rel.cond` `id, s1, r26`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `rel.cond #$id, $s1, r26` | `REL_COND_mLockId_imm` | `id[5:0] 0x10 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | 0 to 63 | - |
| `s1` | read | `r0`-`r31` | 1 |
| `s2` | read | `r26` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock release`.

### `rel.cond` `id, s1, r26` (`REL_COND_mLockId_reg`)

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `rel.cond $id, $s1, r26` | `REL_COND_mLockId_reg` | `id[4:0] x1x10 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |
| `s2` | read | `r26` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock release`.
- Peano's builtins: `__builtin_aie2p_release_cond`, `__builtin_aie2p_release_cond_ptr`.

### `rel` `id, s1`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `rel #$id, $s1` | `REL_mLockId_imm` | `id[5:0] 0x00 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | 0 to 63 | - |
| `s1` | read | `r0`-`r31` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock release`.

### `rel` `id, s1` (`REL_mLockId_reg`)

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `rel $id, $s1` | `REL_mLockId_reg` | `id[4:0] x1x00 s1[4:0] 10000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

- Another one can issue 4 cycles later at the earliest.
- Events: `lock stall`, `lock release`.
- Peano's builtins: `__builtin_aie2p_release`, `__builtin_aie2p_release_ptr`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
