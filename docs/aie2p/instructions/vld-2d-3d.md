---
title: Vector load with 2D or 3D post-modify
mnemonics: [vlda.2d, vlda.2d.128, vlda.3d, vlda.3d.128, vldb.2d, vldb.2d.128, vldb.3d, vldb.3d.128]
defs: ["VLD[AB](_128)?_(2D|3D)(_128)?(_(dmv|dmw|dmx)_(lda|ldb)(_(w|x|bm|fifohl))?)?"]
summary: Loads 128, 256 or 512 bits at the pointer, then advances the pointer by the 2D or 3D counter rule.
group: Vector loads
control: {}
status: {}
api: [add_2d_ptr, add_3d_ptr]
see_also: [vld, vst-2d-3d, padd-2d, padd-3d]
---
## Description

These instructions load as [vld](vld.md) does, into the same destinations, from the address in the pointer, and then step the pointer. The 2D forms
step it as [`padda.2d`](padd-2d.md) does, with the register set `dk` (`mk`, `dnk`, `djk`, `dck`; k = 0..7), the 3D forms as
[`padda.3d`](padd-3d.md) does, with the sets `dk` and `dk2`, where k2 = k + 4 (k = 0..3). `mk`, `djk` and `djk2` are steps in bytes; `dnk` and `dnk2`
hold a dimension's size minus 1; `dck` and `dck2` are the counters. The 3D forms never use `mk2`, the `m` register of the upper set.

## Operation

    address = ptr & ~(size - 1)                                    # size: 16, 32 or 64 bytes
    dst = mem[address : address + size]                            # size 16: the upper 16 bytes of w become 0
    # .2d                                   # .3d
    if dck < dnk:  ptr += djk;  dck += 1    if dck < dnk:        ptr += djk;    dck += 1
    else:          ptr += mk;   dck = 0     elif dck2 < dnk2:    ptr += djk2;   dck = 0;  dck2 += 1
                                            else:                ptr += mk;     dck = 0;  dck2 = 0
    # ptr wraps modulo 2**20

## Corner cases

- The load uses the pointer before the step. The step starts from the pointer as it is, so its low bits survive. The pointer
  is 20 bits; counters and sizes are compared as unsigned 20-bit numbers, as in `padda.2d` / `padda.3d`.
- A 512-bit load into a FIFO register does not touch the FIFO's position register.
- With code 7 in the field of the FIFO register, which no assembler names, the `vlda` moves the pointer and steps the counters, and no register
  gets the data ([vld](vld.md#corner-cases)).

## Timing

As [vld](vld.md). The counter registers are read and written in the first cycle.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vld-2d-3d.svg)

### `vlda.2d`, `vlda.2d.128`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.2d.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDA_2D_128` | `ptr[2:0] mod[2:0] 100 dst[4:0] 000011` |
| `vlda.2d $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDA_2D_dmw_lda_w` | `ptr[2:0] mod[2:0] 100 dst[4:0] 110011` |
| `vlda.2d $dst, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VLDA_2D_dmx_lda_bm` | `ptr[2:0] mod[2:0] 100 dst[4:0] 101011` |
| `vlda.2d $dst, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VLDA_2D_dmx_lda_fifohl` | `ptr[2:0] mod[2:0] 100 dst[2:0] 00001111` |
| `vlda.2d $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDA_2D_dmx_lda_x` | `ptr[2:0] mod[2:0] 100 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vlda.3d`, `vlda.3d.128`

Slot `lda`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vlda.3d.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDA_3D_128` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 000011` |
| `vlda.3d $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDA_3D_dmw_lda_w` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 110011` |
| `vlda.3d $dst, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VLDA_3D_dmx_lda_bm` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 101011` |
| `vlda.3d $dst, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VLDA_3D_dmx_lda_fifohl` | `ptr[2:0] x mod[1:0] 110 dst[2:0] 00001111` |
| `vlda.3d $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDA_3D_dmx_lda_x` | `ptr[2:0] x mod[1:0] 110 dst[3:0] 0110111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb.2d`, `vldb.2d.128`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.2d.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDB_2D_128` | `ptr[2:0] mod[2:0] 100 dst[4:0] 000` |
| `vldb.2d $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDB_2D_dmw_ldb` | `ptr[2:0] mod[2:0] 100 dst[4:0] 001` |
| `vldb.2d $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDB_2D_dmx_ldb_x` | `ptr[2:0] mod[2:0] 100 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### `vldb.3d`, `vldb.3d.128`

Slot `ldb`.

| assembly | `dst` | bytes | definition | encoding |
|---|---|---|---|---|
| `vldb.3d.128 $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VLDB_3D_128` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 000` |
| `vldb.3d $dst, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VLDB_3D_dmw_ldb` | `ptr[2:0] x mod[1:0] 110 dst[4:0] 001` |
| `vldb.3d $dst, [$ptr], $mod` | `x0`-`x11` | 64 | `VLDB_3D_dmx_ldb_x` | `ptr[2:0] x mod[1:0] 110 dst[3:0] 1101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 7 |
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: reads data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `load`.

### Conflicts

Of `vlda*`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): address unit | the pointer | 1 | in the same bundle |
| [Address unit and load port of the lda slot](../core/hazards.md#address-unit-and-load-port-of-the-lda-slot): port to the memory | the access | 1 | in the same bundle |
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `lda` and `st` slots | `dst` | 7 | 3, 5 cycles later; 1 cycle before |
| [Write port of the accumulators](../core/hazards.md#write-port-of-the-accumulators) | `dst` | 7 | 4, 5 cycles later; 2 cycles before |
| [Write port of the FIFO registers](../core/hazards.md#write-port-of-the-fifo-registers) | `dst` | 7 | 5 cycles later |

Of `vldb*`:

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the vector registers](../core/hazards.md#write-ports-of-the-vector-registers): `x`, `ldb` slot | `dst` | 7 | 1 cycle before |

<!-- end table -->
