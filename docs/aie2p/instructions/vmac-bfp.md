---
title: Vector multiply and multiply-accumulate of block floating point
mnemonics: [vmul.f, vnegmul.f, vmac.f, vmsc.f, vaddmac.f, vaddmsc.f]
defs: ["(VMUL|VNEGMUL)_f_vmul_bfp_vmul_bfp_core_(EX_EX|EX_EY|EX_QEY|EY_QEX)",
       "(VMAC|VMSC)_f_vmac_bfp_vmul_bfp_core_(EX_EX|EX_EY|EX_QEY|EY_QEX)",
       "(VADDMAC|VADDMSC)_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_(EX_EX|EX_EY|EX_QEY|EY_QEX)"]
summary: Sums of products of int8 mantissas in the integer multiplier, scaled by one pair of block exponents per lane and added to fp32 lanes.
group: Floating-point multiplication and accumulators
control: {crFPMask: "which of the five flags of a lane reach srFPFlags"}
status: {srFPFlags: "sticky, OR over the lanes: 1 zero, 2 infinity, 4 NaN, 8 flushed to zero, 16 overflow",
         srSparse_of: "set when a compressed operand that is read has a group of 4 elements with more than 2 present; sticky"}
api: ["aie::mul", "aie::mac", "aie::msc", "aie::negmul", "aie::mmul", "mul_8x8_8x8T", "mac_8x8_8x8T_conf", "mul_4x8_8x16T"]
see_also: [vmul, vmul-f, vmac-f, vaddmac-f, vconv-bfp-fp32]
---
## Description

The operands are block floating point registers: int8 mantissas and one exponent byte per block of them. The element with
mantissa `m` in a block with exponent `E` has the value `m * 2**(E - 133)`. The multiplier is the integer one of
[vmul](vmul.md): the configuration word picks the matrix shape, lane `L` gets an integer sum `M` of mantissa products, and
one exponent `ex` of the first operand and one exponent `ey` of the second turn it into the number
`M * 2**(ex + ey - 266)`. That number goes into the fp32 adder of the accumulator, whose 64 lanes are fp32.

| instruction | lane of the 2048-bit result |
|---|---|
| `vmul.f` | product |
| `vnegmul.f` | -product |
| `vmac.f` | acc1 + product |
| `vmsc.f` | acc1 - product |
| `vaddmac.f` | acc1 + acc2 + product |
| `vaddmsc.f` | acc1 + acc2 - product |

The operand forms:

| form | first operand | second operand |
|---|---|---|
| `EX_EX` | `ex<k>`: 64 mantissas (`x<k>`), 8 exponent bytes (`e<k>`) | `ex` |
| `EX_EY` | `ex` | `ey<k>`: `ex<2k>`, then `ex<2k+1>`: 128 mantissas, 16 exponent bytes |
| `EX_QEY` | `ex` | `qey<k>`: `qex<2k>`, then `qex<2k+1>` |
| `EY_QEX` | `ey` | `qex<k>`: the register `ex<k>` and the 128-bit mask `q<k>` |

`vaddmac.f` and `vaddmsc.f` write the register that `acc1` names; the others have a destination of their own.

In the two modes that the intrinsics use, with `X` and `Y` the mantissas, `ex[b]` and `ey[b]` the exponent bytes:

    mul_8x8_8x8T (conf 0x30C):   dst[8r+t]  = 2**(ex[r] + ey[t] - 266) * sum(X[8r+s] * Y[8t+s] for s in range(8))     r, t < 8
    mul_4x8_8x16T (conf 0x3CC):  dst[16r+t] = 2**(ex[r] + ey[t] - 266) * sum(X[8r+s] * Y[8t+s] for s in range(8))     r < 4, t < 16

`Y` is stored transposed: its block `t` is column `t` of the matrix.

![The matrix product of vmul.f with conf 0x30C. The mantissas of s1 are 8 rows of 8, each row with its exponent, those of s2 are 8 columns of 8, each column with its exponent, and lane 8r + t of the result belongs to row r and column t. Lane 21 is the sum of the products of mantissas 16 to 23 of s1 with mantissas 40 to 47 of s2, scaled by the exponents of row 2 and column 5.](../figures/vmac-bfp-matrix.svg)

## Operation

    mode = conf & 0xFE                         # amode (bits 1-2), bmode (3-4), variant (5-7), as in vmul
    X, xe = mantissa bytes and exponent bytes of s1, zero-extended to 128 and 16
    Y, ye = the same of s2; in a compressed mode, of expand(data, mask) of a qex operand

    total[L] = the lane sum of the mode's integer products of X and Y, exactly as vmul computes it: element widths,
               sgn_x, sgn_y, sub_mul, the sub mask bits 16-23; vnegmul.f, vmsc.f and vaddmsc.f invert sub_mul.
               A mode that is not in vmul's tables has total = 0.
    M = total[L] as a 19-bit two's complement number
    ex = xe[xi(mode, L)];  ey = ye[yi(mode, L)]

    # an accumulator the instruction does not have is +0, negated by its sub_acc bit like any other:
    # acc2 of vmac.f and vmsc.f, acc1 and acc2 of vmul.f and vnegmul.f
    a = +0 if zero_acc else acc1
    if shift16: a = a << 16                    # a shift of the fp32 bit pattern (of 64-bit pairs of lanes when amode == 1)
    a = -a if sub_acc1 else a;  b = -acc2 if sub_acc2 else acc2
    dst[L], flags = add(a, b, product(M, ex, ey))     # "The adder" below; in amode 1 and 3: "64-bit lanes" below
    srFPFlags |= flags & crFPMask                     # of all 64 lanes; the flags: "Control and status" below

Which exponent bytes lane `L` reads depends on the mode alone, not on the positions of the mantissas in its sum:

| `conf & 0xFE` | modes | `xi` | `yi` |
|---|---|---|---|
| 0x04, 0x0C, 0x14 | `2,b,0` (b = 0, 1, 2): 8x8x8T | `L // 8` | `L % 8` |
| 0xC4, 0xCC, 0xD4 | `2,b,6`: 4x8x16T | `L // 16` | `L % 16` |
| 0xA4, 0xA8, 0xAC, 0xB4 | `2,b,5`, `0,1,5`: compressed 8x16x8T | `2 * (L // 8)` | `L % 8` |
| all others | | `2 * (L // 16)` | `L % 16` |

`xe` and `ye` have 16 places. An index past the operand's exponent bytes (8 of an `ex` or `qex`, 16 of an `ey` or `qey`) reads an
exponent of 0, which is an ordinary exponent.

### The adder

The three terms are added by the [adder of vmac.f](vmac-f.md#the-adder): the accumulators are its accumulator terms, and the
product is the term

    sign = M < 0,  e = ex + ey - 127,  magnitude = abs(M) << 11              # value: magnitude * 2**(e - 150)

It takes part in `emax` also when `M == 0`. A product is never infinite. It is NaN when `ex == 255` or `ey == 255`. The lane is
then `r | 0x7F800001` as for every NaN, where `r` is the ordinary sum of the terms.

`M` has at most 19 bits, so `vmul.f` and `vnegmul.f` are exact unless the result leaves the fp32 range. The inner sum is
never rounded, whatever the values in the blocks, because one exponent pair holds for the whole lane. Terms with different block
exponents are never aligned inside an instruction; only the accumulators are aligned with the product. An accumulation rounds twice:
each input onto the grid `2**(emax - 150)`, then the sum to 24 bits. The grid is `2**(ex + ey - 277)` when the product's
exponent is the largest, else the unit in the last place of the largest accumulator.

### 64-bit lanes (amode 1 and 3)

The integer lane `k` (0 to 31) is a pair of fp32 lanes, `2k` and `2k+1`, each of which reads the exponent bytes `xi`, `yi` of
its own number. With `s19(v)` the low 19 bits of `v` as a signed number and `>>` the arithmetic shift:

    total = the lane sum;  S = the part of it from the second half of the lane's products: in the 32 x 16 bit modes
            the products of the upper 16 bits of x, else the products from index max(2, n // 2) on (n products per lane)
    32 x 16 bit modes:  A = s19(total - S),  B = s19(S >> 16),  U = B >> 5
    other modes:        A = s19(total - S),  B = s19(S),        U = 0

    d = emax - e in the upper lane 2k+1, where e = ex + ey - 127 of that lane; at most 62

    lane 2k    adds the accumulators and the product A as above, and the number (B << 11) >> d in units of its own grid,
               in the 32 x 16 bit modes shifted 16 bits up
    lane 2k+1  adds the accumulators, the number U at its e (U is not shifted up by 11),
               and 1 if rounding (B << 11) / 2**d to nearest even rounds up

The upper lane differs in its alignment too. It truncates instead of rounding, and shifts `U` as a two's complement number. An
accumulator that is negative after `sub_acc1` or `sub_acc2` counts as the one's complement `~v` of its aligned magnitude `v`, not as
`-v`. This holds for a zero too (`~0 = -1`), also for the +0 of an accumulator input that is missing or zeroed.

These modes read the mantissa bytes of at least one operand as 16-bit or 32-bit integers, so they compute no matrix product
of block floating point values.

### Compressed operands

A compressed mode (the second table of [vmul](vmul.md#operation)) reads its second operand from a `qex`: 64 mantissa bytes, expanded to 128 under
the mask exactly as `vmul`'s `expand` does it with `w = 1` (`w = 2` in `1,1,5` and `1,3,5`). The exponent bytes are not expanded: lane `L` reads
byte `yi` of the register as always, so byte `t` belongs to the block `t` of the expanded matrix. With a `qey`, the modes
that read two compressed operands (`0,0,1`, `0,1,7`, `2,b,7`) put the second one on lanes L+8, and its exponent bytes are
8 to 15.

A compressed mode with an `ex` or `ey` second operand has `total = 0`. A mode that is not compressed reads the mantissa bytes
of a `qex` as they are and ignores the mask.

## Control and status

* Configuration bits 0-13 and 16-23 matter, as listed for `vmul`. `zero_acc`, `sub_acc1`, `sub_acc2` and `shift16` act on
  the fp32 accumulator inputs. On `vmul.f` and `vnegmul.f` they have no effect in 32-bit lanes; in 64-bit lanes `sub_acc1`
  and `sub_acc2` each add -1 to the sum of the upper lane, as `sub_acc2` does on `vmac.f` and `vmsc.f`.
* `sgn_x = 0` or `sgn_y = 0` reads that operand's mantissa bytes as unsigned, 0 to 255.
* `srFPFlags` collects, over all 64 lanes, the flags of each result; `crFPMask` selects which of the five reach it:
  zero (1) for a zero result; infinity (2) with overflow (16), or 2 alone for an infinite accumulator; NaN (4), and then no
  other flag of that lane; underflow (8, with 1) for a result flushed to zero, and for a sum of 0 when the alignment dropped
  nonzero bits of an accumulator or of the product. In 64-bit lanes the bits dropped from `B << 11` count, in the upper lane;
  those dropped from `U` do not: in the upper lane of the 32 x 16 bit modes, bits lost from the product's upper part do not make a
  zero result an underflow. The bf16 instructions behave the same.
* `srSparse_of` is set by a compressed mode with a `qex` or `qey` operand when a group of 4 elements has 3 or 4 present; the
  second half of a `qey` counts only in the modes that read it. The instruction never clears it.
* `crRnd` and `crSat` have no effect.

A flag that passes `crFPMask` also raises a core [event](../core/events.md#events-of-the-flags), except the flag of a flush to zero (8). An
instruction that raises `srSparse_of` raises the event of a sparsity overflow, 70.

## Corner cases

* A block exponent of 255 is not an infinity: every lane that reads it is a NaN, whatever its mantissas are, zeros
  included. No block exponent makes an infinite input; infinities come only from the accumulators or from overflow. So data
  with 0xFF in every byte does produce NaN: with one operand of such bytes, `conf` 0x30C and 0x3CC give 0x7F800001 and flags 4,
  also against a block of zeros.
* The [conversions from fp32](vconv-bfp-fp32.md#corner-cases) give a block the exponent byte 255 when it holds an infinity, a NaN
  or a positive finite value that rounds up to `2**128`. One such value therefore makes a NaN of the whole block here.
* Mantissa -128 is an ordinary value. Exponent 0 is ordinary too: the value is `m * 2**-133`.
* A lane with `M = 0` still takes part in the alignment with its exponents: the accumulators are rounded to multiples of
  `2**(ex + ey - 277)`, so a small one can become 0. A block of zeros as `vconv.bfp16ebs8` writes it (exponent 0) gives a
  grid too fine to matter against ordinary values; a lane whose products cancel under large exponents does not. So a zero block
  should carry a small exponent: a large one left on zero mantissas rounds bits off the accumulator.
* 8-bit mantissas wrap the 19-bit sum only when both operands are read as unsigned (8 * 255 * 255 reads as -4088): signed
  ones reach at most 2^17, one signed and one unsigned operand -261120. Modes with 16-bit elements can wrap it too. `M = -2^18`
  gives `vmul.f` the result -0.
* The 30-bit sum of a 32-bit lane wraps only if `abs(M)` is above 2^18 - 2^14, since two accumulators add less than 2^25 units
  of the grid. Signed mantissas never reach that; it is possible as soon as one operand is unsigned.
* The modes without products still read their exponent bytes: exponent 255 gives NaN there too.
* All 64 lanes are written, those the mode does not use with `M = 0`.

## Timing

The operand cycles are those of the bf16 instructions ([vmac.f](vmac-f.md#timing)): the mantissa and exponent registers and the
configuration word are read in cycle 1, the accumulators in cycle 4, the result is written in cycle 6, and `crFPMask` and
`srFPFlags` are used in cycle 7. A floating point result has no bypass to the accumulator inputs, so a chain of accumulations on one
register runs one instruction every 3 cycles. `srSparse_of` is written in cycle 2: a `mov` can read it 2 cycles after the instruction.

A `vexp2`, a `vtanh` or a `vmov` from a `bm` or `cm` register that is issued 3 cycles after a `vaddmac.f` or `vaddmsc.f` uses the read port of
`acc2` in the same cycle, and the accumulating instruction gets a [wrong `acc2`](../core/hazards.md#the-accumulators).

## Notes

* No setting tells the instruction the block size. A `bfp16ebs16` operand works because the two exponent bytes of a block of 16 are
  equal. The modes of the last row of the table above read only every other byte of `xe`.
* Among the four values of `bmode` in `2,b,0` and `2,b,6`, the values 0, 1 and 2 behave the same; 3 has no products. In other
  modes `bmode` matters in other ways: in `2,b,1` only 3 has products.
* The compressed modes work on block floating point: with at most 2 of every 4 elements of `Y` present, one instruction of the
  mode `2,b,5` is an 8x16x8T product and one of `2,b,7` a 4x16x8T product, twice the inner length of the dense one. Each lane reads
  one exponent byte per operand, so all 16 elements of a row of `X` must share one exponent (`bfp16ebs16`), and all 16 of a column
  of `Y`, whose 8 stored mantissas are one block of the register. No intrinsic or builtin takes a `qex` operand, so these forms
  need assembly. AM027 says that sparsity is not supported for MX block floating point. On this core
  it works with `qex` and `qey` operands.
* `vaddmac.f` aligns and adds its three inputs at once, which can round differently from `vadd.f` followed by `vmac.f`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmac-bfp.svg)

### `vmul.f`, `vnegmul.f` `dst, s1, s2, acc`

Slot `vec`.

| assembly | `s2` | definition | encoding |
|---|---|---|---|
| `vmul.f $dst, $s1, $s2, $acc` | `ex0`-`ex11` | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_EX` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 01001x1` |
| `vmul.f $dst, $s1, $s2, $acc` | `ey0`-`ey5` | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_EY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[2:0] x00101x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `ex0`-`ex11` | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_EX` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 01011x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `ey0`-`ey5` | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_EY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[2:0] x00111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `s1` | read | `ex0`-`ex11` | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_BFP576_BFP1152_ACC2048_mul_conf`, `__builtin_aie2p_BFP576_BFP1152_ACC2048_negmul_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_mul_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_negmul_conf`.

### `vmul.f`, `vnegmul.f` `dst, s1, s2, acc` (`VMUL_f_vmul_bfp_vmul_bfp_core_EX_QEY` .. `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EY_QEX`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmul.f $dst, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_QEY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[0] xxx10101x1` |
| `vmul.f $dst, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VMUL_f_vmul_bfp_vmul_bfp_core_EY_QEX` | `acc[4:0] dst[2:0] 111 s1[2:0] x s2[1:0] xx11001x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_QEY` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[0] xxx10111x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EY_QEX` | `acc[4:0] dst[2:0] 111 s1[2:0] x s2[1:0] xx11011x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### `vmac.f`, `vmsc.f` `dst, acc1, s1, s2, acc`

Slot `vec`.

| assembly | `s2` | definition | encoding |
|---|---|---|---|
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `ex0`-`ex11` | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_EX` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 01001x1` |
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `ey0`-`ey5` | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_EY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[2:0] x00101x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `ex0`-`ex11` | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_EX` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 01011x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `ey0`-`ey5` | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_EY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[2:0] x00111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | `ex0`-`ex11` | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_BFP576_BFP1152_ACC2048_mac_conf`, `__builtin_aie2p_BFP576_BFP1152_ACC2048_msc_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_mac_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_msc_conf`.

### `vmac.f`, `vmsc.f` `dst, acc1, s1, s2, acc` (`VMAC_f_vmac_bfp_vmul_bfp_core_EX_QEY` .. `VMSC_f_vmac_bfp_vmul_bfp_core_EY_QEX`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_QEY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[0] xxx10101x1` |
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VMAC_f_vmac_bfp_vmul_bfp_core_EY_QEX` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] x s2[1:0] xx11001x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_QEY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[0] xxx10111x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VMSC_f_vmac_bfp_vmul_bfp_core_EY_QEX` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] x s2[1:0] xx11011x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, acc2, s1, s2, acc`

Slot `vec`.

| assembly | `s2` | definition | encoding |
|---|---|---|---|
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ex0`-`ex11` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EX` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[3:0] 01000x1` |
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ey0`-`ey5` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EY` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[2:0] x00100x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ex0`-`ex11` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EX` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[3:0] 01010x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ey0`-`ey5` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EY` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[2:0] x00110x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | `ex0`-`ex11` | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_BFP576_BFP1152_ACC2048_addmac_conf`, `__builtin_aie2p_BFP576_BFP1152_ACC2048_addmsc_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_addmac_conf`, `__builtin_aie2p_BFP576_BFP576_ACC2048_addmsc_conf`.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, acc2, s1, s2, acc` (`VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_QEY` .. `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EY_QEX`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_QEY` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[0] xxx10100x1` |
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EY_QEX` | `acc[4:0] acc2[2:0] acc1[2:0] s1[2:0] x s2[1:0] xx11000x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_QEY` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[0] xxx10110x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EY_QEX` | `acc[4:0] acc2[2:0] acc1[2:0] s1[2:0] x s2[1:0] xx11010x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### Conflicts

Of `vmac.f`, `vmsc.f`, `vmul.f`, `vnegmul.f`: none: no port and no unit is shared with another instruction.

Of `vaddmac.f`, `vaddmsc.f`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `acc2` | 4 | 3 cycles later |

<!-- end table -->
