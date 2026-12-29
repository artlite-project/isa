---
title: Vector approximate 2^x
mnemonics: [vexp2]
defs: [VEXP2]
summary: 2^x of 16 fp32 accumulator lanes to 16 bf16 values, by putting x's fixed-point bits into the exponent.
group: Floating-point conversions and functions
control: {}
status: {}
api: ["aie::exp2", "exp2", "__builtin_aie2p_exp2"]
see_also: [vtanh]
---
## Description

`vexp2 w, bm` computes 2^x of each of the 16 fp32 lanes of a 512-bit accumulator register and writes 16 bf16 values to a
`w` register, one half of an `x` register whose other half keeps its value. It is Schraudolph's approximation: `x` as a
fixed-point number with 7 fraction bits, added to the bits of 1.0, *is* the result in bf16. For `x >= 0` that is exact at integers
and a straight line between them, up to 6.1% too high. For negative `x` it is the same with a result one unit in the last place lower.

Only the upper 16 bits of a lane are used (the value truncated to bf16), except to tell a NaN.

## Operation

    for each lane x (fp32 bits):
        if isnan(x):   d = 0x7F81
        else:
            h = x >> 16                                  # x truncated toward zero to bf16
            k = floor(abs(bf16(h)) * 128)                # 7 fraction bits; any large value for inf
            if h & 0x8000:  k = ~k                       # one's complement: -k - 1
            if k >= -126 * 128:
                d = min(k + 0x3F80, 0x7F80)              # 2**(k >> 7) * (1 + (k & 127) / 128)
            else:                                        # below the normal numbers
                v = 128 + (k & 127)                      # the same value on the denormals' grid
                d = min(round_half_even(v / 2**(-126 - (k >> 7))), 0x7F)

## Control and status

No control register changes the result, `crRnd` and `crSat` included, and no flag is written.

## Corner cases

* `x >= 128` and +inf give +inf. `x <= -134` and -inf give 0.
* Every NaN gives the positive NaN 0x7F81, whatever its sign and payload. An fp32 NaN whose upper half is that of an
  infinity is a NaN.
* `+0.0` gives 1. `-0.0` gives 0x3F7F = 1 - 2^-8, as does every negative `x` with `|x| < 1/128`. In general a negative `x`
  gets the value one step below: `vexp2(-n)` of an integer `n` from 1 to 125 is `2^-n (1 - 2^-8)`.
* Denormal results are rounded to nearest, halves to even, and stay below the smallest normal number. At `x = -126` the
  value is `2^-126 (1 - 2^-7)`. At the integers from -127 to -133 the rounding gives exactly `2^x`.

Relative error against 2^x, with the mean over arguments that are uniform in the range:

| argument | range of the error | mean absolute error |
|---|---|---|
| bf16, [-8, 8] | -0.54% to +6.15% | 3.8% |
| bf16, -126 < x < 0 | -0.54% to +5.9% | 3.2% |
| fp32, [-8, 8] | -2.1% to +7.9% | 3.8% |
| fp32, [-32, 32] | -8.3% to +15% | 4.7% |
| fp32, [-126, 128) | -29% to +49% | 12% |

The fp32 rows include the truncation of the argument to bf16, which moves it by up to 1/128 of its power of two: near |x| = 100
the bf16 values are 0.5 apart. For bf16 arguments with a normal result the function is up to 11 bf16 ulp off.

![vexp2 and the exact 2^x for x from 0 to 2. vexp2 is a straight line from 1 at x = 0 to 2 at x = 1, and another to 4 at x = 2, above the exact curve. The relative error is 0 at 0, 1 and 2 and at most 6.15% between them, near x = 0.44 and 1.44.](../figures/vexp2.svg)

## Timing

A `vexp2` can start every cycle, also in a bundle with a scalar `inv`, `sqrt` or `invsqrt`: they do not disturb each other.

It reads `src` through the read port that a `vadd`, `vsub`, `vaddmac` or `vaddmsc` of two accumulator registers, integer or fp32, uses 3
cycles after its issue. A `vexp2` issued 3 cycles after such an instruction is right, but the other one gets a
[wrong second accumulator](../core/hazards.md#the-accumulators).

## Notes

The result never decreases as x grows. `vexp2(-0.0) < vexp2(+0.0)` is the one place where two equal arguments give different
values.

`vexp2` is neither correctly rounded nor IEEE arithmetic, and AM027 states no accuracy for it. A host can compute it bit for bit
from the listing above.

Among the normal results only those of the integers from 0 to 127 are exact. To get exact powers of two with a negative exponent, add a
positive integer to the argument and scale the result back by that power of two.

The error is nearly one-sided and repeats in every binade, so a scale halves it: 0.970 * vexp2(x) is within 3.6% for every bf16 x
with -126 < x < 128. A weighted sum of two values, 0.4817 * (vexp2(x) + 0.7071 * vexp2(x + 0.5)), is within 1.9% for bf16 x in
[-8, 8]. Both bounds are computed from the function above with exact sums and products. They do not hold for an fp32 `x` that is no
bf16 value, because `vexp2` truncates its argument.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vexp2.svg)

### `vexp2`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vexp2 $dst, $src` | `VEXP2` | `dst[4:0] src[4:0] 011110010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `wh0`-`wh11`, `wl0`-`wl11` | 2, MV network |
| `src` | read | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 1 |

- Peano's builtins: `__builtin_aie2p_exp2`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `src` | 1 | 3 cycles before |

<!-- end table -->
