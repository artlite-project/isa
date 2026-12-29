---
title: Vector maximum and minimum, with the comparison mask
mnemonics: [vmax_lt.8, vmax_lt.16, vmax_lt.32, vmax_lt.bf16, vmax_lt.sz3, vmin_ge.8, vmin_ge.16, vmin_ge.32, vmin_ge.bf16, vmin_ge.sz3]
defs: ["(VMAX_LT|VMIN_GE)_(8|16|32|sz3)_vaddSign[01]", "(VMAX_LT|VMIN_GE)_bf16"]
summary: Takes the larger or the smaller of two vectors lane by lane and records which lanes came from the second one.
group: Vector arithmetic and comparison
control: {vaddSign0: "1: the integer lanes of the forms that name vaddsign0 are signed; 0: unsigned", vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["aie::max", "aie::min", "max_lt", "min_ge", "max", "min"]
see_also: [vlt, vmaxdiff, vsub-lt]
---
## Description

`vmax_lt` writes the larger lane to the result and sets the mask bit where `s1 < s2`; `vmin_ge` writes the smaller lane and sets
the bit where `s1 >= s2`. In both, a set bit means the lane was taken from `s2`, and a clear one that it was taken from `s1`:
`vsel` with this mask makes the same choice on two other vectors, which carries the index along in an arg-max. The mask register
is fixed: `r17:r16` for 8-bit lanes (`r16` holds lanes 0..31, `r17` lanes 32..63), `r16` for 16-bit, 32-bit and bf16 lanes.

The integer forms are signed or unsigned as `vaddSign0` or `vaddSign1` says (the encoding names which); the bf16 forms read
neither.

## Operation

    lanes = 512 // w                       # w = 8, 16 or 32; a bf16 lane has 16 bits
    for i in range(lanes):
        a, b = s1[i], s2[i]
        f = a < b if vmax_lt else a >= b   # integers signed if vaddSign else unsigned; bf16: lt, ge below
        d[i] = b if f else a
        bit i of cmp = f
    bits lanes and above of cmp = 0

    # bf16 comparisons; a and b are the 16 bits
    key(x) = x if x < 0x8000 else 0x7fff - x                    # -0.0 gives -1, +0.0 gives 0
    nan(x) = (x & 0x7fff) > 0x7f80
    lt(a, b) = not nan(a) and not nan(b) and key(a) < key(b)
    ge(a, b) = not nan(a) and not nan(b) and key(a) >= key(b)

    # .sz3: the flags are per byte and no mask is written
    for each 32-bit word of the pair:
        lt16 = low halfword of s1 < low halfword of s2          # signed if vaddSign else unsigned
        lt32 = word of s1 < word of s2
        f = [0, lt16, lt32, lt32]                   (vmax_lt)
        f = [0, not lt16, not lt32, not lt32]       (vmin_ge)
        for j in 0..3:
            d.byte[j] = s2.byte[j] if f[j] else s1.byte[j]

## Control and status

`vaddSign0` or `vaddSign1` selects signed lanes. `crSat` has no effect. No status flag is written, also not for a NaN.

## Corner cases

- Equal integer lanes: `vmax_lt` takes `s1` (bit 0), `vmin_ge` takes `s2` (bit 1); the value is the same.
- bf16: -0.0 is below +0.0, so the maximum of the two is +0.0 and the minimum -0.0, in either operand order.
- bf16: with a NaN on either side the flag is false and the result is the lane of `s1`, bit for bit. A NaN is therefore
  passed on when it is in `s1` and dropped when it is only in `s2`: `max` and `min` do not commute on NaNs. A clamp with the
  constant in `s1` and the data in `s2` turns a NaN into the constant; with the data in `s1` the NaN stays.
- bf16: denormals keep their value and are returned as they are.

## Timing

The fixed mask register is not written through the port that instructions with an `r` destination in their encoding use. The result of a
scalar `mov`, `add.nc` or [`vextract`](vextract.md) may therefore land in the same cycle as the mask, for example in a loop of
comparisons. llvm-aie keeps the two apart without need
([hazards](../core/hazards.md#where-llvm-aie-keeps-apart-what-need-not-be)).

## Notes

- The `.sz3` forms have 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
  have them. They have no mask operand and write none. Their byte 0 of every word is always `s1`'s, byte 1 follows the 16-bit
  comparison of the low halfword, bytes 2 and 3 the 32-bit comparison of the word. Probably the field is decoded into one signal per
  lane size, and the code 3 sets none of them. Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).
- Peano's `max(a, b)` and `min(a, b)` put `a` in `s1`.
- All forms write the same mask register, so of two of these instructions in a row only the second mask is left.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmax.svg)

### `vmax_lt.16`, `vmax_lt.32`, `vmax_lt.8`, `vmin_ge.16`, `vmin_ge.32`, `vmin_ge.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vmax_lt.16 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMAX_LT_16_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0110000010` |
| `vmax_lt.16 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMAX_LT_16_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0110010010` |
| `vmax_lt.32 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMAX_LT_32_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0010000010` |
| `vmax_lt.32 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMAX_LT_32_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0010010010` |
| `vmax_lt.8 $d, r17:r16, $s1, $s2, vaddsign0` | `r17:r16` | `VMAX_LT_8_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1010000010` |
| `vmax_lt.8 $d, r17:r16, $s1, $s2, vaddsign1` | `r17:r16` | `VMAX_LT_8_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1010010010` |
| `vmin_ge.16 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMIN_GE_16_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0101100010` |
| `vmin_ge.16 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMIN_GE_16_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0101110010` |
| `vmin_ge.32 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMIN_GE_32_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0001100010` |
| `vmin_ge.32 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMIN_GE_32_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0001110010` |
| `vmin_ge.8 $d, r17:r16, $s1, $s2, vaddsign0` | `r17:r16` | `VMIN_GE_8_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1001100010` |
| `vmin_ge.8 $d, r17:r16, $s1, $s2, vaddsign1` | `r17:r16` | `VMIN_GE_8_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1001110010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vmax_lt16`, `__builtin_aie2p_vmax_lt32`, `__builtin_aie2p_vmax_lt8`, `__builtin_aie2p_vmin_ge16`, `__builtin_aie2p_vmin_ge32`, `__builtin_aie2p_vmin_ge8`.

### `vmax_lt.sz3`, `vmin_ge.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vmin_ge.sz3 $d, $s1, $s2, vaddsign0` | `VMIN_GE_sz3_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1101100010` |
| `vmin_ge.sz3 $d, $s1, $s2, vaddsign1` | `VMIN_GE_sz3_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1101110010` |
| `vmax_lt.sz3 $d, $s1, $s2, vaddsign0` | `VMAX_LT_sz3_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1110000010` |
| `vmax_lt.sz3 $d, $s1, $s2, vaddsign1` | `VMAX_LT_sz3_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1110010010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.

### `vmax_lt.bf16`, `vmin_ge.bf16`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vmax_lt.bf16 $d, r16, $s1, $s2` | `VMAX_LT_bf16` | `d[3:0] s1[3:0] s2[3:0] 1101100111` |
| `vmin_ge.bf16 $d, r16, $s1, $s2` | `VMIN_GE_bf16` | `d[3:0] s1[3:0] s2[3:0] 0101100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | `r16` | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vmax_ltbf16`, `__builtin_aie2p_vmin_gebf16`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
