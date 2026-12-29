---
title: Pointer add over two dimensions
mnemonics: [padda.2d, paddb.2d, padds.2d]
defs: ["PADD[ABS]_2D"]
summary: Advances a pointer by one of two increments, chosen by a counter that runs over a dimension.
group: Pointer arithmetic
control: {}
status: {}
api: [add_2d_ptr, add_2d_byte, "__builtin_aie2p_add_2d"]
see_also: [padd, padd-3d, lda-2d, st-2d]
---
## Description

The step of a 2D walk. A register set `dk` is four registers: `mk` (modifier), `dnk` (size), `djk` (stride) and `dck` (count).
While the counter is below the size, the pointer advances by `dj` and the counter counts; when it has reached the size,
the pointer advances by `m` and the counter starts over. So a dimension of N elements has `dn = N - 1`, its element
stride is `dj`, and `m` leads from the last element of one row to the first of the next.

![A 2D walk over rows of four elements of 64 bytes: the registers, the order in which the elements of memory are reached, and pointer and counter at each access](../figures/walk-2d.svg)

## Operation

    count, size = dck, dnk             # unsigned 20-bit numbers
    if count < size:  ptr = (ptr + djk) mod 2**20;  dck = count + 1
    else:             ptr = (ptr + mk)  mod 2**20;  dck = 0

## Control and status

The counter `dck` changes with the pointer. No flag is written and no core event is raised. The pointer and the counter have write ports of their own:
another result for the same register in the same cycle is ORed with theirs ([pointer registers](../core/hazards.md#pointer-and-address-registers)).

## Corner cases

- The comparison is unsigned and "below", not "equal": a counter above the size wraps at once (`dc` = 7 with `dn` = 3 takes
  `m` and clears the counter).
- A size of 0 takes `m` at every step.
- A size of 0xfffff takes 2**20 - 1 steps of `dj` before the first `m`.
- `dj` and `m` are signed; the pointer wraps at 20 bits.
- One register set may serve two or three slots in one bundle, each with a pointer of its own (`padda.2d [p0], d0`,
  `paddb.2d [p1], d0`, `padds.2d [p2], d0`, or the 2D loads and stores): all of them see the old counter, all pointers
  take the same branch, and the counter steps once. A set can so walk several arrays of the same shape.
- There are only 8 sets, `d0` to `d7`.

## Timing

A step can be issued in every cycle: the next one, in any slot, sees the new pointer and the new counter.

## Notes

Peano's `add_2d_ptr(a, off, size1, count1, inc1)` puts `inc1` into `dj`, `off` into `m` and `size1` into `dn`. It takes the steps in elements of the
pointer's type; `add_2d_byte` takes them in bytes. `dims_2d_from_steps(N, step1, step2)` computes `size1 = N - 1` and `off = step2 - (N - 1) * step1`,
which fits the rule above. The comments in llvm-aie's `aie2p_addr.h` say that the counters are decremented and act at 0; the hardware counts up from 0
([differences](../differences.md#names-and-comments-that-mislead)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/padd-2d.svg)

### `padda.2d`

Slot `lda`.

| assembly | definition | encoding |
|---|---|---|
| `padda.2d [$ptr], $mod` | `PADDA_2D` | `ptr[2:0] mod[2:0] 100x0011001111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

### `paddb.2d`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `paddb.2d [$ptr], $mod` | `PADDB_2D` | `ptr[2:0] mod[2:0] 10011100100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Peano's builtins: `__builtin_aie2p_add_2d`.

### `padds.2d`

Slot `st`.

| assembly | definition | encoding |
|---|---|---|
| `padds.2d [$ptr], $mod` | `PADDS_2D` | `ptr[2:0] mod[2:0] 100x0010110110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

### Conflicts

Of `padda.2d`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |

Of `paddb.2d`, `padds.2d`: none: no port and no unit is shared with another instruction.

<!-- end table -->
