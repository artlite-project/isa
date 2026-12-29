---
title: Broadcast a scalar
mnemonics: [vbcst.8, vbcst.16, vbcst.32, vbcst.64]
defs: ["VBCST_(8|16|32|64)"]
summary: Repeats the low bits of a scalar register in every lane of a vector.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["aie::broadcast", "aie::zeros", "broadcast_to_v64int8", "broadcast_to_v32int16", "broadcast_s32", "__builtin_aie2p_vbroadcast_bf32_bf512",
      "__builtin_aie2p_vbroadcast_bf64_bf512"]
see_also: [vextbcst, vbcstshfl, vpush, vinsert]
---
## Description

`vbcst.W dst, src` writes the low `W` bits of a general register to every `W`-bit lane of an x register. The 64-bit form
takes a register pair (`r1:r0`, the even register low).

## Operation

    dst = [src[W-1:0]] * (512 // W)

## Corner cases

The upper bits of the register are ignored in the 8- and 16-bit forms. No conversion takes place: a bf16 or float value
is broadcast by its bits.

## Notes

- Peano makes a zero vector, for every lane type, with `vbcst.32` of a register that holds 0.
- `vbcst` leaves the repeated scalar on [the vector read bus](vmov.md#the-vector-read-bus).
- It raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vbcst.svg)

### `vbcst.16`, `vbcst.32`, `vbcst.64`, `vbcst.8`

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vbcst.16 $dst, $src` | `r0`-`r31` | `VBCST_16` | `dst[3:0] src[4:0] 0101110010111` |
| `vbcst.32 $dst, $src` | `r0`-`r31` | `VBCST_32` | `dst[3:0] src[4:0] 1001110010111` |
| `vbcst.64 $dst, $src` | [eL](../operands.md#el) | `VBCST_64` | `dst[3:0] src[3:0] x1101110010111` |
| `vbcst.8 $dst, $src` | `r0`-`r31` | `VBCST_8` | `dst[3:0] src[4:0] 0001110010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `src` | read | see above | 1 |

- Peano's builtins: `__builtin_aie2p_vbroadcast_bf32_bf512`, `__builtin_aie2p_vbroadcast_bf64_bf512`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
