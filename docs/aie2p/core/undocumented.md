---
title: Undocumented instructions and encodings
summary: "The 21 instructions that llvm-aie does not have, and what undefined opcodes, register codes and bundle formats do. Nothing here is safe to rely on."
---

**No other source documents what this page describes, so do not rely on it.** llvm-aie's tables, AMD's manuals and Peano's headers do not name these
instructions and codes, no compiler emits them and no assembler has names for them. Nobody promises that they behave this way. The page says what they do
on the one chip that was measured ([coverage](../coverage.md#chips)). Another chip or a later revision can do something else, or give an unused code a
meaning.

It is meant for those who have to know what a stray word does: writers of simulators, disassemblers and debuggers.

## The 21 instructions

The core executes 901 instruction [definitions](../notation.md#definitions): the 880 of llvm-aie's tables and 21 more. The names of the 21 are made up for
this documentation. In the [data](../index.md#the-data) they have the mark `"hidden": true`.

| instructions | definitions | slot | what they do | page |
|---|---|---|---|---|
| `vsel.sz3` | 1 | `mv` | copies the first source | [vsel](../instructions/vsel.md) |
| `vaddsub.sz3` | 1 | `mv` | adds 16-bit lanes; no selector | [vaddsub](../instructions/vaddsub.md) |
| `vsub_lt.sz3`, `vsub_ge.sz3` | 4 | `mv` | subtract 16-bit lanes; no mask | [vsub_lt](../instructions/vsub-lt.md) |
| `vmax_lt.sz3`, `vmin_ge.sz3` | 4 | `mv` | take each byte from the first or the second source; no mask | [vmax](../instructions/vmax.md) |
| `vmaxdiff_lt.sz3` | 2 | `mv` | gives each byte of the difference of 16-bit lanes, or 0; no mask | [vmaxdiff](../instructions/vmaxdiff.md) |
| `vabs_gtz.sz3` | 2 | `mv` | keeps each byte or takes that of the negated 16-bit lane; no mask | [vabs](../instructions/vabs.md) |
| `vneg_gtz.sz3` | 1 | `mv` | negates 16-bit lanes; no mask | [vneg](../instructions/vneg.md) |
| `vbneg_ltz.sz3` | 1 | `mv` | inverts all bits; no mask | [vbneg](../instructions/vbneg.md) |
| `vmov.bus` | 3 | `mv` | reads a [value left in the data path](#values-left-in-the-data-path) | [vmov](../instructions/vmov.md) |
| `vmov.zero` | 1 | `mv` | writes 0 | [vmov](../instructions/vmov.md) |
| `vconv.bfp16ebs16.last` | 1 | `st` | reads the last result of the block-float converter | [vconv.bfp16ebs16.ebs8](../instructions/vconv-bfp16ebs16-ebs8.md) |

The first eight rows, 16 definitions, have one cause: the [size code 3](#size-code-3-of-the-vector-add-and-compare-unit) of the vector add and compare
unit. The last three rows, 5 definitions, are source codes of `vmov` (its `x` form, which moves 512 bits) and of `vconv.bfp16ebs16.ebs8` that select no register. Four of them
read a [value left in the data path](#values-left-in-the-data-path); `vmov.zero` reads 0.

## Size code 3 of the vector add and compare unit

The lane size field of this unit has two bits: 0 means 32, 1 means 16 and 2 means 8 bits. No source defines the code 3. Where it does something, it is an
integer operation:

- Sums, differences and negations have 16-bit lanes: no carry passes from one halfword to the next.
- `vmax_lt`, `vmin_ge`, `vmaxdiff_lt` and `vabs_gtz` choose for each byte and not for each lane. In every 32-bit word, a constant 0 chooses byte 0 (the
  condition counts as false), the 16-bit comparison of the low halfword byte 1, and the 32-bit comparison of the word bytes 2 and 3.
- No comparison mask is written.
- `vsel` and `vaddsub` ignore their selector.
- `vsub_lt.sz3` and `vsub_ge.sz3` do not depend on `vaddSign0` and `vaddSign1`: the comparison that these control reaches neither the result nor a mask.
- In `vadd`, `vsub`, `vlt`, `vge` and `veqz`, code 3 does nothing: no register changes.

![vmax_lt.sz3 on the words a = 0x00050001 and b = 0x00040203. The 32-bit comparison a < b is false and chooses bytes 3 and 2 from a. The 16-bit comparison of the low halfwords is true and chooses byte 1 from b. Byte 0 always comes from a. The result is 0x00050201.](../figures/undocumented-size-code-3.svg)

This looks like a decoder with one output for each size, of which code 3 sets none. That is an interpretation. No use for these forms is known.

## Values left in the data path

Two source fields accept codes that select no register. Most of these codes read what an earlier instruction left in the data path.

| source code | form | what is read |
|---|---|---|
| 40, 42, 44, 46, 48, 49, 50, 52, 53, 54, 56, 57, 58, 60, 61, 62 of `vmov`'s `x` form | `vmov.bus` | the 512-bit read bus of the `mv` slot's first vector source |
| 59, 63 of the same field | `vmov.zero` | 0; the read also leaves 0 on that bus |
| 12 to 15 of `vconv.bfp16ebs16.ebs8`'s source | `vconv.bfp16ebs16.last` | the result of the last block floating point conversion |

- **The bus** holds what the `mv` slot read last, mostly the first vector source of an earlier instruction. 166 instruction forms drive it, and not all
  of them with their source: `vbcst` puts the repeated scalar on it, `veqz` a 0. [vmov](../instructions/vmov.md#the-vector-read-bus) says what each kind leaves there.
- **The converter's result** is that of the last of the six instructions that use the converter: the `vconv.bfp16*` instructions and the pushes with such a
  conversion. It is not converted again: after `vconv.bfp16ebs8.fp32`, `vconv.bfp16ebs16.last` returns the `ebs8` result as it is. No flag is raised.
- A new value can be read from the next bundle on. It was still there after 59 bundles, the longest distance tried.
- No other instruction, in any slot, changes the two values.
- A core reset clears neither. In a new hardware context they hold random bits ([registers](../registers.md#state-that-no-instruction-names)).

So these codes give a free copy of an operand or a result that no register holds any more. A program that reads one of the two values before an instruction
has set it gets a value that nothing defines.

## Undefined register codes

A register field has more codes than its class has registers. What a word with such a code does depends on the kind of the operand.

| operand | what happens |
|---|---|
| vector or accumulator, source or destination, in the `mv`, `vec`, `st`, `lda` and `ldb` slots: the codes after the last register, which would be `x12`-`x15`, `y6`-`y7`, `w24`-`w31`, `bm20`-`bm31`, `cm10`-`cm15`, `dm5`-`dm7` and `ex12`-`ex15` | the instruction does not execute. The code is part of the decoder's match: the word is a NOP, not a read of zero, and a load with such a destination does not move its pointer. Exceptions: both register fields of `vmov`'s `x` form, and the source of `vconv.bfp16ebs16.ebs8` ([above](#values-left-in-the-data-path)) |
| FIFO register of `vlda` and `vst`, code 7 | the instruction runs and moves its pointer and counters; the load writes no register, the store writes 64 zero bytes. The `sp`-relative form was not tried |
| scalar source | reads 0, except in the source field of the scalar `st` |
| scalar destination | that result is dropped, and the rest of the instruction happens (the write of `srCarry`, the post-modification of a pointer), except in the destination of the scalar loads |

In these fields some undefined codes are second names of real registers:

| field | codes | meaning |
|---|---|---|
| source of the scalar [st](../instructions/st-scalar.md) (7 bits) | 11, 27, 43, 59, 75, 91, 107, 123 | read `p0` to `p7`, in this order |
| the same | the other undefined codes | read 0 |
| destination of the scalar [lda](../instructions/lda-scalar.md), [lda.2d](../instructions/lda-2d.md) and [lda.3d](../instructions/lda-3d.md) (7 bits) | the same | write `p0` to `p7` |
| the same | 15, 23, 31 and every eighth up to 127 | write `lr` |
| the same | the other undefined codes | write no register |
| [vmov](../instructions/vmov.md)'s `x` form (6 bits), source and destination | 7, 15, 23, 31, 39, 47, 55 | `lfh0`, `lfl0`, `lfe`, `sfl`, `lfh1`, `lfl1`, `sfh` |
| the same, destination | 40, 42, 44, 46, 48 to 50, 52 to 54, 56 to 63 | the instruction executes and writes no register; its source goes on the read bus, as that of any `vmov` |

## Undefined instruction words

A slot's word that matches none of the 901 definitions is a NOP. No such word was found to do anything.

- In the `alu`, `lda`, `ldb`, `st`, `mv` and `vec` slots every undefined word was run, 20 times each: 20 million words, between 1% (`alu`) and 31%
  (`ldb`) of a slot's words.
- In the `lng` slot 25% of the words are undefined: all those with 3 or 5 in the low 3 bits, 2^40 words. Only 4.3 billion of them were run, random ones
  (0.39% of all) and all with at most 5 of the other bits set or at most 5 clear. **So for `lng` the statement is statistical.** An unknown definition with
  13 free bits or more would have shown; one with fewer could be missed. Every undefined `lng` word is one bit away from a defined one, so nearness to a
  definition does not narrow the search.

[Coverage](../coverage.md#encodings-and-undefined-words) has the counts for each slot and says how the words were run.

## Don't-care bits

395 instruction definitions of llvm-aie have bits that its tables call don't-care. The encodings of these pages show them as `x`. Random values in these
bits change nothing in any of the 395. An assembler writes 0.

## Undefined bundle formats

Some patterns of a bundle's format bits match no format of llvm-aie. The decoder looks at only a few bits, so such a word does one of two things
([the bits the decoder looks at](../bundles.md#which-bits-the-decoder-looks-at)):

- It executes as the documented format of its length from which it differs only in ignored bits. There is no new set of slots and no new place of a slot.
- Nothing in it executes, and it takes **16 bytes, whatever length its lowest bits give**. The program then goes on in the middle of what an assembler
  took for the following bundles.

No bundle word traps or hangs the core because of its format.

## What these tests cannot see

- The tests compare registers, data memory, locks and the core's events. They cannot see an effect that leaves no trace there, such as a value that stays
  in the data path until a later instruction reads it, or an effect on power. The two values [above](#values-left-in-the-data-path) are of this kind.
- Once, the core's events after a batch of undefined words differed from the expected ones. The same words ran 12 more times without a difference, so the
  cause is unknown.
- The five forms with a source code that selects no register (`vmov.bus`, `vmov.zero`, `vconv.bfp16ebs16.last`) were tested after random instructions, but
  not in pairs with every other instruction for [conflicts](hazards.md).
