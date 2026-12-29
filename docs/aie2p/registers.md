---
title: Registers
summary: "All registers that a program can name, how they are built from each other, what they hold when a program starts, and the state that no instruction names."
---

A core has 512-bit vector registers, 2048-bit accumulators, FIFO registers for unaligned streams, 32 scalar registers, address registers, and control and
status registers. Many names overlap: a wide register is made of narrower ones. The last section lists the state of a core that no instruction names.

Which registers an operand can name is in the [operand classes](operands.md). What the unused codes of a register field do is on
[undocumented encodings](core/undocumented.md#undefined-register-codes).

## Vectors

| register | bits | parts |
|---|---|---|
| `x0` .. `x11` | 512 | `wl`, `wh` (256 each) |
| `y0` .. `y5` | 1024 | `y<k>` = `x<2k>`, `x<2k+1>` |
| `e0` .. `e11` | 64 | `el`, `eh` (32 each): the exponents of a block floating point vector |
| `ex0` .. `ex11` | 576 | `x<k>`, `e<k>`; `ewl` = `wl` + `el`, `ewh` = `wh` + `eh` |
| `ey0` .. `ey5` | 1152 | `ex<2k>`, `ex<2k+1>` |
| `q0` .. `q3` | 128 | `ql`, `qh` (64 each): the masks of compressed vectors; also the 128 bits of `lda q`, `vlda.128` |
| `qx0` .. `qx3` | 640 | `x<k>`, `q<k>`; `qwl` = `wl` + `ql`, `qwh` = `wh` + `qh` |
| `qy0`, `qy1` | 1280 | `qx<2k>`, `qx<2k+1>` |
| `qex0` .. `qex3` | 704 | `x<k>`, `e<k>`, `q<k>` |
| `qey0`, `qey1` | 1408 | `qex<2k>`, `qex<2k+1>` |

![The parts that each vector register is made of](figures/registers-vector.svg)

An instruction that takes an `ex`, `qx` or `qex` register uses `x<k>`, `e<k>` and `q<k>` of one number together. To every other instruction these are
separate registers: a write of `x0` leaves `e0` and `q0` as they are.

## Accumulators

| register | bits | parts, lowest bits first |
|---|---|---|
| `dm0` .. `dm4` | 2048 | `cml`, `cmh` |
| `cml0` .. `cmh4` | 1024 | `cml` = `bmll`, `bmlh`; `cmh` = `bmhl`, `bmhh` |
| `bmll0` .. `bmhh4` | 512 | |

A `dm` holds 64 integers of 32 bits, 32 integers of 64 bits or 64 fp32 values. No instruction names 256 bits of an accumulator.

![The parts of accumulator dm0 and the lanes that lie in each](figures/registers-accumulator.svg)

## FIFO registers

| register | bits | parts, lowest bits first | used by | with |
|---|---|---|---|---|
| `lf0` | 1024 | `lfl0`, `lfh0` | `vlda.fill`, `vlda.pop`, `vldb.fill`, `vldb.pop` | the pointer `p0` and the byte count in `r24` |
| `lf1` | 1024 | `lfl1`, `lfh1` | the same | `p1` and `r25` |
| `lfe` | 512 | | `vldb.fillx`, `vldb.popx`, beside `lf0` or `lf1` | `r30` |
| `sf` | 1024 | `sfl`, `sfh` | `vst.push`, `vst.flush` | `p2` and `r26` |

`plfr0` and `plfr1` are the data's names for `p0`, `lf0`, `r24` and `p1`, `lf1`, `r25` together: one field of an instruction chooses all three.

The 512-bit parts can also be moved with `vmov`, loaded with `vlda` and stored with `vst`. How the FIFOs fill and empty is on
[FIFO registers](core/fifos.md).

## Scalars and addresses

| register | bits | read as 32 bits | what it is |
|---|---|---|---|
| `r0` .. `r31` | 32 | | general registers |
| `l0` .. `l15` | 64 | | the pairs `r1:r0` .. `r31:r30`; the even register is the low word |
| `p0` .. `p7` | 20 | zero-extended | pointers |
| `m0` .. `m7` | 20 | sign-extended | amounts that are added to a pointer after an access |
| `dj0` .. `dj7` | 20 | sign-extended | strides, and the index of `[p, dj]` |
| `dn0` .. `dn7`, `dc0` .. `dc7` | 20 | zero-extended | sizes and counters of 2D and 3D addressing |
| `d0` .. `d7` | 80 | | `m<k>`, `dn<k>`, `dj<k>`, `dc<k>`: one set for 2D addressing |
| `d0` .. `d3` in 3D forms | 160 | | `d<k>` and `d<k+4>`: one set for 3D addressing |
| `s0` .. `s3` | 6 | zero-extended | shift amounts |
| `sp` | 20 | zero-extended | stack pointer. All 20 bits count; that it is a multiple of 32 is a convention of compilers |
| `lr` | 20 | zero-extended | return address |
| `lc`, `ls`, `le` | 32, 20, 20 | zero-extended | [hardware loop](instructions/loops.md): passes, address of the first bundle, address of the last 16-byte window |
| `core_id` | 20 | zero-extended | read only: column << 16 \| row |
| `cntr`, `tile_cntr` in the data | 64 | | read only, into a pair `l`: the [cycle timer](instructions/mov-cntr.md) of the tile's core module |

There are 8 sets for 2D addressing and 4 for 3D addressing, no more. A 3D access never uses `m<k+4>`, the modifier of its upper set.

Some instructions use a register that their encoding does not name:

| register | used by |
|---|---|
| `r16`, or `r17:r16` for lanes of 8 bits | the mask that `vmax_lt`, `vmin_ge`, `vmaxdiff_lt`, `vsub_lt`, `vsub_ge`, `vabs_gtz`, `vneg_gtz` and `vbneg_ltz` write |
| `r24`, `r25`, `r26` | the byte counts of the [FIFOs](#fifo-registers) |
| `r26` | the condition of `acq.cond` and `rel.cond` |
| `r27` | the condition of `sel.eqz` and `sel.nez` |
| `r28` | bit 0 is TLAST, in the stream writes that take it from a register |
| `r29` | the lane index of `vinsert`, the shuffle mode of `vbcstshfl` and `vextbcstshfl` |
| `r30` | the shift of `vshift.align`, the distance of the windows of `vldb.fillx` and `vldb.popx` |
| `r31` | the dividend and quotient bits of `divs`; the quarter of the accumulator in which a cascade receive puts its word |
| `s2`, `s3` | the fraction bits of the conversions from (`s2`) and to (`s3`) fixed point |

## Control and status

A write keeps the low bits and drops the rest; a read gives them zero-extended. The [timing page](core/timing.md#control-and-status-registers) says when
an instruction reads its control registers and when its flags are there.

| register | bits | after a core reset | what it does or shows |
|---|---|---|---|
| `crRnd` | 4 | 0 | [rounding mode](core/arithmetic.md#rounding) of the narrowing conversions |
| `crSat` | 2 | 0 | what happens to a value that [does not fit](core/arithmetic.md#moves-between-accumulators-and-vectors) |
| `crSRSMode`, `crUPSMode` | 1 | 0 | accumulator lanes of 32 (0) or 64 bits (1) for `vsrs`, `vups` |
| `crPackSize`, `crUnpackSize` | 1 | 0 | lanes of 4 / 8 bits (0) or 8 / 16 bits (1) for `vpack`, `vunpack` |
| `srsSign0`, `upsSign0`, `packSign0`, `unpackSign0`, `vaddSign0` | 1 | 0 | unsigned lanes for the forms that name this register |
| `srsSign1`, `upsSign1`, `packSign1`, `unpackSign1`, `vaddSign1` | 1 | 1 | signed lanes for the forms that name this register |
| `crSCDEn`, `crMCDEn` | 1 | 1 | cascade receive and send on |
| `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask` | 5 | 31 | which flags of a unit reach its status register, and its event |
| `crFPNlfMask`, `crFPCnvFx2FlMask`, `crFPCnvFl2FxMask` | 8 | 255 | the same for `inv`, `sqrt`, `invsqrt`, for fixed to float and for float to fixed |
| `srFPFlags`, `srF2IFlags`, `srF2FFlags`, `srF2BFlags` | 5 | 0 | [flags](core/arithmetic.md#status-flags) of the accumulator adder, of `vfloor`, of fp32 to bf16, of the block conversions; sticky |
| `srFPNlf`, `srFPCnvFx2Fl`, `srFPCnvFl2Fx` | 8 | 0 | flags of `inv`, `sqrt`, `invsqrt` and of the two scalar conversions; sticky |
| `srSRS_of`, `srUPS_of` | 1 | 0 | a value did not fit in `vsrs`, in `vups`; sticky |
| `srSparse_of` | 1 | 0 | a group of a compressed operand had too many elements; sticky |
| `srFifo_uf` | 1 | 0 | a pop found too few bytes; sticky |
| `srFifo_of` | 1 | 0 | not sticky: every push writes it, every flush clears it |
| `srCarry` | 1 | 0 | [carry or borrow](core/arithmetic.md#the-carry-flag): written by `add`, `adc`, `sub`, `sbc`, `abs` and `jnzd` and by no other scalar instruction; read by `adc` and `sbc`. A `mov` to it in the bundle of an instruction that writes it is lost |
| `srSS0` | 2 | 0 | the last stream read: bit 0 TLAST of the word, bit 1 whether there was a word |
| `srMS0` | 1 | 0 | the last stream write: whether there was room |

- With the reset values the `..Sign0` forms are unsigned and the `..Sign1` forms signed without any write of these registers. Compilers never write the
  `..Sign1` registers, they rely on the reset value.
- A mask only decides which flags are ORed into its status register. No result depends on it.
- `crF2BMask` and `srF2BFlags` keep 5 bits, but only bit 4 is ever raised, by finite inputs too
  ([conversion to block floating point](instructions/vconv-bfp-fp32.md#corner-cases)).
- A sticky flag is raised, not written: it is ORed into the status register when the instruction's result lands. A `mov` that clears the register while
  that instruction is under way does not cancel a flag that lands after it ([sticky flags](core/timing.md#sticky-flags)).
- [Hazards](core/hazards.md#two-results-for-one-register) says what two writes of one register in one cycle leave there.

## What a program finds

A *core reset* is what the host does before it starts another program on a core: it sets and clears the reset bit of `Core_Control` (0x32000). A
*hardware context* is the driver's allocation of a part of the array to a process. A new context starts with a reset of the whole tiles. Then the array's
configuration (switches, locks) is loaded, and each core runs a first program that belongs to it, the *start program*.

| | core reset | new hardware context |
|---|---|---|
| vector, accumulator, FIFO, `r` and address registers, `s0` .. `s3`, `sp` | kept from the program before | 0, except what the start program sets (in these measurements `sp` and `p7`) |
| control and status registers, `lr`, `ls`, `lc`, `le` | the [values above](#control-and-status); `lr`, `ls`, `lc` are 0, `le` is 0xFFFFF | the same |
| data memory | kept | 0, except what the start program stores |
| locks | kept | the design's initial values |

So after a reset the float masks, `crSCDEn`, `crMCDEn` and the five `..Sign1` registers are all ones, and the other control and status registers are 0.
A program that reads a data or address register before it writes it can get a value of the program before. The same binary can then give another result
in the next dispatch.

## State that no instruction names

A core holds more than its registers. Some of this state changes what a program computes, some changes only its time, and much of it survives a core reset.
The result of a program therefore depends on what the programs before it left behind: registers, data memory and locks, words in streams, a lock request
without an answer, broken locks, the turns of the arbiters, and values that stay in the data path.

The addresses in the table are those of the [tile's address map](tile/registers-core.md), as the host reads them. The processor bus of
[lda.tm](instructions/lda-tm.md) does not reach the core's register file (0x30000 to 0x314BF), so a core cannot read `pc`, `fc`, `lci` or the control and
status words with it. A [control packet](tile/control-packets.md) to its own tile reaches them.

| state | how to see it | after a core reset | in a new hardware context | what else changes it |
|---|---|---|---|---|
| `pc`, 20 bits: the bundle in issue | `Core_PC` (0x30F00); a program: `lr` after `jl` | 0 | 0 | every bundle |
| `fc`, 20 bits, the fetch counter: the next 16-byte window of program memory to fetch. In straight code it is the fifth after the window that holds the last byte of the bundle in issue | `Core_FC` (0x30F10); no instruction reads it | 0 | 0 | every fetch |
| `lci`, 32 bits: the program counter's own copy of `lc`, which it counts down at the bundle whose address is `le` | `Core_LCI` (0x30FC0); no instruction reads it | 0 | 0 | each pass; a write of `lc` sets it too ([loops](instructions/loops.md)) |
| read bus of the `mv` slot, 512 bits: mostly the vector that the slot read last | [vmov.bus](core/undocumented.md#values-left-in-the-data-path) | kept | random bits | most vector instructions of the `mv` slot; no other slot's |
| last result of the block-float converter, 576 bits | [vconv.bfp16ebs16.last](core/undocumented.md#values-left-in-the-data-path) | kept | random bits | `vconv.bfp16*`, `vst.push.*.conv` |
| the word that was last at the head of the stream input, with its TLAST | a `.nb` read that fails returns it ([stream read](instructions/stream-read.md)) | kept | random bits, other ones in each core | the next word that comes to the head, read or not |
| words in the core's stream ports and in the tile's stream switch behind them ([streams](core/streams.md#what-stays-in-a-link)) | a read | both ports are empty, and so are the 2 double words of the switch next to each. The rest stays, such as the 27 double words in the middle of a loopback | empty | reads and writes |
| the data words that the tile's control port still waits for, after a write packet that ended too early | the port takes the words of the next packets as data | **kept**, also in a new dispatch | gone | the next words that reach the port ([control packets](tile/control-packets.md#a-packet-of-the-wrong-length)) |
| words in the cascade, two of 512 bits per link | a receive | empty | empty | sends and receives |
| a lock request without an answer ([locks](core/locks.md#a-wait-that-a-core-reset-does-not-end)) | while the core waits: bits 6 to 9 of `Core_Status` (0x32004), one each for the south, west, north and own tile's locks. After a reset nothing shows it, until the lock allows it and its value changes | **kept** | gone | the answer. A later lock instruction of the core on locks of the same tile gives the old request its own kind and change, and can end it when it is served itself. One on another tile's locks changes nothing about it |
| [broken locks](core/locks.md#broken-locks): a `rel` took the value out of 0..63, and every later `acq` and `rel` of the lock waits | `Locks_Overflow` (0x1F120, the sum was above 63) and `Locks_Underflow` (0x1F128, below 0), one bit per lock | kept, also after the lock's value is written | none | a 1 written to the bit, by the host or by a core of the tile, repairs the lock |
| the arbiter of each of the 8 memory banks: whose turn it is when several accesses want the bank in one cycle | a load and a store of the same bytes in one bundle: whether the load has the new value | kept | the order of the core's own slots starts as `lda`, `ldb`, `st` in every bank, and the start program's accesses move it | [the order of the slots](core/memory.md#the-order-of-the-cores-slots-at-a-bank): every access of this core that the bank serves. [The turns with the neighbours and the DMA](core/memory.md#two-levels-of-arbitration) move by rules of their own |
| the arbiter of each lock: two priority lists, one for releases and one for acquires ([locks](core/locks.md#several-masters-at-one-lock)) | which of two cores that ask in one cycle goes on first | kept | both lists of every lock start as: the core south of the tile, its own core, the one north of it, the one east of it, then the DMA channels S2MM 0, S2MM 1, MM2S 0, MM2S 1 | every answer |

A new hardware context starts all of this anew, the arbiters in one known state, except for the three values with random bits. The first program that the
host starts in a new context, after the start program, therefore finds the same state every time apart from these three. Two items were not measured: the
order in which a new context starts the bank arbiters' turns for the DMA and for the host and control packets, and whether a core reset keeps it. A core
reset leaves most of the table to the next program.

This has consequences:

- A read of the bus, of the converter's last result or of the last word of the stream input gives an undefined value until something has set it. These
  bits are not reset at all. In a new context 44% to 48% of the bits of the bus and of the converter's result differ from one core to another, and on one
  core 15% to 21% differ from one context to the next. The last word of the stream input was a different one in each of 32 cores.
- A core that is reset while it waits at a lock still takes the lock later. A host that restarts cores has to let such requests be served first, for
  example by setting a value that allows them.
- The turns of the arbiters decide the order of accesses. A result that depends on this order can differ from one dispatch to the next in one context.

### Control and status words

The tile's address map also shows the control and status registers, packed into five words: `Core_CR1` (0x30F70), `Core_CR2` (0x30F80), `Core_CR3`
(0x30F90), `Core_SR1` (0x30FA0) and `Core_SR2` (0x30FB0). They hold nothing new: each bit is a bit of a register of the
[table above](#control-and-status).

30 bits that a program can write are missing in the words: bit 1 of `crF2IMask`, bits 0 to 3 of `crF2BMask`, bits 1 to 4, 6 and 7 of `crFPCnvFx2FlMask`,
bits 1, 3, 4 and 7 of `crFPCnvFl2FxMask`, and the same bits of the four flag registers. No instruction ever raises these flags. The reverse does not hold:
bits 4 and 6 of `srFPNlf` are never raised either, and the words have them.

### Switches outside the core

Two registers of the tile change what a core's instructions do. The host sets them. A core reset leaves them, and in a new hardware context they start
as 0.

- Bit 0 of `Core_Processor_Bus` (0x32038) has to be 1, or `lda.tm` and `st.tm` [stop the core](tile/registers.md#the-bus-has-to-be-on).
- `Accumulator_Control` (0x36060) chooses the neighbours that the cascade comes from and goes to.

### Is there more?

Three sources list registers of a core:

- AMD's register map of the tile, in the version of aie-codegen ([register headers](differences.md#register-headers)), has all registers of the tables
  above except `core_id`; `cntr` is there as the timer. Of the state that no instruction names it has only `pc`, `fc` and `lci`. No word outside
  of this map holds a register, as far as a core can read ([no hidden registers](tile/registers.md#no-hidden-registers)). The core's own bus does
  not reach the core's register file, so this says nothing of unlisted words there.
- AMD's manual of AIE-ML v2 (AM027), the next generation, lists the same special registers and two more, `F` (128 bits) and `G` (64 bits), for the MX6
  format. AIE2P has neither: they are not in its register map, and no undefined opcode that was run shows a sign of such a register.
- llvm-aie's description of AIE2PS, the same next generation, defines a register `lci`, but no instruction with an operand for it.

AM020 and AM027 mention three rows of the state table: the FIFOs of the cascade, those of the stream switch, and an arbiter for each memory bank. They do
not say how many words a program can leave in a FIFO, in which order the arbiter serves, or what a reset leaves. Of the other rows, the sources have only
what a register of the tile shows (`pc`, `fc`, `lci`, a wait for a lock, a broken lock). The rest was found as results that the documented state did not
explain. State that changed no result and no cycle in any test can still be missing.
