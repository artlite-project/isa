---
title: Extract a vector lane to a scalar register
mnemonics: [vextract.8, vextract.16, vextract.32, vextract.64]
defs: ["VEXTRACT_.*"]
summary: Copies one element of a vector to a general register, sign- or zero-extended.
group: Moves and permutations of vectors
control: {vaddSign0: "8- and 16-bit forms that name vaddsign0: 1 sign-extends the element, 0 zero-extends it",
          vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["aie::vector::get", "extract_elem", "ext_elem"]
see_also: [vinsert, vextbcst]
---
## Description

`vextract.W dst, s1, idx, vaddsignK` reads element `idx` of an x register into a general register (a register pair for 64 bits,
the even register low). The instruction names one of two control bits, `vaddSign0` or `vaddSign1`; the 8- and 16-bit forms
sign-extend the element to 32 bits when that bit is 1 and zero-extend it when it is 0. The index is a 6-bit immediate or a
general register.

## Operation

    n = 512 // W
    e = s1.lane_W[idx % n]
    if W < 32 and vaddSignK: dst = sign_extend(e, 32)
    else:                    dst = zero_extend(e, max(W, 32))

## Control and status

The 32- and 64-bit forms give the same result with either value of `vaddSign0` / `vaddSign1`.

## Corner cases

The index wraps modulo the number of elements (64, 32, 16 or 8), immediates included. A register index counts as
unsigned, so -1 reads the last element. The destination may be the index register, or the pair that holds it.

## Timing

The `r` result is written through a port that `mov`, `add.nc`, `movxm`, `mov.dN`, `vlt`, `vge` and `veqz` use too. Of two of these results
that land in one cycle only the one issued last is written, whether they go to different registers
([hazards](../core/hazards.md#files-with-one-register-per-port)) or to the same one: a `vextract` followed in the next bundle by a `mov`,
`add.nc` or `movxm` is lost.

Results that come over other ports follow other rules:

- A result of the `alu` slot that lands in the same register in the same cycle, such as that of an `add` in the bundle after the
  `vextract`, is ORed with it ([the `r` registers](../core/hazards.md#the-r-registers)). In another register it is independent.
- The fixed mask register of [`vmax_lt`](vmax.md#timing) and its like may be written in the same cycle.

## Notes

- `vextract` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).
- llvm-aie's TableGen lists a use of `vaddSign0` or `vaddSign1` for every width. The 32- and 64-bit results do not depend on it, so a
  write of that register need not stay in order with them.
- Peano takes the `vaddsign1` form for signed elements and the `vaddsign0` form for unsigned ones: compiled code expects the
  registers to hold 1 and 0.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vextract.svg)

### `vextract.16`, `vextract.8` `dst, s1, idx, vaddsign`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vextract.16 $dst, $s1, #$idx, vaddsign0` | `VEXTRACT_16_vec_extract_imm_vaddSign0` | `dst[4:0] s1[3:0] 010 idx[5:0] 1101` |
| `vextract.16 $dst, $s1, #$idx, vaddsign1` | `VEXTRACT_16_vec_extract_imm_vaddSign1` | `dst[4:0] s1[3:0] 011 idx[5:0] 1101` |
| `vextract.8 $dst, $s1, #$idx, vaddsign0` | `VEXTRACT_8_vec_extract_imm_vaddSign0` | `dst[4:0] s1[3:0] 000 idx[5:0] 1101` |
| `vextract.8 $dst, $s1, #$idx, vaddsign1` | `VEXTRACT_8_vec_extract_imm_vaddSign1` | `dst[4:0] s1[3:0] 001 idx[5:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | 0 to 63 | - |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

### `vextract.16`, `vextract.8` `dst, s1, idx, vaddsign` (`VEXTRACT_16_vec_extract_r_vaddSign0` .. `VEXTRACT_8_vec_extract_r_vaddSign1`)

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vextract.16 $dst, $s1, $idx, vaddsign0` | `VEXTRACT_16_vec_extract_r_vaddSign0` | `dst[4:0] s1[3:0] 010 idx[4:0] 00110` |
| `vextract.16 $dst, $s1, $idx, vaddsign1` | `VEXTRACT_16_vec_extract_r_vaddSign1` | `dst[4:0] s1[3:0] 011 idx[4:0] 00110` |
| `vextract.8 $dst, $s1, $idx, vaddsign0` | `VEXTRACT_8_vec_extract_r_vaddSign0` | `dst[4:0] s1[3:0] 000 idx[4:0] 00110` |
| `vextract.8 $dst, $s1, $idx, vaddsign1` | `VEXTRACT_8_vec_extract_r_vaddSign1` | `dst[4:0] s1[3:0] 001 idx[4:0] 00110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | `r0`-`r31` | 1 |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

### `vextract.32`, `vextract.64` `dst, s1, idx, vaddsign`

Slot `mv`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vextract.32 $dst, $s1, #$idx, vaddsign0` | `r0`-`r31` | `VEXTRACT_32_vec_extract_imm_vaddSign0` | `dst[4:0] s1[3:0] 100 idx[5:0] 1101` |
| `vextract.32 $dst, $s1, #$idx, vaddsign1` | `r0`-`r31` | `VEXTRACT_32_vec_extract_imm_vaddSign1` | `dst[4:0] s1[3:0] 101 idx[5:0] 1101` |
| `vextract.64 $dst, $s1, #$idx, vaddsign0` | [eL](../operands.md#el) | `VEXTRACT_64_vec_extract_imm_vaddSign0` | `dst[3:0] x s1[3:0] 110 idx[5:0] 1101` |
| `vextract.64 $dst, $s1, #$idx, vaddsign1` | [eL](../operands.md#el) | `VEXTRACT_64_vec_extract_imm_vaddSign1` | `dst[3:0] x s1[3:0] 111 idx[5:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | 0 to 63 | - |
| `vaddsign0` or `vaddsign1` | read | always | 1, without effect |

### `vextract.32`, `vextract.64` `dst, s1, idx, vaddsign` (`VEXTRACT_32_vec_extract_r_vaddSign0` .. `VEXTRACT_64_vec_extract_r_vaddSign1`)

Slot `mv`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vextract.32 $dst, $s1, $idx, vaddsign0` | `r0`-`r31` | `VEXTRACT_32_vec_extract_r_vaddSign0` | `dst[4:0] s1[3:0] 100 idx[4:0] 00110` |
| `vextract.32 $dst, $s1, $idx, vaddsign1` | `r0`-`r31` | `VEXTRACT_32_vec_extract_r_vaddSign1` | `dst[4:0] s1[3:0] 101 idx[4:0] 00110` |
| `vextract.64 $dst, $s1, $idx, vaddsign0` | [eL](../operands.md#el) | `VEXTRACT_64_vec_extract_r_vaddSign0` | `dst[3:0] x s1[3:0] 110 idx[4:0] 00110` |
| `vextract.64 $dst, $s1, $idx, vaddsign1` | [eL](../operands.md#el) | `VEXTRACT_64_vec_extract_r_vaddSign1` | `dst[3:0] x s1[3:0] 111 idx[4:0] 00110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `idx` | read | `r0`-`r31` | 1 |
| `vaddsign0` or `vaddsign1` | read | always | 1, without effect |

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `mov.d6` | the other |
| 4 cycles before | `mov.d5` | the other |
| 3 cycles before | `mov.d4` | the other |
| 2 cycles before | `mov.d3` | the other |
| 1 cycle before | `mov.d2` | the other |
| 1 cycle later | `add.nc`, `movxm`, some forms of `mov` | this one |

<!-- end table -->
