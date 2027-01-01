---
title: Send to the cascade
mnemonics: [vmov]
defs: ["VMOV_st_mv_mcd_.*"]
summary: Sends a 512-bit register to the neighbouring core over the cascade.
group: Streams and cascade
control: {crMCDEn: "0: nothing is sent; 1 after a core reset"}
status: {}
api: ["put_mcd", "__builtin_aie2p_mcd_write_vec", "__builtin_aie2p_mcd_write_acc32"]
see_also: [vmov-scd, vmov-scd-acc, stream-write]
---
## Description

The cascade is a 512-bit link from a core to one neighbour. `vmov mcd, src` sends a vector register (`x0` .. `x11`) or a
quarter of an accumulator register (`bmll0` .. `bmhh4`), bit for bit. The instruction does not choose the neighbour. The
tile register `Accumulator_Control` (0x36060) does: bit 1 sends the output to the south (0) or the east (1), and bit 0 takes the
input from the north (0) or the west (1). Its reset value is 0: each core sends to the one south of it.
[Streams and cascade](../core/streams.md#cascade) has what all instructions that use the link share.

## Operation

    if crMCDEn:
        wait for room
        send src (512 bits)

## Corner cases

* With `crMCDEn` = 0 the instruction does nothing: it does not wait, not even when the link is full, and nothing reaches the
  neighbour.
* A vector store that writes late gets the vector of the `vmov`, also with `crMCDEn` = 0: a `vst.push` or `vst.flush` 1 bundle before it, a `vst.srs` 2 before, a
  `vst.push.conv` or `vst.flush.conv` 3 before ([the rule](../core/memory.md#a-late-store-and-an-sttm-or-a-vmov-to-mcd)).
* Words arrive in the order sent, intact.
* The link holds two words, whichever way it runs. A sender gets two words ahead of its receiver, and the next send waits: while the receiver has run
  0, 1 or 3 receives, 2, 3 or 5 sends complete.
* A core reset empties the link: a word sent and not received before it is gone.

## Timing

* One word per cycle when the receiver keeps up.
* A send puts its word into the link at the end of its issue cycle. A receive with `vmov` takes a word at the end of its own cycle 5, at the
  earliest one cycle after it was put in. A place in the link is free again 1 cycle after its word was taken.
* A send into a full link stops the core before the next bundle; the cycle counter that its own bundle reads does not show the wait.
* A `vmov .., scd` in the other core takes the word without waiting when it is issued 3 cycles before the send or later. Its result can be read 7
  cycles after its issue, so the earliest use of the word is 4 cycles after the send. In a chain of cores that receive with `vmov` and send the
  words on unchanged, a word takes 4 cycles per core ([times](../core/streams.md#from-core-to-core-over-the-cascade)). The direction of the cascade,
  north to south or west to east, changes none of this.
* `src` and `crMCDEn` are read in the issue cycle: a write of `crMCDEn` in the same bundle does not count for this send,
  one in the bundle before does.
* A send in the same bundle as a receive that waits, or up to 4 bundles behind it, still goes out. In the same bundle it sends
  the old value of the register that is received.
* A send 4 bundles behind a receive is due before the same bundle as the receive. While it has no room, the receive takes no word either
  ([when a word goes and when it comes](../core/streams.md#when-a-word-goes-and-when-it-comes)).
* Core event 25 (cascade stall) is raised in each cycle in which a send waits, event 43 (cascade put) once, when the word goes into the link: in
  cycle 2 of a send that does not wait. The events count words ([events](../core/events.md#events-that-instructions-raise)).

## Notes

AM027 and AM020 describe FIFOs of two words on the output and on the input, four words between two cores; the hardware holds two in total
([differences](../differences.md#am027)). Peano's `put_mcd(value, enable)` sets
`crMCDEn` to `enable` in front of the `vmov`; accumulators go through the `bm` form, vectors through the `x` form.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmov-mcd.svg)

### `vmov`

Slot `st`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vmov mcd, $src` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `VMOV_st_mv_mcd_bm` | `xxx110xxx src[4:0] xx0100` |
| `vmov mcd, $src` | `x0`-`x11` | `VMOV_st_mv_mcd_x` | `xxx111xxx src[3:0] xxx0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | see above | 1 |
| `crMCDEn` | read | always | 1 |

- Events: `cascade put`.
- Peano's builtins: `__builtin_aie2p_mcd_write_acc32`, `__builtin_aie2p_mcd_write_vec`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the x registers](../core/hazards.md#read-port-of-the-x-registers) | `src` | 1 | in the same bundle; 6 cycles before |
| [Store pipeline](../core/hazards.md#store-pipeline): vector data of the write | the data | 5 | 1 to 3 cycles before |

<!-- end table -->
