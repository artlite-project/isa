---
title: Vector shift, round and saturate (accumulator to vector)
mnemonics: [vsrs.2x, vsrs.4x]
defs: ["VSRS_.*"]
summary: Shifts every accumulator lane right, rounds it and narrows it to a vector lane of half (2x) or a quarter (4x) of its width.
group: Narrowing and widening
control: {crSRSMode: "accumulator lanes of 32 bits (0) or 64 bits (1)", crRnd: "the rounding mode", crSat: "wrap (0), saturate (1) or saturate to the symmetric range (2, 3)", srsSign0: "signed (1) or unsigned (0) result, for the forms that name srssign0", srsSign1: "the same, for the forms that name srssign1"}
status: {srSRS_of: "set when a lane's value does not fit the result, with any crSat; sticky"}
api: ["accum.to_vector<T>(shift)", "aie::set_rounding", "aie::set_saturation", "lsrs", "ssrs", "ussrs", "__builtin_aie2p_I256_v16_acc32_srs", "__builtin_aie2p_I512_v32_acc64_srs"]
see_also: [vups, vpack]
---
## Description

`vsrs` is the way from an accumulator back to integers. Each lane of the source accumulator is divided by `2**shift`,
rounded to an integer as `crRnd` says, and narrowed to the result's width, saturating or wrapping as `crSat` says. The
shift is the value of an `s` register, the same for all lanes. Lane *i* of the source gives lane *i* of the result, and
a `w` result leaves the other half of its `x` register as it is. `vsrs` runs in the `st` slot, so it cannot share a bundle with a
vector store.

`crSRSMode` gives the width of the accumulator lanes. The mnemonic gives the ratio: `2x` halves the width, `4x`
quarters it.

| source | result | `2x`, `crSRSMode` 0 | `2x`, `crSRSMode` 1 | `4x`, `crSRSMode` 0 | `4x`, `crSRSMode` 1 |
|---|---|---|---|---|---|
| `bm` (512 bits) | `w` (256) | 16 x acc32 to 16 bits | 8 x acc64 to 32 bits | | |
| `cm` (1024) | `x` (512) | 32 x acc32 to 16 bits | 16 x acc64 to 32 bits | | |
| `cm` (1024) | `w` (256) | | | 32 x acc32 to 8 bits | 16 x acc64 to 16 bits |
| `dm` (2048) | `x` (512) | | | 64 x acc32 to 8 bits | 32 x acc64 to 16 bits |

The accumulator lanes are always signed. The sign bit of the form (`srsSign0` or `srsSign1`) says whether the result is
signed or unsigned.

## Operation

    A = 64 if crSRSMode else 32                  # accumulator lane
    n = A // 2 (vsrs.2x) or A // 4 (vsrs.4x)     # result lane
    s = su & 63
    amount = s if s < 60 else s - 64             # -4..59; negative shifts left
    is_signed = srsSign0 or srsSign1             # the one that the form names
    hi = 2**(n-1) - 1 if is_signed else 2**n - 1
    lo = -2**(n-1) + (1 if crSat >= 2 else 0) if is_signed else 0

    for each lane: a = signed(src[i], A)
        if amount >= 0:  r = round(a, amount, crRnd);  f = floor(a / 2**amount)
        else:            r = f = a * 2**-amount        # exact, not truncated to A bits
        if r > hi or f < lo:  srSRS_of = 1
        if crSat != 0:        r = min(max(r, lo), hi)
        dst[i] = r mod 2**n

    def round(a, k, rnd):                        # exact: no bit is lost before the decision
        q = floor(a / 2**k);  rest = a - q * 2**k
        if rest == 0: return q
        half = 2**(k-1)
        if rnd >= 8 and rest != half:  return q + (rest > half)
        up = [False, True, a < 0, a >= 0, q odd, q even, q odd, q even][rnd & 7]
        return q + up

## Control and status

`crRnd` selects how an inexact value is rounded: down, up, toward or away from zero, to the even or the odd neighbour, or to the
nearest with a choice of six rules for a half. [Rounding](../core/arithmetic.md#rounding) lists all 16 values. An exact value is never
changed.

| `crSat` | the result | the range `srSRS_of` compares with |
|---|---|---|
| 0 | the low `n` bits | the full range |
| 1 | clamped to the full range | the full range |
| 2, 3 | clamped to the symmetric range | the symmetric range |

For an unsigned result both ranges are `0 .. 2**n - 1`.

`srSRS_of` is one bit for all lanes. It is set when the rounded value is above the range, or when the value *before*
rounding is below it. The two ends therefore differ:

- above, rounding counts: `32767.25` sets the flag for a signed 16-bit result under `ceil`, not under `floor`;
- below, it does not: any negative lane sets the flag for an unsigned result, and any value below -32768 does for a
  signed one, also where it rounds to 0 or to -32768;
- with `crSat` 2 or 3 every value below -32767 sets it, `-32767.25` under `ceil` included.

`crSat` 0 and 1 set the flag for the same values: it reports what does not fit, whether or not the result is clamped. The
flag of one lane does not depend on the other lanes. Only an explicit write to `srSRS_of` clears it. A set flag raises core event
48 (srs overflow); no mask register gates it ([events](../core/events.md)).

## Corner cases

- Shifts of 32 to 59 on 32-bit lanes are ordinary shifts: the value is a fraction, and the result is 0, 1 or -1 as the
  rounding mode decides.
- `s` values 60 to 63 (that is, -4 to -1 in the 6 bits of the register) shift *left* by 4 to 1. The shifted value is
  exact: it saturates and sets `srSRS_of` from its true size, also beyond the accumulator lane's width.
- Rounding never overflows: the largest accumulator value rounded up stays positive (and saturates where it does not fit).
- A shift of 0 has nothing to round.

## Timing

The flag is ORed into `srSRS_of` in cycle 4, the cycle of the result. To clear the flag of a `vsrs`, issue a `mov` to `srSRS_of` at least
3 bundles after it. An earlier `mov` does not suppress the flag ([sticky flags](../core/timing.md#sticky-flags)).

A `vsrs` issued 3 bundles after a `vlda` lands in the same cycle, on the same write port of the vector registers. The `vsrs` is right and
the load's register is not ([hazards](../core/hazards.md#vector-registers)):

- A register that shares no bank with the result of the `vsrs` gets a part of that result. After a `vlda x0` and a `vsrs` into `x3`, `x0` holds
  the value of `x3`.
- A register in the same banks keeps its old value. After a `vlda x0` and a `vsrs` into `x2`, `x0` holds what it held before the load.

## Notes

- The `s` register keeps 6 bits, so a shift amount of -1 given to `to_vector` shifts left by 1, and -5 shifts right
  by 59.
- The AIE API documentation calls the shifts -4, -3 and -2 unsafe on AIE-ML, the generation before, unless the result is truncated or
  saturates against 0. On this core all of -4..-1 are exact with every `crSat` and both signs.
- `crRnd` 5 and 7 are round-to-odd: the last bit of the result keeps the fact that something was lost. With `crRnd` 5 in the
  first step, and a last step to nearest with a shift of at least 2, a narrowing in two steps
  [rounds once](../core/arithmetic.md#rounding).
- A saturating left shift by up to 4 (`to_vector` with a shift of -1..-4) saves a wider accumulator, or an extra shift, where a
  gain above 1 is applied at the end.
- The flag works as a range check of a whole accumulator: `vsrs` to an unsigned result with `crSat` 0 or 1 sets it if any
  lane is negative or too large.
- `to_vector` to a type as wide as the accumulator lane (acc32 to int32) is a plain copy in the AIE API: no `vsrs`, no
  shift, no rounding.
- UG1079 names three saturation modes. `crSat` 2 behaves as 3 (symmetric) here, but not in `vpack`.
- `crSat` and `crRnd` keep their values until something writes them: a function that needs a mode sets it.
- Peano sets `crSRSMode` from the accumulator type of the intrinsic.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vsrs.svg)

### `vsrs.2x`, `vsrs.4x`

Slot `st`.

| assembly | `dst` | `src` | definition | encoding |
|---|---|---|---|---|
| `vsrs.2x $dst, $src, $su, srssign0` | `wh0`-`wh11`, `wl0`-`wl11` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `VSRS_2x_mv_w_srs_bm_srsSign0` | `dst[4:0] 0 su[1:0] 0 src[4:0] 001100` |
| `vsrs.2x $dst, $src, $su, srssign1` | `wh0`-`wh11`, `wl0`-`wl11` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | `VSRS_2x_mv_w_srs_bm_srsSign1` | `dst[4:0] 0 su[1:0] 1 src[4:0] 001100` |
| `vsrs.2x $dst, $src, $su, srssign0` | `x0`-`x11` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VSRS_2x_mv_x_srs_cm_srsSign0` | `dst[3:0] 01 su[1:0] 0 src[3:0] 1001100` |
| `vsrs.2x $dst, $src, $su, srssign1` | `x0`-`x11` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VSRS_2x_mv_x_srs_cm_srsSign1` | `dst[3:0] 01 su[1:0] 1 src[3:0] 1001100` |
| `vsrs.4x $dst, $src, $su, srssign0` | `wh0`-`wh11`, `wl0`-`wl11` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VSRS_4x_mv_w_srs_cm_srsSign0` | `dst[4:0] 1 su[1:0] 0 src[3:0] 0001100` |
| `vsrs.4x $dst, $src, $su, srssign1` | `wh0`-`wh11`, `wl0`-`wl11` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VSRS_4x_mv_w_srs_cm_srsSign1` | `dst[4:0] 1 su[1:0] 1 src[3:0] 0001100` |
| `vsrs.4x $dst, $src, $su, srssign0` | `x0`-`x11` | `dm0`-`dm4` | `VSRS_4x_mv_x_srs_dm_srsSign0` | `dst[3:0] 11 su[1:0] 0 src[2:0] x1001100` |
| `vsrs.4x $dst, $src, $su, srssign1` | `x0`-`x11` | `dm0`-`dm4` | `VSRS_4x_mv_x_srs_dm_srsSign1` | `dst[3:0] 11 su[1:0] 1 src[2:0] x1001100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 4 |
| `src` | read | see above | 1 |
| `su` | read | `s0`-`s3` | 1 |
| `crRnd` | read | always | 1 |
| `crSRSMode` | read | always | 1 |
| `crSat` | read | always | 1 |
| `srssign0` or `srssign1` | read | always | 1 |
| `srSRS_of` | bits are set, none is cleared | always | 4 |

- Events: those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_I256_v16_acc32_srs`, `__builtin_aie2p_I256_v16_acc64_srs`, `__builtin_aie2p_I256_v32_acc32_srs`, `__builtin_aie2p_I256_v8_acc64_srs`, `__builtin_aie2p_I512_v16_acc64_srs`, `__builtin_aie2p_I512_v32_acc32_srs`, `__builtin_aie2p_I512_v32_acc64_srs`, `__builtin_aie2p_I512_v64_acc32_srs`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 4 cycles before | `vlda.pop*` | the other |
| 3 cycles before | `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | the other |
| 2 cycles later | `vconv.bf16.fp32`, `vfloor.s32.bf16`, `vpack` | this one |

<!-- end table -->
