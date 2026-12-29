---
title: Vector integer add
mnemonics: [vadd.8, vadd.16, vadd.32]
defs: ["VADD_(8|16|32)"]
summary: Adds two 512-bit vectors lane by lane, wrapping at the lane width.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::add", "add"]
see_also: [vsub, vaddsub]
---
## Description

`vadd.8`, `vadd.16` and `vadd.32` add the 64 bytes, 32 halfwords or 16 words of two vector registers. Each lane wraps
modulo 2^8, 2^16 or 2^32, so the same instruction serves signed and unsigned values.

## Operation

    for i in range(512 // w):              # w = 8, 16, 32
        d[i] = (s1[i] + s2[i]) mod 2**w

## Corner cases

Nothing saturates, whatever `crSat` holds, and no carry or overflow is recorded: 127 + 1 in a byte lane is -128.

## Notes

- An unsigned saturating addition takes three instructions of this unit, for any lane width: `min(a + b, 2^w - 1)` is `~vmaxdiff_lt(~a, b)`
  with unsigned lanes, that is [`vbneg_ltz`](vbneg.md), [`vmaxdiff_lt`](vmaxdiff.md), `vbneg_ltz`.
- The lane size field of the encoding has 2 bits and three values in use. With the fourth value, 3, `vadd` does nothing, while
  [`vaddsub`](vaddsub.md) adds halfwords (`vaddsub.sz3`). Such codes are
  [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).
- `vadd.16` with 0x8000 in every lane flips the sign bits and nothing else. The AIE API negates bf16 vectors this way (`aie::neg`).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vadd.svg)

### `vadd.16`, `vadd.32`, `vadd.8`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vadd.16 $d, $s1, $s2` | `VADD_16` | `d[3:0] s1[3:0] s2[3:0] 0011101011` |
| `vadd.32 $d, $s1, $s2` | `VADD_32` | `d[3:0] s1[3:0] s2[3:0] 0101101011` |
| `vadd.8 $d, $s1, $s2` | `VADD_8` | `d[3:0] s1[3:0] s2[3:0] 0001101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
