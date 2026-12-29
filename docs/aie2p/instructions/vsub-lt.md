---
title: Vector subtract with a comparison mask
mnemonics: [vsub_lt.8, vsub_lt.16, vsub_lt.32, vsub_lt.sz3, vsub_ge.8, vsub_ge.16, vsub_ge.32, vsub_ge.sz3]
defs: ["(VSUB_LT|VSUB_GE)_(8|16|32|sz3)_vaddSign[01]"]
summary: Subtracts two vectors lane by lane and writes the mask of s1 < s2 or s1 >= s2 in the same instruction.
group: Vector arithmetic and comparison
control: {vaddSign0: "1: the lanes of the forms that name vaddsign0 are compared as signed; 0: unsigned", vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["sub_lt", "sub_ge"]
see_also: [vsub, vlt, vmaxdiff]
---
## Description

The result is `s1 - s2` in every lane, wrapped as by `vsub`. The mask holds `s1 < s2` (`vsub_lt`) or `s1 >= s2` (`vsub_ge`),
computed exactly, not from the sign of the wrapped difference. The mask register is fixed: `r17:r16` for 8-bit lanes (`r16`
holds lanes 0..31, `r17` lanes 32..63), `r16` for 16 and 32-bit lanes.

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    for i in range(lanes):
        d[i] = (s1[i] - s2[i]) mod 2**w
        bit i of cmp = s1[i] < s2[i]       # vsub_ge: >= ; signed if vaddSign else unsigned
    bits lanes and above of cmp = 0

    # .sz3: no mask
    for i in range(32):
        d.u16[i] = (s1.u16[i] - s2.u16[i]) mod 2**16

## Control and status

`vaddSign0` or `vaddSign1` selects the signedness of the comparison and leaves the difference unchanged. `crSat` has no effect.
No status flag is written.

## Corner cases

A signed comparison is right where the difference overflows the lane: for bytes 127 and -128, `vsub_lt` gives the difference -1
and a clear bit.

## Notes

`vsub_lt` followed by [`vaddsub`](vaddsub.md#notes) from 0 with the mask of `vsub_lt` gives |s1 - s2| as an unsigned lane, exact for
signed and unsigned inputs.

The `.sz3` forms have 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
have them. They subtract 16-bit lanes, write no mask and do not depend on `vaddSign`; `vsub_lt.sz3` and `vsub_ge.sz3` give the
same result. Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vsub-lt.svg)

### `vsub_ge.16`, `vsub_ge.32`, `vsub_ge.8`, `vsub_lt.16`, `vsub_lt.32`, `vsub_lt.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vsub_ge.16 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VSUB_GE_16_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0101000010` |
| `vsub_ge.16 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VSUB_GE_16_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0101010010` |
| `vsub_ge.32 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VSUB_GE_32_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0001000010` |
| `vsub_ge.32 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VSUB_GE_32_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0001010010` |
| `vsub_ge.8 $d, r17:r16, $s1, $s2, vaddsign0` | `r17:r16` | `VSUB_GE_8_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1001000010` |
| `vsub_ge.8 $d, r17:r16, $s1, $s2, vaddsign1` | `r17:r16` | `VSUB_GE_8_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1001010010` |
| `vsub_lt.16 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VSUB_LT_16_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0100100010` |
| `vsub_lt.16 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VSUB_LT_16_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0100110010` |
| `vsub_lt.32 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VSUB_LT_32_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0000100010` |
| `vsub_lt.32 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VSUB_LT_32_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0000110010` |
| `vsub_lt.8 $d, r17:r16, $s1, $s2, vaddsign0` | `r17:r16` | `VSUB_LT_8_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1000100010` |
| `vsub_lt.8 $d, r17:r16, $s1, $s2, vaddsign1` | `r17:r16` | `VSUB_LT_8_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1000110010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vsub_ge16`, `__builtin_aie2p_vsub_ge32`, `__builtin_aie2p_vsub_ge8`, `__builtin_aie2p_vsub_lt16`, `__builtin_aie2p_vsub_lt32`, `__builtin_aie2p_vsub_lt8`.

### `vsub_ge.sz3`, `vsub_lt.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vsub_lt.sz3 $d, $s1, $s2, vaddsign0` | `VSUB_LT_sz3_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1100100010` |
| `vsub_lt.sz3 $d, $s1, $s2, vaddsign1` | `VSUB_LT_sz3_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1100110010` |
| `vsub_ge.sz3 $d, $s1, $s2, vaddsign0` | `VSUB_GE_sz3_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1101000010` |
| `vsub_ge.sz3 $d, $s1, $s2, vaddsign1` | `VSUB_GE_sz3_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1101010010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1, without effect |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
