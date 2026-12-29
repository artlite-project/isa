---
title: Vector compare with zero
mnemonics: [veqz.8, veqz.16, veqz.32]
defs: ["VEQZ_(8|16|32)"]
summary: Writes a bit mask of the lanes of a vector that are zero.
group: Vector arithmetic and comparison
control: {}
status: {}
api: ["eqz", "aie::eq"]
see_also: [vlt, vsub]
---
## Description

Bit `i` of the mask is 1 where lane `i` of the vector is 0. The mask of `veqz.8` is a 64-bit register pair (`r1:r0` to `r31:r30`, the
even register for lanes 0..31); those of `veqz.16` and `veqz.32` are one of `r16` to `r31`.

## Operation

    lanes = 512 // w                       # w = 8, 16, 32
    for i in range(lanes):
        bit i of cmp = s2[i] == 0
    bits lanes and above of cmp = 0        # 32-bit lanes: bits 16..31 are cleared

## Corner cases

The test is on the bits: a bf16 -0.0 (0x8000) is not zero. `crSat` has no effect.

## Timing

The mask is written through the port that `mov`, `add.nc`, `movxm`, `mov.dN`, `vextract`, `vlt` and `vge` use for their `r`
results. Two of these results that land in one cycle conflict ([hazards](../core/hazards.md#files-with-one-register-per-port)): the one
issued last is written. The pairs are listed [below](#conflicts).

## Notes

- `a == b` of integer vectors is `vsub` then `veqz`. `a != b` is the same, followed by an `xor` of the mask with -1 (two for the 64-bit
  mask). Peano has no other equality compare for integer vectors.
- On bf16 vectors `vsub.16` and `veqz.16` give an equality in two instructions, where Peano's `le & ge` takes three. The two differ only
  for NaNs with equal bits ([compare](vlt.md#notes)).
- With the unused value 3 in the encoding's 2-bit lane size field `veqz` does nothing
  ([undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit)).
- It leaves 0, not its source, on [the vector read bus](vmov.md#the-vector-read-bus), as the other instructions of this unit with one
  source do.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/veqz.svg)

### `veqz.16`, `veqz.32`, `veqz.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `veqz.16 $cmp, $s2` | `r16`-`r31` | `VEQZ_16` | `cmp[3:0] s2[3:0] 01001001010111` |
| `veqz.32 $cmp, $s2` | `r16`-`r31` | `VEQZ_32` | `cmp[3:0] s2[3:0] 10001001010111` |
| `veqz.8 $cmp, $s2` | [eL](../operands.md#el) | `VEQZ_8` | `cmp[3:0] s2[3:0] 00001001010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `cmp` | written | see above | 2 |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_veqz16`, `__builtin_aie2p_veqz32`, `__builtin_aie2p_veqz8`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `mov.d6` | the other |
| 4 cycles before | `mov.d5` | the other |
| 3 cycles before | `mov.d4` | the other |
| 2 cycles before | `mov.d3` | the other |
| 1 cycle before | `mov.d2` | the other |
| 1 cycle later | `add.nc`, `movxm`, some forms of `mov` | this one |

<!-- end table -->
