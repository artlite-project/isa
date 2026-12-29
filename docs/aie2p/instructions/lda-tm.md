---
title: Tile register load
mnemonics: [lda.tm, lda.tm.2d, lda.tm.3d]
defs: ["LDA_TM_.*"]
summary: Loads a 32-bit register of the core's own tile over the processor bus.
group: Scalar loads and stores
control: {}
status: {}
api: ["read_tm", "__builtin_aie2p_read_tm"]
see_also: [st-tm, mov-cntr, mov-control-header]
---
## Description

`lda.tm` reads a 32-bit word into a general register through the processor bus of the core, the path by which a program
reaches the memory-mapped registers of its own tile. It has the address forms of a scalar load: a pointer with a
register or immediate offset, post-increment by a register or an immediate, and the 2D and 3D forms (`lda.tm.2d`,
`lda.tm.3d`). What the bus reaches is described with [the processor bus](../tile/registers.md#the-processor-bus).

The bus is off in a new hardware context, and a core reset keeps its state; bit 0 of `Core_Processor_Bus` (0x32038) enables it. The host sets this
bit: `st.tm` cannot switch the bus on, because it needs the bus itself.

## Operation

    address = (ptr + offset) mod 2**20        # offset: the immediate or dj; 0 in the post-modify, 2D and 3D forms
    d = the tile register at offset address - 0x80000, or 0 if no register answers there    # all 20 bits are decoded
    if post-modify: ptr and dc step as for lda

The address has to be a multiple of 4. `read_tm(reg)` of Peano's headers adds 0x80000 to the register's offset in the tile's address map
(`Timer_Low`: 0x340F8, so 0xB40F8).

## Control and status

No flag of the core is written. Every form raises the core event of a load (38), once, also when no register answers; event 72 then follows two
cycles later.

## Corner cases

- With the bus off the core stops at the instruction. The bundles before it complete. When the host switches the bus on, the access is made and the
  core goes on; a core reset ends the wait too.
- An access that no register answers returns 0, sets bit 2 of `Core_Processor_Bus` (`SLVERR_On_Access`: sticky, write 1 to clear; writing 5 clears
  it and keeps the bus on) and raises core event 72 (`PROCESSOR_BUS_ERROR`). The core goes on. This holds for addresses below 0x80000, for addresses
  that are no multiple of 4 and for offsets in a 16-byte line without a register. A pointer into data memory (0x40000 to 0x7FFFF) is one of them: a
  harmless bus error.
- Registers are decoded by the 16-byte line: the unused words of a line that holds a register read 0 without an error (178 words of a core tile).
- The bus does not reach data memory, program memory, the core's register file or `LOCK_REQUEST`; lock values (0x1F000 + 16 i) can be read and
  written ([areas of a core tile](../tile/registers.md#the-areas-of-a-core-tile)).
- No access of a core hangs the NPU. The host's reads of addresses that no register answers can
  ([host accesses](../tile/host-access.md#which-addresses-get-a-bus-error)).
- Beside an `st.tm` to the same register, the load returns the old value.

## Timing

The result is there after 7 cycles, as for `lda`, and it uses the [write port](../core/hazards.md#write-ports) of the loads. One access per cycle is
sustained, also beside loads and stores of the data memory, and an address that no register answers takes the same time. The register is read 2 cycles
after a [`mov l, cntr`](mov-cntr.md) of the same bundle reads the cycle counter. `lda.tm` of `Timer_Low` therefore returns `cntr` + 2, and one more
for every cycle that the core waits between this bundle and the next.

Only one thing stalls it, a register read of the host in the same tile. While the host polls a register of the tile, 1 or 2 of 100 `lda.tm` of its
core wait 1 or 2 cycles, and the core with them. The cores of other tiles do not wait.

## Notes

- A core can rewrite its own stream switch, buffer descriptors and DMA queues over the bus
  ([a core and its own tile](../tile/registers.md#a-core-and-its-own-tile)).
- `lda.tm` and `st.tm` share the bus's address lines (the unit `TM_AD` in Peano's target description). A bundle with both was
  tried with one address only. Two different ones might reach a third register.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/lda-tm.svg)

### `lda.tm.2d`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm.2d $dst, [$ptr], $mod` | `LDA_TM_2D` | `ptr[2:0] mod[2:0] 100 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Events: `load`.

### `lda.tm.3d`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm.3d $dst, [$ptr], $mod` | `LDA_TM_3D` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Events: `load`.

### `lda.tm` `dst, [ptr, dj]`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm $dst, [$ptr, $dj]` | `LDA_TM_idx` | `ptr[2:0] dj[2:0] 000 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `dj` | read | `dj0`-`dj7` | 1 |

- Events: `load`.

### `lda.tm` `dst, [ptr, imm]`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm $dst, [$ptr, #$imm]` | `LDA_TM_idx_imm` | `ptr[2:0] imm[3:0] 01 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -32 to 28, multiples of 4 | - |

- Events: `load`.
- Peano's builtins: `__builtin_aie2p_read_tm`.

### `lda.tm` `dst, [ptr], mod`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm $dst, [$ptr], $mod` | `LDA_TM_pstm_nrm` | `ptr[2:0] mod[2:0] 010 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

- Events: `load`.

### `lda.tm` `dst, [ptr], imm`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `lda.tm $dst, [$ptr], #$imm` | `LDA_TM_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11 dst[4:0] 100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -32 to 28, multiples of 4 | - |

- Events: `load`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `st.tm*` | the other |
| 3 cycles later | `inv`, `invsqrt`, `sqrt` | this one |
| 5 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 6 cycles later | `mova` | this one |

<!-- end table -->
