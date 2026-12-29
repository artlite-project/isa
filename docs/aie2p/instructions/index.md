---
title: Instructions
summary: The pages of the instructions, by mnemonic.
---

Each page describes the instructions that share an operation: what they calculate, their edge cases, their timing, and for every form the
encoding, the operands with their cycles and the conflicts with other instructions. [All forms](list.md) are in one table.

<!-- table: pages -->

## Scalar arithmetic

| mnemonics | page | what they do |
|---|---|---|
| `abs` | [Scalar absolute value](abs.md) | The absolute value of a signed 32-bit register; srCarry takes the input's sign. |
| `add` | [Scalar add of an immediate](add-immediate.md) | Adds a 7-bit signed constant to a 32-bit register and writes the carry to srCarry. |
| `add.nc` | [Add without carry, in the move slot](add-nc.md) | Adds a register and a register or an 8-bit constant into any scalar or address register, without touching srCarry. |
| `add`, `adc`, `sub`, `sbc` | [Scalar add and subtract, with and without carry](add-sub.md) | Adds or subtracts two 32-bit registers and writes the carry or the borrow to srCarry. |
| `eq`, `ne`, `lt`, `ltu`, `ge`, `geu`, `eqz`, `nez` | [Scalar comparisons](compare.md) | Compares two 32-bit registers, or one with zero, and writes 1 or 0 to a register. |
| `clz`, `clb`, `popcount` | [Count leading zeros, leading sign bits and set bits](count-bits.md) | Counts a register's leading zeros, its leading bits equal to the sign, or its 1 bits. |
| `divs` | [Division step](divs.md) | One step of restoring division; 32 of them divide two unsigned 32-bit numbers. |
| `extend.s8`, `extend.s16`, `extend.u8`, `extend.u16` | [Scalar sign and zero extension](extend.md) | Widens the low 8 or 16 bits of a register to 32 bits, with sign or with zeros. |
| `and`, `or`, `xor` | [Scalar bitwise logic](logic.md) | Bitwise AND, OR or XOR of two 32-bit registers. |
| `mul`, `mac`, `msc` | [Scalar multiply, multiply-add and multiply-subtract](mul.md) | The low 32 bits of a 32 x 32 bit product, alone or added to or subtracted from a register. |
| `sel.eqz`, `sel.nez` | [Scalar select](select.md) | Copies one of two registers, chosen by whether r27 is zero. |
| `ashl`, `lshl` | [Scalar shifts](shift.md) | Shifts a 32-bit register left or right by a signed amount from a register; ashl keeps the sign on a right shift. |

## Scalar functions and conversions

| mnemonics | page | what they do |
|---|---|---|
| `inv` | [Scalar approximate reciprocal](inv.md) | 1 / x of an fp32 value in a general register, within 1 ulp, with optional fixed-point operands. |
| `invsqrt` | [Scalar approximate reciprocal square root](invsqrt.md) | 1 / sqrt(x) of an fp32 value in a general register, within 0.96 ulp, with optional fixed-point operands. |
| `mov` | [Scalar convert between float and fixed point](mov-float-fixed.md) | Converts a general register between fp32 and a 32-bit fixed-point integer, rounding to nearest even. |
| `sqrt` | [Scalar approximate square root](sqrt.md) | The square root of an fp32 value in a general register, within 0.9 ulp, with optional fixed-point operands. |

## Moves and constants

| mnemonics | page | what they do |
|---|---|---|
| `mov` | [Read the cycle counter](mov-cntr.md) | Copies the tile's 64-bit cycle timer into a pair of general registers. |
| `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6` | [Delayed scalar move](mov-delayed.md) | Copies a scalar or address register into a general register that receives the value N cycles later than from `mov`. |
| `mov`, `mova`, `movx`, `movxm` | [Move an immediate into a register](mov-imm.md) | Writes a sign-extended constant of 11 or 32 bits into a scalar register. |
| `mov` | [Scalar register move](mov.md) | Copies a scalar, address, control, status or exponent register into another, cutting or extending it to the destination's width. |
| `movs` | [Move into an address register from the store unit](movs.md) | Copies a general or address register into an address register, in the st slot. |
| `movx` | [Move into a control register](movx-cr.md) | Writes a general register or a 5-bit constant into one of the control registers, in the alu slot. |

## Control flow and synchronization

| mnemonics | page | what they do |
|---|---|---|
| `acq`, `acq.cond` | [Lock acquire](acq.md) | Waits until a lock's value allows the change asked for, and applies it. |
| `done` | [End of the program](done.md) | Stops the core after four more bundles, until the host or an event starts it again. |
| `event`, `event.error`, `event.warning` | [Event marker](event.md) | Signals an event to the tile's event logic, which traces, counts, broadcasts or acts on it; changes no register or memory. |
| `j` | [Jump](j.md) | Continues at an immediate address or at the address in a pointer register, after five delay slots. |
| `jz`, `jnz` | [Jump on zero or non-zero](jcond.md) | Jumps to an immediate address if a scalar register is zero (jz) or not zero (jnz). |
| `jl` | [Jump and link](jl.md) | Jumps like j and writes the address of the bundle after the delay slots to lr. |
| `jnzd` | [Jump if non-zero and decrement](jnzd.md) | Decrements a counter register and jumps to the address in a pointer register if the counter was not zero. |
| `nop`, `nopa`, `nopb`, `nopm`, `nops`, `nopv`, `nopx`, `nopxm` | [No operation](nop.md) | Fills a bundle or one of its slots and does nothing. |
| `rel`, `rel.cond` | [Lock release](rel.md) | Adds a signed value to a lock. |
| `ret` | [Return](ret.md) | Jumps to the address in lr after five delay slots. |

## Pointer arithmetic

| mnemonics | page | what they do |
|---|---|---|
| `padda.2d`, `paddb.2d`, `padds.2d` | [Pointer add over two dimensions](padd-2d.md) | Advances a pointer by one of two increments, chosen by a counter that runs over a dimension. |
| `padda.3d`, `paddb.3d`, `padds.3d` | [Pointer add over three dimensions](padd-3d.md) | Advances a pointer by one of three increments, chosen by two counters that run over an inner and an outer dimension. |
| `padda`, `paddb`, `padds` | [Pointer add](padd.md) | Adds a modifier register or a constant multiple of 64 to a pointer, modulo 2**20. |
| `paddxm` | [Add to the stack pointer](paddxm.md) | Adds a modifier register or a large constant multiple of 64 to sp, modulo 2**20. |

## Scalar loads and stores

| mnemonics | page | what they do |
|---|---|---|
| `lda.2d`, `lda.2d.s8`, `lda.2d.u8`, `lda.2d.s16`, `lda.2d.u16` | [Scalar load with 2D post-modify](lda-2d.md) | Loads a scalar or mask register and advances the pointer by the 2D rule. |
| `lda.3d`, `lda.3d.s8`, `lda.3d.u8`, `lda.3d.s16`, `lda.3d.u16` | [Scalar load with 3D post-modify](lda-3d.md) | Loads a scalar or mask register and advances the pointer by the 3D rule. |
| `lda.s8`, `lda.u8`, `lda.s16`, `lda.u16` | [Byte and halfword load](lda-ext.md) | Loads a byte or a halfword into a general register, sign- or zero-extended to 32 bits. |
| `lda` | [Scalar and mask register load](lda-scalar.md) | Loads 32 bits into a scalar, address or exponent register, or 128 bits into a mask register, over the load unit A. |
| `lda.tm`, `lda.tm.2d`, `lda.tm.3d` | [Tile register load](lda-tm.md) | Loads a 32-bit register of the core's own tile over the processor bus. |
| `st.2d`, `st.2d.s8`, `st.2d.s16` | [Scalar store with 2D post-modify](st-2d.md) | Stores a scalar, mask, byte or halfword and advances the pointer by the 2D rule. |
| `st.3d`, `st.3d.s8`, `st.3d.s16` | [Scalar store with 3D post-modify](st-3d.md) | Stores a scalar, mask, byte or halfword and advances the pointer by the 3D rule. |
| `st.s8`, `st.s16` | [Byte and halfword store](st-part.md) | Stores the low byte or halfword of a general register, as a read-modify-write in the load unit A. |
| `st` | [Scalar and mask register store](st-scalar.md) | Stores a 32-bit scalar, address or exponent register, or a 128-bit mask register, over the store unit. |
| `st.tm`, `st.tm.2d`, `st.tm.3d` | [Tile register store](st-tm.md) | Writes a 32-bit register of the core's own tile over the processor bus. |

## Vector loads

| mnemonics | page | what they do |
|---|---|---|
| `vlda.2d`, `vlda.2d.128`, `vlda.3d`, `vlda.3d.128`, `vldb.2d`, `vldb.2d.128`, `vldb.3d`, `vldb.3d.128` | [Vector load with 2D or 3D post-modify](vld-2d-3d.md) | Loads 128, 256 or 512 bits at the pointer, then advances the pointer by the 2D or 3D counter rule. |
| `vlda`, `vlda.128`, `vldb`, `vldb.128` | [Vector load](vld.md) | Loads 128, 256 or 512 bits into a vector, accumulator or FIFO register; the address bits below the access size are ignored. |
| `vlda.conv.fp32.bf16`, `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16` | [Vector load with bf16 to fp32 conversion](vlda-conv.md) | Loads 16 or 32 bf16 values into the fp32 lanes of an accumulator. |
| `vlda.ups.2x`, `vlda.ups.4x`, `vlda.2d.ups.2x`, `vlda.2d.ups.4x`, `vlda.3d.ups.2x`, `vlda.3d.ups.4x` | [Vector load with upshift (memory to accumulator)](vlda-ups.md) | Loads 32 or 64 bytes and puts every lane, shifted left, into an accumulator lane of twice (2x) or four times (4x) its width. |
| `vldb.4x16.lo`, `vldb.4x16.hi`, `vldb.4x32.lo`, `vldb.4x32.hi`, `vldb.4x64.lo`, `vldb.4x64.hi` | [Parallel table lookup](vldb-4x.md) | Reads 8 bytes at each of four addresses taken from the lanes of a vector register, in one ldb instruction. |
| `vldb.unpack`, `vldb.2d.unpack`, `vldb.3d.unpack` | [Vector load with unpack (double the lane width on the way in)](vldb-unpack.md) | Loads 32 or 64 bytes and sign- or zero-extends every lane to twice its width (4 to 8 bits or 8 to 16 bits). |

## Vector stores

| mnemonics | page | what they do |
|---|---|---|
| `vst.2d`, `vst.2d.128`, `vst.3d`, `vst.3d.128` | [Vector store with 2D or 3D post-modify](vst-2d-3d.md) | Stores 128, 256 or 512 bits at the pointer, then advances the pointer by the 2D or 3D counter rule. |
| `vst.conv.bf16.fp32`, `vst.2d.conv.bf16.fp32`, `vst.3d.conv.bf16.fp32` | [Vector store with fp32 to bf16 conversion](vst-conv.md) | Rounds the 16 or 32 fp32 lanes of an accumulator to bf16 and stores them. |
| `vst.pack`, `vst.2d.pack`, `vst.3d.pack` | [Vector store with pack (halve the lane width on the way out)](vst-pack.md) | Narrows every lane of a vector to half its width (16 to 8 bits or 8 to 4 bits) and stores the 32 or 64 bytes. |
| `vst.srs.2x`, `vst.srs.4x`, `vst.2d.srs.2x`, `vst.2d.srs.4x`, `vst.3d.srs.2x`, `vst.3d.srs.4x` | [Vector store with shift, round and saturate (accumulator to memory)](vst-srs.md) | Shifts every accumulator lane right, rounds it, narrows it to half (2x) or a quarter (4x) of its width and stores the 32 or 64 bytes. |
| `vst`, `vst.128` | [Vector store](vst.md) | Stores 128, 256 or 512 bits of a vector, accumulator or FIFO register; the address bits below the access size are ignored. |

## Loads and stores through a FIFO

| mnemonics | page | what they do |
|---|---|---|
| `vlda.fill.512`, `vldb.fill.512` | [FIFO fill](vld-fill.md) | Loads the next 64-byte line of an unaligned stream into a load FIFO, without taking anything out. |
| `vlda.pop.512`, `vlda.pop.512.2d`, `vlda.pop.512.3d`, `vlda.pop.544`, `vlda.pop.544.2d`, `vlda.pop.544.3d`, `vlda.pop.576`, `vlda.pop.576.2d`, `vlda.pop.576.3d`, `vlda.pop.640`, `vlda.pop.640.2d`, `vlda.pop.640.3d`, `vlda.pop.704`, `vlda.pop.704.2d`, `vlda.pop.704.3d`, `vldb.pop.512`, `vldb.pop.512.2d`, `vldb.pop.512.3d`, `vldb.pop.544`, `vldb.pop.544.2d`, `vldb.pop.544.3d`, `vldb.pop.576`, `vldb.pop.576.2d`, `vldb.pop.576.3d`, `vldb.pop.640`, `vldb.pop.640.2d`, `vldb.pop.640.3d`, `vldb.pop.704`, `vldb.pop.704.2d`, `vldb.pop.704.3d` | [FIFO pop (unaligned vector load)](vld-pop.md) | Takes 64 to 88 bytes from a load FIFO at any byte address, loading at most one 64-byte line on the way. |
| `vldb.fillx.512`, `vldb.popx.512` | [Sliding-window FIFO load](vldb-fillx.md) | Unaligned loads for windows that overlap; the bytes that the next window shares with this one stay in lfe, so each window costs one or two loads. |
| `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d` | [FIFO flush](vst-flush.md) | Writes the bytes waiting in the store FIFO to memory; the 1D, 2D and 3D forms then jump the output pointer. |
| `vst.push.544.conv.bfp16ebs16.ebs8`, `vst.push.544.conv.bfp16ebs16.fp32`, `vst.push.576.conv.bfp16ebs8.fp32`, `vst.flush.512.conv`, `vst.flush.512.conv.2d`, `vst.flush.512.conv.3d` | [Block floating point into the vector store FIFO](vst-push-conv.md) | Converts 64 lanes to block floating point and appends the 68 or 72 bytes to an unaligned stream in memory; the matching flush writes what is left. |
| `vst.push.512`, `vst.push.544`, `vst.push.576` | [FIFO push (unaligned vector store)](vst-push.md) | Appends 64, 68 or 72 bytes to an unaligned output stream and stores the 64-byte line that became complete. |

## Streams and cascade

| mnemonics | page | what they do |
|---|---|---|
| `mov.cph`, `mov.cph.nb`, `mov.cph.tlast`, `mov.cph.nb.tlast` | [Write a control packet header to the stream](mov-control-header.md) | Builds the header word of a control packet (register read or write over streams) from an address, a length, an operation and a response id, and sends it. |
| `mov.ph`, `mov.ph.nb`, `mov.ph.tlast`, `mov.ph.nb.tlast` | [Write a packet header to the stream](mov-packet-header.md) | Builds the header word of a packet-switched stream packet from a stream id, a packet type and the core's own position, and sends it. |
| `mov`, `mov.nb` | [Read a word from the stream](stream-read.md) | Takes the next 32-bit word of the core's stream input into a scalar register, waiting for it or not. |
| `mov`, `mov.nb`, `mov.tlast`, `mov.nb.tlast` | [Write a word to the stream](stream-write.md) | Sends a scalar register as a 32-bit word on the core's stream output, with or without TLAST, waiting for room or not. |
| `vadd`, `vsub`, `vadd.f`, `vsub.f` | [Accumulator add and subtract of a cascade word](vadd-cascade.md) | Adds to a 2048-bit accumulator, or subtracts from it, a 512-bit cascade word placed in one of its quarters. |
| `vaddmac`, `vaddmsc`, `vaddmac.f`, `vaddmsc.f` | [Vector multiply-accumulate with the cascade as second accumulator](vaddmac-cascade.md) | Adds an accumulator, a 512-bit cascade word placed in a quarter of a second one, and the products of vmul, or subtracts the products. |
| `vmov` | [Send to the cascade](vmov-mcd.md) | Sends a 512-bit register to the neighbouring core over the cascade. |
| `vmov`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3` | [Receive from the cascade into a part of an accumulator](vmov-scd-acc.md) | Takes a 512-bit cascade word into one part of a 1024-bit or 2048-bit accumulator register and clears the other parts. |
| `vmov` | [Receive from the cascade](vmov-scd.md) | Takes the next 512-bit word of the cascade input into a vector register or a quarter of an accumulator register. |

## Vector arithmetic and comparison

| mnemonics | page | what they do |
|---|---|---|
| `vabs_gtz.8`, `vabs_gtz.16`, `vabs_gtz.32`, `vabs_gtz.sz3` | [Vector absolute value, with the greater-than-zero mask](vabs.md) | Takes the absolute value of every lane and writes the mask of the lanes greater than zero. |
| `vadd.8`, `vadd.16`, `vadd.32` | [Vector integer add](vadd.md) | Adds two 512-bit vectors lane by lane, wrapping at the lane width. |
| `vaddsub.8`, `vaddsub.16`, `vaddsub.32`, `vaddsub.sz3` | [Vector add or subtract, chosen per lane](vaddsub.md) | Adds or subtracts each lane of two vectors, one bit of a scalar register per lane saying which. |
| `vband`, `vbor` | [Vector bitwise and, or](vbitwise.md) | The bitwise AND or OR of two 512-bit vectors. |
| `vbneg_ltz.s8`, `vbneg_ltz.s16`, `vbneg_ltz.s32`, `vbneg_ltz.sz3` | [Vector bitwise not, with the less-than-zero mask](vbneg.md) | Inverts every bit of a vector and writes the mask of the lanes that were negative. |
| `veqz.8`, `veqz.16`, `veqz.32` | [Vector compare with zero](veqz.md) | Writes a bit mask of the lanes of a vector that are zero. |
| `vlt.8`, `vlt.16`, `vlt.32`, `vlt.bf16`, `vge.8`, `vge.16`, `vge.32`, `vge.bf16` | [Vector compare, less than and greater or equal](vlt.md) | Compares two vectors lane by lane and writes a bit mask to a scalar register. |
| `vmax_lt.8`, `vmax_lt.16`, `vmax_lt.32`, `vmax_lt.bf16`, `vmax_lt.sz3`, `vmin_ge.8`, `vmin_ge.16`, `vmin_ge.32`, `vmin_ge.bf16`, `vmin_ge.sz3` | [Vector maximum and minimum, with the comparison mask](vmax.md) | Takes the larger or the smaller of two vectors lane by lane and records which lanes came from the second one. |
| `vmaxdiff_lt.8`, `vmaxdiff_lt.16`, `vmaxdiff_lt.32`, `vmaxdiff_lt.sz3` | [Vector difference clipped at zero by comparison](vmaxdiff.md) | Writes s1 - s2 where s1 is at least s2 and 0 elsewhere, with a mask of the lanes where s1 is less. |
| `vneg_gtz.8`, `vneg_gtz.16`, `vneg_gtz.32`, `vneg_gtz.sz3` | [Vector negate, with the greater-than-zero mask](vneg.md) | Negates every lane of a vector and writes the mask of the lanes that were greater than zero. |
| `vsel.8`, `vsel.16`, `vsel.32`, `vsel.sz3` | [Vector select by a mask](vsel.md) | Takes each lane from one of two vectors, as the bit of a mask register says. |
| `vsub_lt.8`, `vsub_lt.16`, `vsub_lt.32`, `vsub_lt.sz3`, `vsub_ge.8`, `vsub_ge.16`, `vsub_ge.32`, `vsub_ge.sz3` | [Vector subtract with a comparison mask](vsub-lt.md) | Subtracts two vectors lane by lane and writes the mask of s1 < s2 or s1 >= s2 in the same instruction. |
| `vsub.8`, `vsub.16`, `vsub.32` | [Vector integer subtract](vsub.md) | Subtracts the second vector from the first lane by lane, wrapping at the lane width. |

## Moves and permutations of vectors

| mnemonics | page | what they do |
|---|---|---|
| `vbcst.8`, `vbcst.16`, `vbcst.32`, `vbcst.64` | [Broadcast a scalar](vbcst.md) | Repeats the low bits of a scalar register in every lane of a vector. |
| `vbcstshfl.8`, `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64` | [Broadcast a scalar and shuffle](vbcstshfl.md) | Repeats a scalar in every lane and shuffles that vector with a vector of zeros, in one instruction. |
| `vclr` | [Accumulator clear](vclr.md) | Writes zeros into a 2048-bit accumulator register. |
| `vextbcst.8`, `vextbcst.16`, `vextbcst.32`, `vextbcst.64`, `vextbcst.128` | [Broadcast a vector lane](vextbcst.md) | Repeats one element of a vector in every lane. |
| `vextbcstshfl.16`, `vextbcstshfl.32`, `vextbcstshfl.64`, `vextbcstshfl.128` | [Broadcast a vector lane and shuffle](vextbcstshfl.md) | Takes one element of a vector, repeats it in every lane and shuffles that vector with zeros, in one instruction. |
| `vextract.8`, `vextract.16`, `vextract.32`, `vextract.64` | [Extract a vector lane to a scalar register](vextract.md) | Copies one element of a vector to a general register, sign- or zero-extended. |
| `vinsert.8`, `vinsert.16`, `vinsert.32`, `vinsert.64` | [Insert a scalar into a vector lane](vinsert.md) | Copies a vector and replaces one element with a scalar register's value. |
| `vmov.d` | [Accumulator register copy](vmov-acc.md) | Copies a 2048-bit accumulator register. |
| `vmov`, `vmov.bus`, `vmov.zero` | [Vector register move](vmov.md) | Copies a vector, mask, accumulator or block floating point register, or a part of one, to another. |
| `vpush.lo.8`, `vpush.lo.16`, `vpush.lo.32`, `vpush.lo.64`, `vpush.hi.8`, `vpush.hi.16`, `vpush.hi.32`, `vpush.hi.64` | [Push a scalar into a vector](vpush.md) | Shifts a vector by one lane and puts a scalar in the lane that becomes free. |
| `vshift.align` | [Sliding-window byte shift](vshift-align.md) | Drops 4, 8, 16 or 32 bytes from the low end of a vector and appends the first bytes of the next one, as far as a byte count says. |
| `vshift` | [Byte shift of two vectors](vshift.md) | Returns 64 consecutive bytes of the concatenation of two vectors, at a byte offset from a register. |
| `vshuffle` | [Vector shuffle](vshuffle.md) | Builds a vector from the lanes of two vectors, in one of 56 fixed permutations selected by a register. |

## Narrowing and widening

| mnemonics | page | what they do |
|---|---|---|
| `vpack` | [Vector pack (halve the lane width)](vpack.md) | Narrows every lane of a vector to half its width (16 to 8 bits or 8 to 4 bits), saturating or truncating. |
| `vsrs.2x`, `vsrs.4x` | [Vector shift, round and saturate (accumulator to vector)](vsrs.md) | Shifts every accumulator lane right, rounds it and narrows it to a vector lane of half (2x) or a quarter (4x) of its width. |
| `vunpack` | [Vector unpack (double the lane width)](vunpack.md) | Sign- or zero-extends every lane of a vector to twice its width (4 to 8 bits or 8 to 16 bits). |
| `vups.2x`, `vups.4x` | [Vector upshift (vector to accumulator)](vups.md) | Sign- or zero-extends every vector lane into an accumulator lane of twice (2x) or four times (4x) its width and shifts it left. |

## Integer multiplication and accumulators

| mnemonics | page | what they do |
|---|---|---|
| `vadd`, `vsub`, `vneg` | [Accumulator add, subtract and negate](vadd-acc.md) | Adds, subtracts or negates 2048-bit accumulators in lanes of 32 or 64 bits. |
| `vaddmac`, `vaddmsc` | [Vector integer multiply-accumulate with a second accumulator](vaddmac.md) | Adds two accumulators and the integer products of vmul, or subtracts the products, in one instruction. |
| `vmac`, `vmsc` | [Vector integer multiply-accumulate and multiply-subtract](vmac.md) | Adds the integer products of vmul to an accumulator, or subtracts them from it. |
| `vmul`, `vnegmul` | [Vector integer multiply](vmul.md) | Sums of integer products (up to 1024 in one instruction) in 64 lanes of 32 bits or 32 lanes of 64 bits, the shape chosen by a configuration word. |

## Floating-point multiplication and accumulators

| mnemonics | page | what they do |
|---|---|---|
| `vadd.f`, `vsub.f`, `vneg.f` | [Accumulator add, subtract and negate of fp32](vadd-f.md) | Adds, subtracts or negates 2048-bit accumulators as 64 lanes of fp32. |
| `vaddmac.f`, `vaddmsc.f` | [Vector multiply-accumulate of bf16 with a second accumulator](vaddmac-f.md) | Adds two fp32 accumulators and bf16 products in one sum, or subtracts the products. |
| `vmul.f`, `vnegmul.f`, `vmac.f`, `vmsc.f`, `vaddmac.f`, `vaddmsc.f` | [Vector multiply and multiply-accumulate of block floating point](vmac-bfp.md) | Sums of products of int8 mantissas in the integer multiplier, scaled by one pair of block exponents per lane and added to fp32 lanes. |
| `vmac.f`, `vmsc.f` | [Vector multiply-accumulate and multiply-subtract of bf16](vmac-f.md) | Adds bf16 products to an fp32 accumulator, or subtracts them from it, lane by lane, with the sum rounded in two steps. |
| `vmul.f`, `vnegmul.f` | [Vector multiply of bf16](vmul-f.md) | Products of bf16 elements, lane by lane, as fp32 numbers in an accumulator register. |

## Floating-point conversions and functions

| mnemonics | page | what they do |
|---|---|---|
| `vconv.bf16.fp32` | [Vector convert fp32 to bf16](vconv-bf16-fp32.md) | Rounds the 16 or 32 fp32 lanes of an accumulator to bf16 lanes, in the rounding mode of crRnd. |
| `vconv.bfp16ebs8.fp32`, `vconv.bfp16ebs16.fp32` | [Vector convert fp32 to block floating point](vconv-bfp-fp32.md) | Converts 64 fp32 lanes to int8 mantissas with one exponent for every 8 or 16 lanes. |
| `vconv.bfp16ebs16.ebs8`, `vconv.bfp16ebs16.last` | [Vector convert bfp16ebs8 to bfp16ebs16](vconv-bfp16ebs16-ebs8.md) | Gives two neighbouring blocks of 8 a common exponent, shifting one half's mantissas right. |
| `vconv.fp32.bf16` | [Vector convert bf16 to fp32](vconv-fp32-bf16.md) | Widens 16 or 32 bf16 lanes into the fp32 lanes of an accumulator. |
| `vexp2` | [Vector approximate 2^x](vexp2.md) | 2^x of 16 fp32 accumulator lanes to 16 bf16 values, by putting x's fixed-point bits into the exponent. |
| `vfloor.s32.bf16` | [Vector floor of bf16 to int32 with a binary scale](vfloor.md) | Computes floor(x * 2**shift) of 16 bf16 lanes as saturated 32-bit integers. |
| `vtanh` | [Vector approximate tanh](vtanh.md) | tanh of 16 fp32 accumulator lanes to 16 bf16 values, x below 0.5 and straight lines up to 4. |

<!-- end table -->
