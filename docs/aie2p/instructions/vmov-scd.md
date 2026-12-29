---
title: Receive from the cascade
mnemonics: [vmov]
defs: [VMOV_lda_mv_scd_x, VMOV_lda_mv_scd_bm]
summary: Takes the next 512-bit word of the cascade input into a vector register or a quarter of an accumulator register.
group: Streams and cascade
control: {crSCDEn: "0: the register gets zeros, no word is taken and the instruction does not wait; 1 after a core reset"}
status: {}
api: ["get_scd_v16acc32", "get_scd_v64int8", "__builtin_aie2p_scd_read_vec", "__builtin_aie2p_scd_read_acc32"]
see_also: [vmov-mcd, vmov-scd-acc, stream-read]
---
## Description

`vmov dst, scd` takes the next word that the neighbouring core sent with [`vmov mcd`](vmov-mcd.md) into `x0` .. `x11` or `bmll0` .. `bmhh4`, bit for
bit. It waits as long as there is no word. [Streams and cascade](../core/streams.md#cascade) has what all instructions that use the link share.

## Operation

    if crSCDEn:
        wait for a word
        dst = next word
    else:
        dst = 0

## Corner cases

* With `crSCDEn` = 0 the word stays in the link: a later receive with the enable set gets it. The instruction then completes
  also when the link is empty.
* The destination is the whole 512-bit register; nothing else changes.

## Timing

* `dst` can be read 7 cycles after the issue. One receive per cycle is possible when words are waiting.
* `crSCDEn` is read late, in cycle 5: a `mov` to it up to 3 bundles behind the receive still counts for that receive, also for whether it
  waits.
* A receive without a word does not stop the core at once: the 4 bundles behind it still run, each once, and the core waits
  before the fifth. While it waits, no result lands in a register ([where the core stops](../core/streams.md#where-the-core-stops)).
* The word is taken late too, at the end of cycle 5, and at the earliest one cycle after the sender put it in. So a receive issued up to 3 cycles
  before the other core's send does not wait, and the earliest use of the word is 4 cycles after the send. In a chain of cores that receive
  words and send them on unchanged, a word takes 4 cycles per core ([times](../core/streams.md#from-core-to-core-over-the-cascade)).
* A send 4 bundles behind the receive is due before the same bundle as the receive. It goes out also when the receive waits for its word; but while
  the send has no room, the receive takes no word ([a word in and a word out](../core/streams.md#a-word-in-and-a-word-out)).
* An accumulator instruction with `scd` takes its word 3 cycles earlier in the pipeline than a `vmov`. Issued in the same bundle as the `vmov` or 1 or
  2 bundles behind it, it gets the first word and the `vmov` the second; 3 bundles behind, both take the same word, and `dst` is what the index of the
  accumulator instruction makes of it; from 4 bundles on, program order holds
  ([one word for two instructions](../core/streams.md#one-cascade-word-for-two-instructions)).
* Core event 25 (cascade stall) is raised in each cycle in which a receive waits, event 42 (cascade get) once, when the word is taken: in cycle
  6 of a receive that does not wait. The events count words ([events](../core/events.md#events-that-instructions-raise)).

## Notes

Peano's `get_scd_*(enable)` writes `enable` to `crSCDEn` for the `vmov` and 1 again behind it. It makes use of the late read: the
write of `enable` can stand up to 3 bundles behind the `vmov`, and the write of 1 has to stand at least 4 behind it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmov-scd.svg)

### `vmov`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vmov $dst, scd` | `x0`-`x11` | `VMOV_lda_mv_scd_x` | `xxxxxx100 dst[3:0] x111011` |
| `vmov $dst, scd` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `VMOV_lda_mv_scd_bm` | `xxxxxx000 dst[4:0] 111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `crSCDEn` | read | always | 5 |

- Events: `cascade get`.
- Peano's builtins: `__builtin_aie2p_scd_read_acc32`, `__builtin_aie2p_scd_read_vec`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 1 cycle before | `vlda.pop*` | the other |
| 3 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.bf16.fp32`, `vconv.fp32.bf16`, `vfloor.s32.bf16`, `vmov.bus`, `vpack`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

<!-- end table -->
