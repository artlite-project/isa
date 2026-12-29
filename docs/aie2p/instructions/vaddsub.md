---
title: Vector add or subtract, chosen per lane
mnemonics: [vaddsub.8, vaddsub.16, vaddsub.32, vaddsub.sz3]
defs: ["VADDSUB_(8|16|32|sz3)"]
summary: Adds or subtracts each lane of two vectors, one bit of a scalar register per lane saying which.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["addsub"]
see_also: [vadd, vsub]
---
## Description

Lane `i` of the result is `s1[i] - s2[i]` where bit `i` of `sel` is 1 and `s1[i] + s2[i]` where it is 0, modulo the lane width.
With 8-bit lanes `sel` is a 64-bit register pair (`r1:r0` to `r31:r30`, the even register for lanes 0..31); with 16 and 32-bit lanes it
is one of `r16` to `r31`.

## Operation

    for i in range(512 // w):              # w = 8, 16, 32
        d[i] = (s1[i] - s2[i] if sel >> i & 1 else s1[i] + s2[i]) mod 2**w

    # vaddsub.sz3: no sel
    for i in range(32):
        d.u16[i] = (s1.u16[i] + s2.u16[i]) mod 2**16

## Corner cases

- The 32-bit form has 16 lanes and ignores bits 16 to 31 of `sel`.
- Nothing saturates, whatever `crSat` holds, and no carry or overflow is recorded.

## Notes

- With `s1` = 0 the instruction negates the lanes of `s2` whose bit is 1.
- Two instructions give the absolute difference. [`vsub_lt`](vsub-lt.md) leaves `s1 - s2` and the mask of `s1 < s2`, and `vaddsub`
  from 0 with that mask negates those lanes. The result is |s1 - s2| as an unsigned lane. It is exact for unsigned and for signed
  inputs, if the `vaddSign` register that `vsub_lt` names agrees with them.
- `aie::conj` of cint16 vectors is `vaddsub.16` from 0 with the mask 0xaaaaaaaa, which negates the imaginary parts.
- `vaddsub.sz3` is the form with 3 in the encoding's 2-bit lane size field (0 is 32 bits, 1 is 16, 2 is 8), a value that stands for
  no lane width; Peano's tables do not have it. It adds 16-bit lanes; the four bits of the encoding that name `sel` in the other
  forms have no effect. Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vaddsub.svg)

### `vaddsub.16`, `vaddsub.32`, `vaddsub.8`

Slot `mv`.

| assembly | `sel` | definition | encoding |
|---|---|---|---|
| `vaddsub.16 $d, $s1, $s2, $sel` | `r16`-`r31` | `VADDSUB_16` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 011001` |
| `vaddsub.32 $d, $s1, $s2, $sel` | `r16`-`r31` | `VADDSUB_32` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 001001` |
| `vaddsub.8 $d, $s1, $s2, $sel` | [eL](../operands.md#el) | `VADDSUB_8` | `d[3:0] s1[3:0] s2[3:0] sel[3:0] 101001` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `sel` | read | see above | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vaddsub16`, `__builtin_aie2p_vaddsub32`, `__builtin_aie2p_vaddsub8`.

### `vaddsub.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vaddsub.sz3 $d, $s1, $s2` | `VADDSUB_sz3` | `d[3:0] s1[3:0] s2[3:0] xxxx111001` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
