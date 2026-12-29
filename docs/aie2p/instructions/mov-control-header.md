---
title: Write a control packet header to the stream
mnemonics: [mov.cph, mov.cph.nb, mov.cph.tlast, mov.cph.nb.tlast]
defs: ["MOV_CPH_.*"]
summary: Builds the header word of a control packet (register read or write over streams) from an address, a length, an operation and a response id, and sends it.
group: Streams and cascade
control: {r28: "forms with a r28 operand: bit 0 is the header's TLAST"}
status: {srMS0: "1: the port took the word; 0: a .nb write found no room. Written by every write, not sticky"}
api: []
see_also: [stream-write, mov-packet-header, lda-tm, acq]
---
## Description

`mov.cph ms, addr, #nw, #op, id` sends the header word of a control packet, which the control port of a tile (`TileControl` of its stream switch)
executes as accesses of that tile's registers and memories ([control packets](../tile/control-packets.md#the-packet)). `addr` is an `m` register, `id`
an `r` register, `nw` and `op` are 2-bit immediates. The core adds the parity bit; it adds nothing about its own position. `.nb`, `.tlast` and `r28`
mean what they mean for a plain stream write.

A packet is a stream header ([`mov.ph`](mov-packet-header.md)), this word and, for a write, 1 to 4 data words, with TLAST on the last word. Routes of
the stream switches bring it to the port and the response back: a core can talk to the port of its own tile, of its memtile and of its shim. The port
reaches what the core's [processor bus](../tile/registers.md) does not: data memory, program memory, the register file of a running core and
`LOCK_REQUEST`. A read of `LOCK_REQUEST` is a [lock try that does not wait](../core/locks.md#trying-a-lock-without-waiting).

## Operation

    word  = addr & 0xFFFFF           # bits 19:0
    word |= nw << 20                 # bits 21:20
    word |= op << 22                 # bits 23:22
    word |= (id & 31) << 24          # bits 28:24
    word |= odd parity << 31         # so that the word has an odd number of ones, as in the stream header of mov.ph
    # bits 30:29 are 0
    send word as mov ms does, with the form's TLAST

What the port does with the packet covers `nw + 1` words from `addr` on; the address wraps inside its 16-byte line.

| `op` | the port |
|---|---|
| 0 | writes the data words |
| 1 | reads, and responds with the data |
| 2 | writes the data words, and responds with a header alone |
| 3 | reads as `op` 1 if this word has TLAST; with data words it neither writes nor responds |

A [response](../tile/control-packets.md#the-response) is a stream header, whose stream id is `id` and whose packet type is that of the request or 7 after
an error, and then the data.

## Corner cases

* Only the low 5 bits of `id` and the 20 bits of `addr` count.
* `addr` does not come over the read bus of the address registers that `mov`, `st`, stream writes and register jumps share: `mov.cph` in a bundle
  with one of them neither disturbs it nor is disturbed ([j](j.md)).
* A header sent without TLAST waits in the port for the next word ([stream-write](stream-write.md#corner-cases)).
* A full port: the blocking form waits, the `.nb` form drops the header and writes 0 to `srMS0`.
* **A write packet that ends before its last data word leaves the port waiting**: it takes the words of the next packets as its data. Neither a
  core reset nor a new dispatch clears this, a new hardware context does.
* The access is lost when no register is at the address, when a parity is wrong, or when an access to program memory meets an instruction fetch. Words
  beyond the count of a write packet are read as a new packet. The instruction reports none of this: see
  [errors of control packets](../tile/control-packets.md#errors), [faults](../tile/faults.md#control-packets) and
  [program memory](../tile/program-memory.md#control-packets-against-the-fetch).

## Timing

As a [plain stream write](stream-write.md#timing): `addr`, `id` and `r28` are read in the issue cycle, `srMS0` can be read 3 cycles after it, and the
write raises core event 41 (stream put) once, in its cycle 2.

At the port, packets in a row take 5 to 13 cycles each, by target and number of data words
([packets in a row](../tile/control-packets.md#packets-in-a-row)). A [lock try](../core/locks.md#trying-a-lock-without-waiting) on the core's own tile
takes 23 cycles from the first word sent to the answer.

## Notes

`addr` is the address in the tile, `nw` the number of data words minus 1, `op` the operation and `id` the stream id of the response. mlir-aie's trace
utilities (`python/utils/trace`) build the same word in software. With packets to the shim a core can read and write the
[host's memory](../tile/host-memory.md) by itself. Peano has no intrinsic for `mov.cph` on AIE2P.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-control-header.svg)

### `mov.cph`, `mov.cph.nb`, `mov.cph.nb.tlast`, `mov.cph.tlast` `ms, addr, nw, op, id`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov.cph ms, $addr, #$nw, #$op, $id` | `MOV_CPH_mMStream_tlast_imm` | `0000 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |
| `mov.cph.nb ms, $addr, #$nw, #$op, $id` | `MOV_CPH_nb_mMStream_tlast_imm` | `1000 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |
| `mov.cph.nb.tlast ms, $addr, #$nw, #$op, $id` | `MOV_CPH_nb_tlast` | `1010 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |
| `mov.cph.tlast ms, $addr, #$nw, #$op, $id` | `MOV_CPH_tlast` | `0010 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `addr` | read | `m0`-`m7` | 1 |
| `nw` | read | 0 to 3 | - |
| `op` | read | 0 to 3 | - |
| `id` | read | `r0`-`r31` | 1 |
| `srMS0` | written | always | 3 |

- Events: `stream put`.

### `mov.cph`, `mov.cph.nb` `ms, addr, nw, op, id, r28`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `mov.cph ms, $addr, #$nw, #$op, $id, r28` | `MOV_CPH_mMStream_tlast_reg` | `01x0 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |
| `mov.cph.nb ms, $addr, #$nw, #$op, $id, r28` | `MOV_CPH_nb_mMStream_tlast_reg` | `11x0 op[1:0] addr[2:0] id[4:0] nw[1:0] 0100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `addr` | read | `m0`-`m7` | 1 |
| `nw` | read | 0 to 3 | - |
| `op` | read | 0 to 3 | - |
| `id` | read | `r0`-`r31` | 1 |
| `dst` | read | `r28` | 1 |
| `srMS0` | written | always | 3 |

- Events: `stream put`.

### Conflicts

Of `mov.cph.nb.tlast`, `mov.cph.tlast` and the forms `MOV_CPH_mMStream_tlast_imm`, `MOV_CPH_nb_mMStream_tlast_imm` of `mov.cph`, `mov.cph.nb`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| in the same bundle | some forms of `add.nc` | both |

Of the forms `MOV_CPH_mMStream_tlast_reg`, `MOV_CPH_nb_mMStream_tlast_reg` of `mov.cph`, `mov.cph.nb`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` | the other |
| in the same bundle | some forms of `add.nc` | this one |

<!-- end table -->
