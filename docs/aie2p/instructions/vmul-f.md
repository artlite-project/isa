---
title: Vector multiply of bf16
mnemonics: [vmul.f, vnegmul.f]
defs: ["(VMUL|VNEGMUL)_f_vmul_bf_vmul_bf_core_(X_X|Y_Y)"]
summary: Products of bf16 elements, lane by lane, as fp32 numbers in an accumulator register.
group: Floating-point multiplication and accumulators
control: {crFPMask: "which of the five flags of a lane reach srFPFlags"}
status: {srFPFlags: "sticky, OR over the 64 lanes: 1 zero, 2 infinity, 4 NaN, 8 flushed to zero, 16 overflow"}
api: ["aie::mul", "aie::negmul", "mul_elem_32", "mul_elem_64", "negmul_elem_64", "mul_elem_64_conf"]
see_also: [vmac-f, vaddmac-f, vadd-f, vmac-bfp, vmul]
---
## Description

`vmul.f` multiplies the bf16 elements of two vector registers one by one and writes the products to an accumulator register
`dm0..dm4` as 64 lanes of fp32. `vnegmul.f` writes the negated products. The `X_X` forms take two 512-bit `x` registers
(32 elements, lanes 32 to 63 of the result are +0), the `Y_Y` forms two 1024-bit `y` registers (64 elements).

A general register holds the configuration word of the multiplier, as for [vmul](vmul.md). One value of its mode bits, the one
the intrinsics pass (`conf & 0xFE == 0x3C`), gives this element-wise product. The other values are not used by any intrinsic
and give [something else](#other-mode-words).

## Operation

In the mode 0x3C (amode 2, bmode 3, variant 1), with `x[k]`, `y[k]` the bf16 elements of the operands:

    dst[k] = f32(sign * x[k] * y[k])                                  # k < 32 (X_X) or 64 (Y_Y)
    sign = -1 if (the mnemonic is vnegmul.f) ^ bit11 ^ bit(16 if k is even else 20) else 1
    lanes 32..63 of X_X: +0

The product is exact (two 8-bit significands), denormal operands included. It becomes an fp32 as every sum of the
[accumulator adder](vmac-f.md#the-adder) does:

    |p| >= 2**128            infinity, flags 2 | 16
    0 < |p| < 2**-126        zero of p's sign, flags 1 | 8 (there are no fp32 denormal results)
    p = 0                    +0, flag 1
    0 * inf, or a NaN factor r | 0x7F800001, r = the fp32 bits the same formula gives when the fields are read as numbers; flag 4
    inf * nonzero            infinity of the product's sign, flag 2

### Other mode words

For every other `conf & 0xFE` the "product" is the integer multiplier's lane sum of the raw register bytes, put into the adder
as a significand with the exponents of two bf16 elements:

    M[L] = the lane sum vmul computes under conf from the bytes of s1 and s2 (element widths, sgn_x, sgn_y), but
           bit11, the sub mask bits 16-23 and the mnemonic (vnegmul.f, vmsc.f, vaddmsc.f) negate nothing;
           a mode that is not in vmul's tables, and every compressed mode: M = 0
    xj, yj = the bf16 elements number j of s1, s2 (0 past an x register's 32)
    e(j) = ex + ey - 129,  ex, ey = max(exponent field, 1) of xj, yj     # field 255 is a number like any other
           -1000 (far below every fp32) if the fraction bits of xj or of yj are zero
    s19(v) = the low 19 bits of v as a signed number

    amode 0, 2:  lane j's product term has the exponent e(j), the magnitude abs(s19(M[j])) << 11 and the sign of s19(M[j]):
                 the value s19(M[j]) * 2**(ex + ey - 268)

The adder is that of [vmac.f](vmac-f.md#the-adder); a `vmul.f` adds the term to two zeros. An operand element that is zero, infinite or a
power of two has no fraction bits, so its lane underflows: a signed zero with flags 1 | 8 (flag 1 alone when `s19(M) = 0`), and nothing added
to an accumulator. An exponent field of 255 with other fraction bits is not special either: it gives large numbers, which
overflow to infinity from `2**128`. No operand value gives a NaN. `s19(M) = -2**18` gives -0 with flag 1 (the adder's wrap).

With 64-bit lanes (amode 1) the integer lane `k` covers the fp32 lanes `2k` and `2k+1`, each with the exponent `e(j)` of its own
number. The [64-bit lanes](vmac-bfp.md#64-bit-lanes-amode-1-and-3) of the block floating point multiply work in the same way:

    S = the second half of lane k's sum: in the 32 x 16 bit modes the products of the upper 16 bits of x,
        else the products from index max(2, n // 2) on, in ascending order of the x index (n products per lane)
    32 x 16 bit modes:  A = s19(M - S),  B = s19(S >> 16),  U = B >> 5
    other modes:        A = s19(M - S),  B = s19(S),        U = 0

    lane 2k:    the product term has the magnitude abs(A) << 11 and the sign of A, at e(2k)
    lane 2k+1:  the product term is U itself at e(2k+1), as a two's complement number: not shifted up by 11, and shifted
                down arithmetically (a negative U ends as -1); the bits it loses do not count as lost
    d = emax of lane 2k+1 - e(2k+1), the places its product term is shifted by; at most 62
    lane 2k additionally adds (B << 11) >> d, in units of its grid, in the 32 x 16 bit modes shifted 16 bits up
    lane 2k+1 additionally adds 1 if rounding (B << 11) / 2**d to nearest even rounds up; the bits of B << 11 that the
        shift drops count as lost there

Amode 3 has no integer modes, so `M = 0`.

## Control and status

| `conf` bits | in the mode 0x3C | in the other modes |
|---|---|---|
| 1-7 (amode, bmode, variant) | 0x3C selects the element-wise product | select the integer mode and the lane width |
| 8, 9 (sgn_y, sgn_x) | no effect | signs of the integer elements |
| 11 (sub_mul) | negates all products | no effect |
| 16, 20 | negate the even, the odd lanes | no effect |
| 17-19, 21-23 | no effect | no effect |
| 12, 13 | no effect | negate the two absent accumulators, which shows in the odd lanes of amode 1 and 3 |
| 0, 10 and all others | no effect | no effect |

`crFPMask` selects which flags are ORed into `srFPFlags`. `crRnd` and `crSat` have no effect.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except the flag of a flush to zero (8).

## Corner cases

- A `vmul.f` of `x` registers raises the zero flag (1) whatever its operands are: lanes 32 to 63 are zeros.
- A NaN result is not one fixed pattern: it keeps the sign and fraction bits of the formula above and has all exponent bits
  and bit 0 set.
- The two absent accumulator inputs are zeros of the adder. In 32-bit lanes their negation changes nothing; in the upper half
  of a 64-bit lane a negated zero is -1 in the last place of the grid ([vmac.f](vmac-f.md#64-bit-lanes-amode-1-and-3)).
- Accuracy: the 16-bit product of two significands fits an fp32, so `vmul.f` never rounds; it only flushes or overflows.

## Timing

A `vmac.f` or `vadd.f` takes the result of a `vmul.f` issued 3 cycles before it, one cycle later than after an integer
[vmul](vmul.md). `crFPMask` is read when `srFPFlags` is written, 6 cycles after the vector operands ([vmac.f](vmac-f.md#timing)).

## Notes

- `mul_elem_32` and `mul_elem_64` of bf16 are this instruction with the word 0x3C; `sub_mul` of the `_conf` forms is bit 11.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmul-f.svg)

### `vmul.f`, `vnegmul.f`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmul.f $dst, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VMUL_f_vmul_bf_vmul_bf_core_X_X` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 00001x1` |
| `vmul.f $dst, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VMUL_f_vmul_bf_vmul_bf_core_Y_Y` | `acc[4:0] dst[2:0] 111 s1[2:0] x s2[2:0] x10001x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VNEGMUL_f_vmul_bf_vmul_bf_core_X_X` | `acc[4:0] dst[2:0] 111 s1[3:0] s2[3:0] 00011x1` |
| `vnegmul.f $dst, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VNEGMUL_f_vmul_bf_vmul_bf_core_Y_Y` | `acc[4:0] dst[2:0] 111 s1[2:0] x s2[2:0] x10011x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_bf_mul_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_bf_negmul_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_mul_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_negmul_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_mul_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_negmul_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_mul_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_negmul_conf`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
