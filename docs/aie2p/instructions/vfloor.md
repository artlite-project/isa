---
title: Vector floor of bf16 to int32 with a binary scale
mnemonics: [vfloor.s32.bf16]
defs: ["VFLOOR_s32_bf16_mv_float_to_int_(w|bm)"]
summary: Computes floor(x * 2**shift) of 16 bf16 lanes as saturated 32-bit integers.
group: Floating-point conversions and functions
control: {crF2IMask: "which flags reach srF2IFlags"}
status: {srF2IFlags: "sticky: 1 zero result, 4 NaN input, 8 non-zero input gave zero, 16 saturated"}
api: ["aie::to_fixed_floor", "bfloat16_to_int", "__builtin_aie2p_v16bf16_to_v16i32"]
see_also: [vconv-fp32-bf16, mov-float-fixed]
---
## Description

Each of 16 bf16 lanes is multiplied by 2 to the shift, rounded down (toward -infinity) and saturated to int32. The shift
comes from a shift register `s0..s3`, whose 6 bits are read as a signed number, -32..31. The destination is an `x`
register (16 int32 lanes). The source is a `w` register, or one half of a `bm` accumulator read as 32 bf16 values:
`bm[0]` is the low 16, `bm[1]` the high 16.

## Operation

    shift = sign_extend(shft, 6)
    for k in range(16):
        x = src.bf16[k]                             # bm[imm]: src.u16[16 * imm + k]
        if isnan(x):    v, r = None, 2**31 - 1
        else:
            v = floor(x * 2**shift)                 # infinity stays infinite
            r = clamp(v, -2**31, 2**31 - 1)
        dst.s32[k] = r

        f = 0
        if r == 0:                      f |= 1
        if isnan(x):                    f |= 4
        if r == 0 and x != 0:           f |= 8
        if not isnan(x) and r != v:     f |= 16
        srF2IFlags |= f & crF2IMask

## Control and status

The rounding is always floor and the saturation is always signed 32-bit: `crRnd` and `crSat` change nothing. (The scalar
[conversions](mov-float-fixed.md) always round to nearest even.) `crF2IMask` has one bit per flag and only gates what reaches
`srF2IFlags`: 1 zero result, 4 NaN input, 8 non-zero input gave zero, 16 saturated. A dropped fraction raises no flag.

A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags), except flag 8.

## Corner cases

* NaN of either sign gives 0x7fffffff and only flag 4.
* +infinity gives 0x7fffffff, -infinity 0x80000000, both with flag 16. -2**31 reached exactly does not set it.
* Denormals are not flushed: a negative denormal floors to -1, a positive one to 0 (flags 1 and 8).
* -0 gives 0 with flag 1.
* A negative value whose scaled magnitude is below 1 gives -1, without a flag.

## Timing

`crF2IMask` is read in cycle 2: a move into it in the same bundle counts, one bundle later it does not. The flags can be read by a move three
bundles later. A move into `srF2IFlags` issued two bundles after the instruction lands together with its flags, and the
moved value is what remains: the flags are lost. An earlier move is safe: the flags are ORed into the moved value.

## Notes

The `bm` form reads the accumulator register as 32 plain bf16 lanes, not as fp32 lanes: it floors a bf16 vector that sits
in an accumulator without a move to a vector register. In the AIE API, `to_fixed_floor` is this instruction, and `to_fixed` is a
longer sequence of others.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vfloor.svg)

### `vfloor.s32.bf16` `dst, src[imm], shft`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vfloor.s32.bf16 $dst, $src[$imm], $shft` | `VFLOOR_s32_bf16_mv_float_to_int_bm` | `dst[3:0] 11 shft[1:0] imm[0] src[4:0] 101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2 |
| `src` | read | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 1 |
| `imm` | read | 0 to 1 | - |
| `shft` | read | `s0`-`s3` | 1 |
| `crF2IMask` | read | always | 2 |
| `srF2IFlags` | bits are set, none is cleared | always | 3 |

- Events: those of the [flags](../core/events.md) it sets.

### `vfloor.s32.bf16` `dst, src, shft`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vfloor.s32.bf16 $dst, $src, $shft` | `VFLOOR_s32_bf16_mv_float_to_int_w` | `dst[3:0] 01 shft[1:0] x src[4:0] 101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 2 |
| `src` | read | `wh0`-`wh11`, `wl0`-`wl11` | 1 |
| `shft` | read | `s0`-`s3` | 1 |
| `crF2IMask` | read | always | 2 |
| `srF2IFlags` | bits are set, none is cleared | always | 3 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_v16bf16_to_v16i32`.

### Conflicts

Of the form `VFLOOR_s32_bf16_mv_float_to_int_bm` of `vfloor.s32.bf16`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vlda.pop*` | the other |
| 5 cycles before | `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 2 cycles before | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | the other |

Of the form `VFLOOR_s32_bf16_mv_float_to_int_w` of `vfloor.s32.bf16`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vlda.pop*`, `vunpack` | the other |
| 5 cycles before | `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 2 cycles before | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | the other |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | both |

<!-- end table -->
