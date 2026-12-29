---
title: Arithmetic
summary: "What the arithmetic instructions share: signs and saturation, rounding, the multiplier's modes, floating-point and block floating point rules, flags and approximations."
---

This page holds the rules that several instructions follow. What one instruction does, with its pseudocode and its timing, is on that instruction's page.

| data | arithmetic | rounding | where a value that does not fit goes |
|---|---|---|---|
| integer lanes, vector add and compare | exact, then cut to the lane | none | wraps; `crSat` has no effect |
| integer accumulators of 32 and 64 bits | exact sums of products | none | wraps |
| narrowing (`vsrs` from an accumulator, `vpack` of a vector) | shift and narrow (`vpack`: narrow only) | `crRnd` (`vsrs` only) | `crSat` |
| vector to accumulator (`vups`) | widen and shift left | none | `crSat` |
| fp32 accumulators (bf16 and block floating point products) | not IEEE, see [the adder](#floating-point-accumulation) | fixed, to nearest even | infinity; results below 2^-126 become zero |
| [float conversions](#infinities-nans-and-denormals) | exact, then rounded | `crRnd`, or fixed | infinity, the largest integer, or a larger block exponent |

## Signed and unsigned lanes

The vector units take the signedness of their lanes from one-bit control registers (0: unsigned, 1: signed). Each family of instructions has a pair:

| pair | used by |
|---|---|
| `vaddSign0`, `vaddSign1` | vector comparisons, minimum, maximum, `vsub_lt`, `vsub_ge`, `vmaxdiff_lt`, `vabs_gtz`; `vextract` to 8 and 16 bits |
| `srsSign0`, `srsSign1` | `vsrs`, `vst.srs` |
| `upsSign0`, `upsSign1` | `vups`, `vlda.ups` |
| `packSign0`, `packSign1` | `vpack`, `vst.pack` |
| `unpackSign0`, `unpackSign1` | `vunpack`, `vldb.unpack` |

The encoding of an instruction names one register of its pair, so both signednesses can be set up at once.

After a core reset the `..Sign0` registers are 0 (unsigned) and the `..Sign1` registers 1 (signed). Compilers never write `vaddSign1`, `srsSign1`,
`upsSign1`, `packSign1` or `unpackSign1`: they rely on the reset value. A program that changes one has to set it back.

The integer multiplier has no such registers. Its signs are bits of the [configuration word](#integer-multiplication). The scalar instructions have
separate mnemonics (`lt`, `ltu`).

## Rounding

`crRnd` (4 bits, 0 after a reset) selects how a value that loses bits is rounded. It is read by [vsrs](../instructions/vsrs.md), by the conversions from
fp32 to [bf16](../instructions/vconv-bf16-fp32.md) and to [block floating point](../instructions/vconv-bfp-fp32.md), by
[vconv.bfp16ebs16.ebs8](../instructions/vconv-bfp16ebs16-ebs8.md), and by the stores that convert in the same way ([vst.srs](../instructions/vst-srs.md),
[vst.conv](../instructions/vst-conv.md), [vst.push.conv](../instructions/vst-push-conv.md)). An exact value is never changed.

| `crRnd` | an inexact value goes to | 2.25 | 2.5 | 3.5 | -2.25 | -2.5 | AIE API name |
|---|---|---|---|---|---|---|---|
| 0 | the value below (toward minus infinity) | 2 | 2 | 3 | -3 | -3 | `floor` |
| 1 | the value above (toward plus infinity) | 3 | 3 | 4 | -2 | -2 | `ceil` |
| 2 | the value toward zero | 2 | 2 | 3 | -2 | -2 | `symmetric_floor` |
| 3 | the value away from zero | 3 | 3 | 4 | -3 | -3 | `symmetric_ceil` |
| 4, 6 | the even neighbour, however near the other is | 2 | 2 | 4 | -2 | -2 | none |
| 5, 7 | the odd neighbour, however near the other is (*round to odd*) | 3 | 3 | 3 | -3 | -3 | none |
| 8 | the nearest; a half toward minus infinity | 2 | 2 | 3 | -2 | -3 | `negative_inf` |
| 9 | the nearest; a half toward plus infinity | 2 | 3 | 4 | -2 | -2 | `positive_inf` |
| 10 | the nearest; a half toward zero | 2 | 2 | 3 | -2 | -2 | `symmetric_zero` |
| 11 | the nearest; a half away from zero | 2 | 3 | 4 | -2 | -3 | `symmetric_inf` |
| 12, 14 | the nearest; a half to even | 2 | 2 | 4 | -2 | -2 | `conv_even` |
| 13, 15 | the nearest; a half to odd | 2 | 3 | 3 | -2 | -3 | `conv_odd` |

The modes 4 to 7, 14 and 15 have no name in Peano's headers, but they work.

Some instructions do not read `crRnd`. [vfloor](../instructions/vfloor.md) always rounds down. The scalar
[conversions between fp32 and fixed point](../instructions/mov-float-fixed.md) always round to nearest even, and so do the fp32 accumulator
instructions. `vups`, `vpack`, `vunpack` and the conversion from bf16 to fp32 have no fraction to round.

**Round to odd** makes a narrowing in two steps exact. The first step rounds with `crRnd` 5, the second to nearest with a shift of at least 2. The result
is that of one step with both shifts, as long as the first step does not overflow. This was compared on a million lanes of 32-bit accumulators, half of
them near a tie: a shift by 10 and then one by 2 gives the result of one shift by 12 in every lane. With `conv_even` in both steps, 28% of these lanes
differ.

## Moves between accumulators and vectors

[vsrs](../instructions/vsrs.md) shifts, rounds and narrows an accumulator into a vector. [vups](../instructions/vups.md) widens a vector into an
accumulator at a chosen binary point. [vpack](../instructions/vpack.md) and [vunpack](../instructions/vunpack.md) halve and double lane widths of
vectors.

Loads and stores can have such a conversion built in: [vlda.ups](../instructions/vlda-ups.md), [vldb.unpack](../instructions/vldb-unpack.md),
[vst.srs](../instructions/vst-srs.md), [vst.pack](../instructions/vst-pack.md), and for floats [vlda.conv](../instructions/vlda-conv.md),
[vst.conv](../instructions/vst-conv.md) and [vst.push.conv](../instructions/vst-push-conv.md). They leave the same registers, flags and memory as the
plain conversion and a plain load or store one after the other. They use the same control registers and set the same sticky flags, and no others. Only
their [timing](timing.md#memory-accesses-and-fused-forms) differs.

What happens to a value that does not fit is set by `crSat`:

| `crSat` | `vsrs` | `vups` | `vpack`, signed lanes | `vpack`, unsigned lanes |
|---|---|---|---|---|
| 0 | wraps | wraps | wraps | wraps |
| 1 | clamps to the full range | clamps to the full range | clamps to the full range | clamps |
| 2 | clamps to the symmetric range | clamps to the full range | wraps | clamps |
| 3 | clamps to the symmetric range | clamps to the full range | clamps to the symmetric range | clamps |

"Wraps" means that the low bits are kept. The symmetric range of a signed `n`-bit lane is -(2^(n-1) - 1) to 2^(n-1) - 1; for an unsigned lane both
ranges are 0 to 2^n - 1. `vups` has no symmetric bound: `crSat` 3 clamps to -2^31 or -2^63 too, and an unsigned source clamps to the signed maximum of
the accumulator lane. UG1079 and the AIE API know the values 0, 1 and 3 only ([differences](../differences.md#ug1079)).

| | shift amounts | flag when a value does not fit |
|---|---|---|
| `vsrs` | right by -4 to 59: the values 60 to 63 of the `s` register shift left by 4 to 1. No bit is lost in that, and saturation and the flag see the true value | `srSRS_of` |
| `vups` | left by 0 to 63; 60 to 63 are left shifts like all others | `srUPS_of` |
| `vpack` | none | none |

The two flags do not follow the same rule at the ends of the range: see [vsrs](../instructions/vsrs.md#control-and-status) and
[vups](../instructions/vups.md#corner-cases). Accumulator lanes are 32 or 64 bits as `crSRSMode` or `crUPSMode` says, and always signed.

## Integer multiplication

[vmul](../instructions/vmul.md), [vmac](../instructions/vmac.md) and [vaddmac](../instructions/vaddmac.md) use one multiplier. It writes sums of
products into 64 lanes of 32 bits or 32 lanes of 64 bits. A general register holds the *configuration word*, which chooses the element widths, the signs
of both operands, the arrangement of the products (matrix, element-wise, convolution, complex) and what is negated. The same word configures the
[bf16](../instructions/vmul-f.md) and [block floating point](../instructions/vmac-bfp.md) multiplies.

A *mode* is written as three numbers, `amode,bmode,variant`, which are the bits 2..1, 4..3 and 7..5 of the word. `amode` alone says what an accumulator
lane is: 32 bits (0 and 2) or 64 bits (1 and 3). There are 30 mode words for ordinary operands and 12 for a compressed second operand; all other words
have no products. [vmul](../instructions/vmul.md#operation) has every bit of the word and every mode.

| lanes | element widths of the two operands (most products in one instruction) | with a compressed second operand |
|---|---|---|
| 32 bits | 8 x 4 (1024), 8 x 8 (512), 16 x 8 (256), 16 x 16 (128) | 8 x 4, 8 x 8 |
| 64 bits | 16 x 8 (256), 16 x 16 (128), 32 x 16 (64) | 16 x 8, 16 x 16 |

- Sums wrap modulo 2^32 or 2^64. There is no saturation, no rounding and no overflow flag.
- `amode` 3 has no products: `vmul` writes zeros, and `vmac` copies, shifts or negates the accumulator. Its lanes add as 64 bits, while the shift of the
  accumulator by 16 bits (bit 10 of the word, `shift16`) shifts each 32-bit half on its own.
- Mode `2,3,1` is the bf16 mode. In the integer instructions it multiplies the low bytes of halfwords, as unsigned numbers whatever the sign bits of the
  word say. Each product is made of two parts, for the low and the high 4 bits of the second operand's byte, and each part has its own negate bit.
- A compressed (sparse) operand has at most 2 of every 4 elements present. If 3 or 4 are present, the group counts as zero and `srSparse_of` is set.
  There is no compressed mode for 32 x 16 bits, or for 16-bit elements into 32-bit lanes.
- The [cascade forms](../instructions/vaddmac-cascade.md) of the accumulator instructions, integer, bf16 and block floating point, compute as the
  register forms do, with the second accumulator input made of the cascade word.
- No intrinsic that Peano's headers define uses the modes `0,0,0` (8 x 4 bits, 1024 products in one instruction; the word is 0x300 for signed operands),
  `1,0,1` and `1,3,4` (complex), `1,1,x`, `amode` 2 on the integer instructions, or any compressed mode. The builtins
  `__builtin_aie2p_*_mul_conf` take the configuration word as an integer, so every mode for ordinary operands is one call away. They take no compressed
  operand. A mode without an intrinsic can differ between the chips: `0,0,0` gives
  [other results on Krackan](../instructions/vmul.md#modes-that-no-intrinsic-uses).

## Floating-point accumulation

A `dm` accumulator holds 64 lanes of fp32. [vmul.f](../instructions/vmul-f.md), [vmac.f](../instructions/vmac-f.md),
[vaddmac.f](../instructions/vaddmac-f.md), [vadd.f](../instructions/vadd-f.md), the [block floating point multiplies](../instructions/vmac-bfp.md) and
their cascade forms all sum in one adder:

1. All inputs are aligned to the largest exponent among them.
2. Each is rounded to nearest even onto that grid.
3. The signed values are added in 30 bits.
4. The sum is rounded once, to 24 bits, nearest even.

There are no guard, round or sticky bits. The exact rules are on [vmac.f](../instructions/vmac-f.md#the-adder). `crRnd` and `crSat` have no effect.

**A product is not normalized when it enters.** A bf16 product has the exponent `ea + eb - 129` (`ea`, `eb`: the factors' exponent fields), 2 or 3 below
the exponent of its value. When that is the largest exponent, the grid is 2 or 3 bits finer than the last place of the product as an fp32. When an
accumulator's exponent is the largest, the grid is that accumulator's last place. This is still so for a product whose value is almost 8 times, in some
cases almost 16 times, as large as the accumulator ([the adder](../instructions/vmac-f.md#the-adder)). AM027 describes the alignment with 23 fraction bits,
which holds for accumulators and not for products ([differences](../differences.md#am027)).

For example, `vmac.f` of `acc` = 2^-22 (1 + 2^-8) (0x34808000) and 2.0 x 2.0 gives 0x40800000. The product's exponent is 127, so the grid is 2^-23. The
accumulator is 2.0078 steps of the grid and rounds to 2. The sum, 2^25 + 2 steps, needs 26 bits. The two that do not fit in 24 are exactly a half, which
rounds to even: 4.0. The exact sum is a little above that half and would round to 0x40800001.

![The adder on 2^-22 (1 + 2^-8) + 2.0 x 2.0, bit by bit. The product has the largest exponent, 127, so the grid ends at 2^-23. The accumulator is aligned to it, and its bit of weight 2^-30 is rounded away. The sum has ones at 2^2 and 2^-22. Its last two bits, 10, do not fit into the 24 bits of the result: a tie, which goes to even, so the result is 4.0, 0x40800000.](../figures/vmac-f-adder.svg)

**Nothing here is IEEE addition.**

- `vadd.f` and `vsub.f` round twice: 1.0 - 2^-24 (1 + 2^-6) gives 0x3F7FFFFE (IEEE: 0x3F7FFFFF), and 0x3FC00001 + 0x3F000001 gives 0x40000000
  (IEEE: 0x40000001).
- The difference of two unequal neighbours can be zero: 0x3FFFFFFF - 0x40000000 gives +0 (IEEE: -2^-23). Sterbenz's lemma does not hold across a power
  of two, so `x - bf16(x)` loses the last bit of an `x` that rounds up to a power of two.
- A sum of zero whose alignment dropped bits raises the underflow flag besides the zero flag (1 | 8), so the flags tell an inexact cancellation from an
  exact one.
- `vneg.f` is an addition of a zero to the negated input, not a flip of the sign bit. A denormal becomes a zero of the opposite sign (flags 1 | 8), a
  NaN comes out as `r | 0x7F800001` (`r`: the sum with the NaN's fields read as a number), and both zeros become +0 (flag 1).

**Inputs that an instruction does not have** are zeros to the adder, and the negate bits of the configuration word act on them. This holds for the second
accumulator input of `vmul.f` and `vmac.f`, and for the part of it that a [cascade word](../instructions/vadd-cascade.md) does not fill.

**64-bit lanes** (`amode` 1 and 3) make the odd fp32 lane the upper half of a pair. Its alignment truncates instead of rounding, and it negates the
aligned value `v` by one's complement, `-v - 1`, also a zero. There:

- `vneg.f` of 1.0 gives 0xBF800001, of +0 it gives -0 with the flags 1 | 8, and of -0 it gives +0 with the flag 1. The even lanes, and all lanes under
  `amode` 0 and 2, give 0xBF800000, +0 and +0.
- A negated absent input is not neutral. So the `sub_acc1` and `sub_acc2` bits change the result of a block floating point `vmul.f`, and `acc1 - 0` of a
  cascade accumulation differs from `acc1` in the upper lanes, as in the register forms.
- In the multiplies, the second half of a lane's sum is shifted by the alignment distance of the upper lane, in the bf16 and in the block floating point
  instructions alike ([vmac, block floating point](../instructions/vmac-bfp.md#64-bit-lanes-amode-1-and-3)).

**Other modes.** The bf16 forms of `vmul.f`, `vmac.f` and `vaddmac.f` multiply bf16 elements only in the mode `2,3,1` (0x3C in the bits 7..1 of the
configuration word). In any other mode they read the integer multiplier's lane sums of the raw register bytes as 19-bit significands, with the exponents of
bf16 elements ([vmul.f](../instructions/vmul-f.md#other-mode-words)). The bits that negate products and the instruction's own negation (`vnegmul.f`,
`vmsc.f`) then have no effect, and a lane underflows where an element's fraction bits are zero. A mode without products still aligns the accumulator to the
exponents of the operands' elements, so it is no plain copy.

A floating-point result takes 3 cycles to the accumulator input of any instruction, an integer result 2 ([timing](timing.md#forwarding)).

## Block floating point

A block floating point vector (an `ex` register) holds 64 signed 8-bit mantissas and an exponent byte `E` for each block of 8 or 16 of them. An element
with the mantissa `m` has the value `m * 2^(E - 133)`. In `bfp16ebs8` a block has 8 elements. In `bfp16ebs16` it has 16, and the register holds its
exponent twice.

![The bytes of 64 elements of bfp16ebs8 and bfp16ebs16 in memory and in an ex register](../figures/bfp16-bytes.svg)

**Multiplication** ([vmac, block floating point](../instructions/vmac-bfp.md)) is the [integer multiplier](#integer-multiplication), with its modes, its
expansion of compressed operands and its signs, followed by the [adder](#floating-point-accumulation) of the bf16 instructions.

- The sum of products of a lane is exact whatever the blocks hold. One exponent of each operand scales the whole lane, so terms with different block
  exponents are never aligned inside an instruction. Only the accumulators are aligned with the product.
- The lane sum is read with 19 bits. Mantissas read as unsigned on both sides wrap it (8 x 255 x 255 reads as -4088), and a sum of -2^18 makes `vmul.f`
  return -0.
- A lane whose sum is 0 still takes part in the alignment, with the exponents `ex` and `ey` of its two blocks. Large exponents round bits off the
  accumulator, or all of it.

**The exponent byte 255 is a NaN for the multiplies**, in every lane that reads it and whatever the mantissas are, zeros included. No exponent byte gives
an infinity. Data whose bytes are all 0xFF is therefore a NaN and not a block of small numbers: the result of a lane that reads it is 0x7F800001 with
flag 4, also against a block of zeros.

**The conversion from fp32** ([vconv.bfp16](../instructions/vconv-bfp-fp32.md)) has no code for an infinity or a NaN. It reads an exponent field of 255 as
a number, `1.fraction * 2^128`: an infinity becomes the mantissa 64 or -64, the NaN 0x7FC00000 the mantissa 96, and the block gets the exponent byte 255.
A block with a positive finite value that rounds up to 2^128 gets it too. One such value therefore makes a NaN of its whole block in the multiplies. For
example, the block of 0x7F7FFFFF and seven times 1.0, rounded to nearest even and multiplied by the identity matrix, gives 0x7F800001 in all 8 lanes. The
flag 16 of `srF2BFlags` marks such a block.

**Compressed operands** work with block floating point too. A `qex` or `qey` register holds the mantissas that are present, at most half of all, and a
mask. The modes are `2,b,5` (an 8 x 16 by 16 x 8 matrix product, the second matrix stored by columns) and `2,b,7` (4 x 16 by 16 x 8), with `b` = 0, 1 or 2
in [vmul's table](../instructions/vmul.md#operation). One instruction then has twice the inner length of the dense form. The 16 elements of a row, and
those of a column, share one exponent. AM027 says that block floating point has no sparsity ([differences](../differences.md#am027)).

**Shuffles.** [vshuffle](../instructions/vshuffle.md) of an `ex` register permutes the exponents by a second selector, in bits 15..8 of the mode. With 0
there, as Peano's `shuffle` of bfp16 vectors leaves it, the mantissas move and the result keeps the first operand's exponents.

## Infinities, NaNs and denormals

| instructions | infinite inputs | NaN inputs | denormal inputs | results in the denormal range |
|---|---|---|---|---|
| fp32 accumulator adder (`vmul.f`, `vmac.f`, `vadd.f`, block forms) | the infinity; a NaN for two of opposite signs | `r \| 0x7F800001`: exponent all ones, bit 0 set, sign and fraction of the ordinary sum `r` | count with their value | flushed to a signed zero |
| [fp32 to bf16](../instructions/vconv-bf16-fp32.md) | kept | the payload is cut to 7 bits without rounding, and is 1 if those are 0; sign kept | count with their value | kept, rounded |
| [bf16 to fp32](../instructions/vconv-fp32-bf16.md) | kept | every bit kept | kept | kept |
| [vfloor](../instructions/vfloor.md) (bf16 to int32) | the largest or smallest integer | 0x7FFFFFFF | count with their value: a negative one gives -1 | |
| [fp32 to block floating point](../instructions/vconv-bfp-fp32.md) | read as a number with the exponent 255 | the same | zero in every rounding mode | |
| [fp32 to fixed point](../instructions/mov-float-fixed.md) (`.flt2fx`) | the largest or smallest integer | 0x7FFFFFFF | zero, flagged inexact | |
| [inv](../instructions/inv.md), [sqrt](../instructions/sqrt.md), [invsqrt](../instructions/invsqrt.md) | exact limits; `sqrt` and `invsqrt` of -infinity give a NaN | the input with bit 22 set (made quiet) | zero of the same sign | zero |
| [vexp2](../instructions/vexp2.md), [vtanh](../instructions/vtanh.md) | exact limits | 0x7F81, for `vtanh` with the input's sign | count with the value of their upper 16 bits | kept; `vexp2` rounds to nearest even |
| [bf16 compare](#bf16-comparisons), `vmax_lt`, `vmin_ge` | above or below all finite numbers | every comparison is false | compared by value | |

## Status flags

The float instructions, the conversions and the compressed multiplies report what happened in status registers. The flags of all lanes of an instruction
are ORed. The accumulator instructions always have 64 lanes in this, also those that a form or a mode does not use. Flags are sticky: they are ORed into
the register in the cycle in which they land, and no instruction clears one but a `mov` into the register. A mask register lets each flag bit through or
not; the masks are all ones after a reset. A mask does nothing else: results do not depend on it.

| register | mask | raised by |
|---|---|---|
| `srFPFlags` | `crFPMask` | the fp32 accumulator instructions |
| `srF2FFlags` | `crF2FMask` | fp32 to bf16 |
| `srF2IFlags` | `crF2IMask` | `vfloor` |
| `srF2BFlags` | `crF2BMask` | the conversions to block floating point; only the value 16 |
| `srFPNlf` | `crFPNlfMask` | `inv`, `sqrt`, `invsqrt` |
| `srFPCnvFl2Fx`, `srFPCnvFx2Fl` | `crFPCnvFl2FxMask`, `crFPCnvFx2FlMask` | the scalar conversions, also those built into `inv`, `sqrt`, `invsqrt` |
| `srSRS_of`, `srUPS_of` | none | `vsrs` and `vst.srs`; `vups` and `vlda.ups` |
| `srSparse_of` | none | a multiply that reads a compressed group with too many elements |

The stores and loads with a conversion built in raise the flags of that conversion. The first four registers have 5 bits, the next three 8 bits, the last
three 1 bit. The bits of the first seven mean:

| value | vector instructions | scalar functions and conversions |
|---|---|---|
| 1 | zero result | zero result |
| 2 | infinite result (accumulator instructions, `vconv.bf16.fp32`) | infinite result (not of the conversions) |
| 4 | NaN | NaN, invalid operation |
| 8 | a nonzero value became zero (underflow) | underflow (`inv` only) |
| 16 | overflow or saturation | |
| 32 | | inexact |
| 64 | | saturated (`.flt2fx`) |
| 128 | | division by zero (`inv`, `invsqrt`) |

- No vector conversion flags an inexact result.
- A NaN lane of the accumulator adder raises only flag 4. An overflow raises 2 and 16, an infinite accumulator input 2 alone.
- In the upper lane of the 32 x 16 bit modes (64-bit lanes), bits dropped from the product's upper part do not make a zero result an underflow. Only
  dropped bits of the accumulators and of the part that goes to the lower lane do, in the bf16 and in the block floating point instructions.
- Most flags that pass their mask also raise a [core event](events.md#events-of-the-flags).

A `mov` into a status register wins against flags that land in the same cycle: those flags are lost. Flags that land later are ORed into the moved value.
To clear the flags of an instruction, the `mov` therefore has to be issued late enough. [Sticky flags](timing.md#sticky-flags) has the distances.

## bf16 comparisons

[vlt and vge](../instructions/vlt.md), [vmax_lt and vmin_ge](../instructions/vmax.md) order bf16 values by their bit patterns, read as numbers of a sign
and a magnitude. This is not IEEE 754's order:

- `-0.0 < +0.0` is true.
- Denormals are compared by value.
- A NaN on either side makes `vlt` and `vge` both false. `vmax_lt` and `vmin_ge` then return the lane of the first source, `s1`: `max(x, NaN)` is `x` and
  `max(NaN, x)` is the NaN. No status flag is written.

`crSat` has no effect on any instruction of the vector add and compare unit, integer or bf16.

## Approximations

No instruction divides floats or takes a root with an exactly rounded result. Five instructions compute approximations. None is correctly rounded or IEEE
arithmetic, and AM027 states no accuracy.

| function | values | how it is computed | error against the exact value |
|---|---|---|---|
| [inv](../instructions/inv.md) | one fp32 | table of quadratics | below 0.995 ulp; 88.3% of the results are correctly rounded |
| [sqrt](../instructions/sqrt.md) | one fp32 | table of quadratics | at most 0.873 ulp; 90.2% |
| [invsqrt](../instructions/invsqrt.md) | one fp32 | table of quadratics | at most 0.958 ulp; 89.5% |
| [vexp2](../instructions/vexp2.md) | 16 fp32 to bf16 | the argument in fixed point added to the bits of 1.0 | -0.54% to +6.15% on bf16 arguments in [-8, 8] |
| [vtanh](../instructions/vtanh.md) | 16 fp32 to bf16 | straight lines in the bf16 bits | up to 8.2% (19.4 bf16 ulp), around 0.5 |

- `inv`, `sqrt` and `invsqrt` evaluate a quadratic polynomial in the same way: two products, each truncated on its own, a constant term that includes the
  rounding offset, and no rounding step. Their tables have 388 segments of three coefficients in all.
- `vexp2` and `vtanh` are short formulas on the upper 16 bits of a lane. Only their test for a NaN reads all 32.
- `crRnd` and `crSat` change no result of the five. The masks of `inv`, `sqrt` and `invsqrt` only gate flags; `vexp2` and `vtanh` raise none.
- `inv` raises inexact for every normal input whose mantissa is not 0, and for 2^127 and -2^127, whose exact reciprocal is a denormal and becomes 0.
  Zeros, denormals, infinities and NaNs do not raise it. `sqrt` and `invsqrt` raise it for every positive normal input, `sqrt(4)` included.
- All five can be computed on a host bit for bit from the descriptions on their pages, for example to fold constants.

The `.flt2fx` forms of `inv`, `sqrt` and `invsqrt` share one conversion unit with `mov .flt2fx`, as `vups` shares one with `vlda.ups`. Two instructions
that need such a unit in the same cycle [disturb each other](hazards.md#conversion-units).

## The carry flag

`srCarry` is written by `add` (with a register or a constant), `adc`, `sub`, `sbc`, `abs` and [jnzd](../instructions/jnzd.md). Of the scalar arithmetic
instructions only `adc` and `sbc` read it, and [add.nc](../instructions/add-nc.md) leaves it alone.

`add r, r, #-k` writes the carry of adding the sign-extended constant, while `sub` of `k` writes a borrow. For every `k` other than 0 one is the
complement of the other. A subtraction of a constant over several words that starts with `add #-k` therefore continues with `adc` of -1, not with `sbc`.

## For compilers and libraries

- Do not fold `vadd.f` or `vsub.f` of constants by IEEE rules, do not reassociate them, and do not replace `x - y == 0` by `x == y`. An exclusive or of
  the sign bit is not equivalent to `vneg.f`: they differ for denormals, zeros and NaNs.
- `crRnd` and `crSat` keep their values until something writes them, so code that needs a mode has to set it. A `crRnd` set for integer shifts also changes
  the conversion from fp32 to bf16, which Peano uses for a scalar cast.
- Give a block of zeros a small exponent. Under a large one it still rounds bits off an accumulator. The conversions write the exponent 0.
