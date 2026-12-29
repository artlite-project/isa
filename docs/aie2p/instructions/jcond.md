---
title: Jump on zero or non-zero
mnemonics: [jz, jnz]
defs: ["J(Z|NZ)"]
summary: Jumps to an immediate address if a scalar register is zero (jz) or not zero (jnz).
group: Control flow and synchronization
control: {}
status: {}
api: []
see_also: [j, jnzd, compare]
---
## Description

`jz s0, #i` jumps to `i` if `s0` is 0, `jnz s0, #i` if it is not. There is no register form and no condition flag: a
comparison writes 0 or 1 to a register, which `jz` or `jnz` then tests. Delay slots and targets are those of [`j`](j.md).

## Operation

    taken = (s0 == 0)       # jz;  s0 != 0 for jnz, all 32 bits
    run the 5 delay slots
    continue at i if taken, at the sixth bundle if not

## Control and status

No flag and no register changes. `jz` and `jnz`, taken or not, raise none of the core events that instructions raise; only `jl` and `ret` count as
program flow ([events](../core/events.md#instructions-that-raise-none)).

## Corner cases

* All 32 bits are tested: 0x80000000, 0x10000 and 0x100 are non-zero.
* `s0` is read when the jump issues. A write of it in a delay slot does not change the decision.
* The delay slots run whether the jump is taken or not.
* The target is a program address that has to be a multiple of 16, as for `j`: hand-written assembly marks it with `.p2align 4`.

## Timing

One bundle, taken or not, plus the five slots; a taken jump adds no cycle.

A condition that an instruction with a result of cycle 1 writes is seen in the next bundle, one of `mul` from the second bundle after it, one of
`mov.dN` from bundle N + 1 and one of `lda` from the seventh.

## Notes

The execution trace records for each `jz`, `jnz` and `jnzd` whether it was taken ([trace](../tile/trace.md#frames)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/jcond.svg)

### `jnz`, `jz`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `jnz $s0, #$i` | `JNZ` | `s0[4:0] i[19:0] 1xxxxxxxxxxxxx110` |
| `jz $s0, #$i` | `JZ` | `s0[4:0] i[19:0] 0xxxxxxxxxxxxx110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `s0` | read | `r0`-`r31` | 1 |
| `i` | read | 0 to 1048575 | - |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
