---
title: Vector difference clipped at zero by comparison
mnemonics: [vmaxdiff_lt.8, vmaxdiff_lt.16, vmaxdiff_lt.32, vmaxdiff_lt.sz3]
defs: ["VMAXDIFF_LT_(8|16|32|sz3)_vaddSign[01]"]
summary: Writes s1 - s2 where s1 is at least s2 and 0 elsewhere, with a mask of the lanes where s1 is less.
group: Vector arithmetic and comparison
control: {vaddSign0: "1: the lanes of the forms that name vaddsign0 are compared as signed; 0: unsigned", vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["aie::maxdiff", "maxdiff_lt"]
see_also: [vsub-lt, vmax, vsub, vadd]
---
## Description

Lane `i` of the result is 0 where `s1[i] < s2[i]` and `s1[i] - s2[i]` elsewhere; the mask bit is set where the lane is less. The
mask register is fixed: `r17:r16` for 8-bit lanes (`r16` holds lanes 0..31, `r17` lanes 32..63), `r16` for 16 and 32-bit lanes.

For unsigned lanes this is the saturating subtraction `max(s1 - s2, 0)`. For signed lanes it is that only while the difference
fits the lane (see below).

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    for i in range(lanes):
        lt = s1[i] < s2[i]                 # signed if vaddSign else unsigned, exact
        d[i] = 0 if lt else (s1[i] - s2[i]) mod 2**w
        bit i of cmp = lt
    bits lanes and above of cmp = 0

    # vmaxdiff_lt.sz3: per byte, no mask
    for each 32-bit word of the pair:
        lt16 = low halfword of s1 < low halfword of s2          # signed if vaddSign else unsigned
        lt32 = word of s1 < word of s2
        f = [0, lt16, lt32, lt32]
        diff = the two halfword differences s1 - s2, each mod 2**16
        for j in 0..3:
            d.byte[j] = 0 if f[j] else diff.byte[j]

## Control and status

`vaddSign0` or `vaddSign1` selects the signedness of the comparison; the subtraction wraps either way. `crSat` has no effect. No
status flag is written.

## Corner cases

The difference is not saturated. With signed lanes, `s1 - s2` for `s1 >= s2` can exceed the lane's maximum and then reads back
negative: 127 - (-128) in a byte lane gives -1.

## Notes

- With unsigned lanes `~vmaxdiff_lt(~a, b)` is the saturating addition `min(a + b, 2^w - 1)`. The two inversions are
  [`vbneg_ltz`](vbneg.md), so the addition takes three instructions.
- `vmaxdiff_lt.sz3` is the form with 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
  have it. It writes no mask. Byte 0 of every word of its result is always the difference's low byte; the other bytes follow the rule of
  [`vmax_lt.sz3`](vmax.md#notes). Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmaxdiff.svg)

### `vmaxdiff_lt.16`, `vmaxdiff_lt.32`, `vmaxdiff_lt.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vmaxdiff_lt.16 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMAXDIFF_LT_16_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0100000010` |
| `vmaxdiff_lt.16 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMAXDIFF_LT_16_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0100010010` |
| `vmaxdiff_lt.32 $d, r16, $s1, $s2, vaddsign0` | `r16` | `VMAXDIFF_LT_32_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 0000000010` |
| `vmaxdiff_lt.32 $d, r16, $s1, $s2, vaddsign1` | `r16` | `VMAXDIFF_LT_32_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 0000010010` |
| `vmaxdiff_lt.8 $d, r17:r16, $s1, $s2, vaddsign0` | `r17:r16` | `VMAXDIFF_LT_8_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1000000010` |
| `vmaxdiff_lt.8 $d, r17:r16, $s1, $s2, vaddsign1` | `r17:r16` | `VMAXDIFF_LT_8_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1000010010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vmaxdiff_lt16`, `__builtin_aie2p_vmaxdiff_lt32`, `__builtin_aie2p_vmaxdiff_lt8`.

### `vmaxdiff_lt.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vmaxdiff_lt.sz3 $d, $s1, $s2, vaddsign0` | `VMAXDIFF_LT_sz3_vaddSign0` | `d[3:0] s1[3:0] s2[3:0] 1100000010` |
| `vmaxdiff_lt.sz3 $d, $s1, $s2, vaddsign1` | `VMAXDIFF_LT_sz3_vaddSign1` | `d[3:0] s1[3:0] s2[3:0] 1100010010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
