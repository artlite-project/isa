---
title: Vector unpack (double the lane width)
mnemonics: [vunpack]
defs: ["VUNPACK_.*"]
summary: Sign- or zero-extends every lane of a vector to twice its width (4 to 8 bits or 8 to 16 bits).
group: Narrowing and widening
control: {crUnpackSize: "lanes of 4 to 8 bits (0) or of 8 to 16 bits (1)", unpackSign0: "sign-extend (1) or zero-extend (0), for the forms that name unpacksign0", unpackSign1: "the same, for the forms that name unpacksign1"}
status: {}
api: ["aie::vector::unpack", "unpack", "__builtin_aie2p_unpack_I512_I16_I8", "__builtin_aie2p_unpack_I512_I8_I4", "__builtin_aie2p_unpack_I1024_I16_I8", "__builtin_aie2p_unpack_I1024_I8_I4"]
see_also: [vpack, vups]
---
## Description

`vunpack` doubles the width of every lane: a 256-bit `w` gives a 512-bit `x`, an `x` gives a 1024-bit `y`. Lane *i* of
the source becomes lane *i* of the result, extended by its sign or with zeros. `vunpack` runs in the `ldb` slot.

| source | result | `crUnpackSize` 0 | `crUnpackSize` 1 |
|---|---|---|---|
| `w` (256 bits) | `x` (512) | 64 x 4 to 8 bits | 32 x 8 to 16 bits |
| `x` (512) | `y` (1024) | 128 x 4 to 8 bits | 64 x 8 to 16 bits |

## Operation

    n = 8 if crUnpackSize else 4                 # source lane
    is_signed = unpackSign0 or unpackSign1       # the one that the form names
    for each lane:
        v = signed(src[i], n) if is_signed else unsigned(src[i], n)
        dst[i] = v mod 2**(2n)

## Control and status

`crSat` and `crRnd` have no effect: every source value fits. No status flag is written.

## Corner cases

- With 4-bit sources lane 0 is the low nibble of byte 0.
- The result may overlap the source, which is read before the result is written.

## Timing

The source, `crUnpackSize` and the sign register are read in cycle 7, the cycle of the result. An instruction that is issued after the
`vunpack` can therefore still change what is unpacked, and how: a write of `crUnpackSize` or of the sign register up to 5 bundles behind
the `vunpack` applies to it ([late operands](../core/timing.md#late-operands)).

The source is read through the port of the `x` registers that `vst` and other instructions of the `st` slot use for their data, and
`vldb.4x` for its index register, both in cycle 1. One of these issued 6 bundles after a `vunpack` is right, but the `vunpack` gets the
data that the other instruction reads in place of its own source. The upper half of its source stays right if the other instruction
reads no upper half of a register ([hazards](../core/hazards.md#the-x-registers)).

## Notes

- Peano sets `crUnpackSize` from the intrinsic's types.
- `vunpack` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vunpack.svg)

### `vunpack`

Slot `ldb`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vunpack $dst, $src, unpacksign0` | `x0`-`x11` | `wh0`-`wh11`, `wl0`-`wl11` | `VUNPACK_mv_unpack_w_unpackSign0` | `src[4:0] x010 dst[3:0] 0100` |
| `vunpack $dst, $src, unpacksign1` | `x0`-`x11` | `wh0`-`wh11`, `wl0`-`wl11` | `VUNPACK_mv_unpack_w_unpackSign1` | `src[4:0] x010 dst[3:0] 1100` |
| `vunpack $dst, $src, unpacksign0` | `y0`-`y5` | `x0`-`x11` | `VUNPACK_mv_unpack_x_unpackSign0` | `src[3:0] xx110 dst[2:0] x0100` |
| `vunpack $dst, $src, unpacksign1` | `y0`-`y5` | `x0`-`x11` | `VUNPACK_mv_unpack_x_unpackSign1` | `src[3:0] xx110 dst[2:0] x1100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `src` | read | see above | 7 |
| `crUnpackSize` | read | always | 7 |
| `unpacksign0` or `unpacksign1` | read | always | 7 |

- Peano's builtins: `__builtin_aie2p_unpack_I1024_I16_I8`, `__builtin_aie2p_unpack_I1024_I8_I4`, `__builtin_aie2p_unpack_I512_I16_I8`, `__builtin_aie2p_unpack_I512_I8_I4`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 1 cycle before | `vldb.pop*`, `vldb.popx.512` | the other |
| 6 cycles later | `vconv.bfp16ebs16.ebs8`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*`, `vpack`, `vst.128`, `vst.2d.128`, `vst.2d.pack`, `vst.3d.128`, `vst.3d.pack`, `vst.pack`, `vst.push.512`, `vst.push.544`, `vst.push.544.conv.bfp16ebs16.ebs8`, `vst.push.576`, some forms of `vfloor.s32.bf16`, `vmov`, `vst`, `vst.2d`, `vst.3d` | this one |

<!-- end table -->
