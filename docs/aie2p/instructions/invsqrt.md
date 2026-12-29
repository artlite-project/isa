---
title: Scalar approximate reciprocal square root
mnemonics: [invsqrt]
defs: ["INVSQRT_.*"]
summary: 1 / sqrt(x) of an fp32 value in a general register, within 0.96 ulp, with optional fixed-point operands.
group: Scalar functions and conversions
control: {crFPNlfMask: "which flags reach srFPNlf", s2: "fraction bits of a fixed-point input (.fx2flt forms)", s3: "fraction bits of a fixed-point result (.flt2fx forms)", crFPCnvFx2FlMask: "which flags reach srFPCnvFx2Fl", crFPCnvFl2FxMask: "which flags reach srFPCnvFl2Fx"}
status: {srFPNlf: "sticky: 1 zero result, 2 infinite result, 4 invalid input, 32 inexact, 128 division by zero", srFPCnvFx2Fl: "fixed-point input, sticky: 1 zero, 32 inexact", srFPCnvFl2Fx: "fixed-point result, sticky: 1 zero, 4 NaN, 32 inexact, 64 saturated"}
api: ["aie::invsqrt", "invsqrt", "__builtin_aie2p_invsqrt"]
see_also: [sqrt, inv, mov-float-fixed]
---
## Description

`invsqrt d, s` computes `1 / sqrt(s)` of an fp32 value from a table of quadratics. It is at most 0.958 ulp away from
the exact value, and for 89.5% of the inputs it is the correctly rounded value.

The converting forms are those of [inv](inv.md): `s.fx2flt, s2` takes an int32 with `s2` fraction bits, `d.flt2fx, s3`
gives an int32 with `s3` fraction bits. Each equals `mov .fx2flt`, `invsqrt`, `mov .flt2fx` in a row, results and flags.

## Operation

The `.fx2flt` forms first do `s = fx2flt(s, s2)` and the `.flt2fx` forms last do `d = flt2fx(d, s3)`, each with its own flags
([both functions](mov-float-fixed.md#operation)). The evaluator is that of [inv](inv.md), with other tables; the listing and the
tables below give every result bit for bit.

    sign, e, m = s >> 31, (s >> 23) & 0xFF, s & 0x7FFFFF
    if e == 255 and m:      d = s | 0x00400000,       flags = 4                  # the NaN, made quiet
    elif e == 0:            d = sign << 31 | 0x7F800000, flags = 128 | 2         # zero or denormal: keeps the sign
    elif sign:              d = 0xFFC00000,           flags = 4                  # negative, -inf included
    elif e == 255:          d = 0,                    flags = 1                  # +inf
    else:
        odd = (e - 127) & 1                  # x = y * 4**half with y in [1, 4)
        half = (e - 127 - odd) >> 1
        S = significand(odd, m)              # the value S * 2**-24 of 1 / sqrt(y)
        top = S >> 24                        # 1 only for y == 1
        d = (126 - half + top) << 23 | (0 if top else S & 0x7FFFFF)
        flags = 32
    srFPNlf |= flags & crFPNlfMask

    significand(odd, m):                                # integers throughout, >> drops bits
        first, C0, C1, C2 = the segment that holds m    # the tables below: y in [2, 4) if odd, else y in [1, 2)
        square_shift = 3 if odd else 4
        x = m - first
        T1 = (C1 * x) >> 14
        T2 = (C2 * (((x >> square_shift) ** 2) >> 12)) >> 14
        return (C0 - T1 + T2) >> 5

### Segments

Four segments to a line, each as `C0 C1 C2`. A line starts with the `first` of its first segment; the others follow at the
segments' width. Segments are half as wide as in the rest up to m = 1/2 for `y` in [1, 2) and up to m = 1/8 for `y` in [2, 4)
(m is the mantissa as a fraction).

`y` in [1, 2):

    # 64 segments of width 2**16
    0x000000   536870924 524272 48576   534785980 518192 47744   532725144 512224 46784   530687944 506368 45888
    0x040000   528673948 500632 45120   526682696 494992 44224   524713784 489464 43456   522766792 484040 42688
    0x080000   520841300 478704 41856   518936948 473480 41152   517053316 468336 40320   515190060 463296 39680
    0x0C0000   513346792 458336 38912   511523176 453472 38272   509718856 448688 37568   507933500 443992 36928
    0x100000   506166764 439376 36352   504418348 434840 35712   502687912 430376 35072   500975172 425992 34496
    0x140000   499279820 421680 33856   497601564 417448 33408   495940120 413280 32832   494295212 409184 32320
    0x180000   492666552 405152 31808   491053892 401184 31232   489456960 397280 30720   487875512 393440 30208
    0x1C0000   486309300 389664 29696   484758072 385952 29312   483221592 382288 28736   481699624 378688 28352
    0x200000   480191956 375144 27904   478698352 371656 27520   477218608 368224 27136   475752496 364840 26688
    0x240000   474299808 361504 26240   472860352 358224 25856   471433924 354992 25472   470020324 351808 25088
    0x280000   468619364 348672 24768   467230864 345584 24384   465854628 342536 24000   464490476 339528 23552
    0x2C0000   463138252 336576 23232   461797760 333664 22976   460468840 330792 22656   459151336 327960 22272
    0x300000   457845072 325176 22080   456549892 322424 21760   455265636 319704 21376   453992168 317032 21120
    0x340000   452729320 314392 20800   451476956 311792 20544   450234928 309224 20224   449003088 306696 20032
    0x380000   447781308 304192 19648   446569456 301736 19456   445367376 299304 19200   444174960 296904 18880
    0x3C0000   442992068 294544 18752   441818576 292208 18496   440654360 289896 18112   439499300 287624 17920
    # 32 segments of width 2**17
    0x400000   438353280 285376 17600   436087864 280972 17152   433857236 276688 16736   431660464 272504 16320
    0x480000   429496748 268428 15904   427365240 264452 15520   425265152 260572 15136   423195724 256788 14784
    0x500000   421156204 253088 14400   419145912 249488 14112   417164124 245964 13760   415210184 242524 13440
    0x580000   413283432 239160 13120   411383264 235876 12832   409509076 232668 12544   407660272 229532 12256
    0x600000   405836272 226464 12000   404036556 223468 11744   402260556 220532 11488   400507772 217656 11200
    0x680000   398777724 214856 11008   397069880 212104 10752   395383796 209412 10528   393719024 206780 10304
    0x700000   392075104 204204 10112   390451580 201672 9888   388848080 199200 9696   387264172 196776 9504
    0x780000   385699460 194400 9312   384153568 192072 9120   382626112 189792 8960   381116732 187552 8768

`y` in [2, 4):

    # 16 segments of width 2**16
    0x000000   379625076 370720 8608   378150808 366424 8448   376693564 362200 8288   375253056 358064 8128
    0x040000   373828940 354000 7968   372420908 350008 7808   371028680 346104 7680   369651952 342264 7520
    0x080000   368290424 338496 7392   366943840 334800 7264   365611916 331168 7136   364294392 327600 7008
    0x0C0000   362991008 324096 6880   361701508 320648 6752   360425660 317264 6624   359163232 313952 6528
    # 56 segments of width 2**17
    0x100000   357913948 310668 6360   355454032 304308 6148   353044148 298160 5940   350682624 292220 5752
    0x180000   348367856 286468 5560   346098340 280908 5384   343872604 275524 5216   341689260 270308 5052
    0x200000   339546988 265256 4896   337444508 260360 4748   335380616 255616 4612   333354120 251004 4464
    0x280000   331363936 246540 4340   329408968 242200 4208   327488204 237992 4096   325600640 233896 3972
    0x300000   323745352 229924 3868   321921424 226060 3760   320127972 222300 3652   318364172 218648 3556
    0x380000   316629200 215092 3460   314922296 211632 3364   313242704 208268 3284   311589688 204984 3192
    0x400000   309962576 201788 3108   308360696 198680 3036   306783396 195648 2960   305230048 192688 2880
    0x480000   303700064 189808 2816   302192856 186992 2740   300707876 184252 2676   299244564 181576 2616
    0x500000   297802420 178964 2552   296380912 176412 2492   294979580 173920 2428   293597936 171488 2372
    0x580000   292235524 169112 2320   290891904 166792 2272   289566648 164520 2216   288259348 162304 2168
    0x600000   286969588 160136 2124   285696988 158012 2072   284441176 155940 2028   283201776 153912 1988
    0x680000   281978432 151924 1944   280770812 149980 1900   279578568 148076 1860   278401396 146216 1824
    0x700000   277238960 144392 1788   276090976 142608 1752   274957124 140856 1712   273837132 139144 1684
    0x780000   272730716 137464 1648   271637600 135816 1612   270557528 134204 1584   269490228 132620 1552

## Control and status

No control register changes a result: `crRnd` and `crSat` have no effect. The masks only gate their status registers, bit by bit.
`s2` and `s3` are signed 6-bit numbers (-32..31).

A flag that passes its mask also raises a core [event](../core/events.md#events-of-the-flags) if it is invalid input or division by zero in
`srFPNlf`, or saturation or NaN in `srFPCnvFl2Fx`. The other flags, and all of `srFPCnvFx2Fl`, raise none.

## Corner cases

* Every positive normal input sets "inexact", powers of four too, whose results are exact.
* A denormal counts as a zero of its sign: it gives an infinity of that sign with "division by zero", for a negative denormal
  too (no "invalid").
* No result overflows or underflows: they lie between 2**-64 and 2**63.

Accuracy over all positive normal inputs, against the exact value:

| maximum error | mean error | maximum relative error | mean relative error | correctly rounded |
|---|---|---|---|---|
| 0.958 ulp | 0.267 ulp | 8.25e-8 (2^-23.5) | 2.34e-8 (2^-25.3) | 89.5% |

The function is not monotonic at one place in each pair of binades: the input after `0x3fefffff` (1.875 - 2^-23) gives a
result one ulp *larger* (`0x3f3af4ba` then `0x3f3af4bb`), and so does this pair times any power of 4. The input lies at a segment boundary.
`inv` and `sqrt` are monotonic.

## Timing

All that [inv](inv.md#timing) says about timing holds here too:

- One of `inv`, `sqrt` and `invsqrt` can start every cycle, also in a bundle with `vexp2` or `vtanh`.
- The converting forms have their result in cycle 4 like the plain one. They read `s3` and the masks of `srFPNlf` and `srFPCnvFl2Fx` in
  cycle 4 too, so a write up to 2 cycles after the instruction counts.
- A `mov .flt2fx` issued 3 cycles after a `.flt2fx` form needs the one float-to-fixed converter in the same cycle. Both destinations
  get the `mov`'s number, and the first conversion's flags are lost.
- The result of `invsqrt` is lost if a `mul`, `mac`, `msc` or converting `mov` is issued 2 cycles after it, or a `mova` into a general
  register 3 cycles after it: they take its [write port](../core/hazards.md#write-ports).

## Notes

`aie::invsqrt` of a vector runs one `invsqrt` per lane. `x * invsqrt(x)` is no substitute for `sqrt(x)` at 0: it multiplies 0 by
infinity. Peano never forms the converting forms: `invsqrt(int, sft1, sft2)` of `aie2p_nlf.h` is three instructions, 8 cycles
instead of 4 (see [inv](inv.md#notes)).

The function is neither correctly rounded nor IEEE arithmetic, and AM027 states no accuracy for it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/invsqrt.svg)

### `invsqrt` `{d0}.flt2fx, s3, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `invsqrt ${d0}.flt2fx, s3, $s0` | `INVSQRT_mOptConvDel_mRx` | `s0[4:0] d0[4:0] 0110001000` |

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

### `invsqrt` `{d0}.flt2fx, s3, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `invsqrt ${d0}.flt2fx, s3, ${s0}.fx2flt, s2` | `INVSQRT_mOptConvDel_mRx_mOptConv` | `s0[4:0] d0[4:0] 0111001000` |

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

### `invsqrt` `d0, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `invsqrt $d0, $s0` | `INVSQRT_mRx` | `s0[4:0] d0[4:0] 0100001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `crFPNlfMask` | read | always | 4 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_invsqrt`.

### `invsqrt` `d0, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `invsqrt $d0, ${s0}.fx2flt, s2` | `INVSQRT_mRx_mOptConv` | `s0[4:0] d0[4:0] 0101001000` |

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

Of the forms `INVSQRT_mOptConvDel_mRx`, `INVSQRT_mOptConvDel_mRx_mOptConv` of `invsqrt`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova`, some forms of `mov` | this one |

Of the forms `INVSQRT_mRx`, `INVSQRT_mRx_mOptConv` of `invsqrt`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova` | this one |

<!-- end table -->
