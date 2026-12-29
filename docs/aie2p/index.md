---
title: The AIE2P instruction set
summary: "What this reference of the AIE2P core and its tile covers, how it is organised, how to look something up, and where its data is."
---

AIE2P is the vector core of the NPU in AMD's Ryzen AI processors. This is a reference of its instruction set and of what a program on it meets: the
pipeline, the data memory, locks, streams, and the registers, DMA, events and faults of its tile. It is meant for people who write kernels, compilers,
simulators and debuggers.

What the pages state was measured on the hardware unless the text says otherwise. The names, the assembly and the encodings of the instructions are
those of llvm-aie (Peano), the LLVM compiler for these cores. Where llvm-aie, AMD's manuals or other sources say something else than the hardware does,
[differences](differences.md) lists it.

The measurements were made on one chip, the NPU of a Strix Halo processor (Ryzen AI Max+ 395). Strix Point and Krackan have
the same generation of the core and were not tested; one [multiplier mode](instructions/vmul.md#modes-that-no-intrinsic-uses) is known to differ on
Krackan. [Coverage](coverage.md) says for each topic how it was tested and what was not measured.

## How it is organised

| part | pages |
|---|---|
| Basics | [notation](notation.md), [registers](registers.md), [operand classes](operands.md), [bundles](bundles.md), [builtins](builtins.md), [differences](differences.md), [coverage](coverage.md) |
| The core | [timing](core/timing.md), [hazards](core/hazards.md), [memory](core/memory.md), [control flow](core/control-flow.md), [locks](core/locks.md), [streams and cascade](core/streams.md), [FIFOs](core/fifos.md), [arithmetic](core/arithmetic.md), [events](core/events.md), [undocumented instructions](core/undocumented.md) |
| The tile | [registers](tile/registers.md), [control packets](tile/control-packets.md), [DMA](tile/dma.md), [events](tile/events.md), [trace](tile/trace.md), [program memory](tile/program-memory.md), [host memory](tile/host-memory.md), [faults](tile/faults.md), [host access](tile/host-access.md) |
| Maps of the tiles | registers of the [core module](tile/registers-core.md), [memory module](tile/registers-memory.md), [memtile](tile/registers-memtile.md), [shim](tile/registers-shim.md) and [NoC module](tile/registers-noc.md); events of the [core module](tile/events-core.md), [memory module](tile/events-memory.md), [memtile](tile/events-memtile.md) and [shim](tile/events-shim.md) |
| Instructions | [by group and mnemonic](instructions/index.md), [all forms in one table](instructions/list.md) |

An instruction page covers the forms of one operation: what it computes, the control and status registers it uses, corner cases, timing, and for
every form the encoding, the operands with their cycles and the conflicts with other instructions. What spans several instructions is on the pages of
the core and the tile. Read [notation](notation.md) first: all cycle numbers count the issue of an instruction as its cycle 1.

## How to look something up

| you have | look in |
|---|---|
| a mnemonic | [instructions by group](instructions/index.md), or [all forms](instructions/list.md) |
| a builtin of Peano | [builtins](builtins.md) |
| the bytes of a bundle | [bundles](bundles.md) for the format and its slots, then the encodings in [all forms](instructions/list.md) |
| a register of the assembly, or a control or status register | [registers](registers.md); each instruction page lists the control and status registers it uses |
| an address in a tile, or the name of a register there | the register maps above; [tile registers](tile/registers.md) for who can reach what |
| which event an instruction raises | [core events](core/events.md#events-that-instructions-raise) |
| the number or name of an event | the event maps above; [tile events](tile/events.md) for what an event can do |
| two instructions that disturb each other | [hazards](core/hazards.md), and the last section of each instruction page |
| a wrong value | [timing](core/timing.md), [hazards](core/hazards.md), [order of loads and stores](core/memory.md#order-of-loads-and-stores) |
| a value or a time that differs from run to run | [state that no instruction names](registers.md#state-that-no-instruction-names), [the order of the slots at a bank](core/memory.md#the-order-of-the-cores-slots-at-a-bank), [what stays in a stream](core/streams.md#what-stays-in-a-link) |
| a hang or an error event | [what makes a dispatch hang](tile/faults.md#what-makes-a-dispatch-hang), [faults and their flags](tile/faults.md#faults-and-their-flags), [a core that waits at a lock](core/locks.md#finding-why-a-core-hangs-at-a-lock) |
| what another source says differently | [differences](differences.md) |

## The data

The tables of the instruction pages and the maps come from JSON files in `data/aie2p/`, which a program can read directly. Their fields are described in
[data/README.md](https://github.com/artlite-project/isa/blob/main/data/README.md).

| file | content |
|---|---|
| [`instructions.json`](../../data/aie2p/instructions.json) | every instruction form: mnemonic, assembly, slot, encoding, operands with their cycles, events |
| [`classes.json`](../../data/aie2p/classes.json) | what each operand class allows: registers with their codes, or a range of immediates |
| [`bundles.json`](../../data/aie2p/bundles.json) | the bundle formats, and the bit patterns that select them |
| [`hazards.json`](../../data/aie2p/hazards.json) | which instruction forms conflict: at what distance, whose result is wrong, whether llvm-aie keeps them apart |
| [`instruction_tests.json`](../../data/aie2p/instruction_tests.json) | for every instruction form, how many states were tested on the hardware and with what |
| [`builtins.json`](../../data/aie2p/builtins.json) | Peano's builtins: signature, and the instructions a call compiles to |
| [`registers.json`](../../data/aie2p/registers.json) | the core's registers: assembly name, width, what a reset and a new context leave |
| [`multiplier_modes.json`](../../data/aie2p/multiplier_modes.json) | the modes of the multiplier: which elements of the operands each product and each accumulator lane take |
| [`shuffle_modes.json`](../../data/aie2p/shuffle_modes.json) | the modes of `vshuffle`, for lanes and for exponents |
| [`function_tables.json`](../../data/aie2p/function_tables.json) | the tables behind `inv`, `sqrt` and `invsqrt` |
| [`tile_registers.json`](../../data/aie2p/tile_registers.json) | the registers of the core, memory and shim tiles: module, name, offset, width, fields |
| [`tile_events.json`](../../data/aie2p/tile_events.json) | the numbers and names of the events of each module |
| [`sources.json`](../../data/aie2p/sources.json) | the versions of the other sources |

## Licence

The text is under CC BY 4.0. The data and the code are under Apache-2.0 WITH LLVM-exception.
