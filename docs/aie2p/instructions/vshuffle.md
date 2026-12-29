---
title: Vector shuffle
mnemonics: [vshuffle]
defs: ["VSHUFFLE_.*"]
summary: Builds a vector from the lanes of two vectors, in one of 56 fixed permutations selected by a register.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["aie::interleave_zip", "aie::interleave_unzip", "aie::filter_even", "aie::filter_odd", "aie::transpose", "aie::reverse", "shuffle",
      "__builtin_aie2p_vshuffle", "__builtin_aie2p_vshuffle_576_bfp16"]
see_also: [vbcstshfl, vextbcstshfl, vshift, vsel]
---
## Description

`vshuffle dst, s1, s2, mode` takes the 1024 bits of two vectors, `a` = `s1` with the lower lanes and `b` = `s2`, and writes 512 bits of
them in another order. A general register holds the mode, which selects the permutation. Each mode moves lanes of a fixed width, whatever
type the program gives to the registers.

Three forms share the mnemonic: the destination is an x register, a bm register (a quarter of an accumulator, `bmll0` ..
`bmhh3`), or an `ex` register. An `ex` register is a block floating point vector of 576 bits: 64 mantissa bytes (the x
register), then 8 exponent bytes, exponent `i` for mantissa bytes `8i` .. `8i + 7`. Its form shuffles the mantissas as the
others do and moves the exponents too; both sources are `ex` registers.

53 of the 56 modes are matrix transposes and 3 reverse the order within small groups.

- A transpose `T<w>_<R>x<C>` reads elements of `w` bits as a matrix of `R` rows and `C` columns (row-major) and returns
  the transposed matrix, `C` rows of `R`: result element `k` is source element `(k % R) * C + k // R`.
- When the matrix has 1024 bits, it is `a` followed by `b`, and the result is one half of the transpose: `_lo` or `_hi`.
- When the matrix is smaller, it lies in `a` (`b` is ignored), and the same transpose is applied to each following piece
  of `a` of the matrix's size: `T16_4x4` (256 bits) transposes both halves of `a`, `T16_4x2` (128 bits) all four quarters.
- A flip reverses the elements in each group.

With two rows a transpose interleaves (`T16_2x32`: a0 b0 a1 b1 ..), with two columns it de-interleaves (`T16_32x2`: the
even lanes, `_hi` the odd ones).

## Operation

    cat = a + b                                  # 128 bytes, a first; ex: the 64 mantissa bytes of each
    m = mode & 63                                # ex: bits 15..8 select the exponents (below)
    name, w, R, C, half = MODES[m]               # the table below; half: 0 low, 1 high; m >= 56 is reserved

    if m >= 56:
        dst = cat[0:2] + 62 * [0]                # 16-bit lane 0 of a, zeros
    else:
        src = lanes(cat, w)                      # elements of w bits
        n = 512 // w                             # result elements
        if flip:        dst[k] = src[k - k % G + G - 1 - k % G]          for k in range(n)       # G: the group size
        elif R*C*w == 1024:
            j = half * n + k;  dst[k] = src[(j % R) * C + j // R]        for k in range(n)
        else:
            s = R*C;  dst[p*s + k] = src[p*s + (k % R) * C + k // R]     for p in range(n // s), k in range(s)

    # ex form only: the 8 exponent bytes of the result
    x = (mode >> 8) & 255
    exponents = a's 8 exponent bytes + b's 8
    dst_e = [exponents[i] for i in EXP[x if x < 12 else 0]]      # EXP: the table's middle column

<!-- table: shuffle exponents -->

| mode bits 15..8 | exponents of the result (0..7: `a`'s, 8..15: `b`'s) | moves them as mode |
|---|---|---|
| 0, 12..255 | 0 1 2 3 4 5 6 7 | 22 `T512_1x2_lo` |
| 1 | 8 9 10 11 12 13 14 15 | 23 `T512_1x2_hi` |
| 2 | 0 1 2 3 8 9 10 11 | 10 `T256_2x2_lo` |
| 3 | 4 5 6 7 12 13 14 15 | 11 `T256_2x2_hi` |
| 4 | 0 1 4 5 8 9 12 13 | 8 `T128_4x2_lo` |
| 5 | 2 3 6 7 10 11 14 15 | 9 `T128_4x2_hi` |
| 6 | 0 2 4 6 8 10 12 14 | 6 `T64_8x2_lo` |
| 7 | 1 3 5 7 9 11 13 15 | 7 `T64_8x2_hi` |
| 8 | 0 1 8 9 2 3 10 11 | 12 `T128_2x4_lo` |
| 9 | 4 5 12 13 6 7 14 15 | 13 `T128_2x4_hi` |
| 10 | 0 8 1 9 2 10 3 11 | 14 `T64_2x8_lo` |
| 11 | 4 12 5 13 6 14 7 15 | 15 `T64_2x8_hi` |

<!-- end table -->

### Modes

Source lanes count `a`'s first, then `b`'s. The names are those of Peano's `aie2p_enums.h`.

![The source lanes of the result in the modes that read both operands](../figures/shuffle-two-inputs.svg)

![The source lanes of the result in the modes that read the first operand](../figures/shuffle-one-input.svg)

<!-- table: shuffle modes -->

| mode | name | lane | R x C | inputs | source lane of result lanes 0, 1, 2, ... |
|---|---|---|---|---|---|
| 0 | `T8_64x2_lo` | 8 | 64 x 2, low | a, b | 0 2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 ... |
| 1 | `T8_64x2_hi` | 8 | 64 x 2, high | a, b | 1 3 5 7 9 11 13 15 17 19 21 23 25 27 29 31 ... |
| 2 | `T16_32x2_lo` | 16 | 32 x 2, low | a, b | 0 2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 ... |
| 3 | `T16_32x2_hi` | 16 | 32 x 2, high | a, b | 1 3 5 7 9 11 13 15 17 19 21 23 25 27 29 31 ... |
| 4 | `T32_16x2_lo` | 32 | 16 x 2, low | a, b | 0 2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 |
| 5 | `T32_16x2_hi` | 32 | 16 x 2, high | a, b | 1 3 5 7 9 11 13 15 17 19 21 23 25 27 29 31 |
| 6 | `T64_8x2_lo` | 64 | 8 x 2, low | a, b | 0 2 4 6 8 10 12 14 |
| 7 | `T64_8x2_hi` | 64 | 8 x 2, high | a, b | 1 3 5 7 9 11 13 15 |
| 8 | `T128_4x2_lo` | 128 | 4 x 2, low | a, b | 0 2 4 6 |
| 9 | `T128_4x2_hi` | 128 | 4 x 2, high | a, b | 1 3 5 7 |
| 10 | `T256_2x2_lo` | 256 | 2 x 2, low | a, b | 0 2 |
| 11 | `T256_2x2_hi` | 256 | 2 x 2, high | a, b | 1 3 |
| 12 | `T128_2x4_lo` | 128 | 2 x 4, low | a, b | 0 4 1 5 |
| 13 | `T128_2x4_hi` | 128 | 2 x 4, high | a, b | 2 6 3 7 |
| 14 | `T64_2x8_lo` | 64 | 2 x 8, low | a, b | 0 8 1 9 2 10 3 11 |
| 15 | `T64_2x8_hi` | 64 | 2 x 8, high | a, b | 4 12 5 13 6 14 7 15 |
| 16 | `T32_2x16_lo` | 32 | 2 x 16, low | a, b | 0 16 1 17 2 18 3 19 4 20 5 21 6 22 7 23 |
| 17 | `T32_2x16_hi` | 32 | 2 x 16, high | a, b | 8 24 9 25 10 26 11 27 12 28 13 29 14 30 15 31 |
| 18 | `T16_2x32_lo` | 16 | 2 x 32, low | a, b | 0 32 1 33 2 34 3 35 4 36 5 37 6 38 7 39 ... |
| 19 | `T16_2x32_hi` | 16 | 2 x 32, high | a, b | 16 48 17 49 18 50 19 51 20 52 21 53 22 54 23 55 ... |
| 20 | `T8_2x64_lo` | 8 | 2 x 64, low | a, b | 0 64 1 65 2 66 3 67 4 68 5 69 6 70 7 71 ... |
| 21 | `T8_2x64_hi` | 8 | 2 x 64, high | a, b | 32 96 33 97 34 98 35 99 36 100 37 101 38 102 39 103 ... |
| 22 | `T512_1x2_lo` | 512 | 1 x 2, low | a, b | 0 |
| 23 | `T512_1x2_hi` | 512 | 1 x 2, high | a, b | 1 |
| 24 | `T16_16x4_lo` | 16 | 16 x 4, low | a, b | 0 4 8 12 16 20 24 28 32 36 40 44 48 52 56 60 ... |
| 25 | `T16_16x4_hi` | 16 | 16 x 4, high | a, b | 2 6 10 14 18 22 26 30 34 38 42 46 50 54 58 62 ... |
| 26 | `T16_4x16_lo` | 16 | 4 x 16, low | a, b | 0 16 32 48 1 17 33 49 2 18 34 50 3 19 35 51 ... |
| 27 | `T16_4x16_hi` | 16 | 4 x 16, high | a, b | 8 24 40 56 9 25 41 57 10 26 42 58 11 27 43 59 ... |
| 28 | `T16_8x4` | 16 | 8 x 4 | a | 0 4 8 12 16 20 24 28 1 5 9 13 17 21 25 29 ... |
| 29 | `T16_4x8` | 16 | 4 x 8 | a | 0 8 16 24 1 9 17 25 2 10 18 26 3 11 19 27 ... |
| 30 | `T32_8x4_lo` | 32 | 8 x 4, low | a, b | 0 4 8 12 16 20 24 28 1 5 9 13 17 21 25 29 |
| 31 | `T32_8x4_hi` | 32 | 8 x 4, high | a, b | 2 6 10 14 18 22 26 30 3 7 11 15 19 23 27 31 |
| 32 | `T32_4x8_lo` | 32 | 4 x 8, low | a, b | 0 8 16 24 1 9 17 25 2 10 18 26 3 11 19 27 |
| 33 | `T32_4x8_hi` | 32 | 4 x 8, high | a, b | 4 12 20 28 5 13 21 29 6 14 22 30 7 15 23 31 |
| 34 | `T32_4x4` | 32 | 4 x 4 | a | 0 4 8 12 1 5 9 13 2 6 10 14 3 7 11 15 |
| 35 | `T8_8x8` | 8 | 8 x 8 | a | 0 8 16 24 32 40 48 56 1 9 17 25 33 41 49 57 ... |
| 36 | `T8_16x4` | 8 | 16 x 4 | a | 0 4 8 12 16 20 24 28 32 36 40 44 48 52 56 60 ... |
| 37 | `T8_4x16` | 8 | 4 x 16 | a | 0 16 32 48 1 17 33 49 2 18 34 50 3 19 35 51 ... |
| 38 | `T16_1x2_flip` | 16 | groups of 2 | a | 1 0 3 2 5 4 7 6 9 8 11 10 13 12 15 14 ... |
| 39 | `T16_4x4` | 16 | 4 x 4 | a | 0 4 8 12 1 5 9 13 2 6 10 14 3 7 11 15 ... |
| 40 | `T16_4x2` | 16 | 4 x 2 | a | 0 2 4 6 1 3 5 7 8 10 12 14 9 11 13 15 ... |
| 41 | `T16_2x4` | 16 | 2 x 4 | a | 0 4 1 5 2 6 3 7 8 12 9 13 10 14 11 15 ... |
| 42 | `T16_8x2` | 16 | 8 x 2 | a | 0 2 4 6 8 10 12 14 1 3 5 7 9 11 13 15 ... |
| 43 | `T16_2x8` | 16 | 2 x 8 | a | 0 8 1 9 2 10 3 11 4 12 5 13 6 14 7 15 ... |
| 44 | `T16_16x2` | 16 | 16 x 2 | a | 0 2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 ... |
| 45 | `T16_2x16` | 16 | 2 x 16 | a | 0 16 1 17 2 18 3 19 4 20 5 21 6 22 7 23 ... |
| 46 | `T8_8x4` | 8 | 8 x 4 | a | 0 4 8 12 16 20 24 28 1 5 9 13 17 21 25 29 ... |
| 47 | `T8_4x8` | 8 | 4 x 8 | a | 0 8 16 24 1 9 17 25 2 10 18 26 3 11 19 27 ... |
| 48 | `T32_8x2` | 32 | 8 x 2 | a | 0 2 4 6 8 10 12 14 1 3 5 7 9 11 13 15 |
| 49 | `T32_2x8` | 32 | 2 x 8 | a | 0 8 1 9 2 10 3 11 4 12 5 13 6 14 7 15 |
| 50 | `T64_4x2` | 64 | 4 x 2 | a | 0 2 4 6 1 3 5 7 |
| 51 | `T64_2x4` | 64 | 2 x 4 | a | 0 4 1 5 2 6 3 7 |
| 52 | `T16_8x8_lo` | 16 | 8 x 8, low | a, b | 0 8 16 24 32 40 48 56 1 9 17 25 33 41 49 57 ... |
| 53 | `T16_8x8_hi` | 16 | 8 x 8, high | a, b | 4 12 20 28 36 44 52 60 5 13 21 29 37 45 53 61 ... |
| 54 | `T32_1x16_flip` | 32 | groups of 16 | a | 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 |
| 55 | `T8_1x4_flip` | 8 | groups of 4 | a | 3 2 1 0 7 6 5 4 11 10 9 8 15 14 13 12 ... |

<!-- end table -->

## Corner cases

- Mode bits 6, 7 and 16..31 have no effect in any form; bits 8..15 have none in the x and bm forms.
- Modes 56..63 return the 16-bit lane 0 of `a` in lane 0 and zeros above (the `ex` form's exponents still follow bits 15..8).
- The destination may be a source.
- `ex` form: bits 8..15 and bits 0..5 are independent. To move whole blocks of 8 mantissa bytes with their exponents, pass `mode | x << 8`
  with `x` and `mode` from one row of the exponent table: `6 | 6 << 8`, `10 | 2 << 8`, `23 | 1 << 8` and so on. `T64_4x2` and `T64_2x4` move
  whole blocks too, but no `x` moves the exponents their way; every other mode splits blocks.

## Timing

Only the form that writes an accumulator quarter has [conflicts](#conflicts): it shares the accumulators' write port with loads and
[`vups`](vups.md).

## Notes

- Peano's `shuffle(v64bfp16ebs8 a, b, mode)` passes the mode number through, and the `T*` constants have zeros in bits 15..8, where the
  exponent selector is. So `shuffle(a, b, T64_8x2_lo)` moves the mantissas and keeps the exponents of `a`. Passing `mode | x << 8`
  through the same intrinsic moves both. AM027 says that the shuffle unit shuffles exponents, not how they are selected.
- `aie2p_enums.h` also names `T8_8x16_hilo` = -1 and `T8_16x8_hilo` = -2. These are not modes (8-bit 8 x 16 and 16 x 8
  transposes take two instructions or more); passed to the instruction they are 63 and 62, reserved.
- What no mode does: a rotation of a whole register is `vshift`, a free choice between two registers per lane is `vsel`.
- `vshuffle` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vshuffle.svg)

### `vshuffle` `dst, s1, s2, mod`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vshuffle $dst, $s1, $s2, $mod` | `VSHUFFLE_vec_shuffle_bm` | `dst[3:0] s1[3:0] s2[3:0] mod[4:0] 01110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `bmll0`-`bmll3`, `bmlh0`-`bmlh3`, `bmhl0`-`bmhl3`, `bmhh0`-`bmhh3` | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `mod` | read | `r0`-`r31` | 1 |

### `vshuffle` `dst, s1, s2, mod` (`VSHUFFLE_vec_shuffle_ex`, `VSHUFFLE_vec_shuffle_x`)

Slot `mv`.

| assembly | `dst` | `s1` | `s2` | definition | encoding |
|---|---|---|---|---|---|
| `vshuffle $dst, $s1, $s2, $mod` | `ex0`-`ex11` | `ex0`-`ex11` | `ex0`-`ex11` | `VSHUFFLE_vec_shuffle_ex` | `dst[3:0] s1[3:0] s2[3:0] mod[4:0] 11110` |
| `vshuffle $dst, $s1, $s2, $mod` | `x0`-`x11` | `x0`-`x11` | `x0`-`x11` | `VSHUFFLE_vec_shuffle_x` | `dst[3:0] s1[3:0] s2[3:0] mod[4:0] 00011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2, MV network |
| `s1` | read | see above | 1, MV network |
| `s2` | read | see above | 1, MV network |
| `mod` | read | `r0`-`r31` | 1 |

- Peano's builtins: `__builtin_aie2p_vshuffle`, `__builtin_aie2p_vshuffle_576_bfp16`.

### Conflicts

Of the form `VSHUFFLE_vec_shuffle_bm` of `vshuffle`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 1 cycle before | `vups*` | the other |

Of the forms `VSHUFFLE_vec_shuffle_ex`, `VSHUFFLE_vec_shuffle_x` of `vshuffle`: none, with any instruction up to 8 cycles before or after.

<!-- end table -->
