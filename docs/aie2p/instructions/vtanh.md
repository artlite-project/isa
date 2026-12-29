---
title: Vector approximate tanh
mnemonics: [vtanh]
defs: [VTANH]
summary: tanh of 16 fp32 accumulator lanes to 16 bf16 values, x below 0.5 and straight lines up to 4.
group: Floating-point conversions and functions
control: {}
status: {}
api: ["aie::tanh", "tanh", "__builtin_aie2p_tanh"]
see_also: [vexp2]
---
## Description

`vtanh w, bm` computes an approximation of tanh(x) for each of the 16 fp32 lanes of a 512-bit accumulator register and
writes 16 bf16 values to a `w` register, one half of an `x` register whose other half keeps its value. It is coarse in
the middle of its range:

| \|x\| | result |
|---|---|
| below 0.5 | `x` itself (truncated to bf16) |
| 0.5 to 4 | a straight line in the bf16 bits on each quarter of a binade |
| 4 and above, inf | 1 |

with the sign of `x`. Only the upper 16 bits of a lane are used, except to tell a NaN.

## Operation

    BASE  = [0x3F00, 0x3F11, 0x3F24, 0x3F34,  0x3F47, 0x3F59, 0x3F69, 0x3F70,  0x3F78, 0x3F7C, 0x3F80, 0x3F80]
    SHIFT = [0, 0, 0, 0,                      0, 0, 1, 1,                      2, 2, 4, 4]

    for each lane x (fp32 bits):
        h = x >> 16                              # x truncated toward zero to bf16
        sign, e, f = h >> 15, (h >> 7) & 0xFF, h & 0x7F
        if isnan(x):    r = 0x7F81
        elif e < 126:   r = h & 0x7FFF           # |x| < 0.5
        elif e > 128:   r = 0x3F80               # |x| >= 4
        else:
            i = f >> 1                           # the mantissa's top six bits
            k = (e - 126) * 4 + (i >> 4)         # binade and quarter
            r = BASE[k] + ((i & 15) >> SHIFT[k])
        d = sign << 15 | r

## Control and status

No control register changes the result, `crRnd` and `crSat` included, and no flag is written.

## Corner cases

* A NaN gives 0x7F81 with the input's sign. An fp32 NaN whose upper half is that of an infinity is a NaN.
* `±0` and denormals come back as they are (denormals truncated to bf16).
* From 0.5 on the lowest mantissa bit of the bf16 argument has no effect.

Error against tanh(x), by |x| of a bf16 argument:

| \|x\| | maximum error (bf16 ulp) | maximum relative error | maximum absolute error |
|---|---|---|---|
| below 1/16 | 0.33 | 0.13% | 8.0e-5 |
| 1/16 to 1/8 | 1.3 | 0.52% | 6.4e-4 |
| 1/8 to 1/4 | 5.1 | 2.1% | 5.0e-3 |
| 1/4 to 1/2 | 19.2 | 8.1% | 3.7e-2 |
| 1/2 to 1 | 19.4 | 8.2% | 3.8e-2 |
| 1 to 2 | 4.0 | 2.1% | 1.6e-2 |
| 2 to 4 | 1.5 | 0.58% | 5.7e-3 |
| 4 and above | 0.17 | 0.067% | 6.7e-4 |

Over arguments uniform in [-4, 4] the mean absolute error is 4.1e-3.

![vtanh and the exact tanh for x from 0 to 4.5, with the error below. The two agree closely except around x = 0.5, where vtanh gives 0.5 and tanh is 0.462: the largest error, 0.038. Further on the error stays between -0.010 and 0.016. The dots mark the starts of the quarters of each power of two.](../figures/vtanh.svg)

## Timing

A `vtanh` can start every cycle, also in a bundle with a scalar `inv`, `sqrt` or `invsqrt`: they do not disturb each other.

It reads `src` through the read port that a `vadd`, `vsub`, `vaddmac` or `vaddmsc` of two accumulator registers, integer or fp32, uses 3
cycles after its issue. A `vtanh` issued 3 cycles after such an instruction is right, but the other one gets a
[wrong second accumulator](../core/hazards.md#the-accumulators).

## Notes

The error around 0.5 (tanh(0.5) is 0.4621, the result 0.5) rules `vtanh` out where bf16 accuracy is needed. A SiLU or a
sigmoid built on it inherits the error. The function is odd and never decreases as x grows.

`vtanh` is neither correctly rounded nor IEEE arithmetic, and AM027 states no accuracy for it. A host can compute it bit for bit
from the listing above.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vtanh.svg)

### `vtanh`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vtanh $dst, $src` | `VTANH` | `dst[4:0] src[4:0] 111110010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `wh0`-`wh11`, `wl0`-`wl11` | 2, MV network |
| `src` | read | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 1 |

- Peano's builtins: `__builtin_aie2p_tanh`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `src` | 1 | 3 cycles before |

<!-- end table -->
