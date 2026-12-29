---
title: Sliding-window byte shift
mnemonics: [vshift.align]
defs: [VSHIFT_ALIGN]
summary: Drops 4, 8, 16 or 32 bytes from the low end of a vector and appends the first bytes of the next one, as far as a byte count says.
group: Moves and permutations of vectors
control: {r30: "the number of bytes taken from s2"}
status: {}
api: ["shiftx", "__builtin_aie2p_vshift_I512_I512", "__builtin_aie2p_vshift_bf512_bf512"]
see_also: [vshift, vshuffle]
---
## Description

`vshift.align d, s1, pre, s2, r30` moves a 64-byte window along a stream of bytes. `s1` holds the current window, `s2` the 64 bytes that
come next, `pre` (one of `s0` .. `s3`) a code for the step of the window, and `r30` the number of bytes to take from `s2`.

With a step code of 1, 2, 3 or 4 the first 4, 8, 16 or 32 bytes of `s1` are dropped, zeros enter at the top, and the last `r30` bytes are
then replaced by the first `r30` bytes of `s2`. With the other codes, or with `r30` of 64 and more, it is the plain
[`vshift`](vshift.md) of `s1` and `s2` by `r30`.

![vshift.align with the step code 3, a step of 16 bytes. With r30 = 16 the result is bytes 16 to 63 of s1 and then bytes 0 to 15 of s2. With r30 = 12, 4 zero bytes lie between bytes 16 to 63 of s1 and bytes 0 to 11 of s2. With r30 = 20 the result is bytes 16 to 59 of s1 and then bytes 0 to 19 of s2.](../figures/vshift-align.svg)

## Operation

    t = pre & 7
    s = u32(r30)
    if 1 <= t <= 4 and s < 64:
        x = (s1 + 64 * [0])[(2 << t) : (2 << t) + 64]        # s1 shifted down by 4, 8, 16 or 32 bytes
        d = x[0 : 64 - s] + s2[0 : s]
    else:
        d = vshift(s1, s2, s)

## Corner cases

- Only bits 2..0 of the step register count: 9 to 12, 17 to 20 and so on behave as 1 to 4. The values 0, 5 to 8, 16, 32 and -1 give the
  plain `vshift`.
- The step and `r30` are independent, and nothing checks that they agree. If `r30` is larger than the step, the bytes of `s2` replace
  bytes of `s1`. If it is smaller, zeros stay between the two.
- `r30` of 64..127 returns `s2` shifted down by `r30 - 64` bytes, and 128 and above gives zeros, whatever `pre` holds.
- Any of the three vector operands may be the same register.

## Timing

`s1`, `s2` and `r30` are read in cycle 1. `s1` and `s2` can take the vector result of an `mv`-slot instruction in the bundle before
([forwarding](../core/timing.md#forwarding)). `pre` is read in cycle 1 or 2 (llvm-aie has 1): a `mov` to the `s` register in the bundle before
applies to it, one in the bundle after does not.

## Notes

Peano emits it for `shiftx(a, b, step, shift)`, with the step moved to an `s` register. With the literal 0 as step it emits `vshift`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vshift-align.svg)

### `vshift.align`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vshift.align $d, $s1, $pre, $s2, r30` | `VSHIFT_ALIGN` | `d[3:0] s1[3:0] s2[3:0] pre[1:0] 10100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d` | written | `x0`-`x11` | 2, MV network |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `pre` | read | `s0`-`s3` | 1 |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `shift` | read | `r30` | 1 |

- Peano's builtins: `__builtin_aie2p_vshift_I512_I512`, `__builtin_aie2p_vshift_bf512_bf512`.

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
