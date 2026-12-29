---
title: Scalar multiply, multiply-add and multiply-subtract
mnemonics: [mul, mac, msc]
defs: [MUL, MAC, MSC]
summary: The low 32 bits of a 32 x 32 bit product, alone or added to or subtracted from a register.
group: Scalar arithmetic
control: {}
status: {}
api: ["*", "+="]
see_also: [add-sub]
---
## Description

`mul` writes the low half of the product of two registers. `mac` adds the product to the destination and `msc` subtracts
it: the accumulator `a0` is the destination register itself. The low 32 bits of a product do not depend on whether the
factors are signed, so one instruction serves both. Nothing saturates and no flag is written.

## Operation

    mul: d0 = (s0 * s1) mod 2**32
    mac: d0 = (d0 + s0 * s1) mod 2**32
    msc: d0 = (d0 - s0 * s1) mod 2**32

## Timing

The factors are read in cycle 1, the accumulator of `mac` and `msc` in cycle 2. From this follows:

* Consecutive `mac` and `msc` into one register, one per bundle, accumulate correctly.
* A `mov` to the accumulator may stand in the bundle of the first `mac`, which then adds to the new value.
* One instruction can see two values of one register. In `msc r1, r1, r1, r2` the factor `r1` comes from cycle 1 and the accumulator `r1` from cycle
  2. If a result lands in `r1` in between, the factor is the old value and the accumulator the new one.

The result is one of cycle 2, one cycle later than that of an addition. A fast instruction in the next bundle lands in the same cycle, and nothing
makes it wait:

* **In the same register**, the product stays: `mul r8` followed by `add r8` in the next bundle leaves the product, so the later instruction is the
  one that is lost. This is so for every other result of the alu, mv and long slots (`add`, `sub`, logic, shifts, comparisons, `mov`, `movxm`,
  `divs`). The `add` still writes its `srCarry`. Only a `mova` wins over the product. An instruction two bundles after the `mul`
  overwrites the product as expected.
* **In different registers**, a product disturbs only results on its own write port, which `mova`, the loads and the other slow scalar results share.
  Of two results on this port in one cycle the one issued last is written. With a `mova` one bundle after a
  `mul` the product is lost, and with a `mul` 5 bundles after a load the loaded value is lost.

[The `r` registers](../core/hazards.md#the-r-registers) has the ranks of all write ports.

## Notes

There is no scalar instruction for the upper half of a product: Peano calls `__muldi3` for a 64-bit product, also when an
unsigned division by a constant needs its upper half. Widening multiplications belong to the vector unit.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mul.svg)

### `mul`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `mul $d0, $s0, $s1` | `MUL` | `s0[4:0] d0[4:0] s1[4:0] 11111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 2 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### `mac`, `msc`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `mac $d0, $a0, $s0, $s1` | `MAC` | `s0[4:0] d0[4:0] s1[4:0] 01100` |
| `msc $d0, $a0, $s0, $s1` | `MSC` | `s0[4:0] d0[4:0] s1[4:0] 11100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 2 |
| `a0` | read | `r0`-`r31`, the register of `d0` | 2 |
| `s0` | read | `r0`-`r31` | 1 |
| `s1` | read | `r0`-`r31` | 1 |

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `lda.2d.s16`, `lda.2d.s8`, `lda.2d.u16`, `lda.2d.u8`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`, `lda.s16`, `lda.s8`, `lda.tm*`, `lda.u16`, `lda.u8`, some forms of `lda`, `lda.2d`, `lda.3d`, `mov`, `mov.nb` | the other |
| 2 cycles before | `inv`, `invsqrt`, `sqrt` | the other |
| 1 cycle later | `mova` | this one |

<!-- end table -->
