---
title: Scalar store with 3D post-modify
mnemonics: [st.3d, st.3d.s8, st.3d.s16]
defs: ["ST_3D_.*"]
summary: Stores a scalar, mask, byte or halfword and advances the pointer by the 3D rule.
group: Scalar loads and stores
control: {}
status: {}
api: [add_3d_ptr]
see_also: [st-scalar, st-part, st-2d, padd-3d]
---
## Description

The store of `st` (`st.s8`, `st.s16`) at the pointer, followed by the pointer step of `padda.3d` with the register sets
`dk` and `k + 4`. The byte and halfword forms sit in the lda slot and are read-modify-writes.

## Operation

    # size: 1 (.s8), 2 (.s16), 16 (q0-q3), 4 (every other register)
    address = ptr & ~(size - 1)
    mem[address : address + size] = the low size bytes of src
                                       # 20-bit registers as 32 bits: m, dj sign-extended, p, dn, dc, lr zero-extended
    if dck < dnk:    ptr += djk;  dck += 1       # as padda.3d, j = k + 4: dc, dn unsigned, dj, m signed
    elif dcj < dnj:  ptr += djj;  dck = 0;  dcj += 1
    else:            ptr += mk;   dck = 0;  dcj = 0
    ptr = ptr mod 2**20

## Corner cases

- A stored register that the step changes is stored with its old value.
- The modifier of the upper set, `m(k+4)`, plays no part.
- A stored `p`, `m`, `dn`, `dj` or `dc` register comes over a read bus that a `mov` or `mov.dN` from such a register, or a `j p`, `jl p` or `jnzd`, in
  the same bundle also uses. With registers of different files, the word stored is the bitwise OR of them. With two of one file, it is the `mov`'s
  source or the jump's pointer ([the rule](j.md#another-read-of-an-address-register-in-the-bundle)).

## Timing

The word and mask forms read their source register when they issue, the byte and halfword forms 6 cycles later. The new pointer and
the new counts are results of cycle 1. The order with other accesses is that of [`st`](st-scalar.md#timing) for the word and mask forms, and that of
[`st.s8`](st-part.md#timing) for the byte and halfword forms.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/st-3d.svg)

### `st.3d`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `st.3d $src, [$ptr], $mod` | [mSclSt](../operands.md#msclst) | 4 | `ST_3D_dms_sts` | `ptr[2:0] x mod[1:0] 110 src[6:0] 0011` |
| `st.3d $src, [$ptr], $mod` | `q0`-`q3` | 16 | `ST_3D_dmv_sts_q` | `ptr[2:0] x mod[1:0] 110 src[1:0] 000110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: writes data memory in cycle 5, 4 or 16 bytes.
- Events: `store`.

### `st.3d.s16`, `st.3d.s8`

Slot `lda`.

| assembly | bytes | definition | encoding |
|---|---|---|---|
| `st.3d.s16 $src, [$ptr], $mod` | 2 | `ST_3D_s16` | `ptr[2:0] x mod[1:0] 110 src[4:0] 101110` |
| `st.3d.s8 $src, [$ptr], $mod` | 1 | `ST_3D_s8` | `ptr[2:0] x mod[1:0] 110 src[4:0] 001110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | `r0`-`r31` | 7 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5 and writes data memory in cycle 11, 2 or 1 bytes.
- Another one can issue 4 cycles later at the earliest.
- Events: `load`, `store`.

### Conflicts

Of `st.3d`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read bus of the address registers](../core/hazards.md#read-bus-of-the-address-registers) | `src` | 1 | in the same bundle |
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `src` | 1 | in the same bundle; 6 cycles before |
| [Store pipeline](../core/hazards.md#store-pipeline): write port of the memory | the store | 5 | 1 to 3, 6 cycles before |

Of `st.3d.s16`, `st.3d.s8`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): port to the memory | the access | 1 | in the same bundle |
| [Store pipeline](../core/hazards.md#store-pipeline): address of byte and halfword stores | its address | 5 to 8 | 1 to 3 cycles later; 1 to 3 cycles before |
| [Read port of the r registers](../core/hazards.md#read-port-of-the-r-registers) | `src` | 7 | 6 cycles later |
| [Store pipeline](../core/hazards.md#store-pipeline): late address stage | its address | 8 | 4 cycles later |
| [Store pipeline](../core/hazards.md#store-pipeline): write port of the memory | the store | 11 | 3 to 6 cycles later |
| [Store pipeline](../core/hazards.md#store-pipeline): address of the write | its address | 11 | 3 to 6 cycles later |

<!-- end table -->
