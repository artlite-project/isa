---
title: Event marker
mnemonics: [event, event.error, event.warning]
defs: ["EVENT_.*"]
summary: Signals an event to the tile's event logic, which traces, counts, broadcasts or acts on it; changes no register or memory.
group: Control flow and synchronization
control: {}
status: {}
api: ["event0", "event1", "event_warning", "event_error", "__builtin_aie2p_event"]
see_also: [done, nop]
---
## Description

`event #0`, `event #1`, `event.warning` and `event.error` raise an event in the tile's event logic: the core events 33, 34, 68 (warning) and 69
(error). Traces and performance counters can count and timestamp them; the instruction itself does nothing else.

The event logic can also act on these events, as on any other:

- It can [stop or start a core](../tile/events.md#stopping-and-starting-a-core), so `event #0` can halt its own core.
- It can [broadcast](../tile/events.md#broadcasts) them over the array, set up in `Event_Broadcast0` to `Event_Broadcast15` (0x34010 + 4 n in the core
  module, 0x14010 + 4 n in the memory module). A broadcast reaches both modules of all core tiles, except the module that sends it. It takes 2 cycles
  per row and 4 per column.

## Operation

    raise event 0, 1, warning (2) or error (3)        # no register and no memory changes

## Corner cases

* `event.error` does not stop the core. The program continues and ends as any other, with the same status.
* None of the four leaves a message in the kernel log.

## Timing

One bundle each, also back to back. The event shows in the issue cycle: a trace gives it the time that `mov l, cntr` in the same bundle reads.

## Notes

- Peano's `event0()`, `event1()`, `event_warning()` and `event_error()` are the values 0..3 of `__builtin_aie2p_event`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/event.svg)

### `event.error`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `event.error` | `EVENT_ERROR` | `11xxx010xxxxx0000000` |

- Events: `error`.
- Peano's builtins: `__builtin_aie2p_event`.

### `event.warning`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `event.warning` | `EVENT_WARNING` | `10xxx010xxxxx0000000` |

- Events: `warning`.
- Peano's builtins: `__builtin_aie2p_event`.

### `event` `0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `event #0` | `EVENT_event0` | `00xxx010xxxxx0000000` |

- Events: `event 0`.
- Peano's builtins: `__builtin_aie2p_event`.

### `event` `1`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `event #1` | `EVENT_event1` | `01xxx010xxxxx0000000` |

- Events: `event 1`.
- Peano's builtins: `__builtin_aie2p_event`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
