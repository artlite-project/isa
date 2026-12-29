---
title: Broadcast a scalar and shuffle
mnemonics: [vbcstshfl.8, vbcstshfl.16, vbcstshfl.32, vbcstshfl.64]
defs: ["VBCSTSHFL_.*"]
summary: Repeats a scalar in every lane and shuffles that vector with a vector of zeros, in one instruction.
group: Moves and permutations of vectors
control: {r29: "the shuffle mode, as vshuffle's: bits 5..0"}
status: {}
api: ["shuffle_s8", "shuffle_s16", "shuffle_s32", "shuffle_v2s32", "__builtin_aie2p_vbcst_shuffle8", "__builtin_aie2p_vbcst_shuffle16",
      "__builtin_aie2p_vbcst_shuffle32", "__builtin_aie2p_vbcst_shuffle64"]
see_also: [vbcst, vshuffle, vextbcstshfl]
---
## Description

`vbcstshfl.W dst, src, r29` repeats the low `W` bits of a general register in every lane, as [`vbcst.W`](vbcst.md) does, and shuffles
that vector as [`vshuffle`](vshuffle.md) does, in the mode that `r29` holds. The second operand of the shuffle is zero, not a second copy
of the broadcast.

A mode with two inputs therefore takes one half of the result's lanes from the scalar and fills the other half with zeros, which is a way
to build a masked constant. Two modes do not: 22 (`T512_1x2_lo`) keeps the whole broadcast, and 23 (`T512_1x2_hi`) gives all zeros.

The destination is an `x` register or a quarter of one of the accumulators `dm0` to `dm3` (`bmll0` .. `bmhh3`). The 64-bit form takes a
register pair (`r1:r0`, the even register low).

## Operation

    v = [src[W-1:0]] * (512 // W)
    dst = vshuffle(v, zeros, r29)          # the x form of vshuffle's permutation, mode = r29 & 63

## Corner cases

- Bits 6..31 of `r29` have no effect. Modes 56..63 are reserved: 16-bit lane 0 of the broadcast vector, zeros above.
- A one-input mode whose lanes are at least `W` bits wide leaves the broadcast unchanged; one with narrower lanes
  rearranges the pieces of the scalar (`T8_1x4_flip` with `W` = 32 reverses its bytes in every lane).
- `src` may be `r29` itself (or the pair that holds it).

## Timing

Only the forms that write an accumulator quarter have [conflicts](#conflicts): they share the accumulators' write port with loads and
[`vups`](vups.md).

## Notes

- Peano emits it only for the intrinsics `shuffle_s8` .. `shuffle_v2s32`, and only with an `x` destination. For
  `shuffle(broadcast, zeros, mode)`, which is what the instruction computes, it emits a broadcast, a zero vector and a `vshuffle`.
- It leaves the repeated scalar, before the shuffle, on [the vector read bus](vmov.md#the-vector-read-bus).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vbcstshfl.svg)

### `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8` `dst, src, r29`

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vbcstshfl.16 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_16_vec_broadcast_shuffle_bm` | `dst[3:0] src[4:0] 0101010010111` |
| `vbcstshfl.32 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_32_vec_broadcast_shuffle_bm` | `dst[3:0] src[4:0] 1001010010111` |
| `vbcstshfl.64 $dst, $src, r29` | [eL](../operands.md#el) | `VBCSTSHFL_64_vec_broadcast_shuffle_bm` | `dst[3:0] src[3:0] x1101010010111` |
| `vbcstshfl.8 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_8_vec_broadcast_shuffle_bm` | `dst[3:0] src[4:0] 0001010010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `bmll0`-`bmll3`, `bmlh0`-`bmlh3`, `bmhl0`-`bmhl3`, `bmhh0`-`bmhh3` | 2 |
| `src` | read | see above | 1 |
| `mod` | read | `r29` | 1 |

### `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8` `dst, src, r29` (`VBCSTSHFL_16_vec_broadcast_shuffle_x` .. `VBCSTSHFL_8_vec_broadcast_shuffle_x`)

Slot `mv`.

| assembly | `src` | definition | encoding |
|---|---|---|---|
| `vbcstshfl.16 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_16_vec_broadcast_shuffle_x` | `dst[3:0] src[4:0] 0111010010111` |
| `vbcstshfl.32 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_32_vec_broadcast_shuffle_x` | `dst[3:0] src[4:0] 1011010010111` |
| `vbcstshfl.64 $dst, $src, r29` | [eL](../operands.md#el) | `VBCSTSHFL_64_vec_broadcast_shuffle_x` | `dst[3:0] src[3:0] x1111010010111` |
| `vbcstshfl.8 $dst, $src, r29` | `r0`-`r31` | `VBCSTSHFL_8_vec_broadcast_shuffle_x` | `dst[3:0] src[4:0] 0011010010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `src` | read | see above | 1 |
| `mod` | read | `r29` | 1 |

- Peano's builtins: `__builtin_aie2p_vbcst_shuffle16`, `__builtin_aie2p_vbcst_shuffle32`, `__builtin_aie2p_vbcst_shuffle64`, `__builtin_aie2p_vbcst_shuffle8`.

### Conflicts

Of the forms `VBCSTSHFL_16_vec_broadcast_shuffle_bm`, `VBCSTSHFL_32_vec_broadcast_shuffle_bm`, `VBCSTSHFL_64_vec_broadcast_shuffle_bm`, `VBCSTSHFL_8_vec_broadcast_shuffle_bm` of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 1 cycle before | `vups*` | the other |

Of the forms `VBCSTSHFL_16_vec_broadcast_shuffle_x`, `VBCSTSHFL_32_vec_broadcast_shuffle_x`, `VBCSTSHFL_64_vec_broadcast_shuffle_x`, `VBCSTSHFL_8_vec_broadcast_shuffle_x` of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`: none, with any instruction up to 8 cycles before or after.

<!-- end table -->
