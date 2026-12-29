---
title: Accumulator add, subtract and negate of fp32
mnemonics: [vadd.f, vsub.f, vneg.f]
defs: ["(VADD|VSUB)_f_vmac_cm2_add_reg", "VNEG_f"]
summary: Adds, subtracts or negates 2048-bit accumulators as 64 lanes of fp32.
group: Floating-point multiplication and accumulators
control: {crFPMask: "which of the five flags of a lane reach srFPFlags"}
status: {srFPFlags: "sticky, OR over the 64 lanes: 1 zero, 2 infinity, 4 NaN, 8 flushed to zero, 16 overflow"}
api: ["aie::add", "aie::sub", "aie::neg", "add_conf", "sub_conf", "neg_conf"]
see_also: [vmac-f, vmul-f, vaddmac-f, vadd-acc]
---
## Description

`vadd.f` and `vsub.f` add or subtract two accumulator registers `dm0..dm4` of 64 fp32 lanes; `vneg.f` negates one. They
run in the multiplier's slot (`vec`) and take the same kind of configuration word as [vmul](vmul.md), of which they use the
accumulator bits and the lane width.

## Operation

    A = acc1, B = acc2 as 64 fp32 bit patterns
    if shift16:  A = A << 16            # the bit pattern: per 64-bit pair of lanes when amode == 1, else per lane
    if zero_acc: A = +0
    if sub_acc1: A = -A
    if sub_acc2: B = -B
    upper = conf bit 1 is set and L is odd                # amode 1 and 3
    vadd.f: dst[L], flags = add([A[L], B[L]], upper)      # the adder of vmac.f
    vsub.f: dst[L], flags = add([A[L], -B[L]], upper)
    vneg.f: dst[L], flags = add([-A[L], Z], upper)        # Z: a zero, negated if sub_acc2
    srFPFlags |= flags & crFPMask                         # of all 64 lanes

`add` is the [adder of vmac.f](vmac-f.md#the-adder). Except in the odd lanes of amode 1 and 3, it first rounds the smaller operand (to
nearest even) onto the 24-bit grid of the larger one's exponent, and then rounds the sum once more. This is not the IEEE addition. Denormal
inputs count with their value, results below `2**-126` are flushed to a signed zero, and a NaN result is `r | 0x7F800001`.

## Control and status

| `conf` bits | meaning |
|---|---|
| 0 | zero_acc: `acc1` reads as +0 |
| 1-2 | amode: 1 and 3 make the odd lanes upper halves of 64-bit lanes; 1 also makes shift16 shift 64-bit pairs |
| 10 | shift16: shift `acc1`'s bit pattern left by 16 bits |
| 12 | sub_acc1: negate `acc1` |
| 13 | sub_acc2: negate `acc2` |

The other bits have no effect. `crFPMask` selects which flags are ORed into `srFPFlags`; `crRnd` and `crSat` have no effect.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except the flag of a flush to zero (8).

## Corner cases

- There are no guard bits. A difference that falls into the binade below keeps the grid of the larger operand:
  `1.0 - 2**-24 * (1 + 2**-6)` is `1 - 2**-23` (0x3F7FFFFE), where an exactly rounded subtraction gives `1 - 2**-24`.
- A sum that carries into the binade above is rounded twice: 0x3FC00001 + 0x3F000001 is 2.0, where an exactly rounded sum is
  0x40000001.
- The difference of two close numbers is not always exact, as it is in IEEE arithmetic: when they lie in different binades, the
  smaller one loses its last bit first. 0x3FFFFFFF - 0x40000000 (the number below 2.0, minus 2.0) is +0 with the flags 1 | 8,
  not -2**-23. So a zero difference does not prove two numbers equal, and `x - bf16(x)` drops the last bit of an `x` that
  rounded up to the next power of two.
- A zero sum whose alignment dropped bits raises the flags 1 | 8, an exact cancellation raises 1 alone.
- `vneg.f` is an addition to zero, not a sign flip: a denormal becomes a zero of the opposite sign (flags 1 | 8), and a NaN comes out
  as `r | 0x7F800001`, where `r` is the sum with the NaN's fields read as a number. Both zeros become +0 (flag 1).
- In the odd lanes of amode 1 and 3 (`upper`) the shifter truncates, and every term that is negative after the negations
  is one unit of the grid lower (`-v - 1`). This holds for an input that is negative by itself and for a negated zero too:

  | operation | an odd lane of amode 1 and 3 | an even lane, and every lane of amode 0 and 2 |
  |---|---|---|
  | `vadd.f` of -1.0 and +0 | 0xBF800001 | 0xBF800000 |
  | `vadd.f` of -0 and -0 | -0, flags 1 \| 8 | +0, flag 1 |
  | `vneg.f` of 1.0 | 0xBF800001 | 0xBF800000 |
  | `vneg.f` of +0 | -0, flags 1 \| 8 | +0, flag 1 |
  | `vneg.f` of -0 | +0, flag 1 | +0, flag 1 |

  The intrinsics pass the word 0x3C, which has amode 2.

## Timing

A floating point result reaches `acc1` and `acc2` from an instruction issued 3 cycles before, so a chain of `vadd.f` on one
register runs one instruction every 3 cycles. `srFPFlags` is written and `crFPMask` read in cycle 7, as for [vmac.f](vmac-f.md#timing):
a `mov` from `srFPFlags` issued 7 cycles after the instruction or later sees its flags, and a `mov` to `crFPMask` issued up to
5 cycles after it still applies.

`vadd.f` and `vsub.f` read `acc2` through the read port of the `mv` slot. A `vexp2`, a `vtanh` or a `vmov` from a `bm` or `cm` register that
is issued 3 cycles later makes them read a [wrong `acc2`](../core/hazards.md#the-accumulators). `vneg.f` has no `acc2` and is safe.

## Notes

- The integer `vneg` and `vsub` of accumulators ([vadd](vadd-acc.md)) are other instructions, for lanes of 32- or 64-bit integers.
- A compiler may not fold `vadd.f` or `vsub.f` of constants with IEEE arithmetic, reassociate them, or replace `x - y == 0` by
  `x == y`. `vneg.f` differs from a sign flip for denormals, zeros and NaNs, so an XOR of the sign bit is not equivalent to it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vadd-f.svg)

### `vadd.f`, `vsub.f`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd.f $dst, $acc1, $acc2, $acc` | `VADD_f_vmac_cm2_add_reg` | `acc[4:0] dst[2:0] acc1[2:0] acc2[2:0] xxxx111101x1` |
| `vsub.f $dst, $acc1, $acc2, $acc` | `VSUB_f_vmac_cm2_add_reg` | `acc[4:0] dst[2:0] acc1[2:0] acc2[2:0] xxxx111111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_ACC2048_accfloat_add_conf`, `__builtin_aie2p_ACC2048_accfloat_sub_conf`.

### `vneg.f`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vneg.f $dst, $acc1, $acc` | `VNEG_f` | `acc[4:0] dst[2:0] acc1[2:0] xxxxxxx011111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_ACC2048_accfloat_neg_conf`.

### Conflicts

Of `vadd.f`, `vsub.f`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `acc2` | 4 | 3 cycles later |

Of `vneg.f`: none: no port and no unit is shared with another instruction.

<!-- end table -->
