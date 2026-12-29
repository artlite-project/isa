---
title: Byte shift of two vectors
mnemonics: [vshift]
defs: [VSHIFT]
summary: Returns 64 consecutive bytes of the concatenation of two vectors, at a byte offset from a register.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["aie::shuffle_down", "aie::shuffle_up", "aie::shuffle_down_rotate", "aie::shuffle_up_rotate", "aie::shuffle_down_fill",
      "aie::shuffle_up_fill", "aie::vector::push", "shift", "shift_bytes", "__builtin_aie2p_vshift_I512_I512",
      "__builtin_aie2p_vshift_bf512_bf512"]
see_also: [vshift-align, vshuffle, vpush]
---
## Description

`vshift d, s1, s2, shift` takes the 128 bytes of `s1` followed by `s2`, skips the first `shift` of them and returns the next 64. Behind the
end of `s2` come zeros. A shift down of one register by `k` bytes with zeros entering is `vshift d, any, v, 64 + k`; a rotation by `k`
bytes is `vshift d, v, v, k`.

## Operation

    s = u32(shift)
    if s < 128:  d = (s1 + s2 + 64 * [0])[s : s + 64]        # bytes
    else:        d = 64 * [0]

## Corner cases

The amount is the whole 32-bit register, unsigned: 128 and above, and so every negative value, give zeros. There is no
wrap. The amount counts bytes for every lane type and may be odd. Any two or all three vector operands may be the same
register.

## Timing

`s1`, `s2` and `shift` are read in cycle 1. `s1` and `s2` can take the vector result of an `mv`-slot instruction in the bundle before
([forwarding](../core/timing.md#forwarding)).

## Notes

A shift by one lane that brings in a scalar is one [`vpush`](vpush.md) instead of a `vbcst` and a `vshift`.

`vshift` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vshift.svg)

### `vshift`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vshift $d, $s1, $s2, $shift` | `VSHIFT` | `d[3:0] s1[3:0] s2[3:0] shift[4:0] 10110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `shift` | read | `r0`-`r31` | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
