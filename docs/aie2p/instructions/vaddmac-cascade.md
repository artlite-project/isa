---
title: Vector multiply-accumulate with the cascade as second accumulator
mnemonics: [vaddmac, vaddmsc, vaddmac.f, vaddmsc.f]
defs: ["VADD(MAC|MSC)_vmac_cm2_add_scd.*", "VADD(MAC|MSC)_f_vaddmac_(bf|bfp)_vmac_cm2_add_scd.*"]
summary: Adds an accumulator, a 512-bit cascade word placed in a quarter of a second one, and the products of vmul, or subtracts the products.
group: Streams and cascade
control: {crSCDEn: "0: the second accumulator is zero, no word is taken and the instruction does not wait",
          r31: "which quarter the word becomes; 4 or more: zero, no word is taken",
          crFPMask: "floating point forms: which flags of a lane reach srFPFlags"}
status: {srFPFlags: "floating point forms: as in the register forms; sticky",
         srSparse_of: "integer and block floating point forms with a compressed operand: as in vmul; sticky"}
api: []
see_also: [vaddmac, vaddmac-f, vmac-bfp, vadd-cascade, vmov-scd-acc, vmov-scd]
---
## Description

`vaddmac dm, dm, scd[r31], s1, s2, conf` is `vaddmac` with the cascade in place of its second accumulator register. It takes
the next 512-bit word from the cascade input and uses it as quarter `r31` of a 2048-bit accumulator whose other three quarters
are zero: the value that `vmov dm, scd, r31` would write into a register. The forms with `scd[r31++]` add 1 to `r31` afterwards. No register holds
this second accumulator. The direction of the cascade, north to south or west to east, makes no difference.
[Streams and cascade](../core/streams.md#cascade) has what all instructions that use the link share.

| instruction | operands `s1`, `s2` | result |
|---|---|---|
| `vaddmac`, `vaddmsc` | `x` or `y` with `x`, `y`, `qx` or `qy`, integers | `acc1 + cascade + products`, `acc1 + cascade - products` |
| `vaddmac.f`, `vaddmsc.f`, bf16 | `x`, `x` or `y`, `y` | the same, in fp32 lanes |
| `vaddmac.f`, `vaddmsc.f`, block floating point | `ex`, `ex` / `ex`, `ey` / `ex`, `qey` / `ey`, `qex` | the same, in fp32 lanes |

The first accumulator and the destination are one register.

## Operation

    conf = the configuration register
    k = r31                                        # all 32 bits
    take = crSCDEn and k < 4
    word = the next cascade word (waiting for it) if take else 0
    B = 0                                          # 2048 bits
    if take: B[512 * k : 512 * k + 512] = word
    dst = the register form of the instruction with acc2 = B
    if the form has r31++: r31 = (k + 1) mod 2**32

The register forms are on the pages [vaddmac](vaddmac.md) (integer), [vaddmac-f](vaddmac-f.md) (bf16) and [vmac-bfp](vmac-bfp.md)
(block floating point). With every configuration word, those without products included, the result and the flags are the same as
with `B` in a register.

## Control and status

* `zero_acc` (bit 0) and `shift16` (bit 10) act on `acc1` only.
* `sub_acc2` (bit 13) negates `B`, the word and the zeros around it.
* `amode` (bits 1-2) says how the word is read: 16 lanes of 32 bits, or 8 lanes of 64 bits for amode 1 and 3. In the
  floating point forms it is always 16 lanes of fp32.
* The configuration decides nothing about the receive: the word is taken also when nothing of it reaches the result.

## Corner cases

* An `r31` of 4 or more (negative numbers included) gives `B = 0`, takes no word and does not wait. `r31++` still
  increments. It does not wrap at 4: a fifth receive in a row adds nothing and leaves its word in the link.
* With `crSCDEn` = 0, `B` is 0 and the instruction does not wait. The word stays in the link, and `r31++` still increments.
* `r31` can be the configuration register too. It is then both, and `r31++` adds 1 afterwards.
* In the floating point forms with 64-bit lanes (amode 1, 3), a negated zero in an upper (odd) lane changes the sum: it
  lowers it by one unit of the adder's grid, `2**(emax - 150)` with `emax` the largest exponent of the lane's terms
  ([vmac.f](vmac-f.md)). `sub_acc2` does this in all upper lanes outside the quarter, as it does with a register of zeros.

## Timing

Apart from the cascade and `r31`, these forms behave as the register forms do next to other instructions. `s1`, `s2` and the configuration are read
in cycle 1, `r31` as the index and `crSCDEn` in cycle 2, `acc1` in cycle 4; `dst` is a result of cycle 6 and `srFPFlags` of cycle 7. So a `vst` can
store `dst` from 6 bundles behind, the next accumulation can use it from 2 (integer) or 3 (`.f`) behind, and a `mov` reads the flags from 7 behind.
llvm-aie's TableGen gives the same cycles.

* The word is taken at the end of cycle 2. Issued in the same cycle as the other core's send or later, the instruction does not wait. Without a word,
  one more bundle is issued and then the core waits. (A `vmov .., scd` without a word lets 4 bundles pass.)
* One receive per bundle is possible when words are waiting.
* No accumulator is read for the second input. A `vmov`, `vexp2` or `vtanh` from a `bm` or `cm` register 3 bundles behind the
  register form collides with the read of `acc2` and [spoils the sum](../core/hazards.md#the-accumulators); behind these forms it is safe.

### Order against a `vmov` from `scd`

Two accumulator instructions with `scd` take their words in program order. A `vmov .., scd` takes its word 3 cycles later in the pipeline, at the
end of its cycle 5, so the order depends on the distance:

| the `vmov .., scd` is issued | the `vmov` gets | this instruction gets | words taken |
|---|---|---|---|
| behind it, in the same bundle, or 1 or 2 bundles before | the second word | the first word | 2 |
| 3 bundles before | the first word | the first word | 1 |
| 4 or more bundles before | the first word | the second word | 2 |

At 3 bundles both read the link in one cycle and share one word. This is the only way to use a word twice. It holds for every form of the
`vmov`, with words waiting or not. Stalls do not change the distances, because they stop the whole pipeline.

When the word is shared, the `r31` of this instruction decides for both: the `vmov` gets the first 512, 1024 or 2048 bits of `B`, whatever number or
index it has itself. So a `vmov x, scd` gets the word only if `r31` is 0, and a `vmov.0 cm` or `vmov.1 cm` only if it is 0 or 1, else zeros. With an
`r31` of 4 or more no word is taken, neither waits and both get zeros
([one word for two instructions](../core/streams.md#one-cascade-word-for-two-instructions)).

### `r31` and `crSCDEn`

* As the index, `r31` is read in cycle 2, and so is `crSCDEn`: a `mov` to them in the same bundle counts, one in the
  next bundle does not. As the configuration register, `r31` is read in cycle 1. So when `r31` is both, a `mov r31` in the same bundle changes
  the index and not the configuration.
* `r31++` writes `r31` in cycle 2. An `scd[r31]` or `scd[r31++]` in the next bundle uses the new value; an instruction that reads `r31` in its
  issue cycle sees it from 2 bundles behind on.
* A `mov` into `r31` beside `r31++`: in the same bundle it comes first, and the increment counts from it. One bundle behind, both
  results land in one cycle and `r31` becomes the bitwise OR of them. From 2 bundles behind on, the `mov` stays.
* In a loop of `scd[r31++]` instructions, the `mov` that sets `r31` back to 0 therefore stands in the bundle of the instruction that it is meant
  for, 2 bundles or more behind the last `r31++`. A round of four needs one bundle without a receive.
* `vmov dm, scd, r31++` and `scd[r31++]` can be mixed: whichever takes its word first also reads and increments `r31` first. At
  the distance of 3 they share the index as well as the word, and `r31` is incremented once.

## Notes

* The other core sends with [`vmov mcd`](vmov-mcd.md). With a long sum split over two cores, the receiving core adds its own partial sum,
  the other core's and its last products in one instruction.
* Peano has no intrinsic or pattern for these forms, and its assembler rejects `scd[r31]` and `scd[r31++]`. `addmac(a, b, x, y,
  get_scd_expand_v64acc32(i))` compiles to `vmov dm, scd, r31` and `vaddmac`, which also takes an `lda` slot and an accumulator
  register ([differences](../differences.md#peano-what-does-not-compile-or-is-not-there)).
* llvm-aie's TableGen reserves the unit `SCD` in cycle 4 for these instructions and in cycle 7 for a `vmov .., scd`. The 3 cycles between them are
  the right distance, but these reservations forbid only the distance of 3 bundles and do not say that at 1 and 2 bundles the words change places.
  The link is no operand there, and only `hasSideEffects` orders the receives. So a scheduler that emitted these forms would keep a `vmov` receive
  and a following accumulator receive 1 cycle apart, where the hardware needs 4. Peano emits none of them.
* It also reserves the read port and, for `r31++`, the write port of the scalar registers in cycle 2. The
  hardware has no such conflict: neither an instruction in the next bundle that reads a scalar register nor one whose
  scalar result lands in that cycle disturbs `r31` or is disturbed, unless that result is `r31` itself.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vaddmac-cascade.svg)

### `vaddmac`, `vaddmsc` `dst, acc1, scd[r31++], s1, s2,acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[1:0] xx10000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[0] xx101000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] 111 s1[2:0] 1 s2[1:0] xx11000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[0] xx110100x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[1:0] xx10010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[0] xx101010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] 111 s1[2:0] 1 s2[1:0] xx11010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[0] xx110110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vaddmac`, `vaddmsc` `dst, acc1, scd[r31++], s1, s2,acc` (`VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_X` .. `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_Y`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[3:0] 00000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[2:0] 001000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[3:0] 11000x0` |
| `vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[2:0] 010100x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[3:0] 00010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] 111 s1[3:0] s2[2:0] 001010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[3:0] 11010x0` |
| `vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] 111 s1[2:0] 0 s2[2:0] 010110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |

- Events: `vector`, `cascade get`.

### `vaddmac`, `vaddmsc` `dst, acc1, scd[r31], s1, s2,acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[1:0] xx10000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[0] xx101000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] 110 s1[2:0] 1 s2[1:0] xx11000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[0] xx110100x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_QX` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[1:0] xx10010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_QY` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[0] xx101010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `qx0`-`qx3` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_QX` | `acc[4:0] acc1[2:0] 110 s1[2:0] 1 s2[1:0] xx11010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `qy0`-`qy1` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_QY` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[0] xx110110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vaddmac`, `vaddmsc` `dst, acc1, scd[r31], s1, s2,acc` (`VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_X` .. `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_Y`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[3:0] 00000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[2:0] 001000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[3:0] 11000x0` |
| `vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[2:0] 010100x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_X` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[3:0] 00010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `x0`-`x11` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_Y` | `acc[4:0] acc1[2:0] 110 s1[3:0] s2[2:0] 001010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `x0`-`x11` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_X` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[3:0] 11010x0` |
| `vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_Y` | `acc[4:0] acc1[2:0] 110 s1[2:0] 0 s2[2:0] 010110x0` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6, VEC network |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crSCDEn` | read | always | 2 |

- Events: `vector`, `cascade get`.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, scd[r31++], s1, s2, acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_X_X` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[3:0] 00000x1` |
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_Y_Y` | `acc[4:0] 111 acc1[2:0] s1[2:0] x s2[2:0] x10000x1` |
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `ex0`-`ex11` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EX` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[3:0] 01000x1` |
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `ey0`-`ey5` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EY` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[2:0] x00100x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_X_X` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[3:0] 00010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_Y_Y` | `acc[4:0] 111 acc1[2:0] s1[2:0] x s2[2:0] x10010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `ex0`-`ex11` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EX` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[3:0] 01010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `ey0`-`ey5` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EY` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[2:0] x00110x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, scd[r31], s1, s2, acc`

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_X_X` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[3:0] 00000x1` |
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_Y_Y` | `acc[4:0] 110 acc1[2:0] s1[2:0] x s2[2:0] x10000x1` |
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `ex0`-`ex11` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EX` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[3:0] 01000x1` |
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `ey0`-`ey5` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EY` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[2:0] x00100x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `x0`-`x11` | `x0`-`x11` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_X_X` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[3:0] 00010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `y0`-`y5` | `y0`-`y5` | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_Y_Y` | `acc[4:0] 110 acc1[2:0] s1[2:0] x s2[2:0] x10010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `ex0`-`ex11` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EX` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[3:0] 01010x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `ey0`-`ey5` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EY` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[2:0] x00110x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, scd[r31++], s1, s2, acc` (`VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_QEY` .. `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EY_QEX`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_QEY` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[0] xxx10100x1` |
| `vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EY_QEX` | `acc[4:0] 111 acc1[2:0] s1[2:0] x s2[1:0] xx11000x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_QEY` | `acc[4:0] 111 acc1[2:0] s1[3:0] s2[0] xxx10110x1` |
| `vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EY_QEX` | `acc[4:0] 111 acc1[2:0] s1[2:0] x s2[1:0] xx11010x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `r_out` | written | `r31`, the register of `r` | 2 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `r` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### `vaddmac.f`, `vaddmsc.f` `dst, acc1, scd[r31], s1, s2, acc` (`VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_QEY` .. `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EY_QEX`)

Slot `vec`.

| assembly | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_QEY` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[0] xxx10100x1` |
| `vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EY_QEX` | `acc[4:0] 110 acc1[2:0] s1[2:0] x s2[1:0] xx11000x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ex0`-`ex11` | `qey0`-`qey1` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_QEY` | `acc[4:0] 110 acc1[2:0] s1[3:0] s2[0] xxx10110x1` |
| `vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc` | `ey0`-`ey5` | `qex0`-`qex3` | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EY_QEX` | `acc[4:0] 110 acc1[2:0] s1[2:0] x s2[1:0] xx11010x1` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4`, the register of `acc1` | 6 |
| `acc1` | read | `dm0`-`dm4` | 4, VEC network |
| `c` | read | `r31` | 2 |
| `s1` | read | see above | 1 |
| `s2` | read | see above | 1 |
| `acc` | read | `r0`-`r31` | 1 |
| `crFPMask` | read | always | 7 |
| `crSCDEn` | read | always | 2 |
| `srFPFlags` | bits are set, none is cleared | always | 7 |
| `srSparse_of` | bits are set, none is cleared | always | 2 |

- Events: `vector`, `cascade get`, those of the [flags](../core/events.md) it sets.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
