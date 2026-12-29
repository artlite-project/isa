---
title: Vector register move
mnemonics: [vmov, vmov.bus, vmov.zero]
defs: ["VMOV_alu_mv_mv_.*"]
summary: Copies a vector, mask, accumulator or block floating point register, or a part of one, to another.
group: Moves and permutations of vectors
control: {}
status: {}
api: ["aie::vector::extract", "aie::vector::insert", "aie::concat"]
see_also: [vbcst, vshuffle]
---
## Description

One mnemonic, nine forms. The bits are copied as they are: no conversion, rounding, saturation or flag.

| form | registers | bits |
|---|---|---|
| w | `wl0` .. `wh11` | 256 |
| x | `x0` .. `x11`, the accumulator quarters `bmll0` .. `bmhh4`, the FIFO registers `sfl`, `sfh`, `lfl0`, `lfh0`, `lfl1`, `lfh1`, `lfe` | 512 |
| cm | `cml0` .. `cml4`, `cmh0` .. `cmh4` (halves of the 2048-bit accumulators) | 1024 |
| ex | `ex0` .. `ex11`: an x register and its 8 block exponents | 576 |
| q | `q0` .. `q3` (masks) | 128 |
| qx | `qx0` .. `qx3`: an x register and a q register | 640 |
| qex | `qex0` .. `qex3`: mask, exponents and vector | 704 |
| q to w | `q` source, `w` destination | 128 -> 256 |
| w to q | `w` source, `q` destination | 256 -> 128 |

The x form moves between any two of its registers, for example from an accumulator quarter to a FIFO register.

## Operation

    dst = src                      # equal widths
    q -> w:  dst = src + 16 * [0]  # zero-extended
    w -> q:  dst = src[0:16]       # the low 128 bits

## Corner cases

A move from a q register clears the upper 128 bits of the w register and leaves the other half of the x register it is
part of unchanged. No form touches more than its destination: an x move leaves the block exponents of the `ex`
register it is part of, a cm move the other half of the accumulator.

## Timing

A result in a vector or mask register is forwarded to the vector sources of the `mv` slot, with a latency of 1 cycle instead of 2
([timing](../core/timing.md#forwarding)). This includes the `q`, `qx` and `qex` forms and the moves between `w` and `q`, where llvm-aie marks
no forwarding. Results in accumulator and FIFO registers are not forwarded.

Only moves from or to accumulator and FIFO registers [conflict](#conflicts) with other instructions. A move between vector or mask registers
conflicts with none.

An accumulator source is read through a port that `vadd`, `vsub`, `vaddmac` and `vaddmsc`, integer and floating point, use for their
second accumulator. A `vmov` issued 3 bundles after one of them reads the right value and
[gives the other instruction a wrong second accumulator](vadd-acc.md#timing).

The FIFO registers share their ports with the fill, pop, push and flush instructions
([the FIFO registers' ports](../core/fifos.md#the-fifo-registers-ports)). Nothing stalls; wrong data or a lost write is the only
sign. llvm-aie does not describe the shared read port. For `vmov`:

- With a plain [`vst`](vst.md) of another FIFO register in the same bundle, both get the bitwise OR of the two registers. If the
  two are `lfl0` and `lfl1`, or `lfh0` and `lfh1`, both get the `vmov`'s register.
- A `vmov` from a half of the other stream's FIFO register, 6 bundles after a [`vlda.pop`](vld-pop.md) or
  [`vlda.fill`](vld-fill.md), makes the pop or fill work on that half in place of its own. A `vmov` into such a half 5 bundles
  after it keeps the pop or fill from writing its own half. The `vmov` itself is right.
- A `vmov` into a FIFO register and a load into one that meet in one cycle both write the data of the one issued later.
- A `vmov` into `lfe` 5 bundles after a `vldb.fillx` or `vldb.popx` lands with its result and replaces it.

## Notes

`vmov` raises none of the [core events of instructions](../core/events.md#instructions-that-raise-none).

### Register codes without a name

The 6-bit register field of the x form also takes values that the register names do not cover. Nothing here is safe to rely on
([undocumented](../core/undocumented.md#undefined-register-codes)).

| code | as source | as destination |
|---|---|---|
| 7, 39, 15, 47, 23, 31, 55 | second names of `lfh0`, `lfh1`, `lfl0`, `lfl1`, `lfe`, `sfl`, `sfh` (codes 3, 35, 11, 43, 19, 27, 51) | the same |
| 40, 42, 44, 46, 48, 49, 50, 52, 53, 54, 56, 57, 58, 60, 61, 62 | what is left on the vector read bus (`vmov.bus`) | no register is written |
| 59, 63 | 0 (`vmov.zero`) | no register is written |

`vmov.bus` and `vmov.zero` are names of these pages: no assembler has one for these codes. A `vmov` with such a destination does execute, and its
source goes on the vector read bus.

In the w, cm and ex forms, a source or destination code without a register (w: 24 to 31, cm: 10 to 15, ex: 12 to 15) makes the instruction do
nothing.

### The vector read bus

`vmov.bus` reads the 512-bit bus of the `mv` slot's first vector source. The bus keeps what it carried last, so `vmov.bus` gives a copy of an
operand that is in no register any more. A new value is read already in the next bundle. It is still read 59 bundles later, and a core reset does
not clear it. 166 instruction forms put a value on the bus, all of the `mv` slot; no instruction of another slot changes it.

| instruction | low half | high half |
|---|---|---|
| `vadd`, `vsub`, `vaddsub`, `vsel`, `vband`, `vbor`, compares, minima and maxima with two sources, `vshift`, `vshift.align`, `vshuffle`, `vextract`, `vextbcst`, `vinsert`, `vpush.hi` | the first vector source | the first vector source |
| `vmov` in the x, cm, ex, qx and qex forms | the first 512 bits of the source: the `x` of an `ex`, `qx` or `qex`, the `bmll` or `bmhl` of a `cm` | the same |
| `vconv.fp32.bf16` of an `x` | the source | the source |
| `vbcst`, `vbcstshfl`, `vpush.lo` | the scalar, repeated | the scalar, repeated |
| `vextbcstshfl` | the element, repeated | the element, repeated |
| `vabs_gtz`, `vneg_gtz`, `vbneg_ltz`, `veqz` | 0, since they compute `0 - s2` | 0 |
| `vmov.zero` | 0 | 0 |
| `vmov` from `w` to `w` | the source | 0 |
| `vmov` from `w` to `q`, `vconv.fp32.bf16` of a `w` | the source | unchanged |
| `vexp2`, `vtanh` | the upper 16 bits of the 16 fp32 lanes | unchanged |
| `vmov` from a `q`, `vups`, `vmov.bus`, scalar moves | unchanged | unchanged |

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmov.svg)

### `vmov` `dst, src`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vmov $dst, $src` | `VMOV_alu_mv_mv_cm` | `dst[3:0] xx src[3:0] 010001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `cml0`-`cml4`, `cmh0`-`cmh4` | 2 |
| `src` | read | `cml0`-`cml4`, `cmh0`-`cmh4` | 1 |

### `vmov` `dst, src` (`VMOV_alu_mv_mv_ex` .. `VMOV_alu_mv_mv_w_to_q`)

Slot `mv`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vmov $dst, $src` | `ex0`-`ex11` | `ex0`-`ex11` | `VMOV_alu_mv_mv_ex` | `dst[3:0] xx src[3:0] xx1011100111` |
| `vmov $dst, $src` | `q0`-`q3` | `q0`-`q3` | `VMOV_alu_mv_mv_q` | `00 dst[1:0] x100 src[1:0] x10111100111` |
| `vmov $dst, $src` | `wh0`-`wh11`, `wl0`-`wl11` | `q0`-`q3` | `VMOV_alu_mv_mv_q_to_w` | `dst[4:0] 000 src[1:0] x11111100111` |
| `vmov $dst, $src` | `qex0`-`qex3` | `qex0`-`qex3` | `VMOV_alu_mv_mv_qex` | `00 dst[1:0] xx00 src[1:0] xx0000010111` |
| `vmov $dst, $src` | `qx0`-`qx3` | `qx0`-`qx3` | `VMOV_alu_mv_mv_qx` | `00 dst[1:0] xx00 src[1:0] xx1000010111` |
| `vmov $dst, $src` | `wh0`-`wh11`, `wl0`-`wl11` | `wh0`-`wh11`, `wl0`-`wl11` | `VMOV_alu_mv_mv_w` | `dst[4:0] 0 src[4:0] 00100010111` |
| `vmov $dst, $src` | `q0`-`q3` | `wh0`-`wh11`, `wl0`-`wl11` | `VMOV_alu_mv_mv_w_to_q` | `00 dst[1:0] x1 src[4:0] 01100010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 2, MV network |
| `src` | read | see above | 1, MV network |

### `vmov` `dst, src` (`VMOV_alu_mv_mv_x`)

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vmov $dst, $src` | `VMOV_alu_mv_mv_x` | `dst[5:0] src[5:0] 0010010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvBMXDst](../operands.md#mmvbmxdst) | 2, x: MV network |
| `src` | read | [mMvBMXSrc](../operands.md#mmvbmxsrc) | 1, x: MV network |

### `vmov.bus`, `vmov.zero`

Slot `mv`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vmov.bus $dst` | `VMOV_alu_mv_mv_bus0` | `dst[5:0] 101xx00010010111` |
| `vmov.bus $dst` | `VMOV_alu_mv_mv_bus1` | `dst[5:0] 11xx0x0010010111` |
| `vmov.bus $dst` | `VMOV_alu_mv_mv_bus2` | `dst[5:0] 11xx100010010111` |
| `vmov.zero $dst` | `VMOV_alu_mv_mv_zero` | `dst[5:0] 111x110010010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | [mMvBMXDst](../operands.md#mmvbmxdst) | 2, x: MV network |

### Conflicts

Of the form `VMOV_alu_mv_mv_cm` of `vmov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 3 cycles before | some forms of `vadd`, `vadd.f`, `vaddmac`, `vaddmac.f`, `vaddmsc`, `vaddmsc.f`, `vsub`, `vsub.f` | the other |
| 1 cycle before | `vups*` | the other |

Of the forms `VMOV_alu_mv_mv_ex`, `VMOV_alu_mv_mv_q`, `VMOV_alu_mv_mv_q_to_w`, `VMOV_alu_mv_mv_qex`, `VMOV_alu_mv_mv_qx`, `VMOV_alu_mv_mv_w`, `VMOV_alu_mv_mv_w_to_q` of `vmov`: none, with any instruction up to 8 cycles before or after.

Of the form `VMOV_alu_mv_mv_x` of `vmov`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 6 cycles before | `vlda.fill.512`, `vlda.pop*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vlda.fill.512`, `vlda.pop*`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 3 cycles before | some forms of `vadd`, `vadd.f`, `vaddmac`, `vaddmac.f`, `vaddmsc`, `vaddmsc.f`, `vsub`, `vsub.f` | the other |
| 1 cycle before | `vups*` | the other |
| in the same bundle | some forms of `vst`, `vst.2d`, `vst.3d` | both |

Of `vmov.bus`, `vmov.zero`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 7 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 5 cycles before | `vlda.2d.conv.fp32.bf16`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 1 cycle before | `vups*` | the other |

<!-- end table -->
