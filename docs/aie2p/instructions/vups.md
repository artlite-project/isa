---
title: Vector upshift (vector to accumulator)
mnemonics: [vups.2x, vups.4x]
defs: ["VUPS_.*"]
summary: Sign- or zero-extends every vector lane into an accumulator lane of twice (2x) or four times (4x) its width and shifts it left.
group: Narrowing and widening
control: {crUPSMode: "accumulator lanes of 32 bits (0) or 64 bits (1)", crSat: "wrap (0) or saturate (1, 2, 3) a value that does not fit", upsSign0: "the source lanes are signed (1) or unsigned (0), for the forms that name upssign0", upsSign1: "the same, for the forms that name upssign1"}
status: {srUPS_of: "set when a shifted value does not fit its signed accumulator lane, with any crSat; sticky"}
api: ["aie::accum::from_vector", "sups", "lups", "__builtin_aie2p_acc32_v16_I256_ups", "__builtin_aie2p_acc64_v32_I512_ups"]
see_also: [vsrs, vunpack]
---
## Description

`vups` loads integers into an accumulator at a binary point of choice: lane *i* of the source, extended by its sign or
with zeros, times `2**shift`, becomes lane *i* of the destination. The rest of the `dm` register that the destination is
part of keeps its value. The shift is the value of an `s` register, 0 to 63, the same for all lanes. `vups` runs in the `mv` slot.
`crUPSMode` gives the width of the accumulator lanes, the mnemonic the ratio of the widths.

| source | destination | `2x`, `crUPSMode` 0 | `2x`, `crUPSMode` 1 | `4x`, `crUPSMode` 0 | `4x`, `crUPSMode` 1 |
|---|---|---|---|---|---|
| `w` (256 bits) | `bm` (512) | 16 x 16 bits to acc32 | 8 x 32 bits to acc64 | | |
| `x` (512) | `cm` (1024) | 32 x 16 bits to acc32 | 16 x 32 bits to acc64 | | |
| `w` (256) | `cm` (1024) | | | 32 x 8 bits to acc32 | 16 x 16 bits to acc64 |
| `x` (512) | `dm` (2048) | | | 64 x 8 bits to acc32 | 32 x 16 bits to acc64 |

The accumulator lane is signed whatever the source is.

## Operation

    A = 64 if crUPSMode else 32                  # accumulator lane
    n = A // 2 (vups.2x) or A // 4 (vups.4x)     # source lane
    s = su & 63
    is_signed = upsSign0 or upsSign1             # the one that the form names
    top, bottom = 2**(A-1) - 1, -2**(A-1)

    for each lane: v = signed(src[i], n) if is_signed else unsigned(src[i], n)
        t = v * 2**s                             # exact
        if v != 0 and (s >= A - 1 or not bottom <= t <= top):
            srUPS_of = 1
            if crSat != 0: t = top if v > 0 else bottom
        dst[i] = t mod 2**A

## Control and status

- `crSat` 1, 2 and 3 are the same here: the value is clamped to the full signed range of the accumulator lane. There is no
  symmetric bound, and an unsigned source clamps to `2**(A-1) - 1`, not to `2**A - 1`.
- `crSat` 0 keeps the low `A` bits.
- `crRnd` has no effect: nothing is shifted out below.
- `srUPS_of` is one bit for all lanes: the flag of any lane sets it, with every `crSat`. `vups` never clears it.
- A set `srUPS_of` raises core event 49 (ups overflow); no mask register gates it ([events](../core/events.md)).

## Corner cases

- A source value of -1 with a shift of `A - 1` (31 or 63) gives `-2**(A-1)`, which is exact, and still sets `srUPS_of`. This
  is the only value for which the flag is set and nothing is lost.
- 0 stays 0 at any shift and never sets the flag.
- Shifts of `A` and more move every nonzero value out: without saturation the lane is 0, with it the lane is `top` or
  `bottom` by the sign of the source.
- There is no right shift: `s` values 60 to 63, which shift left by 4 to 1 in `vsrs`, shift left by 60 to 63 here.

## Timing

`crUPSMode` is read in cycle 2, so a `movx` to `crUPSMode` in the bundle of the `vups` applies to it. The source, `crSat` and the sign register
are read in cycle 1: a write to one of them has to be in an earlier bundle. The shift is read in cycle 1 or 2. No program can tell which,
because no instruction that writes an `s` register fits into the bundle of a `vups`.

The flag is ORed into `srUPS_of` in cycle 3, the cycle of the result. To clear the flag of a `vups`, issue a `mov` to `srUPS_of` at least
2 bundles after it. An earlier `mov` does not suppress the flag ([sticky flags](../core/timing.md#sticky-flags)).

There is one conversion unit for `vups` and [`vlda.ups`](vlda-ups.md). A `vlda.ups` issued 6 bundles before a `vups` uses it in the same
cycle ([hazards](../core/hazards.md#conversion-units)). The `vups` is right. The load is not:

- The unit takes the factor, the shift and the sign of the `vups`, and the `vups`'s data as the lower half of the input. The upper
  half is the `vups`'s too if its source has 64 bytes, else the load's.
- The load's register takes the unit's outputs at its usual places: a 2x load takes the first output of each half of the unit, a
  4x load both. When the factor of the `vups` is 2, the second output of a half is 0.
- `srUPS_of` shows the overflow of the `vups` only. When a 4x load of 32 bytes meets a 2x `vups` of 64 bytes, it shows only the
  overflow of the lower half of the `vups`.

## Notes

- Peano sets `crUPSMode` from the accumulator type of the intrinsic.
- `vups` with shift *k* followed by `vsrs` of the same ratio, sign and shift returns the source, if no lane overflowed and *k* is at most
  59 (`vsrs` reads 60 to 63 as left shifts). With `crSat` 2 or 3 there is one exception: `vsrs` turns the most negative value of a signed
  source type into the value above it.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vups.svg)

### `vups.2x`, `vups.4x`

Slot `mv`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vups.2x $dst, $src, $su, upssign0` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `wh0`-`wh11`, `wl0`-`wl11` | `VUPS_2x_mv_ups_w2b_upsSign0` | `dst[4:0] x src[4:0] su[1:0] 010000111` |
| `vups.2x $dst, $src, $su, upssign1` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `wh0`-`wh11`, `wl0`-`wl11` | `VUPS_2x_mv_ups_w2b_upsSign1` | `dst[4:0] x src[4:0] su[1:0] 110000111` |
| `vups.2x $dst, $src, $su, upssign0` | `cml0`-`cml4`, `cmh0`-`cmh4` | `x0`-`x11` | `VUPS_2x_mv_ups_x2c_upsSign0` | `dst[3:0] xx src[3:0] x su[1:0] 011000111` |
| `vups.2x $dst, $src, $su, upssign1` | `cml0`-`cml4`, `cmh0`-`cmh4` | `x0`-`x11` | `VUPS_2x_mv_ups_x2c_upsSign1` | `dst[3:0] xx src[3:0] x su[1:0] 111000111` |
| `vups.4x $dst, $src, $su, upssign0` | `cml0`-`cml4`, `cmh0`-`cmh4` | `wh0`-`wh11`, `wl0`-`wl11` | `VUPS_4x_mv_ups_w2c_upsSign0` | `dst[3:0] xx src[4:0] su[1:0] 001000111` |
| `vups.4x $dst, $src, $su, upssign1` | `cml0`-`cml4`, `cmh0`-`cmh4` | `wh0`-`wh11`, `wl0`-`wl11` | `VUPS_4x_mv_ups_w2c_upsSign1` | `dst[3:0] xx src[4:0] su[1:0] 101000111` |
| `vups.4x $dst, $src, $su, upssign0` | `dm0`-`dm4` | `x0`-`x11` | `VUPS_4x_mv_ups_x2d_upsSign0` | `dst[2:0] xxx src[3:0] x su[1:0] 000100111` |
| `vups.4x $dst, $src, $su, upssign1` | `dm0`-`dm4` | `x0`-`x11` | `VUPS_4x_mv_ups_x2d_upsSign1` | `dst[2:0] xxx src[3:0] x su[1:0] 100100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 3 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 or later |
| `crSat` | read | always | 1 |
| `crUPSMode` | read | always | 2 |
| `upssign0` or `upssign1` | read | always | 1 |
| `srUPS_of` | bits are set, none is cleared | always | 3 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_acc32_v16_I256_ups`, `__builtin_aie2p_acc32_v32_I256_ups`, `__builtin_aie2p_acc32_v32_I512_ups`, `__builtin_aie2p_acc32_v64_I512_ups`, `__builtin_aie2p_acc64_v16_I256_ups`, `__builtin_aie2p_acc64_v16_I512_ups`, `__builtin_aie2p_acc64_v32_I512_ups`, `__builtin_aie2p_acc64_v8_I256_ups`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 4 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 1 cycle later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

<!-- end table -->
