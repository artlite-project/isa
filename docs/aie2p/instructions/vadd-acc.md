---
title: Accumulator add, subtract and negate
mnemonics: [vadd, vsub, vneg]
defs: [VADD_vmac_cm2_add_reg, VSUB_vmac_cm2_add_reg, VNEG]
summary: Adds, subtracts or negates 2048-bit accumulators in lanes of 32 or 64 bits.
group: Integer multiplication and accumulators
control: {}
status: {}
api: ["aie::add", "aie::sub", "aie::neg", "add_conf", "sub_conf", "neg_conf"]
see_also: [vmul, vmac, vaddmac]
---
## Description

`vadd` and `vsub` add or subtract two accumulator registers `dm0..dm4`; `vneg` negates one. They run in the multiplier's
slot (`vec`) and take a configuration word like that of [`vmul`](vmul.md#operation), of which they use the lane width and the accumulator
bits. Floating point accumulators have [instructions of their own](vadd-f.md), `vadd.f`, `vsub.f` and `vneg.f`.

## Operation

    A = acc1 as lanes of 32 bits (conf bit 1 clear) or 64 bits (set)
    B = acc2 likewise
    if shift16:  A = A << 16          # per 64-bit lane for amode 1, per 32-bit word for amode 0, 2 and 3
    if zero_acc: A = 0
    if sub_acc1: A = -A
    if sub_acc2: B = -B
    vadd: dst = A + B                 # per lane, mod 2**32 or 2**64
    vsub: dst = A - B
    vneg: dst = -A

## Control and status

| `conf` bits | meaning |
|---|---|
| 0 | zero_acc: `acc1` reads as 0 |
| 1-2 | amode: 0 and 2 are lanes of 32 bits, 1 and 3 lanes of 64 bits; it also chooses the unit of shift16 |
| 10 | shift16: shift `acc1` left by 16 bits |
| 12 | sub_acc1: negate `acc1` |
| 13 | sub_acc2: negate `acc2` |

The other bits have no effect. No flag is written.

## Corner cases

- Nothing saturates: the lanes wrap. In 64-bit lanes a carry passes from the low to the high word, in 32-bit lanes it does
  not.
- The two negations combine with the mnemonic: `vsub` with sub_acc2 adds, `vneg` with sub_acc1 copies.
- Amode 1 and amode 3 both add 64-bit lanes and differ in shift16: amode 1 shifts the 64-bit lane, amode 3 each of its two
  words.

## Timing

Both accumulators are read in cycle 4. An integer result of the `vec` slot reaches them 2 cycles after its instruction, by
[forwarding](../core/timing.md#forwarding).

`vadd` and `vsub` read `acc2` through a port that an instruction of the `mv` slot also uses for an accumulator source. A `vmov`, `vexp2` or
`vtanh` issued 3 bundles later reads in the same cycle. The later instruction gets the right value. The `vadd` or `vsub` gets parts of the
later instruction's register in place of parts of its own `acc2`:

| quarter of `acc2` | what the `vadd` or `vsub` reads |
|---|---|
| `ll` | the later register (its first quarter if it has two) |
| `lh` | the later register if that is an `lh` or `hh` quarter, its second quarter if it has two, else `acc2` |
| `hl`, `hh` | the later register where it reads an `hl` or `hh` quarter, else `acc2` |

For example, `vadd dm0, dm1, dm2` with a `vmov` from `bmhh3` three bundles later reads `bmhh3` in place of the `ll`, `lh` and `hh`
quarters of `dm2`; only `bmhl2` is its own. With a `vmov` from `bmll3` it reads `bmll3` in place of `bmll2`, and the other three
quarters are its own. `vneg` has no second accumulator and is not affected. The same port serves
[`vaddmac`](vaddmac.md); see [hazards](../core/hazards.md#the-accumulators).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vadd-acc.svg)

### `vadd`, `vsub`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd $dst, $acc1, $acc2, $acc` | `VADD_vmac_cm2_add_reg` | `acc[4:0] dst[2:0] acc1[2:0] acc2[2:0] xxxx111101x0` |
| `vsub $dst, $acc1, $acc2, $acc` | `VSUB_vmac_cm2_add_reg` | `acc[4:0] dst[2:0] acc1[2:0] acc2[2:0] xxxx111111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc2` | read | `dm0`-`dm4` | 4, VEC network |
| `acc` | read | `r0`-`r31` | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_ACC2048_add_conf`, `__builtin_aie2p_ACC2048_sub_conf`.

### `vneg`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vneg $dst, $acc1, $acc` | `VNEG` | `acc[4:0] dst[2:0] acc1[2:0] xxxxxxx011111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `acc` | read | `r0`-`r31` | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_ACC2048_neg_conf`.

### Conflicts

Of `vadd`, `vsub`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the accumulators](../core/hazards.md#read-port-of-the-accumulators) | `acc2` | 4 | 3 cycles later |

Of `vneg`: none: no port and no unit is shared with another instruction.

<!-- end table -->
