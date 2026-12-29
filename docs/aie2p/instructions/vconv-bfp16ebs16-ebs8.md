---
title: Vector convert bfp16ebs8 to bfp16ebs16
mnemonics: [vconv.bfp16ebs16.ebs8, vconv.bfp16ebs16.last]
defs: [VCONV_bfp16ebs16_ebs8, VCONV_bfp16ebs16_last]
summary: Gives two neighbouring blocks of 8 a common exponent, shifting one half's mantissas right.
group: Floating-point conversions and functions
control: {crRnd: "the rounding mode of the shifted mantissas", crF2BMask: "which flags reach srF2BFlags (only bit 4 is ever raised)"}
status: {srF2BFlags: "sticky: 16 when a block's exponent is 255"}
api: ["to_v64bfp16ebs16", "__builtin_aie2p_v64bfp16ebs8_to_v64bfp16ebs16"]
see_also: [vconv-bfp-fp32]
---
## Description

The source and the destination are `ex` registers: 64 int8 mantissas in `x`, exponent bytes in `e`. Blocks 2b and
2b + 1 of the source (8 lanes each) become block b of 16 lanes. Its exponent is the larger of the two. The mantissas of
the block with the smaller one are divided by 2 to the power of the difference and rounded.

## Operation

    for b in range(4):
        E0, E1 = src.e.u8[2 * b], src.e.u8[2 * b + 1]
        E = max(E0, E1)
        for half, Eh in enumerate((E0, E1)):
            for k in range(8 * (2 * b + half), 8 * (2 * b + half + 1)):
                m = src.x.s8[k]
                r = shift_round(abs(m), E - Eh, m < 0, crRnd)
                dst.x.s8[k] = -r if m < 0 else r
        dst.e.u8[2 * b] = dst.e.u8[2 * b + 1] = E
        if E == 255:
            srF2BFlags |= 16 & crF2BMask

    shift_round(s, n, negative, rnd):                        # s / 2**n for s >= 0, exact for any n
        q = s >> n;  rest = s - (q << n)
        if rest == 0: return q
        half = 2**(n - 1)
        if rnd >= 8 and rest != half: return q + (rest > half)
        up = [negative, not negative, False, True, q odd, q even, q odd, q even][rnd & 7]
        return q + up

The 16 modes are those of [rounding](../core/arithmetic.md#rounding).

## Control and status

`crRnd` rounds the shifted mantissas. `crF2BMask` gates the one flag, bit 4 (16) of `srF2BFlags`, set when the common exponent of
a block is 255; it changes nothing in the result. Nothing else raises a flag, an inexact mantissa included. A flag that passes the
mask also raises a core [event](../core/events.md#events-of-the-flags).

## Corner cases

* The exponents are taken as they are: a half whose mantissas are all zero still wins if its exponent byte is larger,
  and the result is never normalised (no exponent goes down, no mantissa goes up).
* E = 0 is an ordinary exponent here: mantissas under it are not treated as zero.
* Any difference up to 255 works. From a difference of 8 on every result is 0, 1 or -1, as the rounding mode says: floor gives -1 for
  a negative mantissa, ceil 1 for a positive one.
* No mantissa can overflow: at a difference of 0 nothing is rounded, and from 1 on the magnitude is at most 64.
* The destination may be the source register.

## Timing

`crRnd` is read in cycle 2: a move into it in the same bundle as the conversion still counts. `crF2BMask` is read in cycle 3: a move
into it still counts one bundle after the conversion, but not later. The flag can be read by a move three bundles later. A move
into `srF2BFlags` issued two bundles after the conversion lands together with the flag, and the moved value is what remains: the flag
is lost. An earlier move is safe: the flag is ORed into the moved value.

## Notes

The flag does not depend on the mantissas: any block of 16 with exponent 255 raises it.

fp32 to `bfp16ebs8` and then to `bfp16ebs16` gives the exponents of the direct `vconv.bfp16ebs16.fp32`. The mantissas are
rounded twice. They still equal those of the direct conversion in the directed modes 0..3 and in round-to-odd (5, 7). In the other modes
some differ by one.

**An undocumented form.** The source field has 4 bits for 12 registers. With the codes 12 to 15 the instruction reads no register and
writes the converter's last result once more. No assembler has a name for this form; these pages call it `vconv.bfp16ebs16.last`. The last
result is that of the latest `vconv.bfp16ebs8.fp32`, `vconv.bfp16ebs16.fp32`, `vconv.bfp16ebs16.ebs8` or `vst.push.*.conv` (three
forms) issued before it. It can be read from the next bundle on, and neither other instructions nor a core reset change it
([values left in the data path](../core/undocumented.md#values-left-in-the-data-path)). All four codes do the same.

    dst = the converter's last result                        # mantissas and exponents, as they were written then

Nothing is converted: the result of a `vconv.bfp16ebs8.fp32` comes back with its two exponents per pair, `crRnd` has no effect and no flag is
raised. In the source fields of `vst.push.544`, `vst.push.576` and `vst.push.544.conv.bfp16ebs16.ebs8` the codes 12 to 15 have no such
meaning: they make the instruction a [NOP](../core/undocumented.md#undefined-register-codes).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vconv-bfp16ebs16-ebs8.svg)

### `vconv.bfp16ebs16.ebs8`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vconv.bfp16ebs16.ebs8 $dst, $src` | `VCONV_bfp16ebs16_ebs8` | `dst[3:0] x0010 src[3:0] 0101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `ex0`-`ex11` | 4 |
| `src` | read | `ex0`-`ex11` | 1 |
| `crF2BMask` | read | always | 3 |
| `crRnd` | read | always | 2 |
| `srF2BFlags` | bits are set, none is cleared | always | 3 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_v64bfp16ebs8_to_v64bfp16ebs16`.

### `vconv.bfp16ebs16.last`

Slot `st`, unknown to llvm-aie.

| assembly | definition | encoding |
|---|---|---|
| `vconv.bfp16ebs16.last $dst` | `VCONV_bfp16ebs16_last` | `dst[3:0] x001011xx0101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `ex0`-`ex11` | 4 |

### Conflicts

Of `vconv.bfp16ebs16.ebs8`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the x registers](../core/hazards.md#read-port-of-the-x-registers) | `src` | 1 | in the same bundle; 6 cycles before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `el`, `eh`, `lda` and `st` slots | `dst` | 4 | 3, 4 cycles before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `lda` and `st` slots | `dst` | 4 | 2 cycles later; 3, 4 cycles before |

Of `vconv.bfp16ebs16.last`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `el`, `eh`, `lda` and `st` slots | `dst` | 4 | 3, 4 cycles before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `lda` and `st` slots | `dst` | 4 | 2 cycles later; 3, 4 cycles before |

<!-- end table -->
