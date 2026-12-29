---
title: FIFO fill
mnemonics: [vlda.fill.512, vldb.fill.512]
defs: ["VLD[AB]_FILL_512"]
summary: Loads the next 64-byte line of an unaligned stream into a load FIFO, without taking anything out.
group: Loads and stores through a FIFO
control: {}
status: {}
api: [fifo_ld_fill, fifo_ld_reset]
see_also: [vld-pop, vldb-fillx]
---
## Description

`vlda.fill.512 [p0, lf0, r24]` reads the 64-byte line at `p0 + r24` and puts it into the load FIFO `lf0` (128 bytes), behind the bytes that the FIFO
already holds, if there is room for it. `p0` is the stream's pointer, and the position register `r24` counts the valid bytes in the FIFO. One bit of
the instruction chooses all three registers: these, or `p1`, `lf1` and `r25`. [vld-pop](vld-pop.md) describes them, and [FIFOs](../core/fifos.md)
has what loads and stores of this kind share.

## Operation

    count = the low 8 bits of r, read as -64..191          # the valid bytes in the FIFO
    if 0 <= count <= 64:
        line = mem[(ptr + r) & 0xFFFFF & ~63][0:64]        # all 20 address bits of r take part
        skip = ptr & 63 if r == 0 (all 32 bits) else 0
        for k in skip..63:  position (count - skip + k) mod 256 of the FIFO = line[k], if that position is below 128
        r = (count + 64 - skip) mod 256                    # all 32 bits written
    else:
        zeros at the positions count .. count + 63 (mod 256) that are below 128
        r = count mod 256
    # ptr is not changed

## Corner cases

- A fill with more than 64 bytes in the FIFO, or with a negative count, loads nothing but still writes zeros where the line
  would have gone, and clears the upper 24 bits of `r`.
- `r == 0` marks the start of a stream: the line's bytes below the pointer are dropped. A register with a zero count but
  other bits set does not.
- A fill leaves `srFifo_uf` unchanged.
- `lfe` is not touched.
- A fill has a data path of its own into the FIFO. A load or a move that writes a FIFO register in the same cycle does not give it other data, as two
  of those do to each other ([vld](vld.md#corner-cases)).

## Timing

The pointer is read, and the position register read and written, in cycle 1. The FIFO is read and written in cycle 7. Fills and pops of one FIFO may
follow each other in every cycle, although each needs the FIFO that the one before leaves. The two FIFOs work side by side: `vlda` on one and `vldb`
on the other may share a bundle. The cycles are those of llvm-aie's TableGen.

A fill reads data memory only when it takes the line, with a count of 0..64. Only then can it meet a bank conflict, and only then does it raise
core event 38 (load).

A `vst` or `vmov` of the other stream's FIFO registers 5 or 6 bundles after a `vlda.fill` can corrupt the fill
([vld-pop](vld-pop.md#a-vst-or-vmov-of-the-other-streams-fifo)). Two fills or pops of one FIFO in one bundle both see the FIFO as it was before the
bundle ([FIFOs](../core/fifos.md#two-loads-of-one-bundle-on-one-fifo)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vld-fill.svg)

### `vlda.fill.512`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `vlda.fill.512 [$ptr, $fifo_reg, $pos]` | `VLDA_FILL_512` | `00 ptr[0] xxx101xxxx0010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1, without effect |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`.

### `vldb.fill.512`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `vldb.fill.512 [$ptr, $fifo_reg, $pos]` | `VLDB_FILL_512` | `10 ptr[0] xxx101xxxx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1, without effect |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`.
- Peano's builtins: `__builtin_aie2p_fifo_ld_fill`.

### Conflicts

Of `vlda.fill.512`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): port to the memory | the access | 1 | in the same bundle |
| [Write port of the FIFO registers](../core/hazards.md#write-port-of-the-fifo-registers): `lfl0`, `lfl1`, `lfh0`, `lfh1` | `fifo_reg_out` | 7 | 5 cycles later |
| [Read port of the FIFO registers](../core/hazards.md#read-port-of-the-fifo-registers): `lfl0`, `lfl1`, `lfh0`, `lfh1` | `fifo_reg` | 7 | 6 cycles later |

Of `vldb.fill.512`: none: no port and no unit is shared with another instruction.

<!-- end table -->
