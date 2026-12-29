---
title: Add to the stack pointer
mnemonics: [paddxm]
defs: [PADDXM_pstm_sp, PADDXM_pstm_sp_imm]
summary: Adds a modifier register or a large constant multiple of 64 to sp, modulo 2**20.
group: Pointer arithmetic
control: {}
status: {}
api: []
see_also: [padd, add-nc]
---
## Description

`paddxm` moves the stack pointer, to make or release a frame. It occupies the long slot, which gives room for a constant from
-262144 to 262080 in steps of 64; the other form takes a modifier register.

## Operation

    sp = (sp + step) mod 2**20         # step: mk (signed), or the immediate, in bytes

## Control and status

No flag is written and no core event is raised.

## Corner cases

The sum wraps at 20 bits. `sp` keeps its low bits: nothing is aligned.

**`paddxm` uses the address unit of the `lda` slot.** In one bundle with an instruction of that slot that has a pointer (a load, `lda.tm`, `padda`, a FIFO fill
or pop), or with `st.s8` and `st.s16`, which take their address from the same unit, both get one wrong pointer, the bitwise OR of the two:

    base = p | sp
    # the lda slot's instruction accesses memory at base (+ its offset or FIFO position)
    # if it steps its pointer by a modifier (post-modify, 2D, 3D, padda):
    step = the OR of both steps         # dj steps of the 2D and 3D forms inside a dimension stay as they are
    p = sp = base + step

* `step` of two immediates, or of an immediate and an `m` register, is their OR. Of two `m` registers it is the `paddxm`'s, but in a 3D form the access's.
* An access with an offset (`[p, #imm]`, `[p, dj]`), a fill and a pop without a modifier only read from the wrong place: `p` and `sp` come out right.
* A pop with a modifier reads at `p | sp` like the others, but adds its bytes before the OR: `p = sp = ((p + size) | sp) + step`.
* Accesses through `sp` in the same bundle are not disturbed, and neither are those of the `ldb` slot and the other stores.

## Timing

The next bundle sees the new `sp`, as an address and as a source of `mov`, whichever instruction wrote it. In the same bundle an sp-relative access or
a `mov` from `sp` still uses the old one.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/paddxm.svg)

### `paddxm` `[sp], mod`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `paddxm [sp], $mod` | `PADDXM_pstm_sp` | `mod[2:0] xxxxxxxxxx1xxxxxxxxxxxxxxxxxxxxxxxxx111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `mod` | read | `m0`-`m7` | 1 |
| `sp` | read | always | 1 |
| `sp` | written | always | 1 |

### `paddxm` `[sp], imm`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `paddxm [sp], #$imm` | `PADDXM_pstm_sp_imm` | `imm[12:0] 0xxxxxxxxxxxxxxxxxxxxxxxxx111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `imm` | read | -262144 to 262080, multiples of 64 | - |
| `sp` | read | always | 1 |
| `sp` | written | always | 1 |

### Conflicts

Of the form `PADDXM_pstm_sp` of `paddxm`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `lda.2d*`, `lda.3d*`, `padda*`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `vlda.2d*`, `vlda.3d*`, `vlda.pop.512.2d`, `vlda.pop.512.3d`, `vlda.pop.544.2d`, `vlda.pop.544.3d`, `vlda.pop.576.2d`, `vlda.pop.576.3d`, `vlda.pop.640.2d`, `vlda.pop.640.3d`, `vlda.pop.704.2d`, `vlda.pop.704.3d`, some forms of `lda`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.s16`, `st.s8`, `vlda`, `vlda.128`, `vlda.conv.fp32.bf16`, `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704`, `vlda.ups.2x`, `vlda.ups.4x` | both |
| in the same bundle | `vlda.fill.512`, some forms of `lda`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.s16`, `st.s8`, `vlda`, `vlda.128`, `vlda.conv.fp32.bf16`, `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704`, `vlda.ups.2x`, `vlda.ups.4x` | the other |

Of the form `PADDXM_pstm_sp_imm` of `paddxm`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `lda.2d*`, `lda.3d*`, `padda*`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `vlda.2d*`, `vlda.3d*`, `vlda.pop.512.2d`, `vlda.pop.512.3d`, `vlda.pop.544.2d`, `vlda.pop.544.3d`, `vlda.pop.576.2d`, `vlda.pop.576.3d`, `vlda.pop.640.2d`, `vlda.pop.640.3d`, `vlda.pop.704.2d`, `vlda.pop.704.3d`, some forms of `lda`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.s16`, `st.s8`, `vlda`, `vlda.128`, `vlda.conv.fp32.bf16`, `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704`, `vlda.ups.2x`, `vlda.ups.4x` | both |
| in the same bundle | `vlda.fill.512`, some forms of `lda`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.s16`, `st.s8`, `vlda`, `vlda.128`, `vlda.conv.fp32.bf16`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.ups.2x`, `vlda.ups.4x` | the other |

<!-- end table -->
