---
title: End of the program
mnemonics: [done]
defs: [DONE]
summary: Stops the core after four more bundles, until the host or an event starts it again.
group: Control flow and synchronization
control: {}
status: {}
api: ["done", "__builtin_aie2p_done"]
see_also: [acq, rel, event]
---
## Description

`done` ends the core's program, or puts the core to sleep until an event. The core halts and sets the done bit of its status register. The host starts
it again, or the event that `Enable_Events` (0x32008) names. Four more bundles are issued after the bundle that holds `done`.

## Operation

    issue the next 4 bundles
    stop;  Core_Status (0x32004): CORE_DONE (bit 20) is set
    on the enable event: go on with the next bundle, the core's state as it was

The done bit survives a reset of the core through its control register: a core that ran `done` and was then put in reset reads
0x100002 (bit 1 is the reset), one that was put in reset while it looped or waited at a lock reads 0x2.

## Control and status

Only the done bit changes, no register of the core. `done` raises none of the core events that instructions raise; the core module's `DISABLED` event
(29) is a state of the core and not one of them.

## Corner cases

* Stores of a word or of a vector (`st`, also of a mask register, `vst`, `vst.128`, `vst.pack`, `vst.conv.bf16`) issued before `done`, with it or in
  the four bundles after it reach memory.
* Stores that take longer are lost when they are issued late: **a `st.s8` or `st.s16` in the bundle before `done`, with it or after it**, a `vst.srs`
  in the third or fourth bundle after it, and late `vst.push` and `vst.flush` ([which stores are
  written](../core/control-flow.md#ending-a-program-done)).
* A `rel`, a stream write or a cascade send in the first four bundles after `done` takes effect; later ones do not run.
* A jump that is pending when `done` issues goes on, because the four bundles are those of the executed path. After a `done` in delay slot 1, slots 2
  to 5 run and the core halts before the target. After one in slot 3, two slots and two bundles of the target run.
* `done` leaves no message in the driver's or the kernel's log.
* A stopped core fetches nothing. Control packets can then write the program memory bank from which it ran
  ([program memory](../tile/program-memory.md#control-packets-against-the-fetch)).

## Timing

The core halts after the fourth bundle following `done`. A core that an event starts runs again one cycle after the event.

## Notes

- The halt and resume events of `Debug_Control1` (0x32014) stop and start a core too, and its state is kept
  ([stopping and starting](../tile/events.md#stopping-and-starting-a-core)).
- **A barrier of all 32 cores is one `done`**, with the cores' ACTIVE events on one broadcast channel as the event that enables them again. The first
  core goes on 9 to 28 cycles after the last one stops, the farthest one at most 47 cycles after it. At least 7 bundles have to lie between two
  `done`s of a core, or cores hang ([a barrier of all cores](../tile/events.md#a-barrier-of-all-cores)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/done.svg)

### `done`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `done` | `DONE` | `xxxxx001xxxxx0000000` |

- Peano's builtins: `__builtin_aie2p_done`.

### Conflicts

Not measured: the core stands still after it, and the test needs a core that goes on.

<!-- end table -->
