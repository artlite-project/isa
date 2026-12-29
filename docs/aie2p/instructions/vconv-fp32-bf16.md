---
title: Vector convert bf16 to fp32
mnemonics: [vconv.fp32.bf16]
defs: ["VCONV_fp32_bf16_mv_ups_(w|x)bf"]
summary: Widens 16 or 32 bf16 lanes into the fp32 lanes of an accumulator.
group: Floating-point conversions and functions
control: {}
status: {}
api: ["ups_to_v16accfloat", "ups_to_v32accfloat", "__builtin_aie2p_v16bf16_to_v16accfloat",
      "__builtin_aie2p_v32bf16_to_v32accfloat"]
see_also: [vconv-bf16-fp32, vfloor]
---
## Description

Each bf16 lane becomes the fp32 lane of the same index: the 16 bits of the bf16 value above 16 zero bits. A `w` source
(16 lanes) fills a `bm` accumulator, an `x` source (32 lanes) fills a `cm` pair; the rest of the `dm` register keeps its
value. The conversion is exact.

## Operation

    for k in range(lanes):                   # 16 (w -> bm) or 32 (x -> cm)
        dst.u32[k] = src.u16[k] << 16

## Corner cases

Every bit pattern goes through unchanged: signed zeros, denormals (which stay denormals in fp32), infinities, and NaNs
with their sign and payload (a signalling NaN is not quieted). No control register is read and no flag is written.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vconv-fp32-bf16.svg)

### `vconv.fp32.bf16`

Slot `mv`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vconv.fp32.bf16 $dst, $src` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `wh0`-`wh11`, `wl0`-`wl11` | `VCONV_fp32_bf16_mv_ups_wbf` | `dst[4:0] x src[4:0] 00110010111` |
| `vconv.fp32.bf16 $dst, $src` | `cml0`-`cml4`, `cmh0`-`cmh4` | `x0`-`x11` | `VCONV_fp32_bf16_mv_ups_xbf` | `dst[3:0] xx src[3:0] 110001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2 |
| `src` | read | see above | 1, MV network |

- Peano's builtins: `__builtin_aie2p_v16bf16_to_v16accfloat`, `__builtin_aie2p_v32bf16_to_v32accfloat`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 1 cycle before | `vups*` | the other |

<!-- end table -->
