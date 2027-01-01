---
title: Read a word from the stream
mnemonics: [mov, mov.nb]
defs: [MOV_lda, MOV_nb_lda]
summary: Takes the next 32-bit word of the core's stream input into a scalar register, waiting for it or not.
group: Streams and cascade
control: {}
status: {srSS0: "bit 1: a word was taken; bit 0: TLAST of the word in dst. Written by every read, not sticky"}
api: ["get_ss", "get_ss_nb", "__builtin_aie2p_get_ss", "__builtin_aie2p_get_ss_nb"]
see_also: [stream-write, vmov-scd]
---
## Description

The core has one 32-bit stream input. Its stream switch decides what arrives there: another core, a DMA channel, the core's own output ([streams and
cascade](../core/streams.md#stream-ports)). `mov dst, ss` takes the next word into `dst` (`r0` .. `r31`) and the word's TLAST bit into `srSS0`; it
waits as long as there is no word. `mov.nb dst, ss` never waits and says in `srSS0` whether it got a word. TLAST is the end-of-packet bit of
AXI4-Stream, which travels with every word.

## Operation

    # mov dst, ss
    wait until a word is there
    dst, tlast = next word
    srSS0 = 2 | tlast

    # mov.nb dst, ss
    if a word is there:
        dst, tlast = next word
        srSS0 = 2 | tlast
    else:
        dst = head                           # the word that was last at the head of the port; nothing is lost
        srSS0 = the TLAST bit of head        # bit 1 is 0

A core reset empties the port and keeps `head`. Until the first successful read it is then a word of the program before: the last one
that this program took, or one that it left unread. In a new hardware context `head` is random, and different in each core.

## Corner cases

* A core's output port sends words in pairs. A word sent without TLAST is not visible until a second word has followed it,
  however long the reader waits: a blocking read then hangs, a `.nb` read fails. The header words of `mov.ph` and `mov.cph` sent without TLAST
  wait for a partner in the same way.
* A word with TLAST that has no partner arrives as one word. The reader sees no padding word.
* `srSS0` has two bits. There is none for TKEEP, AXI4-Stream's mask of the valid bytes of a word.
* A failed `.nb` read always writes `dst`: use the value only after a test of `srSS0`. A program whose first read fails gets a
  word of the program before.
* A core reset empties the input port and the 2 double words of the switch in front of it. Unread words behind them stay in the switch and are the
  next program's first words ([what stays in a link](../core/streams.md#what-stays-in-a-link)). A new hardware context starts empty.

## Timing

* `dst` can be read 7 cycles after the read, `srSS0` 8 cycles after it.
* A core takes one word per cycle when words are waiting.
* A blocking read without a word does not stop the core at once. The 5 bundles behind it still run, each once; the core waits
  before the sixth. In a loopback, a word that one of those 5 bundles sends can be the one that the read waits for.
* While the core waits, no result lands in a register: a load that is on its way lands the same number of bundles
  later as without the wait ([waiting](../core/streams.md#waiting)).
* Through the loopback of one core (output port, switch FIFO, input port) a `.nb` read finds a word when it is issued 8
  cycles or more after the write that completes the pair, or after the TLAST word. A blocking read in the next bundle waits
  7 cycles.
* `.nb` reads may follow each other in every bundle. With one word there, the first takes it and the second fails and
  returns it again.
* A `mov` that writes the same register 6 bundles behind the read lands in the same cycle and loses: the stream word stays.
  From 7 bundles on the `mov` wins.
* The read shares one write port of the `r` and `l` registers with loads, `lda.tm`, `mova`, and the results of `mul`, `mac`, `msc`, `mov .flt2fx`,
  `mov .fx2flt`, `inv`, `sqrt` and `invsqrt`. When one of these that was issued later lands in the same cycle, also in another register, the stream
  word is lost ([hazards](../core/hazards.md#files-with-one-register-per-port)).
* A stream write 5 bundles behind the read is due before the same bundle as the read. It does not wait for the read's word; but while the
  output has no room for it, the read takes nothing in either ([when a word goes and when it comes](../core/streams.md#when-a-word-goes-and-when-it-comes)).
* Core event 24 (stream stall) is raised in each cycle in which a read waits. Every read, blocking or `.nb`, with a word or without, raises event
  40 (stream get) once, in its cycle 6: the event counts tries, not words ([events](../core/events.md#events-that-instructions-raise)).

## Notes

Peano emits `mov dst, ss` for `get_ss(tlast)` and `mov.nb` for `get_ss_nb(success, tlast)`; its header takes `tlast` from bit
0 and `success` from bit 1 of `srSS0`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/stream-read.svg)

### `mov`, `mov.nb`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `mov $dst, ss` | `MOV_lda` | `0xxxxxxxx dst[4:0] 000111` |
| `mov.nb $dst, ss` | `MOV_nb_lda` | `1xxxxxxxx dst[4:0] 000111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `srSS0` | written | always | 8 |

- Events: `stream get`.
- Peano's builtins: `__builtin_aie2p_get_ss`, `__builtin_aie2p_get_ss_nb`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the r registers](../core/hazards.md#write-ports-of-the-r-registers): loads, `mova`, slow `alu` results | `dst` | 7 | 3, 5, 6 cycles later |

<!-- end table -->
