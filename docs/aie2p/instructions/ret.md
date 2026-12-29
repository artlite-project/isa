---
title: Return
mnemonics: [ret]
defs: [RET]
summary: Jumps to the address in lr after five delay slots.
group: Control flow and synchronization
control: {}
status: {}
api: []
see_also: [jl, j]
---
## Description

`ret lr` continues at the address in `lr`, which `jl` wrote, after five delay slots. It is `j` with `lr` as the target
register.

## Operation

    target = lr                   # read when ret issues
    run the 5 delay slots
    continue at target

## Control and status

No flag and no register changes. `ret` raises core event 36 (return). Only `ret` and `jl` raise an event of the program flow.

## Corner cases

* A write of `lr` in a delay slot does not change this return.
* In one bundle with `mov lr, p3`, `ret` goes to the old `lr`.
* No `mov` or `st` in the bundle disturbs the target: `lr` does not come over the read bus of the address registers that `j p`
  uses.
* A return to an address that is not a multiple of 16 starts decoding at the window's first byte, as any jump does. A
  compiler aligns every return address by sizing the delay slots.

## Timing

As [`j`](j.md#timing): no cycle beyond the bundle and its five slots. An `lr` written by a move is seen in the next bundle, one loaded by
`lda` from the seventh bundle after the load.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/ret.svg)

### `ret`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `ret lr` | `RET` | `xxxxx101xxxxx0000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `lr` | read | always | 1 |

- Events: `return`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
