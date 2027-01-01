---
title: Tile register store
mnemonics: [st.tm, st.tm.2d, st.tm.3d]
defs: ["ST_TM_.*"]
summary: Writes a 32-bit register of the core's own tile over the processor bus.
group: Scalar loads and stores
control: {}
status: {}
api: ["write_tm", "__builtin_aie2p_write_tm"]
see_also: [lda-tm, mov-control-header]
---
## Description

`st.tm` writes a general register through the processor bus of the core to a memory-mapped register of its own tile. It has the
address forms of [`lda.tm`](lda-tm.md). What the bus reaches is described with [the processor bus](../tile/registers.md#the-processor-bus).

The bus is off in a new hardware context, and a core reset keeps its state; bit 0 of `Core_Processor_Bus` (0x32038) enables it. The host sets this
bit: `st.tm` cannot switch the bus on, because it needs the bus itself.

## Operation

    address = (ptr + offset) mod 2**20        # offset: the immediate or dj; 0 in the post-modify, 2D and 3D forms
    the tile register at offset address - 0x80000 = s      # all 20 bits are decoded; the address has to be a multiple of 4
    if post-modify: ptr and dc step as for st

## Control and status

No flag of the core is written. Every form raises the core event of a store (39).

## Corner cases

- With the bus off the core stops at the instruction and the register keeps its value. When the host switches the bus on, the write is made and the
  core goes on; a core reset ends the wait too.
- An access that no register answers writes nothing, sets the SLVERR bit (bit 2) of `Core_Processor_Bus` and raises event 72: pointers below 0x80000
  (a pointer into data memory among them), unaligned ones and offsets in a 16-byte line without a register. It is a harmless bus error. The bus does
  not reach data memory, program memory, the core's register file or `LOCK_REQUEST`; lock values (0x1F000 + 16 i) can be read and written.
- [Privileged registers](../tile/registers.md#privileged-registers) ignore every write without an error, an event or a flag, from the core, from
  control packets and from a transaction of the host: `Memory_Control` (0x16010, 0x36070) and `Module_Clock_Control` (0x60000).
  `Module_Reset_Control` (0x60010) gives no error either; only 0, the value that it has, was written to it. `Tile_Control` (0x60020, isolation)
  takes writes.

- **Beside an `lda.tm` in one bundle, both use the OR of the two addresses** ([the rule](lda-tm.md#corner-cases)).
- **A store that writes late is sent to the address of the `st.tm`.** This happens to a `vst.push` or `vst.flush` 1 bundle before the `st.tm`, a
  `vst.srs` 2 before, a `vst.push.conv` or `vst.flush.conv` 3 before and an `st.s8` or `st.s16` 6 before. The register gets its value as always, but the store
  writes at the address of the `st.tm`, read as an address of data memory, which can be in the memory of a neighbour: a vector store its data, a byte or halfword
  store the whole word of the `st.tm` ([the rule](../core/memory.md#a-late-store-and-an-sttm-or-a-vmov-to-mcd)).

## Timing

The source is read in cycle 1. An `lda.tm` one bundle later reads the new value, one in the same bundle the old one. One store per
cycle is sustained and the core never stalls, also at an address that no register answers.

The register is written once the next bundle is issued. In the last bundle before the core stops at an `acq` or a link, the `st.tm` waits with the core. It
cannot start what the core waits for then: put it a bundle earlier ([the last bundle for each wait](../core/streams.md#loads-and-stores-during-a-wait)).

## Notes

- A core can rewrite its own stream switch, buffer descriptors and DMA queues over the bus
  ([a core and its own tile](../tile/registers.md#a-core-and-its-own-tile)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/st-tm.svg)

### `st.tm.2d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm.2d $src, [$ptr], $mod` | `ST_TM_2D` | `ptr[2:0] mod[2:0] 100 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Events: `store`.

### `st.tm.3d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm.3d $src, [$ptr], $mod` | `ST_TM_3D` | `ptr[2:0] x mod[1:0] 110 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Events: `store`.

### `st.tm` `src, [ptr, dj]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm $src, [$ptr, $dj]` | `ST_TM_idx` | `ptr[2:0] dj[2:0] 000 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Events: `store`.

### `st.tm` `src, [ptr, imm]`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm $src, [$ptr, #$imm]` | `ST_TM_idx_imm` | `ptr[2:0] imm[3:0] 01 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -32 to 28, multiples of 4 | - |

- Events: `store`.
- Peano's builtins: `__builtin_aie2p_write_tm`.

### `st.tm` `src, [ptr], mod`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm $src, [$ptr], $mod` | `ST_TM_pstm_nrm` | `ptr[2:0] mod[2:0] 010 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Events: `store`.

### `st.tm` `src, [ptr], imm`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `st.tm $src, [$ptr], #$imm` | `ST_TM_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 src[4:0] 111101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `src` | read | `r0`-`r31` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -32 to 28, multiples of 4 | - |

- Events: `store`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `src` | 1 | in the same bundle; 6 cycles before |
| [Address lines of the tile registers](../core/hazards.md#address-lines-of-the-tile-registers) | the address | 1 | in the same bundle |
| [Store pipeline](../core/hazards.md#store-pipeline): address of the write | its address | 5 | 1 to 3, 6 cycles before |

<!-- end table -->
