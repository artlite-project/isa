---
title: Jump and link
mnemonics: [jl]
defs: ["JL_(lng|alumv_or)"]
summary: Jumps like j and writes the address of the bundle after the delay slots to lr.
group: Control flow and synchronization
control: {}
status: {}
api: []
see_also: [j, ret, jnzd, loops]
---
## Description

`jl #i` and `jl p` are the calls: they jump as `j` does and write to `lr` the address of the bundle that follows the fifth
delay slot, to which `ret` returns. Delay slots and targets are those of [`j`](j.md). A `jl p` must not share a bundle with a `mov`, `st` or
stream write of an address register, for the same reason as `j p` ([control flow](../core/control-flow.md#a-register-jump-beside-a-move-or-a-store)).

## Operation

    lr = address of delay slot 5 + its size          # the bundle after the delay slots; 20 bits
    continue at target after the 5 delay slots

`lr` is written during the delay slots:

    slot 1, 2, 3 read the old lr;  slot 4 and 5 read the new one
    a write of lr in slot 1 or 2 is overwritten by the link;  a write in slot 3, 4 or 5 stays

## Control and status

`lr` is the only register that changes; no flag is written. `jl` raises core event 35 (call).

## Corner cases

* The link is computed from the program counter, not from the stream of bytes: if the call's fifth slot ends a
  zero-overhead loop, `lr` is the address after that slot, not the loop start.
* A `jl` in delay slot 1 or 2 of another taken jump writes a wrong `lr`. The program counter takes the `jl`'s own target early, so `lr` is that target
  plus the length of the bundles that run at the first jump's target, and a `ret` goes there.
* For a `jl` in delay slot 3, 4 or 5 of another taken jump, `lr` is the address after the `jl`'s fifth slot in the order of execution. That slot is
  bundle 3, 4 or 5 at the first jump's target. So `lr` points into the code of that target and not behind the `jl` in the program.
* The target has to be a multiple of 16 (`.p2align 4` in hand-written assembly); see [j](j.md).
* A program counter that is off (a jump to an unaligned address, a zero-overhead loop with more than one bundle in its last
  window) makes `lr` off by the same amount.

## Timing

As [`j`](j.md#timing): no cycle beyond the bundle and its five slots.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/jl.svg)

### `jl` `a`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `jl $a` | `JL_alumv_or` | `xxxxx110xx a[2:0] 0000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `a` | read | `p0`-`p7` | 1 |
| `lr` | written | always | 4 |

- Events: `call`.

### `jl` `i`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `jl #$i` | `JL_lng` | `xxxxx i[19:0] xxxxxxxxxxxxxx100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `i` | read | 0 to 1048575 | - |
| `lr` | written | always | 4 |

- Events: `call`.

### Conflicts

Of the form `JL_alumv_or` of `jl`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6`, some forms of `mov`, `st`, `st.2d`, `st.3d` | both |

Of the form `JL_lng` of `jl`: none, with any instruction up to 8 cycles before or after.

<!-- end table -->
