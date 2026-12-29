---
title: Scalar convert between float and fixed point
mnemonics: [mov]
defs: ["MOV_alu_mv_alu_(flt2fx|fx2flt)"]
summary: Converts a general register between fp32 and a 32-bit fixed-point integer, rounding to nearest even.
group: Scalar functions and conversions
control: {crFPCnvFl2FxMask: "which flags reach srFPCnvFl2Fx", crFPCnvFx2FlMask: "which flags reach srFPCnvFx2Fl"}
status: {srFPCnvFl2Fx: "flt2fx, sticky: 1 zero result, 4 NaN input, 32 inexact, 64 saturated", srFPCnvFx2Fl: "fx2flt, sticky: 1 zero, 32 inexact"}
api: ["float2fix", "fix2float", "__builtin_aie2p_flt2fx", "__builtin_aie2p_fx2flt"]
see_also: [vfloor]
---
## Description

`mov r, r.flt2fx, s3` turns an fp32 value into the int32 nearest to `x * 2**s3`; `mov r, r.fx2flt, s2` turns an int32
into the fp32 nearest to `x * 2**-s2`. The shift register is fixed (`s3` for flt2fx, `s2` for fx2flt) and its 6 bits are
read as a signed number, -32..31: the number of fraction bits of the fixed-point side.

## Operation

x is the value of the source register, r the destination.

    flt2fx:                                     # x: fp32, r: int32
        shift = sign_extend(s3, 6)
        if isnan(x):    r = 2**31 - 1;                         f = 4
        elif isinf(x):  r = 2**31 - 1 if x > 0 else -2**31;    f = 32 | 64
        else:
            y = 0 if x is denormal else x
            v = round_half_even(y * 2**shift)
            r = clamp(v, -2**31, 2**31 - 1)
            f = (r == 0) * 1 | (x is denormal or y * 2**shift is not an integer) * 32 | (r != v) * 64
        srFPCnvFl2Fx |= f & crFPCnvFl2FxMask

    fx2flt:                                     # x: int32, r: fp32
        shift = sign_extend(s2, 6)
        r = f32(x * 2**-shift)                  # to 24 significant bits, halves to even
        f = (x == 0) * 1 | (r is not exact) * 32
        srFPCnvFx2Fl |= f & crFPCnvFx2FlMask

## Control and status

Both round to nearest, halves to even, in every setting of `crRnd`; `crSat` has no effect. The masks are 8 bits wide,
one per flag bit: they gate which flags are ORed into the status register and change nothing in the results.

| flag bit | `srFPCnvFl2Fx` | `srFPCnvFx2Fl` |
|---|---|---|
| 1 | zero result | zero |
| 4 | NaN input | |
| 32 | inexact | inexact |
| 64 | saturated | |

The saturated and NaN flags of flt2fx raise a core [event](../core/events.md#events-of-the-flags) when they pass the mask. The flags of
fx2flt raise none.

## Corner cases

* flt2fx: a NaN of either sign gives 0x7fffffff and only flag 4. Infinity sets 32 and 64; a finite value out of range
  sets 64 alone. -2**31 reached exactly sets nothing.
* flt2fx: a denormal input counts as zero, but as an inexact one: it gives 0 with flags 1 and 32. The other conversions
  [treat denormals](../core/arithmetic.md#infinities-nans-and-denormals) in other ways.
* The destination may be the source register.
* fx2flt: `0` gives +0.0 (flag 1). No input overflows or gives a denormal: results lie between 2**-31 and 2**63 in
  magnitude.

## Timing

Both read their mask register and write their status register in cycle 1, so the flags can be read by a move in the next bundle.
A move into the mask register one bundle earlier counts, one in the same bundle does not. A move into the status register in the
same bundle as the conversion wins, and the flags of the conversion are lost. One bundle earlier it is safe.

The result is written in cycle 2, through the [write port](../core/hazards.md#write-ports) of the general registers that loads, stream reads, `mova`,
`mul`, `mac`, `msc`, `inv`, `sqrt` and `invsqrt` use too. A `mova` into a general register one cycle later takes the port, and the result of
the conversion is lost. In the same way the conversion makes an `inv`, `sqrt` or `invsqrt` issued 2 cycles before it lose its result.

There is one float-to-fixed converter, which the `.flt2fx` forms of [inv](inv.md), `sqrt` and `invsqrt` use in their cycle 4. A
`mov .flt2fx` issued 3 cycles after one of them needs it in the same cycle. Both destinations then get the `mov`'s number, and the
earlier instruction's flags in `srFPCnvFl2Fx` are not raised.

## Notes

With `s2 = 0`, fx2flt is IEEE 754's conversion of an int32 to fp32 (C's `(float)v` in the default rounding mode, LLVM's `sitofp`)
for all 2**32 inputs. With `s3 = 0`, flt2fx is `rint(x)` and `lrint(x)` for every x of magnitude below 2**31. More generally,
`(float)v * 2^-k` is one `mov .fx2flt` with `s2 = k`, and `rint(x * 2^k)` is one `mov .flt2fx` with `s3 = k`, for k from -32 to 31.

Peano uses the two instructions only through the intrinsics and lowers `(float)v` and `(int)x` to library calls, although
`(float)v` is a single `mov .fx2flt`. `(int)x` (`fptosi`) truncates toward zero, which flt2fx does not do. The vector conversion of
bf16 to integers, [vfloor](vfloor.md), floors.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-float-fixed.svg)

### `mov` `d0, {s0}.flt2fx, s3`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `mov $d0, ${s0}.flt2fx, s3` | `MOV_alu_mv_alu_flt2fx` | `s0[4:0] d0[4:0] xxx0101000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 2 |
| `s0` | read | `r0`-`r31` | 1 |
| `m` | read | `s3` | 1 |
| `crFPCnvFl2FxMask` | read | always | 1 |
| `srFPCnvFl2Fx` | bits are set, none is cleared | always | 1 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_flt2fx`.

### `mov` `d0, {s0}.fx2flt, s2`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `mov $d0, ${s0}.fx2flt, s2` | `MOV_alu_mv_alu_fx2flt` | `s0[4:0] d0[4:0] xxx1101000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 2 |
| `s0` | read | `r0`-`r31` | 1 |
| `m` | read | `s2` | 1 |
| `crFPCnvFx2FlMask` | read | always | 1 |
| `srFPCnvFx2Fl` | bits are set, none is cleared | always | 1 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fx2flt`.

### Conflicts

Of the form `MOV_alu_mv_alu_flt2fx` of `mov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 3 cycles before | some forms of `inv`, `invsqrt`, `sqrt` | the other |
| 2 cycles before | `inv`, `invsqrt`, `sqrt` | the other |
| 1 cycle later | `mova` | this one |

Of the form `MOV_alu_mv_alu_fx2flt` of `mov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles before | `inv`, `invsqrt`, `sqrt` | the other |
| 1 cycle later | `mova` | this one |

<!-- end table -->
