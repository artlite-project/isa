---
title: Vector bitwise not, with the less-than-zero mask
mnemonics: [vbneg_ltz.s8, vbneg_ltz.s16, vbneg_ltz.s32, vbneg_ltz.sz3]
defs: ["VBNEG_LTZ_(s8|s16|s32|sz3)"]
summary: Inverts every bit of a vector and writes the mask of the lanes that were negative.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["aie::bit_not", "bneg", "bneg_ltz", "ltz"]
see_also: [vneg, vbitwise]
---
## Description

Every bit of the source is inverted, and the mask marks the source lanes whose sign bit is set, for lanes of 8, 16 or 32 bits.
The lane width matters only for the mask. The mask register is fixed: `r17:r16` for 8-bit lanes (`r16` holds lanes 0..31, `r17`
lanes 32..63), `r16` for 16 and 32-bit lanes.

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    d = ~s2
    for i in range(lanes):
        bit i of cmp = sign bit of s2[i]
    bits lanes and above of cmp = 0

    # vbneg_ltz.sz3: d = ~s2, no mask

## Notes

- "bneg" is a bitwise negation; it is applied to all lanes, not only to the negative ones. `bneg` on any vector type, which `aie::bit_not`
  calls, is this instruction with the mask dropped.
- This is the unit's `x < 0` compare: one source, no zero vector needed. Peano's integer `ltz` is this instruction with the vector result
  dropped.
- No control register takes part, `crSat` included. For unsigned lanes Peano's `bneg_ltz` and `ltz` set the mask to 0 themselves
  (`aie2p_vadd.h`).
- `vbneg_ltz.sz3` is the form with 3 in the encoding's 2-bit lane size field, a value that stands for no lane width; Peano's tables do not
  have it. It inverts and writes no mask. Such forms are [undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit).
- It leaves 0, not its source, on [the vector read bus](vmov.md#the-vector-read-bus), as the other instructions of this unit with one
  source do.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vbneg.svg)

### `vbneg_ltz.s16`, `vbneg_ltz.s32`, `vbneg_ltz.s8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vbneg_ltz.s16 $d, r16, $s2` | `r16` | `VBNEG_LTZ_s16` | `d[3:0] s2[3:0] 01000001010111` |
| `vbneg_ltz.s32 $d, r16, $s2` | `r16` | `VBNEG_LTZ_s32` | `d[3:0] s2[3:0] 00000001010111` |
| `vbneg_ltz.s8 $d, r17:r16, $s2` | `r17:r16` | `VBNEG_LTZ_s8` | `d[3:0] s2[3:0] 10000001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `cmp` | written | see above | 2 |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vbneg_ltz16`, `__builtin_aie2p_vbneg_ltz32`, `__builtin_aie2p_vbneg_ltz8`.

### `vbneg_ltz.sz3`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vbneg_ltz.sz3 $d, $s2` | `VBNEG_LTZ_sz3` | `d[3:0] s2[3:0] 11000001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
