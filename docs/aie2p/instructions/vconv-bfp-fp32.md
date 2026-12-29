---
title: Vector convert fp32 to block floating point
mnemonics: [vconv.bfp16ebs8.fp32, vconv.bfp16ebs16.fp32]
defs: ["VCONV_bfp16ebs(8|16)_fp32"]
summary: Converts 64 fp32 lanes to int8 mantissas with one exponent for every 8 or 16 lanes.
group: Floating-point conversions and functions
control: {crRnd: "the rounding mode of the mantissas", crF2BMask: "which flags reach srF2BFlags (only bit 4 is ever raised)"}
status: {srF2BFlags: "sticky: 16 when a block's exponent is 255 or more"}
api: ["to_v64bfp16ebs8", "to_v64bfp16ebs16", "aie::accum::to_vector<bfp16ebs8>", "__builtin_aie2p_v64accfloat_to_v64bfp16ebs8",
      "__builtin_aie2p_v64accfloat_to_v64bfp16ebs16"]
see_also: [vconv-bfp16ebs16-ebs8, vconv-bf16-fp32]
---
## Description

The source is a `dm` accumulator (64 fp32 lanes), the destination an `ex` register: `x` holds 64 signed 8-bit
mantissas, mantissa k for lane k, and `e` holds 8 exponent bytes (`el` bytes 0..3, `eh` bytes 4..7). Lane k of block b has
the value `m[k] * 2**(E[b] - 133)`. E is the fp32 exponent field of the block's largest magnitude, or one more if the rounding needs it.
The mantissa of that lane is 64 or more in magnitude.

* `bfp16ebs8`: 8 blocks of 8 lanes, `e` byte b is E of block b.
* `bfp16ebs16`: 4 blocks of 16 lanes, `e` bytes 2b and 2b + 1 both hold E of block b.

[Block floating point](../core/arithmetic.md#block-floating-point) has a picture of both layouts.

## Operation

    B = 8 or 16                                              # lanes per block
    for b in range(64 // B):
        v = [src.u32[B * b + k] for k in range(B)]
        ex  = [x >> 23 & 0xff for x in v]                    # exponent fields
        sig = [0 if ex[k] == 0 else (v[k] & 0x7fffff) | 0x800000 for k in range(B)]
        E = max(ex)

        def mantissa(k, E):                                  # value * 2**(133 - E), rounded as crRnd says
            m = shift_round(sig[k], E - ex[k] + 17, v[k] >> 31, crRnd)
            return -m if v[k] >> 31 else m

        m = [mantissa(k, E) for k in range(B)]
        if max(m) > 127:                                     # a positive mantissa rounded up to 128
            E += 1
            m = [mantissa(k, E) for k in range(B)]           # from the inputs again, not from m
        if all(s == 0 for s in sig):
            E = 0
        if E >= 255:
            srF2BFlags |= 16 & crF2BMask
        for k in range(B): dst.x.s8[B * b + k] = m[k]
        for j in range(B // 8): dst.e.u8[(B // 8) * b + j] = min(E, 255)

    shift_round(s, n, negative, rnd):                        # s / 2**n for s >= 0, exact for any n
        q = s >> n;  rest = s - (q << n)
        if rest == 0: return q
        half = 2**(n - 1)
        if rnd >= 8 and rest != half: return q + (rest > half)
        up = [negative, not negative, False, True, q odd, q even, q odd, q even][rnd & 7]
        return q + up

The 16 modes are those of [rounding](../core/arithmetic.md#rounding). The largest n is 17 + 254 + 1.

## Control and status

`crRnd` rounds every mantissa. `crF2BMask` gates the one flag, bit 4 (16), which marks a block whose exponent reaches
255; it changes nothing in the result. `crF2BMask` and `srF2BFlags` have 5 bits, but no other condition raises a flag: not
inexactness, not a zero block. Infinity and NaN raise it because their exponent field is 255, and finite inputs can raise it too.
A flag that passes the mask also raises a core [event](../core/events.md#events-of-the-flags).

## Corner cases

* Denormal inputs are zeros, of either sign and in every rounding mode (a negative denormal does not floor to -1). Normal values that are
  tiny against their block do round: a negative one to the mantissa -1 in floor, a positive one to 1 in ceil.
* A block with only zeros and denormals has E = 0 and mantissas 0. A program that builds a zero block itself should give it a small exponent
  too: a large one on zero mantissas makes the [multiplies](vmac-bfp.md#corner-cases) round bits off the accumulator.
* The smallest normal values follow the same rule: a block whose largest value is `2**-125` gets E = 2 and the mantissa 64.
* The mantissa range is -128..127. A positive value that rounds to 128 raises E; a negative one that rounds to -128 stays.
* Infinity and NaN are read as numbers with exponent 255, `1.fraction * 2**128`: infinity is mantissa 64 (-64), the NaN `0x7fc00000` is
  mantissa 96, and the other lanes of the block are scaled down against it. A positive finite value that rounds up to `2**128` gives its
  block the exponent byte 255 too. The [multiplies](vmac-bfp.md#corner-cases) read this byte as a NaN in every lane that uses it, so one
  such value makes a NaN of its whole block there: the block of 0x7F7FFFFF and seven times 1.0, rounded to nearest even and multiplied by
  the identity matrix, gives 0x7F800001 in all 8 lanes.
* E saturates. Rounding needs E = 256 when a value with exponent 255 rounds to 128, which only a NaN with a long fraction does. The byte is
  then 255, but the mantissas are those of E = 256, half of what the byte calls for: an infinity in the same block gets the mantissa 32.
* A positive value with exponent 254 whose mantissa rounds to 128 gives E = 255 with the mantissa 64, and the flag.

## Timing

`crRnd` is read in cycle 2: a move into it in the same bundle as the conversion still counts. `crF2BMask` is read in cycle 3: a move into it
still counts one bundle after the conversion, but not later. The flag can be read by a move three bundles later. A move into `srF2BFlags`
issued two bundles after the conversion lands together with the flag, and the moved value is what remains: the flag is lost. An earlier move
is safe: the flag is ORed into the moved value.

## Notes

A block with infinity or NaN cannot be told from one whose finite values round up to `2**128`: both have the exponent byte 255
and raise flag 16 (if `crF2BMask` has bit 4).

No instruction converts back to fp32. A program multiplies the block by 1 instead. On such a round trip every lane of a block with
exponent 255 comes back as a NaN, also where the input was an infinity or finite. AM027 lists conversions between MX blocks and
fp32, and to and from `bfloat8`, `float8` and `float16`: those belong to AIE-ML v2. llvm-aie has only fp32 to block floating point
and [bfp16ebs8 to bfp16ebs16](vconv-bfp16ebs16-ebs8.md) for this core.

The converter keeps its last result, which [vconv.bfp16ebs16.last](vconv-bfp16ebs16-ebs8.md#notes) reads again.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vconv-bfp-fp32.svg)

### `vconv.bfp16ebs16.fp32`, `vconv.bfp16ebs8.fp32`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `vconv.bfp16ebs16.fp32 $dst, $src` | `VCONV_bfp16ebs16_fp32` | `dst[3:0] x0010 src[2:0] 11101100` |
| `vconv.bfp16ebs8.fp32 $dst, $src` | `VCONV_bfp16ebs8_fp32` | `dst[3:0] x0010 src[2:0] 01101100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `ex0`-`ex11` | 4 |
| `src` | read | `dm0`-`dm4` | 1 |
| `crF2BMask` | read | always | 3 |
| `crRnd` | read | always | 2 |
| `srF2BFlags` | bits are set, none is cleared | always | 3 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_v64accfloat_to_v64bfp16ebs16`, `__builtin_aie2p_v64accfloat_to_v64bfp16ebs8`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `el`, `eh`, `lda` and `st` slots | `dst` | 4 | 3, 4 cycles before |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `lda` and `st` slots | `dst` | 4 | 2 cycles later; 3, 4 cycles before |

<!-- end table -->
