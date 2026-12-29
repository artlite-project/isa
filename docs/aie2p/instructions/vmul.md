---
title: Vector integer multiply
mnemonics: [vmul, vnegmul]
defs: ["VMUL_vmul_cm_core_(X|Y)_(X|Y|QX|QY)", "VNEGMUL_vmul_cm_core_(X|Y)_(X|Y|QX|QY)"]
summary: Sums of integer products (up to 1024 in one instruction) in 64 lanes of 32 bits or 32 lanes of 64 bits, the shape chosen by a configuration word.
group: Integer multiplication and accumulators
control: {}
status: {srSparse_of: "set when a compressed operand that is read has a group of 4 elements with more than 2 present; sticky"}
api: ["aie::mul", "aie::negmul", "aie::mmul", "aie::sliding_mul_ops", "mul_8x8_8x8", "mul_elem_64", "mul_conv_8x8_8ch"]
see_also: [vmac, vaddmac, vadd-acc]
---
## Description

`vmul` multiplies elements of two vector operands and writes sums of the products to an accumulator register `dm0..dm4`
(2048 bits: 64 lanes of 32 bits or 32 lanes of 64 bits, lane 0 at the low end of `bmll`, then `bmlh`, `bmhl`, `bmhh`).
`vnegmul` writes the negated sums. A general register holds the configuration word: it selects the element widths, the
signs, which element of one operand meets which element of the other in which lane (matrix product, element-wise product,
convolution), and which products are negated.

The first operand is a 512-bit `x` register or a 1024-bit `y` register: `y<k>` is `x<2k>` (bytes 0 to 63) and `x<2k+1>`
(bytes 64 to 127). The second is one of:

- `x` or `y`, read as it is;
- `qx<k>`: the register `x<k>` together with the 128-bit mask `q<k>`. A compressed mode takes `x<k>` as compressed data
  and expands it to 1024 bits under the mask; the other modes read `x<k>` and ignore the mask;
- `qy<k>`: `qx<2k>` and `qx<2k+1>`. The modes that are not compressed read the two `x` registers as one 1024-bit operand; a
  compressed mode expands `qx<2k>`, and some of them `qx<2k+1>` too, each to 1024 bits under its own mask.

A 512-bit operand is zero-extended to 1024 bits. All 2048 bits of the destination are written; the lanes a mode does not use,
and all lanes of a mode that is not in the tables below, become 0.

## Operation

The configuration word:

| bits | name | meaning |
|---|---|---|
| 0 | zero_acc | the first accumulator input reads as 0 (`vmac`, `vaddmac`, `vadd`, ...; no effect on `vmul`) |
| 1-2 | amode | 0: 32-bit lanes; 1: 64-bit lanes; 2: 32-bit lanes, the layouts of block floating point operands; 3: 64-bit lanes, no products |
| 3-4 | bmode | with amode, the element widths |
| 5-7 | variant | the shape |
| 8 | sgn_y | the second operand's elements are signed |
| 9 | sgn_x | the first operand's elements are signed |
| 10 | shift16 | the first accumulator input is shifted left by 16 bits |
| 11 | sub_mul | negate all products |
| 12 | sub_acc1 | negate the first accumulator input |
| 13 | sub_acc2 | negate the second accumulator input |
| 16-23 | sub mask | negate groups of partial products |
| 14, 15, 24-31 | | not read |

The instruction:

    mode = conf & 0xFE                        # amode, bmode, variant
    X = bytes of s1, zero-extended to 128 bytes, as elements of the mode's x width, signed if sgn_x
    Y = the same of s2 with the y width and sgn_y; in a compressed mode, of expand(data, mask, w) of a qx operand
        elements are little-endian, element 0 first; of the 4-bit elements 2i is the low half of byte i, 2i + 1 the high half
    dst[L] = sum over the lane's products (i, j, g) of +-X[i] * Y[j]          mod 2**32 (amode 0, 2) or 2**64 (amode 1)
    a product is negated if bit 16 + g is set XOR sub_mul XOR (the mnemonic is vnegmul)

    where the sub mask table below gives two bits g_lo and g_hi, the product is the sum of two parts, each with its own sign:
    32-bit x:   X[i] = lo + hi,  lo = X[i] mod 2**16 (unsigned),  hi = X[i] - lo:   +-(lo * Y[j]) +-(hi * Y[j])
    mode 2,3,1: Y[j] = lo + hi,  lo = Y[j] mod 2**4,              hi = Y[j] - lo:   +-(X[i] * lo) +-(X[i] * hi)

The modes, with `L` the accumulator lane and `X`, `Y` elements of the widths given. "r x s x c" is a matrix product of an
r x s and an s x c matrix, result and first operand row-major (lane `c * row + column`, `X[s * row + k]`); a `T` marks a
second operand stored column by column (`Y[s * column + k]`), no `T` row by row (`Y[c * k + column]`). The full list of
products of every lane, with their sub mask bits, is in [multiplier_modes.json](../../../data/aie2p/multiplier_modes.json).

There are 30 mode words for an `x` or `y` operand and 12 for a compressed one.

![The elements that lane 0 and the last lane of each mode multiply and add](../figures/multiplier-modes.svg)

| amode, bmode, variant | `conf & 0xFE` | x, y bits | lane L | what | intrinsic (`aie2p_vmult.h`) |
|---|---|---|---|---|---|
| 0,0,0 | 0x00 | 8, 4 | `16r+t`: sum s<16 `X[16r+s] Y[16s+t]` | 4x16x16, [other results on Krackan](#modes-that-no-intrinsic-uses) | none |
| 0,1,0 | 0x08 | 8, 8 | `8r+t`: sum s<8 `X[8r+s] Y[8s+t]` | 8x8x8 | mul_8x8_8x8 |
| 0,1,1 | 0x28 | 8, 8 | `X[L] Y[L] + X[64+L] Y[64+L]` | element-wise, 2 terms | mul_elem_64, mul_elem_64_2 |
| 0,1,2 | 0x48 | 8, 8 | `8r+c`: sum s<8 `X[8(r+s)+c] Y[8s+c]` | convolution, 8 channels | mul_conv_8x8_8ch |
| 0,1,4 | 0x88 | 8, 8 | sum s<8 `X[L+s] Y[s]` | convolution, 64 outputs | mul_conv_64x8 |
| 0,1,6 | 0xC8 | 8, 8 | `16r+t`: sum s<8 `X[8r+s] Y[16s+t]` | 4x8x16 | mul_4x8_8x16 |
| 0,2,0 | 0x10 | 16, 8 | `8r+t`: sum s<4 `X[4r+s] Y[8s+t]` | 8x4x8 | mul_8x4_4x8 |
| 0,2,1 | 0x30 | 16, 8 | `16r+4t+c`: sum s<4 `X[16r+4s+c] Y[16s+4t+c]` | 4x4x4, 4 channels | mul_4x4_4x4_4ch |
| 0,3,0 | 0x18 | 16, 16 | `8r+t`: sum s<2 `X[2r+s] Y[8s+t]` | 8x2x8 | mul_8x2_2x8 |
| 0,3,1 | 0x38 | 16, 16 | `X[L] Y[L]` | element-wise | mul_elem_64 |
| 1,0,0 | 0x02 | 32, 16 | `8r+t`: sum s<2 `X[2r+s] Y[8s+t]` | 4x2x8 | mul_4x2_2x8 |
| 1,0,1 | 0x22 | 32, 16 | `2k+p`: `X[2k] Y[2k+p] + X[2k+1] Y[2k+1-p]` | complex, element-wise | none |
| 1,1,0 = 1,3,0 | 0x0A, 0x1A | 16, 16 | `8r+t`: sum s<4 `X[4r+s] Y[8s+t]` | 4x4x8 | mul_4x4_4x8 (1,3,0) |
| 1,1,1 = 1,3,1 | 0x2A, 0x3A | 16, 16 | `8r+c`: sum s<4 `X[8(r+s)+c] Y[8s+c]` | convolution, 8 channels | mul_conv_4x4_8ch (1,3,1) |
| 1,1,2 = 1,3,2 | 0x4A, 0x5A | 16, 16 | `X[L] Y[L] + X[32+L] Y[32+L]` | element-wise, 2 terms | mul_elem_32, mul_elem_32_2 (1,3,2) |
| 1,1,3 = 1,3,3 | 0x6A, 0x7A | 16, 16 | sum s<4 `X[L+s] Y[s]` | convolution, 32 outputs | mul_conv_32x4 (1,3,3) |
| 1,1,4 = 1,3,4 | 0x8A, 0x9A | 16, 16 | `2k+p`: sum over h in (0, 32) of `X[h+2k] Y[h+2k+p] + X[h+2k+1] Y[h+2k+1-p]` | complex, element-wise, 2 terms | none |
| 1,2,0 | 0x12 | 16, 8 | `8r+t`: sum s<8 `X[8r+s] Y[8s+t]` | 4x8x8 | mul_4x8_8x8 |
| 2,b,0 (b = 0, 1, 2) | 0x04, 0x0C, 0x14 | 8, 8 | `8r+t`: sum s<8 `X[8r+s] Y[8t+s]` | 8x8x8T | none |
| 2,b,6 | 0xC4, 0xCC, 0xD4 | 8, 8 | `16r+t`: sum s<8 `X[8r+s] Y[8t+s]` | 4x8x16T | none |
| 2,3,1 | 0x3C | 8, 8 | `X[2L] Y[2L]`, both unsigned | element-wise, the low bytes of halfwords | none |

No intrinsic with a definition reaches the modes `1,0,1`, `1,1,x` (every variant), `1,3,4`, amode 2 or any compressed mode. The builtins
`__builtin_aie2p_*_mul_conf` take the configuration word as an `int`, so every mode without compression is one call away. The
`mul_` and `mac_` intrinsics that use amode 2 (`mul_8x8_8x8T` of bfp16 is `2,1,0`, `mul_4x8_8x16T` is `2,1,6`, `mul_elem_32`
of bf16 is `2,3,1`) emit the [floating point multiply instructions](vmac-bfp.md), which take the same configuration word.

Compressed modes (a `qx` or `qy` second operand; with `x` or `y` they give no product). `Y` indexes the expanded `qx`, for
a `qy<k>` that of `qx<2k>`. Where the last column says "lanes L+8", lane `L + 8` is the same sum over the same elements of
`X` with the expanded `qx<2k+1>` as `Y`; with a `qx` operand those lanes are 0.

| amode, bmode, variant | `conf & 0xFE` | x, y bits | lane L | what | `qx<2k+1>` of a `qy<k>` |
|---|---|---|---|---|---|
| 0,0,1 | 0x20 | 8, 4 | `16r+2t+h` (r<4, t<4, h<2): sum s<32 `X[32r+s] Y[64t+2s+h]` | 4x32x8 | lanes L+8 |
| 0,1,5 = 2,b,5 | 0xA8, 0xA4, 0xAC, 0xB4 | 8, 8 | `8r+t`: sum s<16 `X[16r+s] Y[16t+s]` | 8x16x8T | not read |
| 0,1,7 = 2,b,7 | 0xE8, 0xE4, 0xEC, 0xF4 | 8, 8 | `16r+t` (r<4, t<8): sum s<16 `X[16r+s] Y[16t+s]` | 4x16x8T | lanes L+8 |
| 1,1,5 = 1,3,5 | 0xAA, 0xBA | 16, 16 | `8r+t`: sum s<8 `X[8r+s] Y[8t+s]` | 4x8x8T | not read |
| 1,2,2 | 0x52 | 16, 8 | `8r+t`: sum s<16 `X[16r+s] Y[16t+s]` | 4x16x8T | not read |

![The same for the modes with a compressed operand](../figures/multiplier-modes-compressed.svg)

A `qx<2k+1>` that is not read does not set `srSparse_of` either.

Expansion of a compressed operand (`w` = bytes per element: 2 in the modes with 16-bit `y`, else 1):

    def expand(data, mask, w):                    # data: 64 bytes of x, mask: the 128 bits of q, one per byte of the result
        for g in range(32 // w):                  # groups of 4 elements of the 1024-bit result
            two = data[2*w*g : 2*w*(g+1)]         # every group has its own 2 data elements
            present = [any mask bit of element 4*g + e is set for e in range(4)]
            if sum(present) == 2: the present ones take two[0], two[1] in order
            if sum(present) == 1: it takes two[0] if e < 2, two[1] if e >= 2
            if sum(present) > 2:  the whole group is 0 and srSparse_of is set
            the elements that are not present are 0

With 4-bit elements (`0,0,1`) the expansion works on bytes, so a mask bit covers two elements.

![A group of two data elements D0 and D1 and the four elements it becomes, by mask, element 0 first. 1010: D0, 0, D1, 0. 1100: D0, D1, 0, 0. 0100: 0, D0, 0, 0. 0010: 0, 0, D1, 0. 1110: four zeros, and srSparse_of is set.](../figures/vmul-expansion.svg)

The sub mask (bits 16-23). Let `s` count the products of a lane from 0 in ascending order of the x index and `p = L & 1`. Bit
`16 + g` negates the product:

| modes | g |
|---|---|
| amode 1, 16 x 16 | `4p + s` |
| amode 1, 16 x 8 | `4p + (s >> 1)` |
| amode 1, 32 x 16 | `4p + s` for the low 16 bits of x, `4p + 2 + s` for the high 16 bits |
| amode 0 and 2, 8 x 8 | `4p + 2 (s & 1) + (s >> 2)` |
| amode 0, 8 x 4 | `4p + 2 ((s >> 1) & 1) + (s >> 3)` |
| amode 0, 16 x 8 | `2 (L & 3) + (s >> 1)` |
| amode 0, 16 x 16 | `2 (L & 3) + s` |
| 2,3,1 | `4p` for the low 4 bits of y, `4p + 1` for the high 4 bits |
| compressed | the row of the widths with `2 (s // 4) + k` in place of `s`, `k` = 0 or 1: which of its group's two data elements the y element is |

## Control and status

- The signs: in every mode except `2,3,1`, `sgn_x` and `sgn_y` make each operand signed or unsigned on its own, 4-bit
  elements included.
- `zero_acc`, `shift16`, `sub_acc1`, `sub_acc2` have no effect on `vmul` and `vnegmul`: there is no accumulator input.
- `crSat`, `crRnd` have no effect and no overflow flag is written.
- `srSparse_of` is set only in a compressed mode with a `qx` or `qy` operand. The instruction never clears it. When it sets the flag it also
  raises core event 70 (sparsity overflow); no mask register gates the event ([events](../core/events.md#events-of-the-flags)).

## Corner cases

- The sums wrap modulo 2^32 or 2^64. The 64 lanes of 32 bits are independent; in 64-bit lanes a carry passes from the low to
  the high word.
- A mode that is not in the tables, all of amode 3 included, writes zeros.
- The word 0 is not "no operation": it is the unsigned int8 x int4 product `0,0,0`.
- Of a compressed operand at most half of the expanded elements are present, so the 32 products per lane of `0,0,1` contain at
  most 16 that are not 0: the most one instruction multiplies is 1024 pairs, as in `0,0,0`.
- A register may be both operands, or be a part of both (`y0` and `qx1`); the accumulators may overlap in every combination.
- With `x` as an operand of a mode that reads 1024 bits, the upper 64 bytes are zeros: `0,1,1` gives the plain product
  `X[L] Y[L]`, `1,1,2` likewise.

### Modes that no intrinsic uses

The tables hold for Strix Halo, the chip that was measured. A mode without an intrinsic can do something else on another chip, and one does:

- **Mode `0,0,0` gives other results on Krackan.** This is a report from a Ryzen AI 7 350 (firmware 1.1.2.64), not a measurement of ours. The machine
  code of the report is right on Strix Halo and wrong there. In its `vmac` with the configuration word 0 and two nonzero elements in each row of `x`, the
  lanes 16 to 31 and 48 to 63 kept the accumulator's value, as if they had no products, and the lanes 0 to 15 and 32 to 47 got wrong sums. What the mode
  computes there is not known.
- The same machine gives right results with mode `0,1,6`, from which `mul_4x16_16x16` builds the same product.
- Whether the other modes without an intrinsic are the same on Krackan and Strix Point is not known.

Code for more than one chip uses the modes of the intrinsics.

## Timing

The cycles are the same in every mode, the compressed ones included. The vector operands, the mask and the configuration word are read in
cycle 1. The result is there for the accumulator inputs of an instruction of the `vec` slot (`vmac`, `vadd`, `vmov.d`) issued 2 cycles
later, by [forwarding](../core/timing.md#forwarding), and for a `vmov`, a `vsrs` or a store issued 6 cycles later.

## Notes

- **int8 x int4.** One instruction in mode `0,0,0` is a whole 4x16x16 matrix product of int8 and int4 elements: 1024 multiplications, twice as
  many as with int8 x int8. The second operand is then 128 bytes per instruction, so the gain needs an operand that is used again, or two
  loads per cycle. No intrinsic emits this mode. `mul_4x16_16x16` of `aie2p_vmult.h` builds the same product, bit for bit, from two 4x8x16
  products of int8, two unpacks and a shuffle, and is the form for every chip: mode `0,0,0` gives
  [other results on Krackan](#modes-that-no-intrinsic-uses). The builtin `__builtin_aie2p_I512_I1024_ACC2048_mul_conf(a, b, 0x300)`, with the 256 int4
  elements of `b` in a 1024-bit vector, compiles to the one `vmul`. Its `mac_conf` form accumulates.
- **Other precisions.** The table of precisions in AM027 lists neither int8 x int4 nor int16 x int8. Its text names "512x 4-bit x 4-bit", but no
  mode reads 4-bit elements in the first operand; a footnote of the table says that 4-bit by 4-bit "can be emulated".
- **Compressed operands.** Compressed modes exist for int8 x int4 and int8 x int8 into 32-bit lanes, and for int16 x int8 and int16 x int16 into
  64-bit lanes. There is none for int32 x int16 or for 16-bit elements into 32-bit lanes, although AM027 says that all integer modes support
  sparsity.
- **Compressed operands in Peano.** They need assembly. No builtin takes a `qx` operand. The headers only declare the sparse multiplies that the
  AIE API calls (`mul_8x16_16x8T` and its family with `_sparse` arguments, `aie2p_aie_api_compat.h`), so a call is an undefined symbol. A load
  of a `v128int8_sparse`, whose mask has 128 bits, stops the compiler with "cannot select".
- **Complex numbers.** In the complex modes even lanes are real parts and odd lanes imaginary parts, as are the even and odd elements of both
  operands. The sub mask 0x0A (`OP_TERM_NEG_COMPLEX`) negates the products of two imaginary parts in the real lanes, which gives the complex
  product. The masks 0xA0 (`OP_TERM_NEG_COMPLEX_CONJUGATE_X`) and 0x50 (`.._Y`) negate one of the two products in the imaginary lanes instead.
  The word 0x0A039A is the sum of two cint16 products per pair of lanes. Peano's headers only declare the cint16 intrinsics
  (`mul_elem_16_2`) that the AIE API's cint16 `mmul` calls, so such a call is an undefined symbol too. The builtins with this word compute the
  product.
- **Negation.** A negated sum needs no further instruction: `vnegmul` or bit 11. Single terms of a sum can be subtracted with the sub mask, as far
  as the grouping above separates them.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmul.svg)

### `vmul`, `vnegmul` `dst, s1, s2,acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VMUL_vmul_cm_core_X_QX` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[1:0] xx10001x0` |
| `vmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VMUL_vmul_cm_core_X_QY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[0] xx101001x0` |
| `vmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VMUL_vmul_cm_core_Y_QX` | `acc[4:0] dst[2:0] 111 s1[2:0] 1 s2[1:0] xx11001x0` |
| `vmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VMUL_vmul_cm_core_Y_QY` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[0] xx110101x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VNEGMUL_vmul_cm_core_X_QX` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[1:0] xx10011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VNEGMUL_vmul_cm_core_X_QY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[0] xx101011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VNEGMUL_vmul_cm_core_Y_QX` | `acc[4:0] dst[2:0] 111 s1[2:0] 1 s2[1:0] xx11011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VNEGMUL_vmul_cm_core_Y_QY` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[0] xx110111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### `vmul`, `vnegmul` `dst, s1, s2,acc` (`VMUL_vmul_cm_core_X_X` .. `VNEGMUL_vmul_cm_core_Y_Y`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VMUL_vmul_cm_core_X_X` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 00001x0` |
| `vmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VMUL_vmul_cm_core_X_Y` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[2:0] 001001x0` |
| `vmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VMUL_vmul_cm_core_Y_X` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[3:0] 11001x0` |
| `vmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VMUL_vmul_cm_core_Y_Y` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[2:0] 010101x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VNEGMUL_vmul_cm_core_X_X` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 00011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VNEGMUL_vmul_cm_core_X_Y` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[2:0] 001011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VNEGMUL_vmul_cm_core_Y_X` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[3:0] 11011x0` |
| `vnegmul $dst, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VNEGMUL_vmul_cm_core_Y_Y` | `acc[4:0] dst[2:0] 111 s1[2:0] 0 s2[2:0] 010111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_mul_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_negmul_conf`, `__builtin_aie2p_I1024_I512_ACC2048_mul_conf`, `__builtin_aie2p_I1024_I512_ACC2048_negmul_conf`, `__builtin_aie2p_I512_I1024_ACC2048_mul_conf`, `__builtin_aie2p_I512_I1024_ACC2048_negmul_conf`, `__builtin_aie2p_I512_I512_ACC1024_mul_conf`, `__builtin_aie2p_I512_I512_ACC1024_negmul_conf`, `__builtin_aie2p_I512_I512_ACC2048_mul_conf`, `__builtin_aie2p_I512_I512_ACC2048_negmul_conf`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
