---
title: Vector integer multiply-accumulate with a second accumulator
mnemonics: [vaddmac, vaddmsc]
defs: ["VADDMAC_vmac_cm2_add_reg_vmul_cm_core_(X|Y)_(X|Y|QX|QY)", "VADDMSC_vmac_cm2_add_reg_vmul_cm_core_(X|Y)_(X|Y|QX|QY)"]
summary: Adds two accumulators and the integer products of vmul, or subtracts the products, in one instruction.
group: Integer multiplication and accumulators
control: {}
status: {srSparse_of: "set when a compressed operand that is read has a group of 4 elements with more than 2 present; sticky"}
api: ["addmac_8x8_8x8_conf", "addmsc_elem_64_conf"]
see_also: [vmul, vmac, vadd-acc]
---
## Description

`vaddmac` computes `acc1 + acc2 + products` and `vaddmsc` computes `acc1 + acc2 - products`, lane by lane, with the
products of `vmul`. The result goes back into `acc1`. Each of the two accumulators has its own negate bit.

## Operation

    P = the lane sums of vmul under conf (with its sub mask and sub_mul)
    A = acc1 as lanes of 32 bits (conf bit 1 clear) or 64 bits (set)
    B = acc2 likewise
    if shift16:  A = A << 16          # per 64-bit lane for amode 1, per 32-bit word for amode 0, 2 and 3
    if zero_acc: A = 0
    if sub_acc1: A = -A
    if sub_acc2: B = -B
    vaddmac: acc1 = A + B + P         # per lane, mod 2**32 or 2**64
    vaddmsc: acc1 = A + B - P

## Control and status

zero_acc and shift16 act on `acc1` only; `acc2` can only be negated (bit 13). sub_mul (bit 11) and the sub mask act on the
products as in `vmul`. No overflow flag is written. `srSparse_of` is set as by [`vmul`](vmul.md#control-and-status), and then
raises core event 70.

## Corner cases

- Nothing saturates: the lanes wrap.
- With a [mode without products](vmac.md#corner-cases) the instruction is an accumulator add under the same bits, as
  [`vadd`](vadd-acc.md). In amode 3 it adds 64-bit lanes, while shift16 shifts each 32-bit word.

## Timing

The vector operands and the configuration word are read in cycle 1, both accumulators in cycle 4. The latencies are those of
[`vmac`](vmac.md#timing), for both accumulator inputs.

A `vmov`, `vexp2` or `vtanh` with an accumulator source, issued 3 bundles after a `vaddmac` or `vaddmsc`, reads through the port of `acc2`. The
`vaddmac` then gets parts of that instruction's register in place of `acc2`, [as `vadd` does](vadd-acc.md#timing).

## Notes

- `dst` is the same register as `acc1`: the encoding has one field for both.
- When a sum was split over two accumulators, a `vaddmac` as the last multiply-accumulate also adds the two, without a `vadd`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vaddmac.svg)

### `vaddmac`, `vaddmsc` `dst, acc1, acc2, s1, s2,acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[1:0] xx10000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[0] xx101000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 1 s2[1:0] xx11000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[0] xx110100x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[1:0] xx10010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[0] xx101010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 1 s2[1:0] xx11010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[0] xx110110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### `vaddmac`, `vaddmsc` `dst, acc1, acc2, s1, s2,acc` (`VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_X` .. `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_Y`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[3:0] 00000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[2:0] 001000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[3:0] 11000x0` |
| `vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[2:0] 010100x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[3:0] 00010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] acc2[2:0] s1[3:0] s2[2:0] 001010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[3:0] 11010x0` |
| `vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] acc2[2:0] s1[2:0] 0 s2[2:0] 010110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_addmac_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_addmsc_conf`, `__builtin_aie2p_I1024_I512_ACC2048_addmac_conf`, `__builtin_aie2p_I1024_I512_ACC2048_addmsc_conf`, `__builtin_aie2p_I512_I1024_ACC2048_addmac_conf`, `__builtin_aie2p_I512_I1024_ACC2048_addmsc_conf`, `__builtin_aie2p_I512_I512_ACC1024_addmac_conf`, `__builtin_aie2p_I512_I512_ACC1024_addmsc_conf`, `__builtin_aie2p_I512_I512_ACC2048_addmac_conf`, `__builtin_aie2p_I512_I512_ACC2048_addmsc_conf`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `acc2` | 4 | 3 cycles later |

<!-- end table -->
