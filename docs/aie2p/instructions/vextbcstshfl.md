---
title: Broadcast a vector lane and shuffle
mnemonics: [vextbcstshfl.16, vextbcstshfl.32, vextbcstshfl.64, vextbcstshfl.128]
defs: ["VEXTBCSTSHFL_.*"]
summary: Takes one element of a vector, repeats it in every lane and shuffles that vector with zeros, in one instruction.
group: Moves and permutations of vectors
control: {r29: "the shuffle mode, as vshuffle's: bits 5..0"}
status: {}
api: ["broadcast_elem and shuffle", "broadcast_elem_128 and shuffle"]
see_also: [vextbcst, vshuffle, vbcstshfl]
---
## Description

`vextbcstshfl.W dst, s1, idx, r29` repeats element `idx` of `s1` in every lane, as [`vextbcst.W`](vextbcst.md) does, and shuffles that
vector as [`vshuffle`](vshuffle.md) does, in the mode that `r29` holds. The second operand of the shuffle is zero. `W` is 16, 32, 64 or
128 bits; there is no 8-bit form. The index is a register.

## Operation

    n = 512 // W
    v = [s1.lane_W[idx % n]] * n
    dst = vshuffle(v, zeros, r29)          # mode = r29 & 63

## Corner cases

- The index is taken modulo the number of elements (32, 16, 8 or 4).
- Bits 6..31 of `r29` have no effect; modes 56..63 are reserved (16-bit lane 0 of the broadcast vector, zeros above).
- The destination may be `s1`.

## Timing

`s1` has no [forwarding](../core/timing.md#forwarding), unlike the `s1` of `vextbcst` and `vshuffle`. A vector result of the `mv` slot can be
read 2 cycles after its instruction, not 1.

## Notes

- Peano selects the 16- and 128-bit forms for a broadcast of an element followed by a one-input `shuffle(v, mode)`, whose second
  input is undefined. For 32 and 64 bits it emits the broadcast and a `vshuffle`. For `shuffle(broadcast_elem(v, i), zeros, mode)`, which
  is what the instruction computes, it emits a broadcast, a zero vector and a `vshuffle`.
- The second input is zero, not a second copy of the broadcast. With `T16_8x8_lo` and a repeated 128-bit element `e`, each group of 8
  result lanes is `e[j] e[j] e[j] e[j] 0 0 0 0`. For 8 copies use `vextbcst`, then `vshuffle` with that register as both inputs.
- It leaves the repeated element, before the shuffle, on [the vector read bus](vmov.md#the-vector-read-bus).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vextbcstshfl.svg)

### `vextbcstshfl.128`, `vextbcstshfl.16`, `vextbcstshfl.32`, `vextbcstshfl.64`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vextbcstshfl.128 $dst, $s1, $idx, r29` | `VEXTBCSTSHFL_128` | `dst[3:0] s1[3:0] idx[4:0] 000011011` |
| `vextbcstshfl.16 $dst, $s1, $idx, r29` | `VEXTBCSTSHFL_16` | `dst[3:0] s1[3:0] idx[4:0] 010011011` |
| `vextbcstshfl.32 $dst, $s1, $idx, r29` | `VEXTBCSTSHFL_32` | `dst[3:0] s1[3:0] idx[4:0] 100011011` |
| `vextbcstshfl.64 $dst, $s1, $idx, r29` | `VEXTBCSTSHFL_64` | `dst[3:0] s1[3:0] idx[4:0] 110011011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1 |
| `idx` | read | `r0`-`r31` | 1 |
| `mod` | read | `r29` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
