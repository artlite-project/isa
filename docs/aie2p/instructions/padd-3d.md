---
title: Pointer add over three dimensions
mnemonics: [padda.3d, paddb.3d, padds.3d]
defs: ["PADD[ABS]_3D"]
summary: Advances a pointer by one of three increments, chosen by two counters that run over an inner and an outer dimension.
group: Pointer arithmetic
control: {}
status: {}
api: [add_3d_ptr, add_3d_byte, "__builtin_aie2p_add_3d"]
see_also: [padd, padd-2d, lda-3d, st-3d]
---
## Description

The step of a 3D walk. It uses two register sets: `dk` for the inner dimension (`dnk`, `djk`, `dck`, and `mk`) and set
`k + 4` for the outer one (`dn`, `dj`, `dc` of the set `k + 4`). The assembler writes the pair as `d0` to `d3`.

While the inner counter is below its size, the pointer advances by the inner stride `djk`. At the end of the inner dimension the outer counter
decides. While it is below its size, the pointer advances by the outer step `dj(k+4)` and the inner counter starts over. When it has reached its size
too, the pointer advances by `mk` and both counters start over. The modifier of the upper set, `m(k+4)`, plays no part.

![A 3D walk: the registers of the two sets, the order in which the elements of memory are reached, and pointer and counters at each access](../figures/walk-3d.svg)

## Operation

    j = k + 4
    if dck < dnk:    ptr += djk;  dck += 1
    elif dcj < dnj:  ptr += djj;  dck = 0;  dcj += 1
    else:            ptr += mk;   dck = 0;  dcj = 0
    ptr = ptr mod 2**20                # sizes and counters: unsigned 20-bit numbers

## Control and status

The counters `dck` and `dc(k+4)` change with the pointer. No flag is written and no core event is raised. The pointer and the counters have write
ports of their own: another result for the same register in the same cycle is ORed with theirs ([pointer
registers](../core/hazards.md#pointer-and-address-registers)).

## Corner cases

- The outer counter is compared and changed only when the inner dimension ends; a counter above its size then wraps.
- Both sizes 0: every step takes `mk`.
- As in 2D, two or three slots of one bundle may use the same pair of sets with different pointers; the counters step once.
- An inner size of 0 walks only the outer dimension; an outer size of 0 makes it a 2D walk with `dj` and `m`.
- There are only 4 pairs of sets, `d0` to `d3`.

## Timing

A step can be issued in every cycle: the next one, in any slot, sees the new pointer and the new counters.

## Notes

Peano's `add_3d_ptr(a, off, size1, count1, inc1, size2, count2, inc2)` puts `inc1` into `djk`, `size1` into `dnk`, `inc2` into the upper set's `dj`,
`size2` into the upper `dn` and `off` into `mk`. It takes the steps in elements of the pointer's type; `add_3d_byte` takes them in bytes.
`dims_3d_from_steps` computes the sizes as N - 1. The comments of llvm-aie's `dims_3d_t` say that the counters count down; they count up from 0
([differences](../differences.md#names-and-comments-that-mislead)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/padd-3d.svg)

### `padda.3d`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `padda.3d [$ptr], $mod` | `PADDA_3D` | `ptr[2:0] x mod[1:0] 110x0011001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

### `paddb.3d`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `paddb.3d [$ptr], $mod` | `PADDB_3D` | `ptr[2:0] x mod[1:0] 11011100100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Peano's builtins: `__builtin_aie2p_add_3d`.

### `padds.3d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `padds.3d [$ptr], $mod` | `PADDS_3D` | `ptr[2:0] x mod[1:0] 110x0010110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

### Conflicts

Of `padda.3d`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |

Of `paddb.3d`, `padds.3d`: none: no port and no unit is shared with another instruction.

<!-- end table -->
