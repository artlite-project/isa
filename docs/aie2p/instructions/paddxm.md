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

Not measured.

<!-- end table -->
