---
title: Scalar load with 3D post-modify
mnemonics: [lda.3d, lda.3d.s8, lda.3d.u8, lda.3d.s16, lda.3d.u16]
defs: ["LDA_3D_.*"]
summary: Loads a scalar or mask register and advances the pointer by the 3D rule.
group: Scalar loads and stores
control: {}
status: {}
api: [add_3d_ptr]
see_also: [lda-scalar, lda-ext, lda-2d, padd-3d]
---
## Description

The load of `lda` (`lda.s8` and so on) at the pointer, followed by the pointer step of `padda.3d` with the register sets
`dk` and `k + 4`.

## Operation

    # size: 1 (.s8, .u8), 2 (.s16, .u16), 16 (q0-q3), 4 (every other register)
    address = ptr & ~(size - 1)
    v = mem[address : address + size]  # .s8, .s16: sign-extended to 32 bits, .u8, .u16: zero-extended
    if dck < dnk:    ptr += djk;  dck += 1       # as padda.3d, j = k + 4: dc, dn unsigned, dj, m signed
    elif dcj < dnj:  ptr += djj;  dck = 0;  dcj += 1
    else:            ptr += mk;   dck = 0;  dcj = 0
    ptr = ptr mod 2**20
    dst = v                            # last; p, m, dn, dj, dc and lr keep the low 20 bits

## Corner cases

- A destination that is also one of the registers of the step ends up with the loaded value.
- The modifier of the upper set, `m(k+4)`, plays no part.
- The destination codes that no assembler names are those of [lda](lda-scalar.md): second names of `p0` to `p7` and of `lr`, and no register for
  the rest.
- Every form raises the core event of a load (38).

## Timing

The loaded value is a result of cycle 7. The new pointer and the new counts are results of cycle 1, for the next bundle. The order with stores and the
results that meet the loaded value are those of [`lda`](lda-scalar.md#timing).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/lda-3d.svg)

### `lda.3d`, `lda.3d.s16`, `lda.3d.s8`, `lda.3d.u16`, `lda.3d.u8`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `lda.3d $dst, [$ptr], $mod` | [mLdaScl](../operands.md#mldascl) | 4 | `LDA_3D_dms_lda` | `ptr[2:0] x mod[1:0] 110 dst[6:0] 1101` |
| `lda.3d $dst, [$ptr], $mod` | `q0`-`q3` | 16 | `LDA_3D_dmv_lda_q` | `ptr[2:0] x mod[1:0] 110 dst[1:0] 001001111` |
| `lda.3d.s16 $dst, [$ptr], $mod` | `r0`-`r31` | 2 | `LDA_3D_s16` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 100101` |
| `lda.3d.s8 $dst, [$ptr], $mod` | `r0`-`r31` | 1 | `LDA_3D_s8` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 000101` |
| `lda.3d.u16 $dst, [$ptr], $mod` | `r0`-`r31` | 2 | `LDA_3D_u16` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 110101` |
| `lda.3d.u8 $dst, [$ptr], $mod` | `r0`-`r31` | 1 | `LDA_3D_u8` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 010101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5, 4 or 16 or 2 or 1 bytes.
- Events: `load`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 1 cycle before | `vlda.pop.544*`, `vlda.pop.576*`, `vlda.pop.640*`, `vlda.pop.704*` | the other |
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 3 cycles later | `inv`, `invsqrt`, `sqrt`, `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32` | this one |
| 5 cycles later | `mac`, `msc`, `mul`, some forms of `mov` | this one |
| 6 cycles later | `add.nc`, `mova`, `movs`, `movxm`, some forms of `mov` | this one |

<!-- end table -->
