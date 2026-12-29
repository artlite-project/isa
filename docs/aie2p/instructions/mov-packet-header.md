---
title: Write a packet header to the stream
mnemonics: [mov.ph, mov.ph.nb, mov.ph.tlast, mov.ph.nb.tlast]
defs: ["MOV_PH_.*"]
summary: Builds the header word of a packet-switched stream packet from a stream id, a packet type and the core's own position, and sends it.
group: Streams and cascade
control: {r28: "forms with a r28 operand: bit 0 is the header's TLAST"}
status: {srMS0: "1: the port took the word; 0: a .nb write found no room. Written by every write, not sticky"}
api: []
see_also: [stream-write, mov-control-header, stream-read]
---
## Description

`mov.ph ms, id, #type` sends one word: the header that packet-switched routes read. The core fills in its own column and
row and the parity bit. `id` is an `r` register, `type` a 3-bit immediate. `.nb`, `.tlast` and `r28` mean what they mean
for a plain stream write.

In front of a [control packet](../tile/control-packets.md) this word is the stream header, and [mov.cph](mov-control-header.md) makes the word
behind it.

## Operation

    word  = id & 31                  # bits 4:0, stream id
    word |= type << 12               # bits 14:12
    word |= row << 16                # bits 20:16
    word |= column << 21             # bits 27:21
    word |= odd parity << 31         # so that the word has an odd number of ones
    # all other bits (11:5, 15, 30:28) are 0
    send word as mov ms does, with the form's TLAST

`column` and `row` are those of the tile the core runs in, the same numbers that a read of `CORE_ID` returns (row in its low
bits, column from bit 16). This holds on all 32 cores (columns 0 to 7, rows 2 to 5). No larger number occurs, so the widths of the two fields are
those that AM020 gives.

## Corner cases

* Only the low 5 bits of `id` count.
* A header sent without TLAST waits in the port for the next word, as any word does
  ([stream-write](stream-write.md#corner-cases)). Normally that is the first word of the packet's data.
* A full port: the blocking form waits, the `.nb` form drops the header and writes 0 to `srMS0`.

## Timing

As a [plain stream write](stream-write.md#timing): `id` and `r28` are read in the issue cycle, `srMS0` can be read 3 cycles after it, and the write
raises core event 41 (stream put) once, in its cycle 2.

## Notes

The layout is that of the packet header in AM020. Bits 11:5 stay 0 whatever `id` holds: a header that needs them has to be built
in a register, parity included, and sent with `mov ms`. Peano has no intrinsic for `mov.ph` on AIE2P.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-packet-header.svg)

### `mov.ph`, `mov.ph.nb`, `mov.ph.nb.tlast`, `mov.ph.tlast` `ms, id, pcktType`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov.ph ms, $id, #$pcktType` | `MOV_PH_mMStream_tlast_imm` | `000100 pcktType[2:0] id[4:0] xx0100` |
| `mov.ph.nb ms, $id, #$pcktType` | `MOV_PH_nb_mMStream_tlast_imm` | `100100 pcktType[2:0] id[4:0] xx0100` |
| `mov.ph.nb.tlast ms, $id, #$pcktType` | `MOV_PH_nb_tlast` | `101100 pcktType[2:0] id[4:0] xx0100` |
| `mov.ph.tlast ms, $id, #$pcktType` | `MOV_PH_tlast` | `001100 pcktType[2:0] id[4:0] xx0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `pcktType` | read | 0 to 7 | - |
| `srMS0` | written | always | 3 |

- Events: `stream put`.

### `mov.ph`, `mov.ph.nb` `ms, id, pcktType, r28`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov.ph ms, $id, #$pcktType, r28` | `MOV_PH_mMStream_tlast_reg` | `01x100 pcktType[2:0] id[4:0] xx0100` |
| `mov.ph.nb ms, $id, #$pcktType, r28` | `MOV_PH_nb_mMStream_tlast_reg` | `11x100 pcktType[2:0] id[4:0] xx0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `id` | read | `r0`-`r31` | 1 |
| `pcktType` | read | 0 to 7 | - |
| `dst` | read | `r28` | 1 |
| `srMS0` | written | always | 3 |

- Events: `stream put`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| in the same bundle | some forms of `add.nc` | this one |

<!-- end table -->
