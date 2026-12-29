---
title: Read the cycle counter
mnemonics: [mov]
defs: [MOV_alu_mv_mv_mv_cntr2l]
summary: Copies the tile's 64-bit cycle timer into a pair of general registers.
group: Moves and constants
control: {}
status: {}
api: [get_cycles, "aie::tile::current().cycles", "__builtin_readcyclecounter"]
see_also: [mov]
---
## Description

`mov l, cntr` writes the current value of the tile's cycle timer into a register pair: the low word into the even register,
the high word into the odd one. It is the timer of the core module, which `Timer_Control` (0x34000) resets. It counts from that
reset, not from the start of the core's program ([timers](../tile/events.md#counters-and-timers)).

## Operation

    r(2k)     = timer[31:0]           # dst = l<k>, k = 0 to 15: l0 is r1:r0, l15 is r31:r30
    r(2k + 1) = timer[63:32]

## Corner cases

- The two words belong to one instant, also while the low word overflows: 0:FFFFFFFF is followed by 1:00000000 in the next cycle.
- The timer stands while its tile is idle (its clock is off), so it is no measure of time between two runs.

## Timing

The value is the timer at the instruction's issue, so the difference of two reads is the number of cycles between their issues:
1 back to back, and one more for every cycle that the core waited in between.

A stall shows where the core stands, not at the instruction that causes it. A load uses its memory bank in cycle 5, so the bank conflict of a load in
bundle i lengthens the gap between bundles i + 3 and i + 4.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-cntr.svg)

### `mov`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov $dst, cntr` | `MOV_alu_mv_mv_mv_cntr2l` | `dst[3:0] xxxxx0101001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [eL](../operands.md#el) | 1 |

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `mov.d6` | the other |
| 5 cycles before | `mov.d5` | the other |
| 4 cycles before | `mov.d4` | the other |
| 3 cycles before | `mov.d3` | the other |
| 2 cycles before | `mov.d2` | the other |
| 1 cycle before | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | the other |

<!-- end table -->
