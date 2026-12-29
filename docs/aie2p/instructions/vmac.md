---
title: Vector integer multiply-accumulate and multiply-subtract
mnemonics: [vmac, vmsc]
defs: ["VMAC_vmul_cm_core_(X|Y)_(X|Y|QX|QY)", "VMSC_vmul_cm_core_(X|Y)_(X|Y|QX|QY)"]
summary: Adds the integer products of vmul to an accumulator, or subtracts them from it.
group: Integer multiplication and accumulators
control: {}
status: {srSparse_of: "set when a compressed operand that is read has a group of 4 elements with more than 2 present; sticky"}
api: ["aie::mac", "aie::msc", "aie::mmul", "aie::sliding_mul_ops", "mac_8x8_8x8_conf", "msc_elem_64_conf"]
see_also: [vmul, vaddmac, vadd-acc]
---
## Description

`vmac` adds the lane sums of `vmul` to the accumulator `acc1` and writes `dst`; `vmsc` subtracts them from it. The
configuration word, the operands and the table of modes are those of `vmul`. The accumulator input can be zeroed, shifted
left by 16 bits and negated on the way in.

## Operation

    P = the lane sums of vmul under conf (with its sub mask and sub_mul)
    A = acc1 as lanes of 32 bits (conf bit 1 clear) or 64 bits (set)
    if shift16:  A = A << 16          # per 64-bit lane for amode 1, per 32-bit word for amode 0, 2 and 3
    if zero_acc: A = 0
    if sub_acc1: A = -A
    vmac: dst = A + P                 # per lane, mod 2**32 or 2**64
    vmsc: dst = A - P

## Control and status

`conf` bit 0 (zero_acc), bit 10 (shift16) and bit 12 (sub_acc1) act on the accumulator input. Bit 11 (sub_mul) and bits 16-23 (the sub mask)
act on the products, so `vmsc` with bit 11 set adds. Bit 13 (sub_acc2) has no effect. No overflow flag is written. `srSparse_of` is set as
by [`vmul`](vmul.md#control-and-status), and then raises core event 70.

## Corner cases

- Nothing saturates: the lanes wrap.
- A mode without products writes the processed accumulator input: `vmac` is then an accumulator copy, shift or negation. These are amode 3,
  every word that is not in [the tables of modes](vmul.md#operation), and a compressed mode with an `x` or `y` second operand.
- In amode 3 the lanes are 64 bits wide for the sum, but shift16 shifts each 32-bit word of them on its own: the upper half
  of the low word is lost, it does not move into the high word.
- `dst` may be `acc1`; every combination of accumulator registers works.

## Timing

The vector operands and the configuration word are read in cycle 1 and `acc1` in cycle 4, in every mode. By
[forwarding](../core/timing.md#forwarding) a `vmac` can take the result of an integer instruction of the `vec` slot that was issued 2 cycles
before it. A loop that issues one `vmac` per cycle therefore needs two accumulators, used in turn. The result is there for a `vmov`, a `vsrs`
or a store issued 6 cycles later.

A floating point result is not forwarded: [`vmac.f`](vmac-f.md) after `vmac.f` on one accumulator needs 3 cycles.

## Notes

- `vmac` with zero_acc is `vmul`. The AIE API's `_conf` intrinsics expose zero_acc, shift16, sub_mul and sub_acc1 as
  arguments, so one call site in a loop serves the first and the following iterations.
- `dst` and `acc1` are separate fields: the input accumulator need not be overwritten.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmac.svg)

### `vmac`, `vmsc` `dst, acc1, s1, s2,acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmac $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VMAC_vmul_cm_core_X_QX` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[1:0] xx10001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VMAC_vmul_cm_core_X_QY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[0] xx101001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VMAC_vmul_cm_core_Y_QX` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 1 s2[1:0] xx11001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VMAC_vmul_cm_core_Y_QY` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[0] xx110101x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VMSC_vmul_cm_core_X_QX` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[1:0] xx10011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VMSC_vmul_cm_core_X_QY` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[0] xx101011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VMSC_vmul_cm_core_Y_QX` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 1 s2[1:0] xx11011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VMSC_vmul_cm_core_Y_QY` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[0] xx110111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, those of the [flags](../core/events.md) it sets.

### `vmac`, `vmsc` `dst, acc1, s1, s2,acc` (`VMAC_vmul_cm_core_X_X` .. `VMSC_vmul_cm_core_Y_Y`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vmac $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VMAC_vmul_cm_core_X_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 00001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VMAC_vmul_cm_core_X_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[2:0] 001001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VMAC_vmul_cm_core_Y_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[3:0] 11001x0` |
| `vmac $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VMAC_vmul_cm_core_Y_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[2:0] 010101x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VMSC_vmul_cm_core_X_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[3:0] 00011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VMSC_vmul_cm_core_X_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[3:0] s2[2:0] 001011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VMSC_vmul_cm_core_Y_X` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[3:0] 11011x0` |
| `vmsc $dst, $acc1, $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VMSC_vmul_cm_core_Y_Y` | `acc[4:0] dst[2:0] acc1[2:0] s1[2:0] 0 s2[2:0] 010111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_I1024_I1024_ACC2048_mac_conf`, `__builtin_aie2p_I1024_I1024_ACC2048_msc_conf`, `__builtin_aie2p_I1024_I512_ACC2048_mac_conf`, `__builtin_aie2p_I1024_I512_ACC2048_msc_conf`, `__builtin_aie2p_I512_I1024_ACC2048_mac_conf`, `__builtin_aie2p_I512_I1024_ACC2048_msc_conf`, `__builtin_aie2p_I512_I512_ACC1024_mac_conf`, `__builtin_aie2p_I512_I512_ACC1024_msc_conf`, `__builtin_aie2p_I512_I512_ACC2048_mac_conf`, `__builtin_aie2p_I512_I512_ACC2048_msc_conf`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
