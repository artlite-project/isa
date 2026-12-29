---
title: Vector compare, less than and greater or equal
mnemonics: [vlt.8, vlt.16, vlt.32, vlt.bf16, vge.8, vge.16, vge.32, vge.bf16]
defs: ["(VLT|VGE)_(8|16|32)_vaddSign[01]", "(VLT|VGE)_bf16"]
summary: Compares two vectors lane by lane and writes a bit mask to a scalar register.
group: Vector arithmetic and comparison
control: {vaddSign0: "1: the integer lanes of the forms that name vaddsign0 are signed; 0: unsigned", vaddSign1: "the same for the forms that name vaddsign1"}
status: {}
api: ["aie::lt", "aie::ge", "aie::gt", "aie::le", "lt", "ge", "gt", "le"]
see_also: [veqz, vmax, vsub-lt]
---
## Description

`vlt` sets bit `i` of the mask where `s1[i] < s2[i]`, `vge` where `s1[i] >= s2[i]`. Lanes are bytes, halfwords, words or bf16
values. The mask of the 8-bit forms is a 64-bit register pair (`r1:r0` to `r31:r30`, the even register for lanes 0..31); the others
write one of `r16` to `r31`. The masks have the layout that `vsel` and `vaddsub` take: bit `i` for lane `i`.

Integer lanes are signed or unsigned as a control register says: each integer form exists twice in the encoding, one reading
`vaddSign0` and one reading `vaddSign1`, so code can keep both signednesses set up. The bf16 forms read neither.

## Operation

    lanes = 512 // w                       # w = 8, 16 or 32; a bf16 lane has 16 bits
    for i in range(lanes):
        a, b = s1[i], s2[i]                # signed if vaddSign else unsigned
        bit i of cmp = a < b               # vge: a >= b
    bits lanes and above of cmp = 0        # 32-bit lanes: bits 16..31 are cleared

    # bf16: a and b are compared as follows
    def key(x):                            # 16 bits -> a signed integer in the order of the values
        return x if x < 0x8000 else 0x7fff - x          # -0.0 gives -1, +0.0 gives 0
    def nan(x):
        return (x & 0x7fff) > 0x7f80
    lt = not nan(a) and not nan(b) and key(a) < key(b)
    ge = not nan(a) and not nan(b) and key(a) >= key(b)

## Control and status

`vaddSign0` or `vaddSign1` (one bit) selects signed lanes for the integer forms. `crSat` has no effect. No status flag is written,
also not for a NaN.

## Corner cases

- bf16: the order is the order of the bit patterns as sign-magnitude numbers. `-0.0 < +0.0` is true, unlike IEEE 754.
- bf16: a NaN of either sign and any payload, on either side, makes both `vlt` and `vge` false. `vge` is therefore not the
  complement of `vlt`.
- bf16: denormals are compared by their value; they are not flushed to zero.
- bf16: the infinities order above and below every finite number.

## Timing

The mask is written through the port that `mov`, `add.nc`, `movxm`, `mov.dN`, `vextract` and `veqz` use for their `r` results. Two of these
results that land in one cycle conflict ([hazards](../core/hazards.md#files-with-one-register-per-port)): the one issued last is written.
The pairs are listed [below](#conflicts).

## Notes

- `x > y` and `x <= y` have no instruction, although AM027 lists them among the compare modes: they are `vlt` and `vge` with the
  operands exchanged. `x < 0` is [`vbneg_ltz`](vbneg.md).
- The only floating point format is bf16. There is no 8-bit floating point form, although AM027 speaks of limited support for 16-bit
  and 8-bit formats.
- Peano's `eq` on bf16 vectors is `le & ge` and `ne` is `lt | gt` (`aie2p_vadd.h`). With the order above, `-0.0 == +0.0` is
  false, and `ne` is false for a NaN, where IEEE 754's `!=` is true.
- `le & ge` holds exactly where the two bit patterns are equal and no NaN. `vsub.16` and `veqz.16` give the same mask in two
  instructions instead of three, except that they call two NaNs with equal bits equal.
- `vge.bf16` of a vector with itself is a NaN test: the bit is 0 for a NaN and 1 for everything else.
- With the unused value 3 in the encoding's 2-bit lane size field `vlt` and `vge` do nothing: no register changes. In other
  instructions of this unit the value 3 does something ([undocumented](../core/undocumented.md#size-code-3-of-the-vector-add-and-compare-unit)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vlt.svg)

### `vge.16`, `vge.32`, `vge.8`, `vlt.16`, `vlt.32`, `vlt.8`

Slot `mv`.

| assembly | `cmp` | definition | encoding |
|---|---|---|---|
| `vge.16 $cmp, $s1, $s2, vaddsign0` | `r16`-`r31` | `VGE_16_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 1001010011` |
| `vge.16 $cmp, $s1, $s2, vaddsign1` | `r16`-`r31` | `VGE_16_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 1101010011` |
| `vge.32 $cmp, $s1, $s2, vaddsign0` | `r16`-`r31` | `VGE_32_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 1010010011` |
| `vge.32 $cmp, $s1, $s2, vaddsign1` | `r16`-`r31` | `VGE_32_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 1110010011` |
| `vge.8 $cmp, $s1, $s2, vaddsign0` | [eL](../operands.md#el) | `VGE_8_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 1000010011` |
| `vge.8 $cmp, $s1, $s2, vaddsign1` | [eL](../operands.md#el) | `VGE_8_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 1100010011` |
| `vlt.16 $cmp, $s1, $s2, vaddsign0` | `r16`-`r31` | `VLT_16_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 0001010011` |
| `vlt.16 $cmp, $s1, $s2, vaddsign1` | `r16`-`r31` | `VLT_16_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 0101010011` |
| `vlt.32 $cmp, $s1, $s2, vaddsign0` | `r16`-`r31` | `VLT_32_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 0010010011` |
| `vlt.32 $cmp, $s1, $s2, vaddsign1` | `r16`-`r31` | `VLT_32_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 0110010011` |
| `vlt.8 $cmp, $s1, $s2, vaddsign0` | [eL](../operands.md#el) | `VLT_8_vaddSign0` | `cmp[3:0] s1[3:0] s2[3:0] 0000010011` |
| `vlt.8 $cmp, $s1, $s2, vaddsign1` | [eL](../operands.md#el) | `VLT_8_vaddSign1` | `cmp[3:0] s1[3:0] s2[3:0] 0100010011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `cmp` | written | see above | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |
| `vaddsign0` or `vaddsign1` | read | always | 1 |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vge16`, `__builtin_aie2p_vge32`, `__builtin_aie2p_vge8`, `__builtin_aie2p_vlt16`, `__builtin_aie2p_vlt32`, `__builtin_aie2p_vlt8`.

### `vge.bf16`, `vlt.bf16`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `vge.bf16 $cmp, $s1, $s2` | `VGE_bf16` | `cmp[3:0] s1[3:0] s2[3:0] 1001100111` |
| `vlt.bf16 $cmp, $s1, $s2` | `VLT_bf16` | `cmp[3:0] s1[3:0] s2[3:0] 0001100111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `cmp` | written | `r16`-`r31` | 2 |
| `s1` | read | `x0`-`x11` | 1, MV network |
| `s2` | read | `x0`-`x11` | 1, MV network |

- Events: `vector`.
- Peano's builtins: `__builtin_aie2p_vgebf16`, `__builtin_aie2p_vltbf16`.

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
