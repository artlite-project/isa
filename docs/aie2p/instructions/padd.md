---
title: Pointer add
mnemonics: [padda, paddb, padds]
defs: ["PADD[ABS]_pstm_nrm(_imm)?"]
summary: Adds a modifier register or a constant multiple of 64 to a pointer, modulo 2**20.
group: Pointer arithmetic
control: {}
status: {}
api: ["+", "+="]
see_also: [padd-2d, padd-3d, paddxm, lda-scalar]
---
## Description

`padda`, `paddb` and `padds` move a pointer without a memory access. The three mnemonics are the same operation on the address generation units of the
three slots: `padda` in the lda slot, `paddb` in the ldb slot, `padds` in the st slot. Up to three pointers advance in one
bundle.

The amount is a modifier register (`m0`-`m7`, a signed number of bytes) or a constant from -512 to 448 in steps of 64.

## Operation

    ptr = (ptr + step) mod 2**20       # step: mk, or the immediate, in bytes

## Control and status

No flag is written and no core event is raised.

## Corner cases

- The sum wraps silently at both ends of the 20-bit address space. No alignment is applied: the pointer keeps every bit.
- Advancing one pointer from two slots in one bundle does not add both amounts: each slot computes its own sum from the old
  pointer, and the pointer receives the bitwise or of the two sums.
- Every pointer step has a write port of its own. A step is therefore ORed with any other result that lands in the same pointer in the same cycle, a
  load included ([pointer registers](../core/hazards.md#pointer-and-address-registers)).

## Timing

The pointer and the modifier are read in cycle 1. The next bundle sees the new pointer; an access in the bundle of the step uses the old one.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/padd.svg)

### `padda` `[ptr], mod`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `padda [$ptr], $mod` | `PADDA_pstm_nrm` | `ptr[2:0] mod[2:0] 010x0011001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

### `padda` `[ptr], imm`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `padda [$ptr], #$imm` | `PADDA_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11x0011001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -512 to 448, multiples of 64 | - |

### `paddb` `[ptr], mod`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `paddb [$ptr], $mod` | `PADDB_pstm_nrm` | `ptr[2:0] mod[2:0] 01011100100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

### `paddb` `[ptr], imm`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `paddb [$ptr], #$imm` | `PADDB_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 1111100100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -512 to 448, multiples of 64 | - |

### `padds` `[ptr], mod`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `padds [$ptr], $mod` | `PADDS_pstm_nrm` | `ptr[2:0] mod[2:0] 010x0010110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `m0`-`m7` | 1 |

### `padds` `[ptr], imm`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `padds [$ptr], #$imm` | `PADDS_pstm_nrm_imm` | `ptr[2:0] imm[3:0] 11x0010110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `imm` | read | -512 to 448, multiples of 64 | - |

### Conflicts

Of `padda`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |

Of `paddb`, `padds`: none: no port and no unit is shared with another instruction.

<!-- end table -->
