---
title: Receive from the cascade into a part of an accumulator
mnemonics: [vmov, vmov.0, vmov.1, vmov.2, vmov.3]
defs: ["VMOV_[0-3].*_mv_scd_.*", VMOV_2, VMOV_3, "VMOV_lda_mv_scd_dm_.*"]
summary: Takes a 512-bit cascade word into one part of a 1024-bit or 2048-bit accumulator register and clears the other parts.
group: Streams and cascade
control: {crSCDEn: "0: the register gets zeros and no word is taken", r31: "the r31 forms: which quarter; 4 or more: zeros and no word is taken"}
status: {}
api: ["get_scd_v32acc32_lo", "get_scd_v32acc32_hi", "get_scd_v64acc32_0", "get_scd_expand_v64acc32", "get_scd_expand_v64acc32_incr"]
see_also: [vmov-scd, vmov-mcd]
---
## Description

The cascade word is 512 bits, the accumulator registers are 1024 (`cml0` .. `cmh4`) and 2048 bits (`dm0` .. `dm4`).
These forms take the next word from the cascade ([vmov-scd](vmov-scd.md)), put it into one part of the destination and write zeros to all other parts,
so that a single word can be added to a wide accumulator.

| form | destination | part that gets the word |
|---|---|---|
| `vmov.0 cm, scd` / `vmov.1 cm, scd` | `cm` | low / high 512 bits |
| `vmov.0 dm, scd` .. `vmov.3 dm, scd` | `dm` | quarter 0 .. 3 |
| `vmov dm, scd, r31` | `dm` | quarter `r31` |
| `vmov dm, scd, r31++` | `dm` | quarter `r31`, then `r31 = r31 + 1` |

Quarters count from the low end: `dm1` is `bmll1`, `bmlh1`, `bmhl1`, `bmhh1`.

## Operation

    k = the number in the mnemonic, or r31
    take = crSCDEn and k < number of 512-bit parts of dst
    word = the next cascade word (waiting for it) if take else 0
    dst = 0
    if take: dst[512 * k : 512 * k + 512] = word
    if the form has r31++: r31 = (r31 + 1) mod 2**32

## Corner cases

* All 32 bits of `r31` count. An index of 4 or more (negative numbers included) clears `dst`, takes no word and does not
  wait.
* `r31++` increments also when no word is taken. It does not wrap at 4: after quarter 3 the next receive clears `dst`
  and leaves the word in the link.
* A loop of five `vmov dm, scd, r31++` therefore leaves the fifth word in the link, and every later receive is one word behind.
* The old contents of the other parts are lost in every form: to assemble four words into one `dm`, receive each quarter
  with `vmov bm, scd`.
* **An accumulator instruction with `scd` 3 bundles behind the `vmov` takes the same word**, and its `r31` then counts for both. The `vmov` gets the
  word in the quarter that this `r31` names, whatever its own number or index says. A `vmov.0 cm` or `vmov.1 cm` gets it only if that `r31` is 0
  or 1, else zeros. If it is above 3, neither instruction takes a word, and the register gets zeros
  ([one word for two instructions](../core/streams.md#one-cascade-word-for-two-instructions)).

## Timing

* `dst` can be read 7 cycles after the issue.
* `r31` and `crSCDEn` are read late, in cycle 5: a `mov` to either up to 3 bundles behind the `vmov` still changes what this `vmov`
  does, whether it waits included. An accumulator instruction with `scd` reads both in cycle 2.
* `r31++` writes `r31` in cycle 5: an instruction that reads it in its issue cycle sees the new value from 5 bundles behind on. The
  next receive reads `r31` just late enough: four `vmov dm, scd, r31++` in four consecutive bundles fill the quarters 0 to 3.
* `r31++` also chains between these forms and accumulator instructions with `scd[r31++]`: whichever takes its word first increments first. When
  the two share a word, `r31` is incremented once.
* A `mov` into `r31` behind an `r31++` receive does one of three things:

  | the `mov` is issued | effect |
  |---|---|
  | 1 to 3 bundles behind | it sets the index of this receive, and the increment counts from it |
  | 4 bundles behind | both results land in the same cycle, and `r31` becomes the bitwise OR of the two |
  | 5 or more bundles behind | it sets `r31` for what follows |

  So in a loop of `vmov dm, scd, r31++`, the write that sets `r31` back to 0 may stand up to 3 bundles behind the receive that it is meant for, or 5
  or more bundles behind the last `r31++` receive of the round before.
* Waiting for a word works as for [vmov-scd](vmov-scd.md#timing).

## Notes

Peano's `get_scd_expand_*(pos)` is the `r31` form and `get_scd_expand_*_incr(pos)` the `r31++` form;
`get_scd_v32acc32_lo` / `_hi` are `vmov.0` / `vmov.1` into a `cm`, `get_scd_v64acc32_0` .. `_3` are `vmov.0` .. `vmov.3`.
`get_scd_v64acc32()` without a suffix is four `vmov bm, scd`. The 1024-bit `get_scd_expand_v32acc32(pos)` also receives into a
`dm` and keeps its low half: with `pos` 2 or 3 it takes the word and returns zeros.

Peano compiles `get_scd_v64acc32_k(en)` wrongly ([differences](../differences.md#peanos-headers-compiler-and-assembler-wrong-results)): the number of
the quarter lands in the enable operand. The code is `vmov.k dm, scd` with a `mov` of the constant `k`, instead of `en`, into `crSCDEn` 3 bundles
behind it. That register keeps only bit 0, so `_0` and `_2` return zeros and leave the word in the link, and `_1` and `_3` receive even with `en` = 0.
The header's forms without an argument call the same intrinsic. The `r31` form (`get_scd_expand_v64acc32(k)`) is right.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vmov-scd-acc.svg)

### `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vmov.0 $dst, scd` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VMOV_0_mv_scd_cm` | `xxxxxx010 dst[3:0] 0111011` |
| `vmov.0 $dst, scd` | `dm0`-`dm4` | `VMOV_0_mv_scd_dm_imm` | `xxxxxx110 dst[2:0] 00111011` |
| `vmov.1 $dst, scd` | `cml0`-`cml4`, `cmh0`-`cmh4` | `VMOV_1_mv_scd_cm` | `xxxxxx010 dst[3:0] 1111011` |
| `vmov.1 $dst, scd` | `dm0`-`dm4` | `VMOV_1_mv_scd_dm_imm` | `xxxxxx110 dst[2:0] 01111011` |
| `vmov.2 $dst, scd` | `dm0`-`dm4` | `VMOV_2` | `xxxxxx110 dst[2:0] 10111011` |
| `vmov.3 $dst, scd` | `dm0`-`dm4` | `VMOV_3` | `xxxxxx110 dst[2:0] 11111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `crSCDEn` | read | always | 5 |

- Events: `cascade get`.
- Peano's builtins: `__builtin_aie2p_scd_ACC2048`, `__builtin_aie2p_scd_expand_hi`, `__builtin_aie2p_scd_expand_lo`.

### `vmov` `dst, scd, r31++`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `vmov $dst, scd, r31++` | `VMOV_lda_mv_scd_dm_dyn` | `xxxxxx101 dst[2:0] xx111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 7 |
| `r_out` | written | `r31`, the register of `r` | 5 |
| `r` | read | `r31` | 5 |
| `crSCDEn` | read | always | 5 |

- Events: `cascade get`.
- Peano's builtins: `__builtin_aie2p_scd_expand_ACC1024_incr`, `__builtin_aie2p_scd_expand_ACC2048_incr`.

### `vmov` `dst, scd, r31`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `vmov $dst, scd, r31` | `VMOV_lda_mv_scd_dm_reg` | `xxxxxx001 dst[2:0] xx111011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `dm0`-`dm4` | 7 |
| `c` | read | `r31` | 5 |
| `crSCDEn` | read | always | 5 |

- Events: `cascade get`.
- Peano's builtins: `__builtin_aie2p_scd_expand_ACC1024`, `__builtin_aie2p_scd_expand_ACC2048`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` | the other |
| 4 cycles later | `vups*` | this one |
| 5 cycles later | `vconv.fp32.bf16`, `vmov.bus`, `vmov.zero`, some forms of `vbcstshfl.16`, `vbcstshfl.32`, `vbcstshfl.64`, `vbcstshfl.8`, `vmov`, `vshuffle` | this one |

<!-- end table -->
