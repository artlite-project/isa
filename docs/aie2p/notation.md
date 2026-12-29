---
title: Notation
summary: "The words and symbols that the pages use: slots, cycles, functions in the pseudocode, sources."
---

The pages use the words and symbols below without explaining them.

## The machine

The *core* is a processor with vector units and its own program memory. It sits in a *tile* with 64 KB of data memory, locks and a DMA. The core issues
one *bundle* per cycle: a group of instructions, at most one per *slot*:

| slot | what runs in it |
|---|---|
| `lda` | loads through the first load port, stores of bytes and halfwords (they read the word first), pointer arithmetic, small constants (`mova`), stream and cascade reads |
| `ldb` | loads through the second load port, table lookups (`vldb.4x`), `vunpack`, pointer arithmetic |
| `st` | all other stores, conversions that narrow (`vsrs`, `vpack`, `vconv` to a smaller format), `vfloor` (bf16 to 32-bit integers), stream and cascade writes, moves into address registers (`movs`), pointer arithmetic |
| `alu` | scalar arithmetic and multiplication, `inv`, `sqrt`, `invsqrt`, jumps through a register, `ret`, `jnzd`, locks, `done`, `event`, writes of control registers (`movx`) |
| `mv` | register moves, permutes, vector add and compare, conversions that widen (`vups`, `vconv.fp32.bf16`), `vexp2`, `vtanh` |
| `vec` | the multiplier and the accumulators |
| `lng` | instructions with a long constant (`movxm`, `j`, `jl`, `jz`, `jnz`, `paddxm`), in place of `alu` and `mv` |

A bundle has 2 to 16 bytes; the [formats](bundles.md#formats) list which slots fit together at which length.

The array of the NPU is a grid of tiles, 8 columns by 6 rows. A column has, from row 0 up, a *shim*, whose DMA reaches the host's memory, a *memtile*
with memory and a DMA but no core, and four *core tiles*. The *stream switch* of each tile connects the DMA channels and the core of the tile and the
switches of the tiles beside it. The *neighbours* of a core are the core tiles whose data memory and locks it can use.

| word | meaning |
|---|---|
| *part-word store* | `st.s8` or `st.s16`: it reads a 32-bit word, changes a byte or a halfword of it and writes the word back |
| *mask register*, *FIFO register* | [`q0` to `q3`](registers.md) and [`lf0`, `lf1`, `lfe`, `sf`](core/fifos.md) |
| *firmware* | the program of the NPU's own processor. It carries out what the host asks for |
| *driver* | `amdxdna`, the kernel's driver of the NPU, in the version of the xdna-driver repository |
| *hardware context* | the use of the array by one program of the host. A new one starts with a state that [registers](registers.md#what-a-program-finds) lists |
| *dispatch* | one job that the host hands to the NPU: the cores' programs run until the host is told that the job has ended |
| *transaction* | a list of register writes, polls and other operations that the firmware runs as part of a dispatch |
| *core reset* | the reset bit of `Core_Control`, with which the host starts [another program](core/control-flow.md#start-stop-and-reset) in the same context |

## Definitions

A *definition* (or *form*) is one entry of the instruction tables: one mnemonic with one encoding and one set of operand classes (`VADD_8`). The core
has 901 of them: the 880 of llvm-aie's TableGen and [21 that it does not have](core/undocumented.md#the-21-instructions). In 395 definitions some bits of
the encoding are `x`: TableGen calls them don't-care, and their value [changes nothing](core/undocumented.md#dont-care-bits).

## Time

Nothing waits for a result. The cycle in which an instruction issues is its cycle 1. For an instruction that issues at time `t`:

- an operand of cycle `u` is read at time `t + u - 1`;
- a result of cycle `c` is there for reads from time `t + c` on. A read before that gets the old value.

The *latency* from a result of cycle `c` to an operand of cycle `u` is `c - u + 1`: the reader has to issue at least so many bundles after the writer. For
example, a load has its result in cycle 7, so an `add`, which reads its sources in cycle 1, can use it from 7 bundles after the load on.

![A load of r0 lands at the end of its cycle 7: a reader 6 bundles behind it gets the old value, one 7 bundles behind it the new one](figures/timing-latency.svg)

*Forwarding* gives a result one cycle earlier, between instructions of one kind only: a vector result of an mv-slot instruction reaches the
vector sources of mv-slot instructions, and an accumulator written by an integer instruction of the vec slot reaches the accumulator
inputs of that slot. The pages name the exceptions.

A *stall* stops the core. While it lasts, no bundle issues and no result lands in a register, so distances counted in bundles stay the same. Loads and
stores that are on their way to memory still arrive there in some stalls ([stalls](core/timing.md#stalls)).

Cycle counts are cycles of the core, also in measurements of the tile around it. [Timing](core/timing.md) describes the pipeline.

## Addresses

Addresses of data memory are those that the core's pointers hold. A register of the tile is given by its offset in the
[tile's address map](tile/registers-core.md), as in `Core_Status` (0x32004).

## Functions in the pseudocode

| | |
|---|---|
| `u32(x)`, `s32(x)` | the low 32 bits of `x`, read as unsigned or as two's complement |
| `signed(x, n)`, `unsigned(x, n)`, `sext(x)` | the same for `n` bits, or for the width that the text gives |
| `x mod 2**20` | pointers, sizes, program addresses and the counters `dc` of 2D and 3D addressing have 20 bits and wrap (the loop count `lc` has 32 bits) |
| `mem[a : b]` | the bytes from address `a` up to and without `b`, least significant byte first |
| `x[i]` | lane `i` of a vector, lane 0 in the least significant bits |

## Sources

What the pages state is measured, unless they say otherwise. They name these other sources:

| name | what it is |
|---|---|
| *AM027* | AMD's architecture manual of AIE-ML v2, the generation after this core and close to it |
| *AM029* | the register reference of AIE-ML v2 |
| *UG1079* | AMD's AI Engine kernel and graph programming guide |
| *AM020*, *AM025* | the architecture manual and the register reference of AIE-ML, the generation before |
| *Peano*, *llvm-aie* | the LLVM compiler for these cores |
| *TableGen*, *instruction tables* | the machine description of llvm-aie (`llvm/lib/Target/AIE/aie2p/`) |
| *AIE API* | the C++ library of `aie::` functions |
| *intrinsics* | the functions of Peano's headers (`aie2pintrin.h`) |
| *mlir-aie* | the compiler and the libraries that build designs for the whole array |
