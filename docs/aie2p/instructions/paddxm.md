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

**`paddxm` uses the address unit of the `lda` slot.** In one bundle with an instruction of that slot that has a pointer (a load from memory, `st.s8`,
`st.s16`, `padda`, a FIFO fill or pop), the unit gets one wrong pointer for both, the bitwise OR of the two:

    base = p | sp
    # the lda slot's instruction accesses memory at base (+ its offset or FIFO position)
    # if it steps its pointer by a modifier (post-modify, 2D, 3D, padda):
    step = the OR of both steps         # dj steps of the 2D and 3D forms inside a dimension stay as they are
    p = sp = base + step

* `step` of two immediates, or of an immediate and an `m` register, is their OR. Of two `m` registers it is the `paddxm`'s, but in a 3D form the access's.
* An access with an offset (`[p, #imm]`, `[p, dj]`), a fill and a pop without a modifier only read from the wrong place: `p` and `sp` come out right.
* **Only the address unit gets the OR. The FIFO of a fill or pop takes its pointer from the register.** It adds the bytes of a pop before the OR, so a pop with a
  modifier gives `p = sp = ((p + size) | sp) + step`. And at the [start of a stream](../core/fifos.md#when-a-fill-or-pop-loads) it drops the first `p & 63` bytes of
  the line, not `(p | sp) & 63`. The two differ where `sp` is no multiple of 64.
* Accesses through `sp` in the same bundle are not disturbed, and neither are those of the `ldb` and `st` slots. `lda.tm` is an access of the `lda` slot
  like the others: it reads the register at `p | sp`.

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

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |

<!-- end table -->
