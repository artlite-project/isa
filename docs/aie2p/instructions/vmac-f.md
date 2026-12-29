---
title: Vector multiply-accumulate and multiply-subtract of bf16
mnemonics: [vmac.f, vmsc.f]
defs: ["(VMAC|VMSC)_f_vmac_bf_vmul_bf_core_(X_X|Y_Y)"]
summary: Adds bf16 products to an fp32 accumulator, or subtracts them from it, lane by lane, with the sum rounded in two steps.
group: Floating-point multiplication and accumulators
control: {crFPMask: "which of the five flags of a lane reach srFPFlags"}
status: {srFPFlags: "sticky, OR over the 64 lanes: 1 zero, 2 infinity, 4 NaN, 8 flushed to zero, 16 overflow"}
api: ["aie::mac", "aie::msc", "mac_elem_32", "mac_elem_64", "msc_elem_64", "mac_elem_64_conf"]
see_also: [vmul-f, vaddmac-f, vadd-f, vmac-bfp, vmac]
---
## Description

`vmac.f` computes `acc1 + product` and `vmsc.f` computes `acc1 - product` in 64 lanes of fp32, with the products of
[vmul.f](vmul-f.md). The accumulator input can be zeroed, negated or shifted on the way in. `dst` and `acc1` may be the same
register.

## Operation

    P = the product terms of vmul.f under conf                        # vmsc.f negates them (mode 0x3C only)
    A = acc1 as 64 fp32 bit patterns
    if shift16:  A = A << 16            # the bit pattern: per 64-bit pair of lanes when amode == 1, else per lane
    if zero_acc: A = +0
    if sub_acc1: A = -A
    Z = a zero, negated if sub_acc2     # the adder input that no operand drives
    upper = conf bit 1 is set and L is odd                            # amode 1 and 3: "64-bit lanes" below
    dst[L], flags = add([A[L], Z, P[L]], upper)
    srFPFlags |= flags & crFPMask       # of all 64 lanes

### The adder

All floating point instructions of the accumulator ([vaddmac.f](vaddmac-f.md), [vadd.f](vadd-f.md), the block floating point
multiplies) add in this way. Every input is a term: a sign, an exponent `e` and an integer magnitude, with the value
`magnitude * 2**(e - 150)`:

| term | e | magnitude |
|---|---|---|
| accumulator lane | max(exponent field, 1) | the 24-bit significand (denormals as they are) |
| bf16 product | `ea + eb - 129`; ea, eb: max(exponent field, 1) | `(ma * mb) << 11`; ma, mb: the 8-bit significands |
| zero (Z, a zeroed `acc1`) | not used | 0 |

Infinities and NaNs also have the magnitude their fields spell (exponent 255, fraction with the leading 1). A bf16 product
is NaN if a factor is NaN or if it is 0 * infinity, else infinite if a factor is infinite. The sum:

    def add(terms, upper):
        emax = max(t.e for the terms t with t.magnitude != 0)              # no such term: 0
               # the product term counts also when its magnitude is 0, except the bf16 product of the mode 0x3C
        total = 0;  lost = False
        for t in terms:
            d = emax - t.e if t.magnitude != 0 else 0
            v = t.magnitude / 2**d, rounded to nearest even                # upper: truncated
            lost |= v * 2**d != t.magnitude
            total += -v if t's sign is negative else v                     # upper: ~v (which is -v - 1) for -v
        total = total as a 30-bit two's complement number                  # wraps
        sign = total < 0;  mag = abs(total) mod 2**29                      # -2**29 gives -0
        r = mag * 2**(emax - 150), rounded to 24 significant bits, nearest even, with that sign
        if   mag == 0:         r = zero of the sign,      flags = 1 | (8 if lost else 0)
        elif abs(r) >= 2**128: r = infinity of the sign,  flags = 2 | 16
        elif abs(r) < 2**-126: r = zero of the sign,      flags = 1 | 8
        else:                                             flags = 0
        if a term is NaN, or there are infinite terms of both signs:  r = r | 0x7F800001 (as bits),  flags = 4
        elif a term is infinite:                                      r = that infinity,             flags = 2
        return r, flags

The adder works in one step: one alignment of all terms, one signed sum, one rounding. It has no guard, round or sticky bits, and
nothing in it is IEEE 754's addition. `total` is +0 when the terms cancel, whatever their signs; if the alignment dropped bits on the
way to that zero, the flags are 1 | 8 and not 1 alone, so they tell an inexact cancellation from an exact one. Terms that are
accumulators and bf16 products add up to less than 2**28, so the wrap to 30 bits shows only under the
[other mode words](vmul-f.md#other-mode-words).

The `e` of a product is not normalized. For two normal factors it is 2 below the exponent field of the product's value as an fp32, or 3
below when `ma * mb >= 2**15`. What sets the grid `2**(emax - 150)` is `e`, not the size of the value:

- When the product's `e` is the largest, the grid is 2 or 3 bits finer than the last place of the product.
- When an accumulator's `e` is the largest, the grid is that accumulator's last place. This is still so when the exponent
  field of the product's value is 2 higher than the accumulator's, or 3 higher with `ma * mb >= 2**15`: such a product can be almost 8, or
  almost 16, times larger than the accumulator.

Each term is rounded onto the grid on its own, and the sum is rounded once more.

![The adder on 2^-22 (1 + 2^-8) + 2.0 x 2.0, bit by bit. The product has the largest exponent, 127, so the grid ends at 2^-23. The accumulator is aligned to it, and its bit of weight 2^-30 is rounded away. The sum has ones at 2^2 and 2^-22. Its last two bits, 10, do not fit into the 24 bits of the result: a tie, which goes to even, so the result is 4.0, 0x40800000.](../figures/vmac-f-adder.svg)

### 64-bit lanes (amode 1 and 3)

The mode 0x3C has amode 2; the words with amode 1 multiply as in the [other mode words](vmul-f.md#other-mode-words) of `vmul.f`. Under amode
1 and 3 the adder treats the odd lane `2k+1` as the upper half of a 64-bit lane (`upper` above): its shifter truncates,
and a negative term is the one's complement of its aligned magnitude, `~v`, because both carry-ins go to the even lane,
which works as a 32-bit lane does. The sign that counts is the one after all negations, so an input that is negative by
itself is included: an `acc1` of -1.0 with nothing added gives 0xBF800001. A zero is no exception: `~0 = -1`, for an
`acc1` of -0, for a zeroed `acc1` under `sub_acc1` and for `Z` under `sub_acc2`.

## Control and status

| `conf` bits | meaning |
|---|---|
| 0 | zero_acc: `acc1` reads as +0 |
| 1-7 | the multiplier's mode; bit 1 also selects 64-bit lanes (shift16's unit for amode 1, the odd lanes' adder) |
| 8, 9 | signs of the integer elements in the other mode words (no effect in mode 0x3C) |
| 10 | shift16: `acc1`'s bit pattern is shifted left by 16 bits before anything else |
| 11 | sub_mul: negate the products (mode 0x3C) |
| 12 | sub_acc1: negate `acc1` |
| 13 | sub_acc2: negate the zero in the second accumulator's place (no effect in 32-bit lanes) |
| 16, 20 | negate the products of the even, the odd lanes (mode 0x3C) |

The other bits have no effect. `crFPMask` selects which flags are ORed into `srFPFlags`. `crRnd` and `crSat` have no effect.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except the flag of a flush to zero (8).

## Corner cases

- An accumulator that is small against the product is rounded before the addition, so the result can differ from the
  exactly rounded `acc + a * b`. With `acc = 2**-22 * (1 + 2**-8)` (0x34808000) and `a = b = 2.0` the result is 4.0
  (0x40800000): the accumulator rounds to `2**-22` on the grid `2**-23`, a tie in the final rounding. The exact sum rounds to
  0x40800001.
- Denormal fp32 accumulators are used with their value; a result in their range is flushed to zero, also when nothing is added
  to them (`acc + 0 * 0` of a denormal gives a signed zero, flags 1 | 8).
- shift16 shifts the fp32 bit pattern: sign, exponent and upper fraction bits come from the lower 16 bits of the old pattern.
- A product of +0 or -0 leaves a normal `acc1` unchanged, and makes +0 of an `acc1` of -0.
- With the `X_X` form, lanes 32 to 63 add +0 to `acc1`: a zero or a denormal there raises the zero flag.
- A word whose mode gives no product is no plain move of `acc1`: the exponents of the operands' elements (those with fraction bits)
  still set the grid, so `acc1` is rounded to it. Under 0x3C, zero factors do not.

## Timing

`acc1` is read 3 cycles after the vector operands. A `vmac.f` takes the result of a floating point multiply or add issued 3
cycles before it: the bypass that gives the integer instructions 2 cycles ([vmac](vmac.md)) does not take floating point
results. So a chain of accumulations on one register runs one instruction every 3 cycles, and a loop with one `vmac.f` per
cycle rotates among three accumulators. An accumulating instruction that is issued 1 or 2 cycles after the `vmac.f` reads the old value. The result is
written in cycle 6, so a `vmov` or a store, which read in cycle 1, get it from 6 cycles after the `vmac.f` on.

`crFPMask` is read when `srFPFlags` is written: a `mov` to `crFPMask` issued up to 5 cycles after the instruction still
applies to it, and a `mov` from `srFPFlags` sees its flags when issued 7 cycles after it or later.

## Notes

- The `_conf` intrinsics take zero_acc, sub_mul and sub_acc1 as arguments; shift16 and the sub mask need a word of one's own,
  passed to the builtin (`__builtin_aie2p_I1024_I1024_ACC2048_bf_mac_conf`), which takes any word. No bf16 intrinsic passes the
  sub mask. With bits 16 or 20 one `vmac.f` adds products of alternating signs, as complex products of bf16 numbers need.
- A host computation that rounds the exact sum once, or that keeps a fixed number of guard bits, differs from the hardware on some
  inputs, by many units of the result when the terms cancel: the grid depends on which term has the largest `e`.
- AM027 says that all floating point additions align the mantissas to the largest exponent, with 23 fraction bits. That holds for
  accumulator terms. A product counts with its unnormalized exponent, as above.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmac-f.svg)

### `vmac.f`, `vmsc.f`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VMAC_f_vmac_bf_vmul_bf_core_X_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 00001x1` |
| `vmac.f $dst, $acc1, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VMAC_f_vmac_bf_vmul_bf_core_Y_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] x s2[2:0] x10001x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VMSC_f_vmac_bf_vmul_bf_core_X_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 00011x1` |
| `vmsc.f $dst, $acc1, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VMSC_f_vmac_bf_vmul_bf_core_Y_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] x s2[2:0] x10011x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_bf_mac_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_bf_msc_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_mac_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_msc_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_mac_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_msc_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_mac_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_msc_conf`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
