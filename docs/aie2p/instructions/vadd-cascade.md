---
title: Accumulator add and subtract of a cascade word
mnemonics: [vadd, vsub, vadd.f, vsub.f]
defs: ["(VADD|VSUB)_vmac_cm2_add_scd(_incr)?", "(VADD|VSUB)_f_vmac_cm2_add_scd(_incr)?"]
summary: Adds to a 2048-bit accumulator, or subtracts from it, a 512-bit cascade word placed in one of its quarters.
group: Streams and cascade
control: {crSCDEn: "0: the second operand is zero, no word is taken and the instruction does not wait",
          r31: "which quarter the word becomes; 4 or more: zero, no word is taken",
          crFPMask: "vadd.f and vsub.f: which flags of a lane reach srFPFlags"}
status: {srFPFlags: "vadd.f and vsub.f: as in the register forms; sticky"}
api: []
see_also: [vadd-acc, vadd-f, vaddmac-cascade, vmov-scd-acc, vmov-scd]
---
## Description

`vadd dm, dm, scd[r31], conf` takes the next 512-bit word from the cascade input and adds it to one quarter of an accumulator
register, the one that `r31` names. The second operand is a 2048-bit value with the word in quarter `r31` and zeros elsewhere, as
`vmov dm, scd, r31` would write it into a register. `vsub` subtracts it; `vadd.f` and `vsub.f` do the same with fp32 lanes.
The forms with `scd[r31++]` add 1 to `r31` afterwards. The destination can differ from the input. The arithmetic is that of the register forms with
this second operand. [Streams and cascade](../core/streams.md#cascade) has what all instructions that use the link share.

## Operation

    conf = the configuration register
    k = r31                                        # all 32 bits
    take = crSCDEn and k < 4
    word = the next cascade word (waiting for it) if take else 0
    B = 0                                          # 2048 bits
    if take: B[512 * k : 512 * k + 512] = word
    dst = acc1 + B  (vadd)   or   acc1 - B  (vsub), as the register form with acc2 = B
    if the form has r31++: r31 = (k + 1) mod 2**32

The register forms are on the pages [vadd-acc](vadd-acc.md) (integer) and [vadd-f](vadd-f.md) (fp32).

## Control and status

| `conf` bits | meaning |
|---|---|
| 0 | zero_acc: `acc1` reads as 0 |
| 1-2 | amode: 0 and 2 are lanes of 32 bits; 1 and 3 lanes of 64 bits, in the `.f` forms fp32 lanes whose odd ones are upper halves |
| 10 | shift16: shift `acc1` left by 16 bits, per 64-bit lane for amode 1, per 32-bit word otherwise |
| 12 | sub_acc1: negate `acc1` |
| 13 | sub_acc2: negate all of `B`, the zeros included; `vsub` with it adds |

The other bits have no effect.

## Corner cases

* An `r31` of 4 or more gives `B = 0`, takes no word and does not wait. `r31++` increments also then, and with
  `crSCDEn` = 0; it does not wrap at 4.
* The integer forms leave `acc1` as it is outside the quarter (but for `conf`'s bits 0, 10 and 12).
* The `.f` forms add a zero outside the quarter, and that changes some values. In all lanes with amode 0 or 2, and in the even lanes with 1 or 3,
  `-0` becomes `+0`, a denormal becomes a zero of its sign, and a NaN becomes `0x7F800001` with its sign. These lanes also raise flags: 1 for a
  zero, 1 and 8 for a denormal, 4 for a NaN, 2 for an infinity.
* In the odd lanes of the `.f` forms with amode 1 or 3, a negated or negative term `-v`, a zero included, enters the sum as
  `-v - 1`, counted in units of the last place of the larger operand's 24-bit significand ([vadd.f](vadd-f.md#corner-cases)). `B` counts as
  negated in `vadd.f` with `sub_acc2`, and in `vsub.f` without it. Outside the quarter this gives:

  | `acc1` | `B` not negated | `B` negated |
  |---|---|---|
  | `1.0` | `1.0` | `0x3F7FFFFE` |
  | `-1.0` | `0xBF800001` | `0xBF800002` |
  | `+0` | `+0` (flag 1) | `-0` (flags 1 and 8) |
  | `-0` | `-0` (flags 1 and 8) | `-0` (flags 1 and 8) |

  A denormal still becomes a zero of its sign, except next to `-2**-126`, which the extra unit can reach. Use amode 2 for sums
  of fp32 numbers.

## Timing

* `conf` is read in cycle 1, `r31` and `crSCDEn` in cycle 2, `acc1` in cycle 4. The result is one of cycle 6, `srFPFlags` (`.f` forms) one of cycle
  7. A following accumulation can take the result from 2 bundles behind (`vadd`, `vsub`) or 3 (`.f`), a `vst` from 6.
* The word is taken at the end of cycle 2, 3 cycles earlier in the pipeline than by a `vmov .., scd`. Issued in the same cycle as the other
  core's send or later, the instruction does not wait.
* The page of `vaddmac` with the cascade has three rules that hold here too: the [order against a `vmov ..,
  scd`](vaddmac-cascade.md#order-against-a-vmov-from-scd), which can share a word with this instruction, what happens [when there is no
  word](vaddmac-cascade.md#timing), and [writes of `r31` nearby](vaddmac-cascade.md#r31-and-crscden).
* The direction of the cascade, north to south or west to east, makes no difference.

## Notes

* Adding another core's partial sum costs one instruction of the `vec` slot, no `lda` slot and no accumulator register.
  Four words into one accumulator with `scd[r31++]` are a chain, one word every 2 bundles (3 for `.f`). Chains on different
  accumulators can overlap and take one word per bundle.
* Peano has no intrinsic or pattern for these forms, and its assembler rejects `scd[r31]` and `scd[r31++]`
  ([vaddmac-cascade](vaddmac-cascade.md#notes)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vadd-cascade.svg)

### `vadd`, `vsub` `dst, acc1, scd[r31], acc`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd $dst, $acc1, scd[r31], $acc` | `VADD_vmac_cm2_add_scd` | `acc[4:0] dst[2:0] acc1[2:0] 110xxxx111101x0` |
| `vsub $dst, $acc1, scd[r31], $acc` | `VSUB_vmac_cm2_add_scd` | `acc[4:0] dst[2:0] acc1[2:0] 110xxxx111111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |

- Events: `vector`, `cascade get`.

### `vadd`, `vsub` `dst, acc1, scd[r31++], acc`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd $dst, $acc1, scd[r31++], $acc` | `VADD_vmac_cm2_add_scd_incr` | `acc[4:0] dst[2:0] acc1[2:0] 111xxxx111101x0` |
| `vsub $dst, $acc1, scd[r31++], $acc` | `VSUB_vmac_cm2_add_scd_incr` | `acc[4:0] dst[2:0] acc1[2:0] 111xxxx111111x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6, VEC network |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |

- Events: `vector`, `cascade get`.

### `vadd.f`, `vsub.f` `dst, acc1, scd[r31], acc`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd.f $dst, $acc1, scd[r31], $acc` | `VADD_f_vmac_cm2_add_scd` | `acc[4:0] dst[2:0] acc1[2:0] 110xxxx111101x1` |
| `vsub.f $dst, $acc1, scd[r31], $acc` | `VSUB_f_vmac_cm2_add_scd` | `acc[4:0] dst[2:0] acc1[2:0] 110xxxx111111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vadd.f`, `vsub.f` `dst, acc1, scd[r31++], acc`

Slot `vec`.

| assembly | definition | encoding |
|---|---|---|
| `vadd.f $dst, $acc1, scd[r31++], $acc` | `VADD_f_vmac_cm2_add_scd_incr` | `acc[4:0] dst[2:0] acc1[2:0] 111xxxx111101x1` |
| `vsub.f $dst, $acc1, scd[r31++], $acc` | `VSUB_f_vmac_cm2_add_scd_incr` | `acc[4:0] dst[2:0] acc1[2:0] 111xxxx111111x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 6 |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
