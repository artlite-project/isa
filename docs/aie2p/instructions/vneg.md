---
title: Vector negate, with the greater-than-zero mask
mnemonics: [vneg_gtz.8, vneg_gtz.16, vneg_gtz.32, vneg_gtz.sz3]
defs: ["VNEG_GTZ_(8|16|32|sz3)"]
summary: Negates every lane of a vector and writes the mask of the lanes that were greater than zero.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::neg", "neg_gtz", "neg"]
see_also: [vabs, vbneg, vsub]
---
## Description

Every lane of the result is the two's complement negation of the source lane, and the mask marks the source lanes that are
greater than zero as signed numbers. The mask register is fixed: `r17:r16` for 8-bit lanes (`r16` holds lanes 0..31, `r17` lanes
32..63), `r16` for 16 and 32-bit lanes. No control register takes part, `crSat` included.

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    for i in range(lanes):
        d[i] = (-s2[i]) mod 2**w
        bit i of cmp = signed(s2[i]) > 0
    bits lanes and above of cmp = 0

    # vneg_gtz.sz3: no mask
    for i in range(32):
        d.u16[i] = (-s2.u16[i]) mod 2**16

## Corner cases

The most negative value negates to itself (-128 gives -128 in a byte lane), with a clear mask bit.

## Notes

- The name reads as "negate where greater than zero", but every lane is negated. Only the mask depends on the sign.
- Peano's `neg_gtz` on unsigned vector types is this instruction too, so its mask still compares the lanes as signed: 200 in an unsigned
  byte lane gives a clear bit. `vabs_gtz` with unsigned lanes gives the unsigned `x > 0`.
- `vneg_gtz.sz3` is the form with 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
  have it. It negates 16-bit lanes and writes no mask. Such forms are
  [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).
- It leaves 0, not its source, on [the vector read bus](vmov.md#the-vector-read-bus), as the other instructions of this unit with one source
  do.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vneg.svg)

### `vneg_gtz.16`, `vneg_gtz.32`, `vneg_gtz.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vneg_gtz.16 $d, r16, $s2` | `r16` | `VNEG_GTZ_16` | `d[3:0] s2[3:0] 01100001010111` |
| `vneg_gtz.32 $d, r16, $s2` | `r16` | `VNEG_GTZ_32` | `d[3:0] s2[3:0] 00100001010111` |
| `vneg_gtz.8 $d, r17:r16, $s2` | `r17:r16` | `VNEG_GTZ_8` | `d[3:0] s2[3:0] 10100001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vneg_gtz16`, `__builtin_aie2p_vneg_gtz32`, `__builtin_aie2p_vneg_gtz8`.

### `vneg_gtz.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vneg_gtz.sz3 $d, $s2` | `VNEG_GTZ_sz3` | `d[3:0] s2[3:0] 11100001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
