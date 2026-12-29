---
title: Scalar approximate reciprocal
mnemonics: [inv]
defs: ["INV_.*"]
summary: 1 / x of an fp32 value in a general register, within 1 ulp, with optional fixed-point operands.
group: Scalar functions and conversions
control: {crFPNlfMask: "which flags reach srFPNlf", s2: "fraction bits of a fixed-point input (.fx2flt forms)", s3: "fraction bits of a fixed-point result (.flt2fx forms)", crFPCnvFx2FlMask: "which flags reach srFPCnvFx2Fl", crFPCnvFl2FxMask: "which flags reach srFPCnvFl2Fx"}
status: {srFPNlf: "sticky: 1 zero result, 2 infinite result, 4 invalid input, 8 underflow, 32 inexact, 128 division by zero", srFPCnvFx2Fl: "fixed-point input, sticky: 1 zero, 32 inexact", srFPCnvFl2Fx: "fixed-point result, sticky: 1 zero, 4 NaN, 32 inexact, 64 saturated"}
api: ["aie::inv", "inv", "__builtin_aie2p_inv"]
see_also: [sqrt, invsqrt, mov-float-fixed]
---
## Description

`inv d, s` computes the reciprocal of the fp32 value in a general register. It is not IEEE division: the result comes from
a table of quadratics. It is less than 0.995 ulp away from the exact value, and for 88.3% of the inputs it is the correctly rounded
value. The input's mantissa alone chooses the result's mantissa; the exponent is negated.

Three forms convert on the way:

| form | does |
|---|---|
| `inv d, s` | `d = inv(s)` |
| `inv d, s.fx2flt, s2` | `d = inv(fx2flt(s, s2))`: `s` is an int32 with `s2` fraction bits |
| `inv d.flt2fx, s3, s` | `d = flt2fx(inv(s), s3)`: `d` is an int32 with `s3` fraction bits |
| `inv d.flt2fx, s3, s.fx2flt, s2` | both |

Each converting form equals the separate instructions (`mov .fx2flt`, `inv`, `mov .flt2fx`), results and flags, and takes no
longer than the plain one. The conversions themselves are on [mov-float-fixed](mov-float-fixed.md).

## Operation

The `.fx2flt` forms first do `s = fx2flt(s, s2)` and the `.flt2fx` forms last do `d = flt2fx(d, s3)`, each with its own flags
([both functions](mov-float-fixed.md#operation)).

    sign, e, m = s >> 31, (s >> 23) & 0xFF, s & 0x7FFFFF
    if e == 255 and m:      d = s | 0x00400000,       flags = 4            # the NaN, made quiet
    elif e == 255:          d = sign << 31,           flags = 1            # 1 / inf = 0
    elif e == 0:            d = sign << 31 | 0x7F800000, flags = 128 | 2   # zero or denormal
    else:
        S = significand(m)                   # 2**23 < S <= 2**24, the value S * 2**-24 of 1 / 1.m
        one = S >> 24                        # 1 only for m == 0
        biased = 253 - e + one
        if biased <= 0:     d = sign << 31,   flags = 1 | 8 | 32           # no denormal results
        else:               d = sign << 31 | biased << 23 | (0 if one else S & 0x7FFFFF)
                            flags = 32 if m else 0
    srFPNlf |= flags & crFPNlfMask

    significand(m):                                     # integers throughout, >> drops bits
        first, C0, C1, C2 = the segment that holds m    # the table below
        x = m - first
        T1 = (C1 * x) >> 14
        T2 = (C2 * (((x >> 2) ** 2) >> 12)) >> 14
        return (C0 - T1 + T2) >> 4

`inv`, `sqrt` and `invsqrt` are one quadratic evaluator over different tables. The two products are truncated separately, and the sum is
truncated to `S`. There is no rounding step: the constant `C0` includes the rounding offset. The listing and the table below give every
result bit for bit.

Example: `s = 0x40490FDB` (pi) has e = 128, m = 0x490FDB, in the segment that starts at 0x490000 with `170943980 212616
1052`. So x = 0xFDB, T1 = 52673, T2 = 16, S = 170891323 >> 4 = 0xA2F983, biased = 125, and d = 0x3EA2F983.

### Segments

Four segments to a line, each as `C0 C1 C2`. A line starts with the `first` of its first segment; the others follow at the
segments' width. The first 5/8 of the mantissa range (`m < 0x500000`) has segments half as wide as the rest.

    # 80 segments of width 2**16
    0x000000   268435462 524272 4050   266354564 516172 3954   264305684 508264 3866   262288082 500532 3776
    0x040000   260301054 492980 3694   258343902 485592 3608   256415966 478376 3532   254516586 471312 3452
    0x080000   252645140 464408 3378   250801014 457652 3304   248983618 451044 3232   247192370 444580 3166
    0x0C0000   245426708 438248 3096   243686094 432056 3032   241969998 425996 2972   240277898 420056 2908
    0x100000   238609300 414240 2846   236963718 408548 2790   235340680 402972 2734   233739724 397508 2678
    0x140000   232160400 392152 2622   230602278 386908 2572   229064928 381764 2518   227547944 376728 2472
    0x180000   226050916 371784 2420   224573458 366940 2374   223115190 362192 2330   221675736 357532 2284
    0x1C0000   220254740 352964 2240   218851844 348484 2200   217466704 344084 2156   216098990 339772 2118
    0x200000   214748374 335540 2080   213414534 331384 2040   212097158 327304 2002   210795946 323300 1966
    0x240000   209510606 319368 1928   208240848 315512 1896   206986386 311724 1864   205746942 307996 1826
    0x280000   204522262 304344 1796   203312068 300752 1764   202116116 297224 1732   200934152 293760 1704
    0x2C0000   199765926 290352 1674   198611210 287004 1644   197469770 283716 1616   196341368 280480 1586
    0x300000   195225792 277304 1562   194122822 274180 1536   193032246 271108 1510   191953852 268088 1486
    0x340000   190887442 265116 1460   189832814 262196 1438   188789780 259324 1414   187758140 256496 1390
    0x380000   186737716 253716 1368   185728322 250980 1346   184729782 248288 1324   183741924 245640 1302
    0x3C0000   182764572 243032 1280   181797568 240472 1264   180840736 237944 1242   179893924 235460 1224
    0x400000   178956978 233012 1202   178029740 230604 1184   177112060 228232 1166   176203796 225900 1150
    0x440000   175304796 223600 1132   174414922 221336 1116   173534042 219108 1100   172662010 216908 1080
    0x480000   171798698 214744 1064   170943980 212616 1052   170097724 210516 1036   169259802 208444 1018
    0x4C0000   168430096 206404 1002   167608488 204400  992   166794852 202416  974   165989082 200468  962
    # 24 segments of width 2**17
    0x500000   165191058 198538  941   163617804 194772  914   162074242 191116  889   160559532 187562  865
    0x580000   159072866 184102  840   157613486 180742  818   156180632 177470  796   154773604 174288  775
    0x600000   153391692 171188  754   152034244 168170  733   150700610 165234  715   149390172 162374  697
    0x680000   148102324 159586  679   146836492 156870  662   145592116 154222  645   144368656 151642  629
    0x700000   143165584 149126  614   141982400 146672  599   140818606 144276  584   139673738 141938  569
    0x780000   138547342 139660  556   137438960 137434  543   136348172 135260  530   135274568 133140  518

## Control and status

No control register changes a result: `crRnd` and `crSat` have no effect. The three masks are 8 bits wide, one per flag
bit, and only gate what reaches their status registers. `s2` and `s3` are read as signed 6-bit numbers
(-32..31).

A flag that passes its mask also raises a core [event](../core/events.md#events-of-the-flags) if it is underflow, invalid input or division by zero in
`srFPNlf`, or saturation or NaN in `srFPCnvFl2Fx`. The other flags, and all of `srFPCnvFx2Fl`, raise none.

## Corner cases

* A denormal input counts as a zero of its sign and gives infinity with "division by zero".
* A finite `|x| > 2**126` gives a zero of the input's sign with the flags 1 | 8 | 32. That includes 2**127, whose reciprocal would be an
  exact denormal. `±2**126` gives `±2**-126` with no flag.
* "Inexact" is set for every normal input whose mantissa is not 0 (such a reciprocal has no exact fp32 value) and for `±2**127`,
  but not for denormals and NaNs. The only results with no flag are the normal reciprocals of powers of two, which are exact.
* A negative input gives the positive input's result with the sign set.
* With `.flt2fx`, an infinite result saturates by its sign (0x7fffffff or 0x80000000), so that `inv` of 0 gives 0x7fffffff
  and of -0 0x80000000. A NaN of either sign gives 0x7fffffff.
* `d` may be the input register.

Accuracy over all normal inputs with a normal result, against the exact 1 / x (the maximum is at the input `0x3FD06F30`):

| maximum error | mean error | maximum relative error | mean relative error | correctly rounded |
|---|---|---|---|---|
| 0.9944 ulp | 0.271 ulp | 1.03e-7 (2^-23.2) | 2.43e-8 (2^-25.3) | 88.3% |

The function is monotonic over all inputs: on positive ones it never increases as x grows.

## Timing

This section holds for `inv`, `sqrt` and `invsqrt` alike.

One of the three, in any form, can start every cycle, with a `vexp2` or `vtanh` in the same bundle: they do not disturb each other.

A converting form has its result in cycle 4, like the plain one; the three separate instructions need 8 cycles. It reads `s2` and
`crFPCnvFx2FlMask` in cycle 1 with its input, but `s3` and the masks of `srFPNlf` and `srFPCnvFl2Fx` only in cycle 4: a `mov` into these
[up to 2 cycles after the instruction](../core/timing.md#when-a-control-register-is-read) still takes effect.

There is one float-to-fixed converter. It serves a `mov .flt2fx` in the `mov`'s cycle 1 and a `.flt2fx` form in that form's
cycle 4, so a `mov .flt2fx` issued 3 cycles after a `.flt2fx` form needs it in the same cycle. *Both* destinations then get the
`mov`'s number, and the flags of the first conversion in `srFPCnvFl2Fx` are not raised.

The result uses the [write port](../core/hazards.md#write-ports) of the general registers that loads, stream reads, `mova`, `mul`, `mac`, `msc` and
the converting `mov`s use too. Of two results that arrive there in one cycle only the one issued last is written; the other destination
keeps its old value, although it is another register. So the result of `inv` is lost if a `mul`, `mac`, `msc`, `mov .flt2fx` or
`mov .fx2flt` follows 2 cycles later, or a `mova` into a general register 3 cycles later. A load into a general register that was
issued 3 cycles before the `inv` loses its own.

## Notes

Peano selects `inv` for `__builtin_aie2p_inv` (`aie::inv`, `inv`), never for `1.0f / x`, which calls the soft-float
`__divsf3`. It has no pattern for the converting forms of `inv`, `sqrt` and `invsqrt`: `inv(int, sft1, sft2)` of `aie2p_nlf.h`
compiles to `mov .fx2flt`, `inv`, `mov .flt2fx`, 8 cycles instead of 4. A compiler gains these cycles if it selects the converting
forms for `flt2fx(inv(fx2flt(x)))` and for its two halves; it may write `s3` up to 2 cycles after the instruction. llvm-aie's machine
description has the forms and reserves the converter for them. `aie::inv` of a vector runs one `inv` per lane (bf16 lanes go to fp32
and back on the vector unit).

The result is a known function of the input bits, so a compiler can evaluate `inv` of a constant exactly. The function is neither
correctly rounded nor IEEE's division, and AM027 states no accuracy for it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/inv.svg)

### `inv` `{d0}.flt2fx, s3, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `inv ${d0}.flt2fx, s3, $s0` | `INV_mOptConvDel_mRx` | `s0[4:0] d0[4:0] 1010001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `m` | read | `s3` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `crFPCnvFl2FxMask` | read | always | 4 |
| `crFPNlfMask` | read | always | 4 |
| `srFPCnvFl2Fx` | bits are set, none is cleared | always | 4 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.

### `inv` `{d0}.flt2fx, s3, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `inv ${d0}.flt2fx, s3, ${s0}.fx2flt, s2` | `INV_mOptConvDel_mRx_mOptConv` | `s0[4:0] d0[4:0] 1011001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `m` | read | `s3` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `m_1` | read | `s2` | 1 |
| `crFPCnvFl2FxMask` | read | always | 4 |
| `crFPCnvFx2FlMask` | read | always | 1 |
| `crFPNlfMask` | read | always | 4 |
| `srFPCnvFl2Fx` | bits are set, none is cleared | always | 4 |
| `srFPCnvFx2Fl` | bits are set, none is cleared | always | 1 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.

### `inv` `d0, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `inv $d0, $s0` | `INV_mRx` | `s0[4:0] d0[4:0] 1000001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `crFPNlfMask` | read | always | 4 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_inv`.

### `inv` `d0, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `inv $d0, ${s0}.fx2flt, s2` | `INV_mRx_mOptConv` | `s0[4:0] d0[4:0] 1001001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `m` | read | `s2` | 1 |
| `crFPCnvFx2FlMask` | read | always | 1 |
| `crFPNlfMask` | read | always | 4 |
| `srFPCnvFx2Fl` | bits are set, none is cleared | always | 1 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.

### Conflicts

Of the forms `INV_mOptConvDel_mRx`, `INV_mOptConvDel_mRx_mOptConv` of `inv`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova`, some forms of `mov` | this one |

Of the forms `INV_mRx`, `INV_mRx_mOptConv` of `inv`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova` | this one |

<!-- end table -->
