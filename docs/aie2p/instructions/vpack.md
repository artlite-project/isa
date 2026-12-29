---
title: Vector pack (halve the lane width)
mnemonics: [vpack]
defs: ["VPACK_.*"]
summary: Narrows every lane of a vector to half its width (16 to 8 bits or 8 to 4 bits), saturating or truncating.
group: Narrowing and widening
control: {crPackSize: "lanes of 8 to 4 bits (0) or of 16 to 8 bits (1)", crSat: "wrap or saturate, differently for signed and unsigned lanes", packSign0: "signed (1) or unsigned (0) lanes, for the forms that name packsign0", packSign1: "the same, for the forms that name packsign1"}
status: {}
api: ["aie::vector::pack", "pack", "__builtin_aie2p_pack_I512_I8_I16", "__builtin_aie2p_pack_I512_I4_I8", "__builtin_aie2p_pack_I1024_I8_I16", "__builtin_aie2p_pack_I1024_I4_I8"]
see_also: [vunpack, vsrs]
---
## Description

`vpack` halves the width of every lane of its source: a 512-bit `x` gives a 256-bit `w`, a 1024-bit `y` gives an `x`.
Lane *i* of the source becomes lane *i* of the result, and a `w` result leaves the other half of its `x` register as it
is. There is no shift and no rounding: a lane is either cut to its low half or clamped to the range of the narrow type.
`vpack` runs in the `st` slot, so it cannot share a bundle with a vector store.

| source | result | `crPackSize` 0 | `crPackSize` 1 |
|---|---|---|---|
| `x` (512 bits) | `w` (256) | 64 x 8 to 4 bits | 32 x 16 to 8 bits |
| `y` (1024) | `x` (512) | 128 x 8 to 4 bits | 64 x 16 to 8 bits |

The sign bit of the form says how the source and the result are read: both signed, or both unsigned.

## Operation

    n = 8 if crPackSize else 4                   # result lane; the source lane has 2n bits
    is_signed = packSign0 or packSign1           # the one that the form names
    hi = 2**(n-1) - 1 if is_signed else 2**n - 1
    lo = -2**(n-1) + (1 if crSat == 3 else 0) if is_signed else 0
    saturate = crSat in (1, 3) if is_signed else crSat != 0

    for each lane: v = signed(src[i], 2n) if is_signed else unsigned(src[i], 2n)
        if saturate: v = min(max(v, lo), hi)
        dst[i] = v mod 2**n

## Control and status

| `crSat` | signed lanes | unsigned lanes |
|---|---|---|
| 0 | low half | low half |
| 1 | clamp to the full range | clamp |
| 2 | low half | clamp |
| 3 | clamp to the symmetric range | clamp |

No status flag records an overflow.

## Corner cases

- An unsigned source is read as unsigned: a bit pattern with the top bit set saturates to the maximum, not to 0.
- With 4-bit results lane 0 is the low nibble of byte 0.
- The result may overlap the source: the source is read before the result is written.

## Notes

- `crSat` 2 differs from `vsrs`, where it saturates symmetrically.
- Peano sets `crPackSize` from the intrinsic's types.
- UG1079 and the AIE API know `crSat` 0, 1 and 3 only.
- `vpack` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).
- To narrow by more than half, or to shift and round on the way, use `vsrs` from an accumulator.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vpack.svg)

### `vpack`

Slot `st`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vpack $dst, $src, packsign0` | `wh0`-`wh11`, `wl0`-`wl11` | `x0`-`x11` | `VPACK_mv_pack_w_packSign0` | `dst[4:0] 0110 src[3:0] 0101100` |
| `vpack $dst, $src, packsign1` | `wh0`-`wh11`, `wl0`-`wl11` | `x0`-`x11` | `VPACK_mv_pack_w_packSign1` | `dst[4:0] 0110 src[3:0] 1101100` |
| `vpack $dst, $src, packsign0` | `x0`-`x11` | `y0`-`y5` | `VPACK_mv_pack_x_packSign0` | `dst[3:0] x0001 src[2:0] x0101100` |
| `vpack $dst, $src, packsign1` | `x0`-`x11` | `y0`-`y5` | `VPACK_mv_pack_x_packSign1` | `dst[3:0] x0001 src[2:0] x1101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2 |
| `src` | read | see above | 1 |
| `crPackSize` | read | always | 1 |
| `crSat` | read | always | 1 |
| `packsign0` or `packsign1` | read | always | 1 |

- Peano's builtins: `__builtin_aie2p_pack_I1024_I4_I8`, `__builtin_aie2p_pack_I1024_I8_I16`, `__builtin_aie2p_pack_I512_I4_I8`, `__builtin_aie2p_pack_I512_I8_I16`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vlda.pop*`, `vunpack` | the other |
| 5 cycles before | `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 2 cycles before | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | both |

<!-- end table -->
