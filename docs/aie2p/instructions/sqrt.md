---
title: Scalar approximate square root
mnemonics: [sqrt]
defs: ["SQRT_.*"]
summary: The square root of an fp32 value in a general register, within 0.9 ulp, with optional fixed-point operands.
group: Scalar functions and conversions
control: {crFPNlfMask: "which flags reach srFPNlf", s2: "fraction bits of a fixed-point input (.fx2flt forms)", s3: "fraction bits of a fixed-point result (.flt2fx forms)", crFPCnvFx2FlMask: "which flags reach srFPCnvFx2Fl", crFPCnvFl2FxMask: "which flags reach srFPCnvFl2Fx"}
status: {srFPNlf: "sticky: 1 zero result, 2 infinite result, 4 invalid input, 32 inexact", srFPCnvFx2Fl: "fixed-point input, sticky: 1 zero, 32 inexact", srFPCnvFl2Fx: "fixed-point result, sticky: 1 zero, 4 NaN, 32 inexact, 64 saturated"}
api: ["aie::sqrt", "sqrt", "_sqrtf", "__builtin_aie2p_sqrtf"]
see_also: [invsqrt, inv, mov-float-fixed]
---
## Description

`sqrt d, s` computes the square root of an fp32 value from a table of quadratics. It is at most 0.873 ulp away from the exact root, and for
90.2% of the inputs it is the correctly rounded value. The mantissa and the parity of the exponent choose the result's mantissa; the
exponent is halved.

The converting forms are those of [inv](inv.md): `s.fx2flt, s2` takes an int32 with `s2` fraction bits, `d.flt2fx, s3`
gives an int32 with `s3` fraction bits. Each equals `mov .fx2flt`, `sqrt`, `mov .flt2fx` in a row, results and flags.

## Operation

The `.fx2flt` forms first do `s = fx2flt(s, s2)` and the `.flt2fx` forms last do `d = flt2fx(d, s3)`, each with its own flags
([both functions](mov-float-fixed.md#operation)). The evaluator is that of [inv](inv.md), with other tables; the listing and the
tables below give every result bit for bit.

    sign, e, m = s >> 31, (s >> 23) & 0xFF, s & 0x7FFFFF
    if e == 255 and m:      d = s | 0x00400000,       flags = 4            # the NaN, made quiet
    elif e == 0:            d = sign << 31,           flags = 1            # zero or denormal: keeps the sign
    elif sign:              d = 0xFFC00000,           flags = 4            # negative, -inf included
    elif e == 255:          d = s,                    flags = 2            # +inf
    else:
        odd = (e - 127) & 1                  # x = y * 4**half with y in [1, 4)
        half = (e - 127 - odd) >> 1
        S = significand(odd, m)              # the value S * 2**-23 of sqrt(y)
        top = S >> 24                        # 1 if S rounded up to 2
        d = (127 + half + top) << 23 | (0 if top else S & 0x7FFFFF)
        flags = 32
    srFPNlf |= flags & crFPNlfMask

    significand(odd, m):                                # integers throughout, >> drops bits
        first, C0, C1, C2 = the segment that holds m    # the tables below: y in [2, 4) if odd, else y in [1, 2)
        square_shift, slope_shift = (3, 14) if odd else (4, 15)
        x = m - first
        T1 = (C1 * x) >> slope_shift
        T2 = (C2 * (((x >> square_shift) ** 2) >> 12)) >> 14
        return (C0 + T1 - T2) >> 4

### Segments

Four segments to a line, each as `C0 C1 C2`. A line starts with the `first` of its first segment; the others follow at the
segments' width. For `y` in [1, 2) the first 5/8 of the mantissa range have segments half as wide as the rest; for `y` in [2, 4) all
segments have one width.

`y` in [1, 2):

    # 40 segments of width 2**17
    0x000000   134217736 262140 4048   135262248 260116 3956   136298752 258142 3880   137327440 256204 3780
    0x080000   138348472 254316 3704   139362032 252464 3620   140368264 250658 3556   141367344 248882 3464
    0x100000   142359408 247148 3396   143344608 245450 3332   144323080 243786 3264   145294960 242158 3208
    0x180000   146260384 240560 3144   147219480 238990 3072   148172368 237454 3020   149119168 235946 2964
    0x200000   150059992 234466 2904   150994952 233014 2848   151924160 231590 2800   152847720 230190 2748
    0x280000   153765736 228816 2704   154678296 227468 2660   155585512 226140 2612   156487464 224836 2564
    0x300000   157384248 223556 2528   158275944 222298 2484   159162656 221058 2440   160044448 219840 2396
    0x380000   160921408 218644 2364   161793616 217466 2328   162661152 216302 2276   163524080 215164 2256
    0x400000   164382480 214040 2216   165236424 212932 2180   166085976 211842 2144   166931200 210770 2112
    0x480000   167772168 209712 2072   168608944 208672 2048   169441584 207650 2032   170270152 206640 2000
    # 12 segments of width 2**18
    0x500000   171094712 205638 1950   172732016 203690 1896   174353952 201794 1843   175960936 199951 1793
    0x600000   177553376 198157 1744   179131656 196413 1702   180696152 194713 1658   182247224 193055 1616
    0x700000   183785200 191440 1576   185310416 189865 1540   186823176 188328 1503   188323792 186825 1463

`y` in [2, 4):

    # 64 segments of width 2**17
    0x000000   189812536 185362 1432   191289704 183929 1398   192755544 182531 1367   194210328 181164 1339
    0x080000   195654288 179826 1306   197087672 178519 1280   198510704 177240 1254   199923608 175988 1228
    0x100000   201326600 174761 1202   202719880 173560 1178   204103648 172384 1155   205478104 171230 1132
    0x180000   206843416 170101 1110   208199784 168991 1086   209547368 167905 1066   210886344 166839 1047
    0x200000   212216872 165793 1028   213539104 164767 1009   214853208 163758  989   216159312 162771  975
    0x280000   217457584 161797  955   218748144 160843  939   220031136 159905  923   221306688 158984  908
    0x300000   222574928 158078  891   223835984 157189  879   225089984 156311  862   226337024 155451  849
    0x380000   227577240 154603  834   228810728 153770  821   230037608 152950  810   231257968 152144  797
    0x400000   232471936 151348  784   233679584 150567  772   234881032 149795  757   236076360 149039  750
    0x480000   237265672 148290  736   238449048 147554  724   239626584 146829  715   240798360 146115  706
    0x500000   241964456 145412  697   243124968 144716  684   244279960 144032  674   245429520 143357  664
    0x580000   246573720 142693  658   247712632 142037  648   248846336 141389  638   249974896 140751  630
    0x600000   251098384 140122  623   252216872 139500  615   253330416 138886  604   254439088 138281  597
    0x680000   255542952 137684  590   256642064 137094  581   257736488 136514  578   258826288 135939  570
    0x700000   259911520 135370  560   260992240 134809  553   262068496 134258  550   263140360 133709  541
    0x780000   264207872 133169  535   265271088 132635  528   266330056 132107  520   267384832 131586  514

## Control and status

No control register changes a result: `crRnd` and `crSat` have no effect. The masks only gate their status registers, bit by bit.
`s2` and `s3` are signed 6-bit numbers (-32..31).

A flag that passes its mask also raises a core [event](../core/events.md#events-of-the-flags) if it is invalid input in `srFPNlf`, or
saturation or NaN in `srFPCnvFl2Fx`. The other flags, and all of `srFPCnvFx2Fl`, raise none.

## Corner cases

* Every positive normal input sets "inexact", exact squares too (`sqrt(1)`, `sqrt(4)`).
* A denormal counts as a zero of its sign: the result is that zero, for a negative denormal too (no "invalid"). `sqrt(-0)`
  is -0.
* A zero raises "zero result" (`inv` and `invsqrt` raise "division by zero" and "infinite result" for it).
* No result overflows or underflows: they lie between 2**-63 and 2**64.
* Exact squares have exact roots: `sqrt(k * k)` is `k` for every integer `k` whose square is an fp32 value, also with `k * k` scaled by any
  power of 4.

Accuracy over all positive normal inputs, against the exact root:

| maximum error | mean error | maximum relative error | mean relative error | correctly rounded |
|---|---|---|---|---|
| 0.873 ulp | 0.264 ulp | 9.53e-8 (2^-23.3) | 2.23e-8 (2^-25.4) | 90.2% |

The function is monotonic over all inputs: it never decreases as x grows.

## Timing

All that [inv](inv.md#timing) says about timing holds here too:

- One of `inv`, `sqrt` and `invsqrt` can start every cycle, also in a bundle with `vexp2` or `vtanh`.
- The converting forms have their result in cycle 4 like the plain one. They read `s3` and the masks of `srFPNlf` and `srFPCnvFl2Fx` in
  cycle 4 too, so a write up to 2 cycles after the instruction counts.
- A `mov .flt2fx` issued 3 cycles after a `.flt2fx` form needs the one float-to-fixed converter in the same cycle. Both destinations
  get the `mov`'s number, and the first conversion's flags are lost.
- The result of `sqrt` is lost if a `mul`, `mac`, `msc` or converting `mov` is issued 2 cycles after it, or a `mova` into a general
  register 3 cycles after it: they take its [write port](../core/hazards.md#write-ports).

## Notes

Peano selects `sqrt` for `__builtin_aie2p_sqrtf` (`aie::sqrt`, `_sqrtf`). `__builtin_sqrtf` and `sqrtf` call the library's
`sqrtf`, not the instruction. `sqrt(int, sft1, sft2)` of `aie2p_nlf.h` compiles to `mov .fx2flt`, `sqrt`, `mov .flt2fx`, never to
a converting form: 8 cycles instead of 4 (see [inv](inv.md#notes)).

The function is neither correctly rounded nor IEEE's square root, and AM027 states no accuracy for it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/sqrt.svg)

### `sqrt` `{d0}.flt2fx, s3, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `sqrt ${d0}.flt2fx, s3, $s0` | `SQRT_mOptConvDel_mRx` | `s0[4:0] d0[4:0] 0010001000` |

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

### `sqrt` `{d0}.flt2fx, s3, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `sqrt ${d0}.flt2fx, s3, ${s0}.fx2flt, s2` | `SQRT_mOptConvDel_mRx_mOptConv` | `s0[4:0] d0[4:0] 0011001000` |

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

### `sqrt` `d0, s0`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `sqrt $d0, $s0` | `SQRT_mRx` | `s0[4:0] d0[4:0] 0000001000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 4 |
| `s0` | read | `r0`-`r31` | 1 |
| `crFPNlfMask` | read | always | 4 |
| `srFPNlf` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_sqrtf`.

### `sqrt` `d0, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `sqrt $d0, ${s0}.fx2flt, s2` | `SQRT_mRx_mOptConv` | `s0[4:0] d0[4:0] 0001001000` |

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

Of the forms `SQRT_mOptConvDel_mRx`, `SQRT_mOptConvDel_mRx_mOptConv` of `sqrt`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova`, some forms of `mov` | this one |

Of the forms `SQRT_mRx`, `SQRT_mRx_mOptConv` of `sqrt`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 3 cycles later | `mova` | this one |

<!-- end table -->
