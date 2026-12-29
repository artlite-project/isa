---
title: Vector store with 2D or 3D post-modify
mnemonics: [vst.2d, vst.2d.128, vst.3d, vst.3d.128]
defs: ["VST(_128)?_(2D|3D)(_128)?(_(dmv|dmw|dmx)_sts(_(w|x|bm|fifohl))?)?"]
summary: Stores 128, 256 or 512 bits at the pointer, then advances the pointer by the 2D or 3D counter rule.
group: Vector stores
control: {}
status: {}
api: [add_2d_ptr, add_3d_ptr]
see_also: [vst, vld-2d-3d, padd-2d, padd-3d]
---
## Description

These instructions store as [vst](vst.md) does, to the address in the pointer, and then step the pointer. The 2D forms step it as
[`padda.2d`](padd-2d.md) does, with the register set `dk` (`mk`, `dnk`, `djk`, `dck`; k = 0..7), the 3D forms as [`padda.3d`](padd-3d.md) does, with
the sets `dk` and `dk2`, where k2 = k + 4 (k = 0..3). `mk`, `djk` and `djk2` are steps in bytes; `dnk` and `dnk2` hold a dimension's size minus 1;
`dck` and `dck2` are the counters. The 3D forms never use `mk2`, the `m` register of the upper set.

## Operation

    address = ptr & ~(size - 1)                                    # size: 16, 32 or 64 bytes
    mem[address : address + size] = the low size bytes of src
    # .2d                                   # .3d
    if dck < dnk:  ptr += djk;  dck += 1    if dck < dnk:        ptr += djk;    dck += 1
    else:          ptr += mk;   dck = 0     elif dck2 < dnk2:    ptr += djk2;   dck = 0;  dck2 += 1
                                            else:                ptr += mk;     dck = 0;  dck2 = 0
    # ptr wraps modulo 2**20

## Corner cases

- The store uses the pointer before the step. The step starts from the pointer as it is, so its low bits survive. Counters and sizes are compared
  as unsigned 20-bit numbers, as in `padda.2d` and `padda.3d`.
- A FIFO register as the source does not touch any FIFO position register.
- With code 7 in the field of the FIFO register, which no assembler names, the `vst` moves the pointer, steps the counters and stores 64 zero
  bytes ([vst](vst.md#corner-cases)).

## Timing

As [vst](vst.md#timing). The pointer and the counters are read and written in the first cycle.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vst-2d-3d.svg)

### `vst.2d`, `vst.2d.128`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.2d.128 $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VST_2D_128` | `ptr[2:0] mod[2:0] 100 src[4:0] 011100` |
| `vst.2d $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VST_2D_dmw_sts_w` | `ptr[2:0] mod[2:0] 100 src[4:0] 010101` |
| `vst.2d $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VST_2D_dmx_sts_bm` | `ptr[2:0] mod[2:0] 100 src[4:0] 001101` |
| `vst.2d $src, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VST_2D_dmx_sts_fifohl` | `ptr[2:0] mod[2:0] 100 src[2:0] 01010110` |
| `vst.2d $src, [$ptr], $mod` | `x0`-`x11` | 64 | `VST_2D_dmx_sts_x` | `ptr[2:0] mod[2:0] 100 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d7` | 1 |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### `vst.3d`, `vst.3d.128`

Slot `st`.

| assembly | `src` | bytes | definition | encoding |
|---|---|---|---|---|
| `vst.3d.128 $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 16 | `VST_3D_128` | `ptr[2:0] x mod[1:0] 110 src[4:0] 011100` |
| `vst.3d $src, [$ptr], $mod` | `wh0`-`wh11`, `wl0`-`wl11` | 32 | `VST_3D_dmw_sts_w` | `ptr[2:0] x mod[1:0] 110 src[4:0] 010101` |
| `vst.3d $src, [$ptr], $mod` | `bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4` | 64 | `VST_3D_dmx_sts_bm` | `ptr[2:0] x mod[1:0] 110 src[4:0] 001101` |
| `vst.3d $src, [$ptr], $mod` | `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe` | 64 | `VST_3D_dmx_sts_fifohl` | `ptr[2:0] x mod[1:0] 110 src[2:0] 01010110` |
| `vst.3d $src, [$ptr], $mod` | `x0`-`x11` | 64 | `VST_3D_dmx_sts_x` | `ptr[2:0] x mod[1:0] 110 src[3:0] 0100110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `ptr_out` | written | `p0`-`p7`, the register of `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `src` | read | see above | 1 |
| `ptr` | read | `p0`-`p7` | 1 |
| `mod` | read | `d0`-`d3` | 1 |

- Memory: writes data memory in cycle 5, 16 or 32 or 64 bytes.
- Events: `store`.

### Conflicts

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Read port of the x registers](../core/hazards.md#read-port-of-the-x-registers) | `src` | 1 | in the same bundle; 6 cycles before |
| [Read port of the FIFO registers](../core/hazards.md#read-port-of-the-fifo-registers): bus of `vmov` and `vst` | `src` | 1 | in the same bundle |
| [Read port of the FIFO registers](../core/hazards.md#read-port-of-the-fifo-registers): `lfl0`, `lfl1`, `lfh0`, `lfh1` | `src` | 1 | in the same bundle; 6 cycles before |
| [Store pipeline](../core/hazards.md#store-pipeline): write port of the memory | the store | 5 | 1 to 3, 6 cycles before |

<!-- end table -->
