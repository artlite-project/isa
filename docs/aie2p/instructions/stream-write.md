---
title: Write a word to the stream
mnemonics: [mov, mov.nb, mov.tlast, mov.nb.tlast]
defs: ["MOV_st_mMStream_.*", "MOV_nb_st_mMStream_.*", MOV_tlast, MOV_nb_tlast]
summary: Sends a scalar register as a 32-bit word on the core's stream output, with or without TLAST, waiting for room or not.
group: Streams and cascade
control: {r28: "forms with a r28 operand: bit 0 is the word's TLAST"}
status: {srMS0: "1: the port took the word; 0: a .nb write found no room. Written by every write, not sticky"}
api: ["put_ms", "put_ms_nb", "__builtin_aie2p_put_ms", "__builtin_aie2p_put_ms_nb"]
see_also: [stream-read, mov-packet-header, mov-control-header, vmov-mcd]
---
## Description

The core has one 32-bit stream output ([streams and cascade](../core/streams.md#stream-ports)). A write puts a register's word on it. `src` is any
`r`, `p`, `m`, `dn`, `dj` or `dc` register. A 20-bit register sends the 32 bits that a move to an `r` register would give: `p`, `dn` and `dc`
zero-extended, `m` and `dj` sign-extended.

| form | TLAST |
|---|---|
| `mov ms, src` | 0 |
| `mov.tlast ms, src` | 1 |
| `mov ms, src, r28` | bit 0 of `r28` |

TLAST is AXI4-Stream's end-of-packet bit: it travels with the word, and packet-switched routes end a packet at it.

Each form also exists as `.nb`, which drops the word instead of waiting when the port has no room.

## Operation

    tlast = 0, 1 or (r28 & 1)
    if the port has room:
        send (src, tlast)
        srMS0 = 1
    elif .nb:
        srMS0 = 0                  # the word is lost
    else:
        wait for room, then send; srMS0 = 1

## Corner cases

* **Send an even number of words, or end with TLAST.** The stream switch moves 64-bit double words, and the port pairs 32-bit words for it: a word
  without TLAST stays in the port until a second word follows, and both travel together. It does not leave by itself, however long it waits. A
  second word of any form completes the pair (`mov`, `mov.ph`, `mov.cph`, with or without TLAST).
* A word with TLAST that has no partner travels alone and takes a whole double word of the switch.
* A word that a `.nb` write could not send is lost and is not a partner: a first word that waits keeps waiting.
* How many words fit depends on the route. A [loopback](../core/streams.md#what-a-loopback-holds) of a core takes 71 words without TLAST or 39 with it
  before a write waits.
* Words that nobody has read can survive a core reset and [reach the next program](../core/streams.md#what-stays-in-a-link).
* **A write that sends a `p`, `m`, `dn`, `dj` or `dc` register must not share its bundle with a `mov` or an `st` of another of these registers, nor
  with a register jump** (`j p`, `jl p`, `jnzd`) through another pointer. All of them read over one bus, and all get the bitwise OR of one register per
  register file: the word sent is that OR, and a jump goes to it ([hazards](../core/hazards.md#address-registers-read-as-data), [j](j.md)). Peano's
  assembler accepts such bundles, and llvm-aie's TableGen reserves nothing against them.
* A blocking write that finds no room waits for as long as nothing is drained. In a loopback that is for ever if the
  reads that would make room are behind it.

## Timing

* `src` and `r28` are read in the issue cycle. `srMS0` can be read 3 cycles after the write.
* Core event 24 (stream stall) is raised in each cycle in which a write waits. Every write, a `.nb` write without room included, raises event 41
  (stream put) once, in its cycle 2: the event counts tries, not words ([events](../core/events.md#events-that-instructions-raise)).
* The port takes one word per cycle while it has room.
* A write gives its word to the port at the end of its issue cycle. A full port stops the core before the next bundle; the cycle counter that
  the write's own bundle reads does not show the wait.
* In a full loopback, the read that makes room has to be at least 6 bundles ahead of the write. At 5 bundles or fewer the core waits for ever, because
  the read takes nothing while the write waits. With room, the write goes out even while such a read waits for its word
  ([when a word goes and when it comes](../core/streams.md#when-a-word-goes-and-when-it-comes)).
* [stream-read](stream-read.md#timing) has the time from a write to a read of the same core.

## Notes

Peano emits `mov ms, src` / `mov.tlast` for `put_ms(value, tlast)` with a constant `tlast`, the `r28` form for a
variable one, and `mov.nb` for `put_ms_nb`; its `success` result is `srMS0`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/stream-write.svg)

### `mov`, `mov.nb`, `mov.nb.tlast`, `mov.tlast` `ms, src`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov ms, $src` | `MOV_st_mMStream_tlast_imm` | `000101xxx src[6:0] 0100` |
| `mov.nb ms, $src` | `MOV_nb_st_mMStream_tlast_imm` | `100101xxx src[6:0] 0100` |
| `mov.tlast ms, $src` | `MOV_tlast` | `001101xxx src[6:0] 0100` |
| `mov.nb.tlast ms, $src` | `MOV_nb_tlast` | `101101xxx src[6:0] 0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7` | 1 |
| `srMS0` | written | always | 3 |

- Events: `stream put`.

### `mov`, `mov.nb` `ms, src, r28`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov ms, $src, r28` | `MOV_st_mMStream_tlast_reg` | `01x101xxx src[6:0] 0100` |
| `mov.nb ms, $src, r28` | `MOV_nb_st_mMStream_tlast_reg` | `11x101xxx src[6:0] 0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7` | 1 |
| `dst` | read | `r28` | 1 |
| `srMS0` | written | always | 3 |

- Events: `stream put`.
- Peano's builtins: `__builtin_aie2p_put_ms`, `__builtin_aie2p_put_ms_nb`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read bus of the address registers](../core/hazards.md#read-bus-of-the-address-registers) | `src` | 1 | in the same bundle |
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `src` | 1 | in the same bundle; 6 cycles before |

<!-- end table -->
