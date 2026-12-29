---
title: Sliding-window FIFO load
mnemonics: [vldb.fillx.512, vldb.popx.512]
defs: ["VLDB_(FILLX|POPX)_512"]
summary: Unaligned loads for windows that overlap; the bytes that the next window shares with this one stay in lfe, so each window costs one or two loads.
group: Loads and stores through a FIFO
control: {r30: "bits 5..0: the pointer bits that say a stream continues; bits 8..6: a code for the distance of the windows, 8 to 36 bytes"}
status: {}
api: [fifo_ld_fillx, fifo_ld_popx]
see_also: [vld-pop, vld-fill, vshift-align]
---
## Description

A window of 64 bytes at an unaligned address lies in two lines of memory. When windows overlap, the next one starts with bytes
that are already in the core. `vldb.popx.512` keeps them: besides the FIFO `lf0` or `lf1` of [vld-pop](vld-pop.md) it uses the
register `lfe`, in which it leaves the bytes from the start of the *next* window on. It takes the first bytes of its window
from `lfe`, loads only the line after them, and returns the 64 bytes. A `padd` then moves the pointer to the next window.

`vldb.fillx.512` does the same without taking bytes out: it fills the FIFO with the start of a window, and a plain pop of 544 or 576
bits (which loads one more line) takes them out. This gives windows of 68 or 72 bytes.

![Three vldb.popx.512 with windows of 64 bytes that are 34 bytes apart. The first, at 0x70000, takes its whole window from the loaded line and leaves the last 30 bytes in lfe. The second, at 0x70022, takes 30 bytes from lfe and 34 from line 0x70040, and leaves 60 bytes. The third, at 0x70044, takes 60 bytes from lfe and 4 from line 0x70080, and leaves 64 bytes.](../figures/vldb-fillx.svg)

`r30` holds two fields: a mask (bits 5..0) and a 3-bit code (bits 8..6) for the distance `k` from one window to the next:

| code | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| `k`, bytes | 8 | 16 | 32 | 9 | 18 | 36 | 17 | 34 |

The intrinsics write `(step << 6) | mask` into `r30`, so their `step` argument is the code, of which only the low 3 bits count. The default of both
arguments is 31, which gives code 7: 34 bytes, half of a 544-bit element.

## Operation

    off = ptr & 63
    cont = (ptr & r30 & 63) != 0                          # popx
    cont = (ptr & r30 & 63) != 0 and (ptr & 32) != 0      # fillx
    line = mem[((ptr + (64 if cont else 0)) & 0xFFFFF) & ~63][0:64]
    if not cont:                                 # the window's first bytes come from memory
        FIFO[0:64 - off] = line[off:64]
        FIFO[64 - off:64] = lfe[64 - off:64]     # FIFO[64:128] is kept
        count = 64 - off
    else:                                        # they come from lfe
        FIFO[0:64 - off] = lfe[0:64 - off]
        FIFO[64 - off:128 - off] = line
        FIFO[128 - off:128] is kept
        count = 128 - off
    k = (8, 16, 32, 9, 18, 36, 17, 34)[(r30 >> 6) & 7]      # the code's distance
    lfe = FIFO[k:k + 64]
    # fillx:  r = count;  the pointer is not changed
    # popx:   dst = FIFO[0:64];  FIFO = FIFO[64:128] then 64 zeros;  r = (count - 64) mod 256;
    #         ptr = (ptr + 64) mod 2**20

One bit of the instruction chooses `p0`, `lf0` and `r24`, or `p1`, `lf1` and `r25`: `ptr`, `FIFO` and `r` above. Both
instructions write all 32 bits of `r`, the position register, and neither reads it.

## Corner cases

- The bits of `r30` above bit 8 have no effect.
- Both leave `srFifo_uf` unchanged. llvm-aie's TableGen declares that `popx` writes it, but it never does.
- A `popx` that starts a stream (`cont` false) at an unaligned address returns `64 - off` good bytes, then bytes of the old `lfe`, and leaves a
  negative count.
- `lfe` has one write port for all slots. Of two results of different bundles that land in one cycle, the one issued last stays: a `vmov` into
  `lfe` issued 5 bundles after a `popx` or `fillx` replaces what these leave there. Two results of one bundle, a `vlda` of `lfe` beside a `popx` or
  `fillx`, are ORed ([FIFOs](../core/fifos.md#writes)).
- With a mask of 0 every access is a start.

## Timing

`r30` is read twice: the mask in cycle 1, with the pointer, and the code in cycle 7, with the FIFO and `lfe`. A
write to `r30` that lands in between gives one instruction the old mask and the new code. The FIFO and `lfe` are written in
cycle 7, `r` and the pointer in cycle 1. The data of `popx` can be read 8 cycles after issue. Another access of the same FIFO may
follow in the next cycle. The pointer step between two windows needs a bundle of its own, because `popx` writes the pointer
too, so a window takes at least 2 cycles. Both instructions read data memory every time, also when the window's first bytes come from `lfe`.

## Notes

Windows of 64 bytes, `k` bytes apart, cost one load each, for every one of the eight distances:

    r30 = (code << 6) | 63 ;  m0 = k - 64
    loop:  vldb.popx.512 x, [p0, lf0, r24] ; padda [p0], m0

This is right from the first window on if the start is 64-byte aligned. For another start, `lfe` first needs the 64 bytes at
the start (`vlda.fill.512`, `vlda.pop.512`, `vmov lfe, x`); then it is right at every offset. The AIE API's sliding-window
streams use the same mask with distances of 8, 16 and 32 bytes.

Windows of 68 or 72 bytes, `k` bytes apart (all eight distances):

    r30 = (code << 6) | 31 ;  m0 = k - 68  (or k - 72)
    loop:  vldb.fillx.512 [p0, lf0, r24] ; vlda.pop.544 ex, [p0, lf0, r24] ; padda [p0], m0

A window then costs two loads. The loop needs no preparation if the start's offset in its line is at most 32. This is the reason for the rule
by which `fillx` continues: at offsets up to 32 the line itself gives the pop enough bytes (32 or more), so `lfe` is needed only above.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vldb-fillx.svg)

### `vldb.fillx.512`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `vldb.fillx.512 [$ptr, $fifo_reg, $pos]` | `VLDB_FILLX_512` | `01 ptr[0] xxx101xxxx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1, without effect |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `conf_e1` | read | `r30` | 1 |
| `conf_e7` | read | `r30` | 7 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1, without effect |
| `lfe` | read | always | 7 |
| `lfe` | written | always | 7 |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`.
- Peano's builtins: `__builtin_aie2p_fifo_ld_fillx`.

### `vldb.popx.512`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `vldb.popx.512 $dst, [$ptr, $fifo_reg, $pos]` | `VLDB_POPX_512` | `10 ptr[0] xxx000 dst[3:0] 0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `x0`-`x11` | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `conf_e1` | read | `r30` | 1 |
| `conf_e7` | read | `r30` | 7 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1, without effect |
| `lfe` | read | always | 7 |
| `lfe` | written | always | 7 |
| `srFifo_uf` | written | always | 3, without effect |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_ld_popx`.

### Conflicts

Of `vldb.fillx.512`: none: no port and no unit is shared with another instruction.

Of `vldb.popx.512`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `ldb` slot | `dst` | 8 | 1 cycle later |

<!-- end table -->
