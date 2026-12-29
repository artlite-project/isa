---
title: Jump if non-zero and decrement
mnemonics: [jnzd]
defs: [JNZD]
summary: Decrements a counter register and jumps to the address in a pointer register if the counter was not zero.
group: Control flow and synchronization
control: {}
status: {srCarry: "set if s0 was not 0 (the carry of s0 + 0xFFFFFFFF); not sticky"}
api: []
see_also: [j, jcond, loops]
---
## Description

`jnzd d0, s0, p` writes `s0 - 1` to `d0` and jumps to the address in `p` if `s0`, the value before the subtraction, is not
0. It closes a counted loop that is not a zero-overhead loop. Delay slots and targets are those of
[`j`](j.md).

## Operation

    taken = (s0 != 0)
    d0 = (s0 - 1) mod 2**32               # written whether the jump goes or not
    srCarry = 1 if s0 != 0 else 0
    run the 5 delay slots;  continue at p if taken

A loop closed by `jnzd r0, r0, p` with `r0 = n` before it runs its body `n + 1` times and leaves `r0` at 0xFFFFFFFF.

## Control and status

`srCarry` is overwritten on every execution. The incoming carry plays no part. `jnzd` raises none of the core events that instructions raise.

## Corner cases

* All 32 bits of `s0` are tested.
* A `mov` in the same bundle that writes the same register as `d0`: the register gets the bitwise OR of the two results.
* `s0` is read before any write of the bundle.
* A `mov` from a `p`, `m`, `dn`, `dj`, `dc` or `sp` register, or a scalar `st` or stream write of one, in the same bundle changes the target
  ([j](j.md#another-read-of-an-address-register-in-the-bundle)).
* The target has to be a multiple of 16 (`.p2align 4` in hand-written assembly).

## Timing

As [`j`](j.md#timing): the bundle and its five delay slots, taken or not. A counter loaded by `lda` is seen from the seventh bundle after the load.

## Notes

The execution trace records whether a `jnzd` was taken, but not the target of a taken one. A decoder has to take the pointer from the code
([trace](../tile/trace.md#what-the-code-has-to-supply)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/jnzd.svg)

### `jnzd`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `jnzd $d0, $s0, $a` | `JNZD` | `s0[4:0] d0[4:0] a[2:0] 1000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `a` | read | `p0`-`p7` | 1 |
| `srCarry` | written | always | 1 |

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read bus of the address registers](../core/hazards.md#read-bus-of-the-address-registers) | `a` | 1 | in the same bundle |

<!-- end table -->
