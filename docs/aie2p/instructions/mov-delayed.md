---
title: Delayed scalar move
mnemonics: [mov.d1, mov.d2, mov.d3, mov.d4, mov.d5, mov.d6]
defs: ["MOV_d[1-6]"]
summary: Copies a scalar or address register into a general register that receives the value N cycles later than from `mov`.
group: Moves and constants
control: {}
status: {}
api: []
see_also: [mov]
---
## Description

`mov.dN dst, src` (N = 1 to 6) reads `src` when it is issued and writes `dst` N cycles later than `mov` would. Until then `dst` keeps its old value,
and later writes of `src` have no effect on the copy. Several of them can be in flight at once, so they hold values in the pipeline without occupying
a register.

The destination is a general register. The sources are those of `mov` without the exponent registers, `core_id` included.

## Operation

    v = extend32(src)                  # at issue: m and dj sign-extended, the other narrow registers zero-extended
    dst = v                            # a result of cycle N + 1

## Corner cases

- An instruction that reads `dst` before the value arrives gets the old content.
- A source in `p`, `m`, `dn`, `dj`, `dc` or `sp` comes over a read bus that a scalar `st`, a stream write or a register jump of the same bundle use
  too, if they read such a register ([j](j.md#another-read-of-an-address-register-in-the-bundle)).
- **A later instruction can make the delayed value get lost.** The mv slot and the long slot share one write port for the general registers. If a
  later instruction of these slots writes *any* general register in the cycle in which the delayed value lands, `dst` keeps its old content, and the
  later instruction is right. This happens at these distances after the `mov.dN`:

  | later instruction, with a general register as destination | bundles after `mov.dN` |
  |---|---|
  | `mov` (not from an exponent register), `add.nc`, `movxm` | N |
  | `mov.dM` with M < N | N - M |
  | `vextract`, `vlt`, `vge`, `veqz`, `mov` from an exponent register | N - 1 |

- Results of other slots (`movx`, `mova`, loads) and results in other register files do not disturb the delayed value, unless they land in `dst`
  itself in the same cycle ([two results for one register](../core/hazards.md#the-r-registers)). A result of the mv slot in a fixed register, such as
  the flags of `vmax_lt` in `r16`, does not disturb it either.
- An ordinary write of `dst` that lands before the delayed value is overwritten by it.

## Notes

llvm-aie's instruction tables describe the delay and the write port, so the compiler's scheduler does not form the collision. Hand-written code has to
keep it in mind ([write ports](../core/hazards.md#files-with-one-register-per-port)).

`mov.d6 r1, r2` in every bundle makes `r1` a delay line: a read of `r1` gives what `r2` held seven bundles earlier, where an ordinary `mov` gives the
value of the bundle before. This keeps a loop-carried scalar alive in a pipelined loop without register copies.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/mov-delayed.svg)

### `mov.d1`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d1 $dst, $src` | `MOV_d1` | `dst[4:0] 00 src[6:0] 00101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 2 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### `mov.d2`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d2 $dst, $src` | `MOV_d2` | `dst[4:0] 00 src[6:0] 10101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 3 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### `mov.d3`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d3 $dst, $src` | `MOV_d3` | `dst[4:0] 01 src[6:0] 00101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 4 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### `mov.d4`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d4 $dst, $src` | `MOV_d4` | `dst[4:0] 01 src[6:0] 10101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 5 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### `mov.d5`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d5 $dst, $src` | `MOV_d5` | `dst[4:0] 10 src[6:0] 00101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 6 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### `mov.d6`

Slot `mv`.

| assembly | definition | encoding |
|---|---|---|
| `mov.d6 $dst, $src` | `MOV_d6` | `dst[4:0] 10 src[6:0] 10101011` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `r0`-`r31` | 7 |
| `src` | read | [mMvSclSrc](../operands.md#mmvsclsrc) | 1 (status registers: or later) |

### Conflicts

Of `mov.d1`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 5 cycles before | `mov.d6` | the other |
| 4 cycles before | `mov.d5` | the other |
| 3 cycles before | `mov.d4` | the other |
| 2 cycles before | `mov.d3` | the other |
| 1 cycle before | `mov.d2` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `add.nc`, `movxm`, some forms of `mov` | this one |

Of `mov.d2`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 4 cycles before | `mov.d6` | the other |
| 3 cycles before | `mov.d5` | the other |
| 2 cycles before | `mov.d4` | the other |
| 1 cycle before | `mov.d3` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | this one |
| 2 cycles later | `add.nc`, `movxm`, some forms of `mov` | this one |

Of `mov.d3`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 3 cycles before | `mov.d6` | the other |
| 2 cycles before | `mov.d5` | the other |
| 1 cycle before | `mov.d4` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `mov.d2` | this one |
| 2 cycles later | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | this one |
| 3 cycles later | `add.nc`, `movxm`, some forms of `mov` | this one |

Of `mov.d4`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 2 cycles before | `mov.d6` | the other |
| 1 cycle before | `mov.d5` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `mov.d3` | this one |
| 2 cycles later | `mov.d2` | this one |
| 3 cycles later | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | this one |
| 4 cycles later | `add.nc`, `movxm`, some forms of `mov` | this one |

Of `mov.d5`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 1 cycle before | `mov.d6` | the other |
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `mov.d4` | this one |
| 2 cycles later | `mov.d3` | this one |
| 3 cycles later | `mov.d2` | this one |
| 4 cycles later | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | this one |
| 5 cycles later | `add.nc`, `movxm`, some forms of `mov` | this one |

Of `mov.d6`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `jnzd`, `mov.nb.tlast`, `mov.tlast`, some forms of `j`, `jl`, `mov`, `mov.nb`, `st`, `st.2d`, `st.3d` | both |
| 1 cycle later | `mov.d5` | this one |
| 2 cycles later | `mov.d4` | this one |
| 3 cycles later | `mov.d3` | this one |
| 4 cycles later | `mov.d2` | this one |
| 5 cycles later | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`, some forms of `mov` | this one |
| 6 cycles later | `add.nc`, `movxm`, some forms of `mov` | this one |

<!-- end table -->
