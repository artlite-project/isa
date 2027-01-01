---
title: Coverage
summary: "Which chip was measured, how things were tested, how many tests each topic has on which inputs, what differs, and what was not measured."
---

## Chips

Everything in this documentation was measured on one machine, a Strix Halo (Ryzen AI Max+ 395), of one stepping. This holds for the core and for
the tile around it (registers, control port, program memory banks, events). Strix Point and Krackan, which also have an AIE2P core, were not tested.
One difference is known from a report: the multiplier's mode `0,0,0` gives
[other results on Krackan](instructions/vmul.md#modes-that-no-intrinsic-uses).

Results from other chips are welcome. The `check` command of [art-tools](https://github.com/artlite-project/art-tools) compares the NPU of the
machine that it runs on with this documentation: `art-tools check --json report.json` writes a report that can be attached to an issue there, and
`--quick` runs fewer tests of each kind. Some of its parts read registers of tiles through the driver, which needs the module of
[xdna-driver](https://github.com/amd/xdna-driver).

The reports so far, with the clock of the array and the number of parts by their result. A *part* is a group of tests for one statement; speeds have no
expected value.

<!-- table: chips -->

| chip | firmware | driver | clock | tests | equal | speeds | different | skipped | failed |
|---|---|---|---|---|---|---|---|---|---|
| NPU Strix Halo | 1.1.2.65 | 0.19.0 | 1810 MHz | 56,584,572,308 | 546 | 5 | 0 | 0 | 0 |

<!-- end table -->

On this chip, everything that is compared below is equal, bit for bit and cycle for cycle, except for the few cases that the tables name. What was not
tested, or could not be tested completely, is listed at the end under [Not measured](#not-measured).

## How things were tested

- **Whole states.** A test is the whole state of a core before and after a piece of code: all registers, the control and status registers and
  832 bytes of data memory. A side effect that nobody expects shows as a difference.
- **A second implementation.** What the NPU gives is compared bit for bit with a software implementation of the core that was written from the
  measured rules. It has one function for each instruction definition, in exact integer arithmetic, and a cycle-level pipeline that knows only the
  measured tables. In the tables below, *differences* counts the results on which the NPU and this implementation disagree.
- **Random and directed inputs.** Random states, with values drawn to reach corner cases, come first. Directed tests at the limits follow, and
  exhaustive runs where the input space is small enough.
- **Cycles.** Each operand of each definition was run against a reader or a writer at every distance, which shows the cycle in which the value is
  taken or appears. Where random states cannot tell the old value from the new one, states were chosen that can.
- **Between instructions.** Pairs of instructions ran at short distances, then random sequences and compiled programs. The second
  implementation has to give their results and their cycles.
- **Between cores.** Two to four cores and the DMA work at one memory bank or one lock, and columns of cores are linked by cascades. Each core logs
  the cycle of its bundles. The second implementation plays all of them from one start state, and every logged cycle has to come out.
- **Outside of what is documented.** Undefined instruction words, undefined register codes, undefined bundle formats and don't-care bits ran on whole
  states too, so a register or a byte of the tested memory that changes shows.
- **The instruction pages.** They were checked by a blind test: from the pages alone, a function was written for every instruction that works on
  the state of one core, and the results of test programs for jumps, locks, streams, cascades and tile registers were predicted. Where a
  prediction differed, the page was wrong or silent, and it was corrected.

A *definition* (or form) is one entry of the instruction tables: one instruction with one encoding. *llvm-aie* means the instruction tables of
that compiler ([notation](notation.md#sources)).

## All instructions

The core has 901 definitions with 352 mnemonics, described on 119 [instruction pages](instructions/index.md): the 880 of llvm-aie and
[21 that llvm-aie does not have](core/undocumented.md#the-21-instructions).

| what | how much | inputs | differences |
|---|---|---|---|
| results of every definition | 901 definitions | 14.4 million random whole states in all | 0 |
| directed or exhaustive tests on top | 791 of the 901 definitions | see the topics below | 0 |
| random sequences with their cycles | 233,928 sequences x 16 states | see [timing](#timing) | 0 |
| programs compiled by Peano | 44 | see [timing](#timing) | 0 |

The number of states and the directed tests of each definition are in [`instruction_tests.json`](../../data/aie2p/instruction_tests.json). The
110 definitions with random states only are the 88 plain vector loads and stores, the 12 forms of `lda.tm` and `st.tm`, the 8 `nop`, `vclr` and
`vmov.zero`. Most of them have tests as a group, in the sections on [memory](#memory-banks-and-order) and the [tile](#the-tile).

**Operand cycles.** The definitions have 4,764 operand cycles, those of implicit registers included. 4,746 are measured. The other 18 belong to
operands that are declared but never read, never changed or never written, so they have no effect. None is taken over from llvm-aie without a
measurement. 8 of the measured ones, the shift of the eight [vups](instructions/vups.md) forms, are known only as cycle 1 or 2. No program can tell
the two apart: every instruction that writes an `s` register is in the `mv` or `lng` slot and has its result in cycle 1, so it cannot share the
bundle of the `vups`.

**Exhaustive runs** cover

- all 2^32 inputs of `vconv.bf16.fp32`, `mov .flt2fx`, `mov .fx2flt`, the approximate float functions and the 32-bit one-source forms of the add and
  compare unit;
- all fractions of the block floating-point conversions;
- all pairs of 16-bit lanes in the add and compare unit, except `vaddsub.16`, but not in the multipliers;
- every mode word, shift amount, index and FIFO position.

**Whole programs.** Programs of one core, with its own locks, and of several cores linked by cascades can be simulated bit for bit and cycle for cycle
([random whole programs](#random-whole-programs)). For cores that share a memory bank or locks there are exact rules of who is served in which cycle, but they are
not joined into one simulator of whole programs. A simulation also has to know the state that earlier programs left behind: registers, data memory and locks, words
left in streams, a lock request without an answer, broken locks, the turns of the arbiters, and the values that stay in the data path
([registers](registers.md#state-that-no-instruction-names)).

## Encodings and undefined words

### Undefined words

A word of a slot is *undefined* if it matches no definition of llvm-aie and none of the 21 others. A test compares the whole register state and the
tested memory with those of the same code without the words. Every undefined word that was run is a
[NOP](core/undocumented.md#undefined-instruction-words).

| slot | undefined words | share of the slot's words | run |
|---|---|---|---|
| `alu` | 10,752 | 1% | all |
| `lda` | 58,496 | 6% | all |
| `ldb` | 40,832 | 31% | all |
| `st` | 210,560 | 20% | all |
| `mv` | 607,424 (without the 173,056 words of the definitions that llvm-aie does not have) | 14% | all |
| `vec` | 19,365,888 | 29% | all |
| `lng` | 2^40 (3 and 5 in the low 3 bits, all other bits free) | 25% | 0.39% at random, and structured words |

In the six slots that were run completely, 20 million words together, each word ran 20 times: 8 times in a bundle of its own among other undefined
words, 8 times beside defined instructions in the other slots, and 4 times with an undefined word in every slot, each time with another state, order
and company.

For `lng` the claim is statistical. These words were run:

- 4,295 million random ones (0.39%);
- the 8 undefined values of the five bits that some `lng` definition fixes, each with the other bits all 0, all 1, and 4,096 times random;
- the 2.7 million words that have at most 5 of the 39 free bits set, or at most 5 clear.

A hidden definition with 13 free bits or more would have shown, because a random word hits a definition with `n` free bits with probability
2^-(40-n). Every undefined `lng` word is one bit away from a defined one, so nearness to a definition does not narrow the search.

After every 32 dispatches the test also compared, on each core, the 16 locks, the status bits of all 128 [core events](core/events.md) and the
numbers of vector, load, store and program-flow events. One comparison of the event status differed once, and never again in 12 further runs of
the same words.

As a control, known instructions were hidden among the undefined words. All of them were found, except one in each of 4 of the 48 runs beside defined
instructions (`lda` twice, `ldb`, `vec`). There a neighbour writes the control's result again, so the control leaves no trace.

### Don't-care bits and values in the data path

| what | how much | inputs | differences |
|---|---|---|---|
| [don't-care bits](core/undocumented.md#dont-care-bits) of llvm-aie | the 395 definitions that have them | random values | 0 |
| of these, definitions that need no partner | 279 definitions | random bits against 0 | 0, except the read of the cycle counter, which reads the time, and a store outside the tested memory |
| all definitions, jumps, loops, locks, streams, cascades, 2,064 random sequences | the same tests as with zeros in these bits | random bits from two seeds | 0 |
| cascade forms of `vaddmac` and `vaddmsc` | 56 forms | a directed test of their own | 0 |
| the two values that [stay in the data path](core/undocumented.md#values-left-in-the-data-path): which other instructions change them | 765 definitions between the writer and the read | read bus of the `mv` slot, last converter result | 0: none does |
| the same: random sequences of 5, 12 and 20 bundles | 3,072 sequences x 16 states | 10,700 reads of the bus, 9,900 repeated converter results | 0 |
| [vconv.bfp16ebs16.last](instructions/vconv-bfp16ebs16-ebs8.md), which repeats the converter's last result | 1,024 random sequences of 20 bundles x 16 states | every distance from the instruction whose result it repeats | 0 |

### Bundle formats

The [bits that the decoder looks at](bundles.md#which-bits-the-decoder-looks-at) were found with words of each length: half of them random, half
formats of llvm-aie with up to three fixed bits flipped. Each word ran on random whole states. The same slot contents, packed in every format of
llvm-aie of that length, ran beside it, and so did a 16-byte bundle in which nothing executes. The one that leaves the same state tells how the
decoder reads the word.

| what | how much | result |
|---|---|---|
| words from which the table was derived | 12,000 words per length, 84,000 in all | every word with a result fits |
| other words that check the table | 42,000 | every word with a result fits |
| words in the gaps of three format bits (below) | 3,960 | every word with a result fits |
| where the next bundle starts after an undefined word that executes nothing | 512 words of each length from 4 to 14 bytes, followed by 0 to 10 `nop` and six instructions that leave marks | at byte 16 and at no other byte |

117 of the first words, 56 of the second and 16 of the third gave no result. They are no exceptions to the table: all but one write `sp`, through
which the test finds its data, and that one stores over the mark that ends the test. The llvm-aie formats beside them do the same.

Some words were left out because they would reach untested addresses or stop the test: those whose fields read as `lda.tm`, `st.tm`, a lock, a stream
or cascade access, a jump, `done`, `event` or a `padd` of `sp` in the format that the table gives, and those that read as a tile register access or a
lock in another format of the length (from 10 bytes on: another format with the same low 7 bits). This left 51 combinations of three format bits
in 10 bytes and one in 12 bytes without a word. A new draw of 12,000 words left 32 combinations open in 10 bytes and one in 12 bytes. The 3,960 words
of the table's third row fill these. 484 of them read as a tile register access or a lock in another format, which is harmless as long as the pointers
lie in data memory.

## Scalar instructions, pointers, scalar loads and stores

| what | how much | inputs | differences |
|---|---|---|---|
| scalar integer arithmetic (pages `add-sub`, `add-immediate`, `logic`, `abs`, `shift`, `count-bits`, `extend`, `compare`, `select`, `mul`, `divs`) | 32 definitions | directed and exhaustive | 0 |
| which of them change [srCarry](core/arithmetic.md#the-carry-flag) | all 32 | whole states with a random `srCarry` | 0: only `add`, `adc`, `sub`, `sbc` and `abs` do |
| [two results in one `r` register](core/hazards.md#the-r-registers) in one cycle | 32 writers, every pair that can arrive together | destinations `r0`, `r8`, `r23`, `r31` | 0 |
| short sequences for rotation, `clrsb`, `ctz`, 64-bit add and subtract, flag masks and short division | all that these pages propose | against what they are said to compute | 0 |
| scalar moves, pointer arithmetic, scalar loads and stores | 103 definitions | random states and operands, directed tests with all operands and limits, and pairs of instructions | 0 |
| sequences of loads and stores of 1 to 64 bytes | 126,976 sequences of 10 to 40 bundles | all three slots, `vst.srs` included, any alignment, in a region of 130 bytes; compared are the memory, the loaded registers and the cycles between two reads of the cycle counter | 0 |

The cycle in which the comparisons read their sources, and `sel` its value and condition, needed a directed measurement, because random operands never
changed their results. It is the cycle that llvm-aie has.

`mov l, cntr`, which reads the time, is checked against a second read one cycle later. In the last row, a test counts as equal if one of the 9
possible start states of its two banks' [arbiters](core/memory.md#the-order-of-the-cores-slots-at-a-bank) explains all of it. FIFO stores, compressed
stores and converting stores are not in these sequences.

## Vector loads and stores

### Plain accesses, FIFOs and lookups

These are the pages `vld`, `vld-2d-3d`, `vst`, `vst-2d-3d`, `vld-fill`, `vld-pop`, `vldb-fillx`, `vst-push`, `vst-flush` and `vldb-4x`
([index](instructions/index.md)). The rules of the FIFOs are on [FIFO registers](core/fifos.md).

| what | how much | inputs | differences |
|---|---|---|---|
| pops and fills of the load FIFOs | all 42 | every position with every pointer offset, every bit of the position register above the position | 0 |
| `vldb.fillx`, `vldb.popx`, pushes, flushes, lookups | directed tests of their own | `r30` (mask and step of `vldb.fillx` and `vldb.popx`), values of the store FIFO's position register, address bits of the lookups | 0 |
| sequences for unaligned streams, strided elements and sliding windows | the documented ones, and the shorter ones that fail | | 0 |
| random programs of FIFO instructions | 4,096 | up to three per bundle, 0 to 8 cycles apart | 0 |
| a fill or pop in each load slot of one bundle, both on one FIFO | all 36 pairs | | 0 |
| fills, pops, pushes and flushes with pointers outside of 0x40000..0x7FFFF: the bytes, event 60 | 2,592 comparisons | | 0 |
| `vldb.4x`, values and stalls | all combinations of memory regions | also with the data in the neighbouring cores' memories | 0 |
| unaligned streams of the AIE API, compiled with Peano | every start offset | | 0 |

The cycle of every register that a FIFO instruction reads or writes, `srFifo_uf` included, was measured.

### Converting loads and stores

These are the 175 definitions on the pages `vlda-ups`, `vldb-unpack`, `vlda-conv`, `vst-srs`, `vst-pack`, `vst-conv` and `vst-push-conv`.

| what | how much | inputs | differences |
|---|---|---|---|
| all converting definitions | 175 | grids of control and data values for each conversion and for the FIFO forms; the address wrap and high bits of `r26`; streams, [seeking flushes](core/fifos.md#seeking-flushes), the order of pushes and flushes | 0 |
| fused forms against the conversion plus a plain load or store | `srs`, `ups`, `pack`, `unpack`, the store conversions and the pushes | loops on the cores, streams of 128 blocks written and read back; each comparison has a control program that has to differ | 0 |
| `vst.conv.bf16.fp32` against `vconv.bf16.fp32` | all 2^32 inputs | all 16 rounding modes | 0 |
| `vst.srs` against `vsrs` | 4 MB of accumulator lanes | all 16,384 control states | 0 |
| block floating-point pushes of fp32 against the conversion plus a plain push | 3 MB of inputs | all 16 rounding modes; the [conversion](#floating-point-conversions-and-functions) has tests of its own | 0 |
| block floating-point streams | 128 blocks, written and read back | all 16 aligned starts, a flush every 8 pushes (576 bits) or 16 pushes (544 bits) | 0; as a control, with periods of 9 and 17 pushes 22 of 32 streams are wrong |

The cycles of those reads and writes that the general measurement of operand cycles did not reach were measured separately.

### Stores that meet

[Two stores of one core](core/memory.md#stores-that-meet-in-the-store-pipeline) that are closer than llvm-aie allows were tested bit for bit, without
a difference: every pair of definitions that can meet, three and four stores in one cycle, FIFO counts at their limits, and random sequences with
stores at every distance. The rules for plain and `vst.srs` stores that meet stores of a byte or halfword were found a second time, independently,
from random sequences of loads and stores. Three things give all of these results, and those of the stores that meet an `st.tm` or a `vmov` to `mcd`:
[one write in a cycle](core/memory.md#one-write-in-a-cycle), the late address stage, and the one address register of the
[byte and halfword stores](instructions/st-part.md#inside-the-core).

## Vector arithmetic, permutations and integer conversions

### Permutes

| what | how much | inputs | differences |
|---|---|---|---|
| all definitions that move or select lanes in the `mv` slot, `vsel.sz3` among them | 76 definitions | 16,384 random tests each, and exhaustive or directed runs | 0 |
| operand values | every index, mode, shift amount, step code, mask bit, extracted 8-bit and 16-bit value, move register | | 0 |
| operand registers | every register in every operand's place, and every way in which operands can share registers | no state is excluded | 0 |
| exponent selector of [vshuffle](instructions/vshuffle.md) on `ex` registers | every mode (bits 5..0) with every value of bits 15..8 of the mode register | | 0 |
| step of [vshift.align](instructions/vshift-align.md) | all 64 values of the step register | | 0 |

### Add and compare

| what | how much | inputs | differences |
|---|---|---|---|
| all definitions | 87 definitions | whole states and directed tests | 0 |
| bytes | all pairs of values | | 0 |
| halfwords and bf16 | all 2^32 pairs, except `vaddsub.16` | loops on the cores, one hash of the results for each value of `s2`; a single wrong pair would show | 0 |
| `vaddsub.16` | every halfword against 64 halfwords (int16) | | 0 |
| 32-bit forms with one source | all 2^32 words | | 0 |
| 32-bit forms with two sources (int32) | 10^6 pairs of special words and 2^19 close pairs | | 0 |
| short sequences for `a ^ b`, `\|a - b\|` and the unsigned saturating add | all pairs of bytes | | 0 |
| short sequences that test for NaN or replace a NaN by a constant | all bf16 values | | 0 |
| `vsub.16` then `veqz.16` as a test of bf16 values for equality | 1.5 million pairs | among them every bf16 value against zeros, infinities, NaNs, denormals and itself | 0 |

### Integer conversions

| what | how much | inputs | differences |
|---|---|---|---|
| [vups](instructions/vups.md), [vsrs](instructions/vsrs.md), [vpack](instructions/vpack.md), [vunpack](instructions/vunpack.md) | 24 definitions | values near every limit, tie and power of two | 0 |
| `vsrs`, `vups` | 393,216 random tests per definition | lanes of all magnitudes, every control register random | 0 |

## Multipliers and accumulators

### Integer multiply-accumulates

The 53 definitions of the integer unit, with the plain moves and adds of accumulators, on [vmul](instructions/vmul.md),
[vmac](instructions/vmac.md), [vaddmac](instructions/vaddmac.md), [vadd](instructions/vadd-acc.md), [vclr](instructions/vclr.md) and
[vmov](instructions/vmov-acc.md):

| what | inputs | differences |
|---|---|---|
| all definitions | whole states and directed tests | 0 |
| 30 dense and 12 compressed [mode words](core/arithmetic.md#integer-multiplication) | their 16,768 products and the sub mask bits of these, against the rules on [vmul](instructions/vmul.md) | 0 |
| configuration word | all 128 mode fields on every multiply definition; every configuration bit alone on every measured mode | 0 |
| operand values | all int8 x int8, int8 x int4 and int16 x int8 pairs under all sign settings; every 16-bit element with 64 others | 0 |
| ends of the range | beside random elements under random sub masks, in every mode of every multiply definition | 0 |
| compressed operands | every value of every mask byte in every compressed mode | 0 |
| accumulators | every accumulator mode with all settings of its four control bits at the lanes' limits; every combination of accumulator registers; every overlap of the vector operands | 0 |

The cycles of the reads and writes were measured in every mode of the configuration word.

### fp32 accumulation with bf16 operands

The 15 definitions on [vmul.f](instructions/vmul-f.md), [vmac.f](instructions/vmac-f.md), [vaddmac.f](instructions/vaddmac-f.md) and
[vadd.f](instructions/vadd-f.md):

| what | inputs | differences |
|---|---|---|
| all definitions | random states, also with the operands restricted to bf16 values, to fp32 values or to raw bits, and directed tests; every configuration word is covered | 0 |
| bf16 operands | every bf16 value in `x` and in `y` against 14 special values of the other operand | 0 |
| fp32 values in the accumulator | every pair of 86 special values under every accumulator mode and negation | 0 |
| multiply-accumulates | 32,768 triples per definition | 0 |
| configuration word | every mode field with every value of bits 0 and 8..13; every value of bits 16..31; on one register form per mnemonic | 0 |
| the integer multiplier's other modes | every one, with elements at the limits | 0 |
| flags | every `crFPMask` with every earlier `srFPFlags` | 0 |
| rounding | accumulators within a few units of the product or of each other; bf16 sums that round up to a power of two, 2^128 among them; lane sums at the edges of the 19-bit significand; the flags of one lane of a 64-bit lane pair alone | 0 |

### Block floating-point multiply-accumulates

The 24 definitions of `vmul.f`, `vnegmul.f`, `vmac.f`, `vmsc.f`, `vaddmac.f` and `vaddmsc.f` on `ex`, `ey`, `qex` and `qey` operands
([page](instructions/vmac-bfp.md)):

| what | inputs | differences |
|---|---|---|
| all definitions | whole states (256 tests) and directed tests | 0 |
| modes | all 128 mode fields on every definition | 0 |
| exponents | all pairs of exponent bytes, those with 255 among them; distances of -60 to 60 between the exponents of accumulator and product, with fractions that are critical for rounding | 0 |
| mantissas | all int8 x int8 pairs of the 8x8x8T mode under the four sign settings; lane sums around +-2^18; every element mask of a group of the compressed operands | 0 |
| sums that cancel | to 0 or to a few units of the adder's grid, in every mode, one lane pair at a time; this decides which dropped bits make a zero result an underflow | 0 |
| corners | mantissas, exponents and accumulators at their limits together, with operands that share registers | 0 |
| the Operation section of the page, written out as a separate scalar program | results and flags of 9,600 such corner states of all definitions | 0 |

To see that these tests can catch an error, 28 single changes (widths, carries, wraps, flags, one's complements) were made to the second
implementation. The tests of cancelling sums and of corners detect every change that is not an identity. Which exponent byte each lane reads under
each mode field was found by moving a block exponent of 255, which makes the lane a NaN, over the byte positions.

### Accumulator instructions that take a cascade word

The 64 definitions of [vaddmac and vaddmsc](instructions/vaddmac-cascade.md) and of [vadd and vsub](instructions/vadd-cascade.md) with `scd`:

| what | inputs | differences |
|---|---|---|
| all definitions | 64 operand choices x 256 tests per definition, whole states of both ends of the cascade | 0 |
| index | `r31` from 0 to 8, every single bit, every bit together with the value 2, and all ones, each with `crSCDEn` on and off | 0 |
| configuration | all 128 mode fields alone, with each other configuration bit and with random bits; for the adds every `amode` with every accumulator bit; `r31` as configuration and index at once | 0 |
| registers | every accumulator register in every place, every vector register, the don't-care bits | 0 |
| float forms | all pairs of 32 special fp32 values (accumulator lane, cascade lane) in every `amode` and negation; for the multiply-adds also near magnitudes, cancelling and special values | 0 |
| sender west of the receiver instead of north | 524,288 tests (64 definitions x 32 operand choices x 256), whole states of both cores | 0 |

What each of them reads and when, which instruction gets which word, the stalls, the cycles of the results and the throughput were measured in timing
tests of their own.

## Floating-point conversions and functions

### Conversions

| what | how much | inputs | differences |
|---|---|---|---|
| seven `vconv`, two `vfloor`, `mov .flt2fx`, `mov .fx2flt` | the 11 definitions of llvm-aie | whole states; directed inputs, all 16-bit inputs, all flag masks x earlier flag values | 0 |
| `vconv.bf16.fp32` | all 2^32 inputs | all 16 `crRnd` modes | 0 |
| `mov .flt2fx` and `mov .fx2flt` | all 2^32 inputs | all 64 shifts | 0 |
| block floating-point conversions | all fractions | for each lane: fraction, sign, distance and mode beside one fixed lane of 1.0; structured blocks for what the lanes do to each other | 0 |

The cycles in which the conversions read their masks and write their flags were measured with a move into the status register at the same time.

### Approximate functions

| what | how much | inputs | differences |
|---|---|---|---|
| [inv](instructions/inv.md), [sqrt](instructions/sqrt.md), [invsqrt](instructions/invsqrt.md), [vexp2](instructions/vexp2.md), [vtanh](instructions/vtanh.md) | 14 definitions | whole states | 0 |
| `vexp2`, `vtanh`: the low half of a lane is ignored | all 2^32 lane values | each against the same value with a nonzero mark as its low half | 0 |
| `vexp2`, `vtanh`: values | every upper half | in every lane | 0 |
| `inv`, `sqrt`, `invsqrt`: values | every mantissa for the exponents that the functions' tables cover, and the special exponents | | 0 |
| `inv`, `sqrt`, `invsqrt`: all other normal inputs | all | against the result for the same mantissa with the exponent moved, flags too | 0 |
| the three forms that convert, against `mov .fx2flt`, the plain form and `mov .flt2fx` in sequence | all 2^32 inputs; every mantissa at all 64 shifts | | 0 |
| directed whole states | every register pair, all 64 x 64 values of `s2` x `s3`, all mask values, all `crRnd` x `crSat`, seven scalar functions in seven consecutive cycles, the collision with `mov .flt2fx` | | 0 |

Together these runs cover every input of the 14 approximate definitions. In the runs over all inputs of the forms with both conversions, `s2` equals
`s3`; the directed tests have every pair of `s2` and `s3` on 32 or more values.

## Streams and cascade

The rules are on [streams and cascade](core/streams.md).

| what | how much | inputs | differences |
|---|---|---|---|
| stream reads and writes, `mov.ph`, `mov.cph`, `vmov` to and from the cascade | 32 definitions | 64 operand choices x 256 tests per definition; for the cascade, the states of both cores | 0 |
| directed tests of these | every header field on every core, all 2^20 addresses of a control header, every bit of `r28`, every register and index | also with a full port | 0 |
| random programs of 14 to 30 moves over one link | | mixed forms, the enables and `r31` changing in between | 0 |
| programs that wait for each other over links | | data words, status registers, and the cycle counter read in most bundles | 0 |
| [what a loopback holds](core/streams.md#what-a-loopback-holds): 3 words in the output port, a pairing register, 31 double words in the switch, 4 words in the input port | 96 random sequences of writes and reads | | 0 |
| [what a core reset leaves](core/streams.md#what-stays-in-a-link) in a loopback | 32 different fillings | | 0 |
| columns of two to four cores that pass cascade words on | 2,048 columns, 1.5 million cycles of waiting | every word and every cycle | 0 |
| programs that read their own stream back | 6,144 programs | every word and every cycle | 0 |
| the same columns and programs with loads that [meet at a bank](core/timing.md#a-bank-conflict-during-a-wait) | 1,664 columns, 9,216 programs | every word and every cycle | 0 |
| one stream read that waits 0 to 13 cycles, with up to 20 bank conflicts around it | 5,243 tests | the issue cycle of each of 40 bundles | 0 |
| `lda.tm` of the timer around such a read, with and without a conflict | 1,260 tests | | 0 |

Measured directly: the operand cycles, where the core waits and what a wait freezes; which loads and stores still reach memory [during a
wait](core/streams.md#loads-and-stores-during-a-wait), 9 kinds of store, the loads and `st.tm` around each of 6 waits (five at links and `acq`), `lda.tm`
around three of them (`acq`, a stream read, a stream write); which stores [meet](core/memory.md#stores-that-meet-in-the-store-pipeline) with one of these
waits between them; the stall events of a conflict during each; what the links hold and what a core reset leaves in them, in both directions of the
cascade; a cascade that leads out of the array; the time from core to core; and what happens to results that collide.

## Timing

The number of measured operand cycles is given [above](#all-instructions); the rules are on [timing](core/timing.md).

| what | how much | inputs | differences |
|---|---|---|---|
| [forwarding](core/timing.md#forwarding) of accumulators: integer results reach an accumulator operand of the `vec` slot one cycle earlier, float results do not, whoever reads | all 92 producers x 95 accumulator operands | | 0 |
| random sequences of 12 to 20 bundles of one to three instructions | 233,928 sequences x 16 states | results read at every distance; up to 201 mnemonics without memory, up to 305 with loads, stores and FIFOs that meet in one cycle or on one bank | 0 |
| programs that Peano compiled and pipelined in software, from mlir-aie and others | 44 programs | the same 64 KB of data memory after the same number of cycles | 0 |
| the path of a program, rebuilt from the [execution trace](tile/trace.md#the-execution-trace) | the same 44 programs | every bundle | 0 |

Control flow is not in the random sequences. It has [random programs of its own](#control-flow-and-locks), and is in the random whole programs.

### Random whole programs

A program of about 50 bundles runs on up to eight random states, from the first bundle to the last. Everything that it can see is known when it starts: registers, data
memory, locks, words in streams, the turns of the bank arbiters, the timer. The second implementation gives every register, the 64 KB of data memory and the number of
cycles before the NPU runs the program. A program that never ends or runs into undefined words is replaced before it runs, and an access that would leave the core's
memory is taken out. A few registers are kept for the programs' own use: loop counters, conditions, jump targets, the pointers to the tile's registers, the enables of the
cascades. What instructions do to each other is not avoided: they meet on ports, results collide, and the waits for memory, locks, streams and cascades overlap. A part
of the instructions is chosen to meet an earlier one, from the [conflict data](#instructions-that-disturb-each-other).

Every program has all the kinds of instructions that work on registers and memory, on top of the features of its row:

| features | programs | runs on a core | differences |
|---|---|---|---|
| loops, jumps, moves of `sp`, the cycle counter, the tile's registers, readers of stale buses | 10,132 | 78,523 | 0 |
| moves of `sp`, the cycle counter, the tile's registers, readers of stale buses, stores that write late | 10,132 | 78,523 | 0 |
| the cycle counter, streams | 10,264 | 39,773 | 0 |
| the cycle counter, locks | 10,264 | 39,773 | 0 |
| the cycle counter, cascades | 10,948 | 10,948 | 0 |
| the cycle counter, streams, cascades | 10,948 | 10,948 | 0 |
| all but cascades | 10,264 | 39,773 | 0 |
| all | 10,948 | 10,948 | 0 |

In a row with cascades a program is one of the four of a column, which send each other words. The differences that earlier programs of this kind showed are in the rules now:

- the [width of a write](core/memory.md#one-write-in-a-cycle), and what a [byte or halfword store beside an `st.tm`](core/memory.md#a-late-store-and-an-sttm-or-a-vmov-to-mcd) writes,
- [words that come in together](core/streams.md#when-a-word-goes-and-when-it-comes),
- the [pointer that a FIFO takes beside a `paddxm`](instructions/paddxm.md#corner-cases),
- the [`id` of a header as an operand of a read port](core/hazards.md#read-ports) and the [value on the vector read bus](instructions/vmov.md#the-vector-read-bus),
- a [`mov` against a status](core/timing.md#a-move-and-a-status-in-one-cycle).

As a control, the second implementation was given a wrong rule on purpose, for 22 rules, one after the other: the programs found each.

## Instructions that disturb each other

900 of the 901 definitions were each run after every other one of them, 0 (the same bundle) to 8 cycles later, on independent registers and memory. The
result is the [conflict data](core/hazards.md#one-rule-for-all-conflicts): every conflicting pair with its distances. The data does not contain the
memory order, which is a table of [rules](core/memory.md#order-of-loads-and-stores).

One rule gives the same pairs: two instructions conflict if they use one [port or unit](core/hazards.md#who-uses-which-port) in the same cycle, for different
registers. From the ports and their cycles alone follow 34,063 combinations of a pair and a distance, and all of them are in the data. The data has 24 more: they are
the FIFO forms beside `paddxm` for further kinds of registers. Three of the 34,063 were not seen in a measurement, because both results are 0: a `vmov` from `scd` that
takes nothing, 5 bundles before a `vmov.zero`.

For 750 definitions, with the choices of register files 995 x 995 cases, a pair ran with 8 sets of values, and the conflicts were compared with
llvm-aie's description: 26,442 combinations of a pair and a distance conflict on both sides. The other 150 need code around the pair, which gives them
what they use and makes their effect visible:

| definitions | what is around the pair |
|---|---|
| 20 stream moves (`mov` to `ms` and from `ss`, `mov.ph`, `mov.cph`) | the stream comes back at the core's own input, two words wait there before the pair, and all words are read after it. Two stream moves were not run together |
| 76 forms of `vadd`, `vsub`, `vaddmac`, `vaddmsc` and `vmov` that use the cascade | `crSCDEn` = `crMCDEn` = 0: they take and send nothing. What they give their neighbour was not compared |
| 8 `acq`, `rel` | the tile's own locks, with a value that lets every `acq` go on; their values are read after the pair |
| 12 `lda.tm`, `st.tm` | two performance counters that stand still, read after the pair |
| 8 jumps | a mark behind the delay slots that a taken jump skips, `lr` compared; the other instruction stands before the jump, in its bundle, in a delay slot or at the target. Stream moves, locks, `lda.tm`, `st.tm` and `paddxm` are among the others |
| 2 `paddxm` | the new `sp` is kept in another register. Stream moves, locks, `lda.tm` and `st.tm` are among the others |
| 6 `vldb.4x` | addresses in the test's own memory |
| 3 `vmov.bus`, `vconv.bfp16ebs16.last` | a known value in the [data path](core/undocumented.md#values-left-in-the-data-path). Behind an instruction that can leave one there, they are compared with what they read 16 bundles behind it |
| 1 `mov` from the cycle counter | its result counts as right if it is a possible time |
| `vmov.zero`, 4 `event`, 8 `nop` | nothing |

Together these are 2.75 million tests with one set of values, most of them with a second one; the pairs that differ ran again on a core of their own with 4 other sets. `done` is the one definition without: the core stands still after it. 12 of the cascade
forms also ran beside 763 other definitions, 7 bundles before to 8 behind, with a neighbour that sends.

The 12 cascade forms are `vadd`, `vadd.f`, `vaddmac` with dense and with compressed operands, and `vaddmac.f` with bf16 and with block floating-point
operands, each with and without `r31++`.

More tests of instructions that meet:

| what | how much | differences |
|---|---|---|
| every pair of memory accesses (order and bank stalls), two to four stores in one cycle | all | 0 |
| two results that land in one register in one cycle | every two kinds of results that can, 1,388 pairs of instructions, each pair also with each instruction alone | 0 |
| an `lda.tm` beside an `st.tm` in one bundle, every two address forms, on four registers of one line | 17,856 | 0 |
| a vector store that writes late, and an `st.tm` or a `vmov` to `mcd` in the cycle of its write or 1 or 2 cycles beside it, all 62 such stores | 24,160 | 0 |
| random sequences that seek such results | 65,664 sequences x 16 states | 0 |
| rules of the register ports, in random sequences in which nothing is avoided | 4 runs (plain, seeking two results in one register, with memory accesses, both) of 8,208 sequences of 14 bundles from 16 states | 0 |
| the 12 cascade forms against the same instruction with a register in place of the cascade word | over 145,000 tests per run | only that the register form collides with a `vmov`, `vexp2` or `vtanh` from a `bm` or `cm` register 3 bundles later, and the cascade form does not |
| the same beside the instructions with which llvm-aie expects a conflict at a scalar port: `add.nc`, `movxm`, scalar and delayed moves, `vextract`, `vlt`, `vge`, `veqz`, `vmax_lt`, `sel`, `acq`, `vinsert`, `vbcst`, a `vst.push` | six runs | no conflict |

Conflicts can depend on the register numbers. The units that llvm-aie reserves and on which the pairwise run saw no conflict were therefore run again
over all register numbers. This is how the conflicts of the units `DMX_WRS`, `DM_ADS`, `P_DMV_WRS`, `AGUS__PE2_DM_AD`, `DJ_RM_PORT` and `AGU_RM_PORT`
were found: they are real. The rest is listed on [differences](differences.md#units-reserved-without-a-conflict).

## Memory banks and order

The rules are on [data memory](core/memory.md).

### A core alone

| what | how much | inputs | differences |
|---|---|---|---|
| order of loads and stores | 22,424 loads | random programs of 32-byte accesses over all banks | 0 |
| order of the halves of accesses of 4 to 64 bytes | 166,532 halves | six random runs | 0 |
| order of table lookups (`.lo` and `.hi` forms of `vldb.4x`) and stores | 41,408 lanes | | 0 |
| bank stalls | 98,149 tests | 1,612 pairs of access kinds x 5 address relations x 13 distances | 0 |
| random sequences | 8,208 sequences x 16 states | all addressing modes, overlapping accesses | 0 |

A bank's arbiter starts in one of 3 states. The first three rows find it from the program's own outcomes. The random sequences count as equal if one
of the 9 states of their two banks explains all of it.

### Several masters

| what | how much | what is compared | differences |
|---|---|---|---|
| two to four cores at one bank | 93 groups, 196,200 bundles | every cycle of every core, from one start state | 0 |
| DMA channels against the core or one neighbour | 118,886 DMA accesses | whether the rule puts the channel first in each lost cycle | 0 |
| two or three of the DMA channels and control packets, with 0 to 2 loads of the core | 30 runs, 28,804 accesses | every access of two watched masters in its cycle | 0 |
| a [control packet](tile/control-packets.md) of the core to its own data memory, 1 to 28 bundles in front of a load or store at the same word | 224 tests | which of the two came first, and the cycles lost | 0 |
| each of the four DMA channels alone against `vldb.4x` | 94,953 cycles lost to the DMA, on 32 cores with a lookup in every bundle | whether the rule puts the channel first in each of them; lookups that do not use the channel's bank lose none | 0 |
| several banks at once, a core alone and against one to three neighbours | 348 groups, 364,800 bundles | every logged cycle of every core | 0 |

A load and a store of one bundle into one neighbour's memory were counted directly: in two banks they cost nothing, in one bank a cycle, 400 cases.

- In the first row three further groups are left out, because one of their cores ran alone.
- The third row also tells the rule of the [lower level of arbitration](core/memory.md#two-levels-of-arbitration) from seven others (`S2MM 0` in the
  `axi` group, other turns or sizes of the `dma` or `axi` group). Those explain only 10 or 22 of the 30 runs.
- In the last row, the core that owns the banks runs random bundles of `vldb.4x` and of 64-byte and 32-byte loads and stores (up to two of them), and
  the neighbours run 32-byte and 64-byte loads. The owner asks 1, 2, 3 and 4 banks in 40,433, 63,181, 14,211 and 19,743 bundles, and one bank twice in
  41,325. The other possible rule, that a request that was served is asked again while its core stands, explains none of the 348 groups.

## Control flow and locks

The family has 41 definitions on the pages [j](instructions/j.md), [jl](instructions/jl.md), [jcond](instructions/jcond.md),
[jnzd](instructions/jnzd.md), [ret](instructions/ret.md), [loops](instructions/loops.md), [acq](instructions/acq.md), [rel](instructions/rel.md),
[done](instructions/done.md), [event](instructions/event.md), [nop](instructions/nop.md), [lda.tm](instructions/lda-tm.md) and
[st.tm](instructions/st-tm.md). The rules are on [control flow](core/control-flow.md) and [locks](core/locks.md).

### Jumps, loops and events

| what | how much | inputs | differences |
|---|---|---|---|
| random programs of jumps and zero-overhead loops | the 8 jump definitions | also: address bits above program memory, moves beside register jumps, `lc` of 0 and with high bits set, bank conflicts, a long lock wait | 0 |
| `pc`, `fc`, `lc`, `ls`, `le`, `lci` of cores that wait inside a loop, read by the driver | 2,048 cores | | 0 |
| corner cases that the instruction pages state | one test each | | 0 |

Measured directly, with directed programs:

- the cycles of jumps, loops, lock instructions and events, and the events that `done` raises;
- `le`, `ls` and jump targets with low bits set, `lc` after a jump out of a loop, how late a condition, a pointer or `lr` may be written;
- what stays on the bus that reads address registers: every register file, a move, a jump, a store and a stream write, and `movs` and `mov.cph` beside
  them;
- [state that no instruction names](registers.md#state-that-no-instruction-names): `fc`, `lci` and the other loop registers in reset and in a new
  hardware context, the raw control and status words, the values in the data path, the start state of the bank arbiters;
- `mov l, cntr` while the low word of the counter overflows;
- the float events against the sticky flags and their masks, and moves into flag registers in the cycle in which a flag is raised.

### Locks

| what | how much | inputs | differences |
|---|---|---|---|
| all lock definitions | 8 definitions | random lock values, changes, ids and predicates; all 64 lock values x 128 changes | 0 |
| 1 to 6 lock instructions close together on one core | 20,480 random programs | with and without bank conflicts; the locks and the cycle of every bundle | 0 |
| two to four cores that share locks | 1,457 random programs, 261,397 lock instructions | the cycle of every bundle of every core | 0 |
| three and four cores at one lock | 35 groups, 201,600 lock instructions | the cycle of every bundle of every core | 0 |
| up to four cores and the DMA at one lock | all programs with [several masters](core/locks.md#several-masters-at-one-lock) | who is answered first, cycle by cycle, against the priority lists | 0 |
| `acq` of an own lock that is not free, then 1 to 3 bundles later `acq` or `rel` of a neighbour's lock | 456 cores | the core has to wait and all locks have to be right | 0 |
| the same with two locks of the own tile | 192 cores | the core has to go on without the first lock, as the [rule](core/locks.md#two-lock-instructions-close-together) says | 0 |
| repair of a [broken lock](core/locks.md#broken-locks) from its own core | 32 cores, both directions | after `st.tm` wrote 1 to the lock's bit, the next `acq` passes on all 32; without the write on none | 0 |

The DMA leaves no log in these tests. The place of each DMA channel in a lock's priority list is therefore taken to be the last one that the cores'
logs do not exclude. The four channels' places are told apart by their releases.

Measured directly:

- neighbours' locks: the ids, ids without a memory module, the cycles from a release to the woken core;
- which stores around a `rel` the woken core and a waiting DMA see, and a neighbour's store into the word of a byte or halfword store;
- a lock instruction close behind one that waits for another tile's lock;
- the loads and stores around an `acq` that waits: which see the memory of before or after the release, and what still goes out while the core stands;
- locks that a release took out of 0..63: which registers show them, what survives a core reset, what repairs them.

## Core events

Which [events](core/events.md) an instruction raises is known for all 901 definitions. 808 were run:

| definitions | how they were run |
|---|---|
| 768 | 16 times each in 8 operand choices on random states, with every flag's mask open and the performance counters on all events in turn |
| 28 more: jumps, locks, streams, cascades, `event` and `done` | in programs of their own, also with waits; one of the 768 is in these programs too |
| 12: `lda.tm` and `st.tm` | in the tests of the [tile's registers](#the-tile) |

The other 93, forms of locks, stream writes, cascade moves and the cascade forms of the `vec` slot, take the events of a form of the same kind that
was run. For 90 definitions the number of sparsity overflow events (core event 70) equals the number of flags that the second implementation raises.

Measured directly: the events of instructions whose flags are already set, for all 10 flag registers; the [group events](core/events.md#events-that-stand-for-a-group)
22 and 32 with their members; 46 and 47 with an access to a lock that does not exist.

## The tile

### Registers and control port

| what | how much | result |
|---|---|---|
| [lda.tm](instructions/lda-tm.md) and [st.tm](instructions/st-tm.md) | all 12 forms on `Performance_Counter0` with random pointers, modifiers and counters; the cycles of the address operands with `Performance_Counter1` as a second address, the time of the access on `Timer_Low` | equal |
| what the [processor bus](tile/registers.md#the-processor-bus) reaches | the tile's offsets 0x10000..0x7FFFF with one form of each: every documented register and all 109,871 undocumented words read, 109,693 of the latter written | 458 of the 723 documented registers of a core tile answer; none of the undocumented words is a register |
| registers of the other tiles | 28,670 16-byte lines of a memtile and 64,511 of a shim, one word each by control packets, without `LOCK_REQUEST` and the FIFOs, whose reads change something | no registers beside the documented ones |
| registers, [control port](tile/control-packets.md) and [program memory](tile/program-memory.md) against the instruction fetch | 790,000 scripted accesses on 32 cores | 0 wrong values; 0 to 15 of 240,000 cycle counts are 1 or 2 higher on the NPU, because an `lda.tm` of a core whose tile the host polls waits for the host's read |
| control packets into the code of a running program | 6,502 packets | each written or lost as the rules say |

### Host memory

The [times](tile/host-memory.md#latency), the [cost of a write](tile/host-memory.md#writing) and the time of a
[call of the host](tile/host-memory.md#calling-the-host-in-the-middle-of-a-program) are on the page of host memory.

| what | how much | right |
|---|---|---|
| dependent reads of random 64-byte lines by a core, each address from the data of the read before | 512 reads | 512 |
| writes of 64 bytes at random lines of a 1 MB or 64 MB buffer, the rest of the buffer checked too | 256 writes | 256, nothing else changed |
| writes of 4 words or more with 8 buffer descriptors in rotation | 256 writes | 256 |
| reads after writes behind a [fence](tile/host-memory.md#a-fence) with a shim lock | 13,000 rounds with blocks of 1, 16, 64 and 256 words | 13,000, no old data |
| calls of the host by a core | 200 calls | 200 |

### Barriers and faults

| what | how much | result |
|---|---|---|
| [barrier of all cores](tile/events.md#a-barrier-of-all-cores) with `done` | 32 cores, 64 barriers, 7 runs, random work of about 25 cycles or more | every core passes every barrier |
| the same, [shortest distance](tile/events.md#work-between-two-barriers) between two waits | 200 barriers, 5 runs for each distance | holds from 7 bundles on, fails with 6 or fewer |
| [faults](tile/faults.md) of a core | 11 faults in one dispatch, one per core, the flags read by the host afterwards | a twelfth core without a fault shows no flag |

### Accesses of the host

The accesses that get a [bus error](tile/host-access.md#which-addresses-get-a-bus-error) were tried in dispatches of their own: with the driver's
register read in columns 0, 1 and 5, with the driver's register write at one address (core (1, 2), 0x38004), and with transactions in all columns.

The rules of that page were also written as a program that reads a transaction and says whether it will finish or be lost, and at which operation. It
was compared with these cases:

| what | how much | differences |
|---|---|---|
| single cases | 29 | 0 |
| crashes in the firmware's log | 26 | 0, all explained |
| random transactions on the NPU | 88, of which 18 have a bad read, 7 of these in columns 0 to 3 | 0; in all 7 the firmware names the same operation |
| transactions of working programs | 789 (631,988 words) | 0, nothing to complain about |

## Agreement with llvm-aie's tables

What was measured equals llvm-aie's tables in these places. Where they differ, [differences](differences.md) lists it.

| instructions | what agrees |
|---|---|
| integer multiply-accumulates | operand cycles in every mode, the implicit use of `srSparse_of`, the register lists |
| block floating-point multiply-accumulates | operand cycles, and the implicit `srSparse_of`, `srFPFlags` and `crFPMask` |
| fp32 accumulator instructions | operand cycles (vectors and configuration 1, accumulators 4, result 6, `srFPFlags` and `crFPMask` 7); no implicit register that llvm-aie does not declare |
| [accumulator instructions that take a cascade word](instructions/vaddmac-cascade.md) | configuration read in cycle 1, `r31` and `crSCDEn` in cycle 2, `acc1` in cycle 4, result in cycle 6, `srFPFlags` in cycle 7 |
| floating-point conversions | implicit registers (checked on random control and status state), the cycles of the mask reads and of the status writes |
| approximate float functions | implicit registers, latencies and cycles |
| stream and plain cascade moves | operand cycles of all 32 definitions |
| converting loads and stores | the registers that the tables declare. Some reads and writes of `crSat`, `crF2FMask`, `srF2FFlags`, `crRnd` and `src` needed directed inputs to show; all are real |

## Not measured

The list names what was not run and what is not known. These families have no difference and no open question about a rule: the scalar integer
arithmetic, the permutes, the integer conversions, the converting loads and stores, the 15 fp32 accumulator definitions, the 64 accumulator
definitions that take a cascade word, and the 32 stream and plain cascade moves. Where their inputs are too many to run completely, the list says so.

### Chips

- Strix Point and Krackan: no check was run on them. The one known difference, in a mode of the integer multiplier that no intrinsic uses, comes from a
  [report](instructions/vmul.md#modes-that-no-intrinsic-uses).

### Too large to run completely

Values near the limits, structured values and random values cover these.

- Operand pairs of the multipliers with 16-bit and 32-bit elements: integer (int16 x int16, int32 x int16), bf16 and block floating point.
- The elements of a whole matrix together, integer or mantissas, and the operands of the convolution modes. Which lane takes which element comes from
  tests in which one byte of each operand is not zero, for every pair of bytes, confirmed with random and extreme operands.
- Triples of fp32 inputs of the accumulator unit's adder (2^96), and the operand values of the undocumented modes of the float multiply. The lane sums
  of these modes are those of the integer multiply-accumulate unit, where the operand values are checked.
- The 2^64 pairs of 32-bit words of the two-source add, subtract and compare forms. Nothing measured points to a gap.
- The 32-bit and 64-bit lanes of `vups`, `vsrs`, `vst.srs` and `vlda.ups`, and the fp32 inputs of the block floating-point pushes.
- All lanes of a block floating-point conversion together. Each lane is exhaustive beside one fixed lane of 1.0. Structured blocks cover which lane
  overflows, and exponents at the ends of the range.
- The undefined words of the `lng` slot: a hidden instruction with fewer than 13 free bits could be missed.

### Encodings

- An undefined word whose only effect stays in the data path until a later instruction reads it, or shows only in power. The test compares registers,
  memory, locks and events.
- The one comparison of events that [differed once](#undefined-words) has no explanation. A single event that does not come back gives nothing to
  search with.

### Memory, DMA and streams

- Accesses of the host, through the shim, at a data memory bank against the other masters. Control packets were run.
- Stores of neighbour cores against several banks, and refills and flushes of the FIFOs beside accesses of neighbours.
- `vldb.4x` while control packets, or several DMA channels at once, use the same banks.
- A stream of at most 6.4 bytes a cycle into `S2MM 1` while the core loads the same bank in every cycle. That it loses nothing is inferred.
- The state in which a new hardware context finds the [arbiter's](core/memory.md#two-levels-of-arbitration) `dma` and `axi` groups, and whether a core
  reset keeps it.
- The cycle in which a DMA channel asks for its next line if its buffer descriptors are longer than 2 words.
- Which earlier load's bytes a load from a neighbour memory that does not exist returns.
- How many tasks the [queues](tile/dma.md#task-queues-and-tokens) of the core tile's and the memtile's DMA channels hold.
- What stream routes between two cores hold, and their times. They need registers of the stream switch that the tests did not set.

### Events

- The [group event](core/events.md#events-that-stand-for-a-group) 22 with the debug halt (27) and the stalls of memory errors (30, 31).

### Tile and host accesses

- A write of the driver (`AIE_TILE_WRITE`) to a [privileged register](tile/registers.md#privileged-registers) of a core tile, and a write of a value
  other than 0 to `Module_Reset_Control` (0x60010).
- Writes of a control packet to the register file of a core.
- Whether a core's bus error stays harmless in every sequence of accesses. Single accesses to every address were run, not all orders of them.
- Why the bus error of a read reaches the firmware from columns 0 to 3 and not from columns 4 to 7, for the reads of a transaction and for those of
  the driver.
- Recovery of a [halted firmware](tile/host-access.md#after-a-halt-of-the-firmware) by hibernation, which powers the chip off as a reboot does but
  keeps the session.
- The column in a packet header on a partition that does not start at column 0. This does not arise with the driver used, which gives every context
  all 8 columns.

### Inside of the hardware

- How `vtanh` and `vexp2` are built. The documented functions give the hardware's result for every input, but another construction could too, and
  nothing depends on it. No table of theirs is reachable: a read of the tile's whole address map shows no register or memory beyond the documented
  ones.
- How `inv`, `sqrt` and `invsqrt` are built. For the documented way to evaluate them, the coefficients (C0, C1, C2) of each segment are the only
  solution, and that way was chosen because it has one.

### Inferred, not shown

Both concern a [halted firmware](tile/host-access.md#after-a-halt-of-the-firmware):

- that the SMU, the chip's system management unit, wants a firmware that has suspended before it powers the NPU off;
- that the `START` command of the PSP, the platform security processor, releases a reset that only a power-off sets again. This fits a `START` that is
  accepted on a halted firmware and changes nothing.
