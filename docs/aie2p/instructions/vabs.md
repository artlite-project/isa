---
title: Vector absolute value, with the greater-than-zero mask
mnemonics: [vabs_gtz.8, vabs_gtz.16, vabs_gtz.32, vabs_gtz.sz3]
defs: ["VABS_GTZ_(8|16|32|sz3)_vaddSign[01]"]
summary: Takes the absolute value of every lane and writes the mask of the lanes greater than zero.
group: Vector arithmetic and comparison
control: {vaddSign0: "1: the lanes of the forms that name vaddsign0 are signed; 0: unsigned", vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["aie::abs", "abs", "abs_gtz", "gtz"]
see_also: [vneg, vbneg]
---
## Description

The mask bit of a lane is set where the lane is greater than zero, and the result keeps those lanes and negates the others. With
signed lanes this is the absolute value; with unsigned lanes the result equals the source and the mask holds the non-zero lanes.
The mask register is fixed: `r17:r16` for 8-bit lanes (`r16` holds lanes 0..31, `r17` lanes 32..63), `r16` for 16 and 32-bit
lanes.

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    for i in range(lanes):
        gtz = s2[i] > 0                    # signed if vaddSign else unsigned (that is, s2[i] != 0)
        d[i] = s2[i] if gtz else (-s2[i]) mod 2**w
        bit i of cmp = gtz
    bits lanes and above of cmp = 0

    # vabs_gtz.sz3: per byte, no mask
    for each 32-bit word of s2:
        f = [0, low halfword > 0, word > 0, word > 0]           # signed if vaddSign else unsigned
        neg = the two halfwords negated, each mod 2**16
        for j in 0..3:
            d.byte[j] = s2.byte[j] if f[j] else neg.byte[j]

## Control and status

`vaddSign0` or `vaddSign1` selects signed lanes. No status flag is written.

## Corner cases

The most negative value has no positive counterpart and comes back unchanged, with a clear mask bit: `abs(-128)` in a byte lane
is -128. Nothing saturates, whatever `crSat` holds.

## Notes

- `vabs_gtz.sz3` is the form with 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
  have it. It writes no mask and negates byte 0 of every word, whatever the signedness. The other bytes follow the rule of
  [`vmax_lt.sz3`](vmax.md#notes). Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).
- It leaves 0, not its source, on [the vector read bus](vmov.md#the-vector-read-bus), as the other instructions of this unit with one
  source do.
- There is no bf16 or fp32 form. Peano's `abs` of a bf16 vector is a `vband` that clears the sign bits.
- The integer form gives a wrong absolute value of a negative float: `vabs_gtz.32` of 0xbf800000 (-1.0) with signed lanes is 0x40800000
  (4.0). Peano's fp32 intrinsics `min_abs`, `max_abs`, `ge_abs` and `lt_abs` have this error: they cast their second operand to int32
  before `abs` (`aie2p_vadd.h`).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vabs.svg)

### `vabs_gtz.16`, `vabs_gtz.32`, `vabs_gtz.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vabs_gtz.16 $d, r16, $s2, vaddsign0` | `r16` | `VABS_GTZ_16_vaddSign0` | `d[3:0] s2[3:0] 01010110010111` |
| `vabs_gtz.16 $d, r16, $s2, vaddsign1` | `r16` | `VABS_GTZ_16_vaddSign1` | `d[3:0] s2[3:0] 01110110010111` |
| `vabs_gtz.32 $d, r16, $s2, vaddsign0` | `r16` | `VABS_GTZ_32_vaddSign0` | `d[3:0] s2[3:0] 00010110010111` |
| `vabs_gtz.32 $d, r16, $s2, vaddsign1` | `r16` | `VABS_GTZ_32_vaddSign1` | `d[3:0] s2[3:0] 00110110010111` |
| `vabs_gtz.8 $d, r17:r16, $s2, vaddsign0` | `r17:r16` | `VABS_GTZ_8_vaddSign0` | `d[3:0] s2[3:0] 10010110010111` |
| `vabs_gtz.8 $d, r17:r16, $s2, vaddsign1` | `r17:r16` | `VABS_GTZ_8_vaddSign1` | `d[3:0] s2[3:0] 10110110010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vabs_gtz16`, `__builtin_aie2p_vabs_gtz32`, `__builtin_aie2p_vabs_gtz8`.

### `vabs_gtz.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vabs_gtz.sz3 $d, $s2, vaddsign0` | `VABS_GTZ_sz3_vaddSign0` | `d[3:0] s2[3:0] 11010110010111` |
| `vabs_gtz.sz3 $d, $s2, vaddsign1` | `VABS_GTZ_sz3_vaddSign1` | `d[3:0] s2[3:0] 11110110010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
