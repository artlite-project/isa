---
title: Vector convert fp32 to bf16
mnemonics: [vconv.bf16.fp32]
defs: ["VCONV_bf16_fp32_mv_(w|x)_srs_bf"]
summary: Rounds the 16 or 32 fp32 lanes of an accumulator to bf16 lanes, in the rounding mode of crRnd.
group: Floating-point conversions and functions
control: {crRnd: "the rounding mode, 0..15", crF2FMask: "which of the five flags reach srF2FFlags"}
status: {srF2FFlags: "sticky: 1 zero result, 2 infinite result, 4 NaN input, 8 non-zero input gave zero, 16 finite input gave infinity"}
api: ["to_v16bfloat16", "to_v32bfloat16", "aie::accum::to_vector<bfloat16>", "__builtin_aie2p_v16accfloat_to_v16bf16",
      "__builtin_aie2p_v32accfloat_to_v32bf16"]
see_also: [vconv-fp32-bf16, vconv-bfp-fp32]
---
## Description

Every fp32 lane of the source accumulator is rounded to the bf16 lane of the same index: a `bm` register gives a `w`
register (the other half of its `x` register keeps its value), a `cm` pair gives an `x` register. bf16 has the exponent
range of fp32, so the conversion only rounds off the lower 16 bits, as `crRnd` says.

## Operation

    for k in range(lanes):                           # 16 (bm -> w) or 32 (cm -> x)
        x = src.u32[k]
        sign, mag = x >> 31, x & 0x7fffffff
        if mag > 0x7f800000:                          # NaN
            r = 0x7f80 | max((mag >> 16) & 0x7f, 1)
        else:
            q, rest = mag >> 16, mag & 0xffff
            r = q + round_up(q, rest, 0x8000, sign, crRnd)      # may carry into the exponent, up to 0x7f80
        dst.u16[k] = sign << 15 | r

        f = 0
        if r == 0:                                   f |= 1
        if r == 0x7f80 and mag <= 0x7f800000:        f |= 2
        if mag > 0x7f800000:                         f |= 4
        if r == 0 and mag != 0:                      f |= 8
        if r == 0x7f80 and mag < 0x7f800000:         f |= 16
        srF2FFlags |= f & crF2FMask

    round_up(q, rest, half, sign, mode):             # whether the magnitude q goes up; rest: the dropped bits, half: half of a unit of q
        if rest == 0: return 0
        if mode >= 8 and rest != half: return rest > half
        return [sign, not sign, False, True, q odd, q even, q odd, q even][mode & 7]

`crRnd` selects one of the sixteen modes of [rounding](../core/arithmetic.md#rounding), the same for every conversion that rounds. Peano's
`aie2p_defines.h` calls them `rnd_floor`, `rnd_ceil`, `rnd_sym_floor` and `rnd_sym_ceil` (0 to 3), `rnd_neg_inf`, `rnd_pos_inf`,
`rnd_sym_zero` and `rnd_sym_inf` (8 to 11), `rnd_conv_even` (12) and `rnd_conv_odd` (13).

## Control and status

`crRnd` is the rounding mode of all lanes. `crF2FMask` has one bit per flag: a flag is ORed into `srF2FFlags` only where the mask
has a 1, and a bit of `srF2FFlags` that is already set stays. The mask changes nothing in the result. No other control register
matters.

| flag | raised by a lane with |
|---|---|
| 1 | a zero result |
| 2 | an infinite result |
| 4 | a NaN input |
| 8 | a nonzero input and a zero result |
| 16 | a finite input and an infinite result |

An inexact result alone raises no flag.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except flag 8.

## Corner cases

* Denormals are kept, not flushed: an fp32 denormal rounds to a bf16 denormal (or to 0, or up to the smallest normal
  number). Flag 8 needs a result of zero, so a denormal result raises nothing.
* A finite value overflows to infinity only if the rounding mode takes it up: in mode 0 `0x7f7fffff` gives `0x7f7f`
  (no flag) and `0xff7fffff` gives -infinity (flags 2 and 16); mode 1 is the mirror image. Modes 2, 5 and 7 never overflow.
* NaN: the sign and the top 7 payload bits are kept, without rounding. If those 7 bits are zero the result's payload
  is 1, so a NaN never becomes infinity. A signalling NaN is not quieted.
* Infinity gives infinity and flag 2, not 16. -0 gives -0 and flag 1.

## Timing

`crRnd` and `crF2FMask` are read in cycle 1: a move into one of them counts if it is issued one bundle earlier, and not in the same
bundle. The flags can be read by a move two
bundles later. A move into `srF2FFlags` issued one bundle after the conversion lands together with its flags, and the moved
value is what remains: the flags of that conversion are lost. A move in the same bundle or earlier is safe: the flags are
ORed into the moved value. Conversions in successive bundles all add their flags.

## Notes

[vsrs](vsrs.md) and its stores round as `crRnd` says too, so a program that sets `rnd_floor` for integer code changes this conversion as
well. Peano lowers a scalar cast from `float` to `bfloat16` (LLVM's `fptrunc`) to this instruction with the
value in lane 0. Such a cast rounds as `crRnd` says, although LLVM defines `fptrunc` as rounding to nearest even. The other 15 lanes
are undefined and can raise flags.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vconv-bf16-fp32.svg)

### `vconv.bf16.fp32`

Slot `st`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vconv.bf16.fp32 $dst, $src` | `wh0`-`wh11`, `wl0`-`wl11` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `VCONV_bf16_fp32_mv_w_srs_bf` | `dst[4:0] 0000 src[4:0] 101100` |
| `vconv.bf16.fp32 $dst, $src` | `x0`-`x11` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VCONV_bf16_fp32_mv_x_srs_bf` | `dst[3:0] x0100 src[3:0] x101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2 |
| `src` | read | see above | 1 |
| `crF2FMask` | read | always | 1 |
| `crRnd` | read | always | 1 |
| `srF2FFlags` | bits are set, none is cleared | always | 2 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_v16accfloat_to_v16bf16`, `__builtin_aie2p_v32accfloat_to_v32bf16`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vlda.pop*` | the other |
| 5 cycles before | `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 2 cycles before | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | the other |

<!-- end table -->
