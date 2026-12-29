---
title: Vector multiply-accumulate of bf16 with a second accumulator
mnemonics: [vaddmac.f, vaddmsc.f]
defs: ["(VADDMAC|VADDMSC)_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_(X_X|Y_Y)"]
summary: Adds two fp32 accumulators and bf16 products in one sum, or subtracts the products.
group: Floating-point multiplication and accumulators
control: {crFPMask: "which of the five flags of a lane reach srFPFlags"}
status: {srFPFlags: "sticky, OR over the 64 lanes: 1 zero, 2 infinity, 4 NaN, 8 flushed to zero, 16 overflow"}
api: ["addmac_elem_32", "addmac_elem_64", "addmsc_elem_64", "addmac_elem_64_conf"]
see_also: [vmul-f, vmac-f, vadd-f, vmac-bfp]
---
## Description

`vaddmac.f` computes `acc1 + acc2 + product` and `vaddmsc.f` computes `acc1 + acc2 - product` in 64 lanes of fp32, with the
products of [vmul.f](vmul-f.md). The three inputs of a lane are added at once. The result goes back into `acc1`.

## Operation

    P = the product terms of vmul.f under conf                        # vaddmsc.f negates them (mode 0x3C only)
    A = acc1, B = acc2 as 64 fp32 bit patterns
    if shift16:  A = A << 16            # the bit pattern: per 64-bit pair of lanes when amode == 1, else per lane
    if zero_acc: A = +0
    if sub_acc1: A = -A
    if sub_acc2: B = -B
    upper = conf bit 1 is set and L is odd       # amode 1 and 3: the odd lanes truncate and take ~v for -v
    acc1[L], flags = add([A[L], B[L], P[L]], upper)     # the adder of vmac.f: one alignment, one final rounding
    srFPFlags |= flags & crFPMask                # of all 64 lanes

## Control and status

zero_acc (bit 0) and shift16 (bit 10) act on `acc1` only; `acc2` can only be negated (bit 13). The other bits of the
configuration word act as in [vmac.f](vmac-f.md#control-and-status), and so does `crFPMask` for `srFPFlags`.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except the flag of a flush to zero (8).

## Corner cases

- The three terms are aligned to one exponent: `vaddmac.f` is not `vadd.f` followed by `vmac.f`, nor `vmac.f` followed by
  `vadd.f`. A large accumulator that another input cancels has already set the grid on which the third is rounded.
- Infinities of both signs among the three inputs give a NaN (flag 4).
- Everything else about the sum is as in the [adder](vmac-f.md#the-adder): no guard bits, the unnormalized exponent of a product,
  denormal inputs used with their value and results below `2**-126` flushed to a signed zero.

## Timing

Both accumulators are read 3 cycles after the vector operands. A floating point result reaches them from an instruction
issued 3 cycles before or earlier, as for [vmac.f](vmac-f.md#timing), where the cycles of `crFPMask` and `srFPFlags` are too.

A `vexp2`, a `vtanh` or a `vmov` from a `bm` or `cm` register that is issued 3 cycles later uses the read port of `acc2` in the same cycle, and
the `vaddmac.f` or `vaddmsc.f` gets a [wrong `acc2`](../core/hazards.md#the-accumulators).

## Notes

- `dst` is the same register as `acc1`: the encoding has one field for both.
- `vaddmac.f` merges the addition of two partial sums into the last multiply-accumulate. With 3 cycles between dependent
  floating point accumulations, a loop of one multiply-accumulate per cycle keeps three partial sums; the last `vaddmac.f` of the
  reduction can join two of them.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vaddmac-f.svg)

### `vaddmac.f`, `vaddmsc.f`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_X_X` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[3:0] 00000x1` |
| `vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_Y_Y` | `acc[4:0] acc2[2:0] acc1[2:0] s1[2:0] x s2[2:0] x10000x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_X_X` | `acc[4:0] acc2[2:0] acc1[2:0] s1[3:0] s2[3:0] 00010x1` |
| `vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_Y_Y` | `acc[4:0] acc2[2:0] acc1[2:0] s1[2:0] x s2[2:0] x10010x1` |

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

- Events: `vector`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_bf_addmac_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_bf_addmsc_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_addmac_conf`, `__builtin_aie2p_I512_I512_ACC1024_bf_addmsc_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_addmac_conf`, `__builtin_aie2p_I512_I512_ACC2048_bf_addmsc_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_addmac_conf`, `__builtin_aie2p_I512_I512_ACC512_bf_addmsc_conf`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `acc2` | 4 | 3 cycles later |

<!-- end table -->
