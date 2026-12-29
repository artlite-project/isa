---
title: FIFO pop (unaligned vector load)
mnemonics: [vlda.pop.512, vlda.pop.512.2d, vlda.pop.512.3d, vlda.pop.544, vlda.pop.544.2d, vlda.pop.544.3d, vlda.pop.576,
            vlda.pop.576.2d, vlda.pop.576.3d, vlda.pop.640, vlda.pop.640.2d, vlda.pop.640.3d, vlda.pop.704, vlda.pop.704.2d,
            vlda.pop.704.3d, vldb.pop.512, vldb.pop.512.2d, vldb.pop.512.3d, vldb.pop.544, vldb.pop.544.2d, vldb.pop.544.3d,
            vldb.pop.576, vldb.pop.576.2d, vldb.pop.576.3d, vldb.pop.640, vldb.pop.640.2d, vldb.pop.640.3d, vldb.pop.704,
            vldb.pop.704.2d, vldb.pop.704.3d]
defs: ["VLD[AB]_POP_\\d+_(normal_pop|fifo_1d_pop|2D|3D)"]
summary: Takes 64 to 88 bytes from a load FIFO at any byte address, loading at most one 64-byte line on the way.
group: Loads and stores through a FIFO
control: {}
status: {srFifo_uf: "sticky: the pop took more bytes than the FIFO held"}
api: [fifo_ld_pop, fifo_ld_pop_1d_byte, fifo_ld_pop_2d_byte, fifo_ld_pop_3d_byte, aie::block_vector_input_buffer_stream]
see_also: [vld-fill, vldb-fillx, vst-push, vld, vld-2d-3d]
---
## Description

A pop hands out the next bytes of an unaligned stream. Three registers hold the stream's state. One bit of the instruction
chooses all three: `p0`, `lf0` and `r24`, or `p1`, `lf1` and `r25`.

- The FIFO `lf0` or `lf1`, 128 bytes: `lfl` holds bytes 0..63, `lfh` bytes 64..127. Byte 0 is the next byte of the stream.
- The position register `r24` or `r25`: its low 8 bits are the number of valid bytes in the FIFO, 0..191, or -64..-1
  (values 192..255) after an underflow.
- The pointer `p0` or `p1`: the address of the FIFO's byte 0. `p + count` is then 64-byte aligned.

The width says how many bytes the pop takes and how they split:

| pop | bytes | blocks | per block, in stream order | destination |
|---|---|---|---|---|
| 512 | 64 | 1 | 64 data | `x` |
| 544 | 68 | 4 | 1 exponent, 16 data | `ex`: `x` and `e` (8 bytes, each exponent in two of them) |
| 576 | 72 | 8 | 1 exponent, 8 data | `ex`: `x` and `e` |
| 640 | 80 | 8 | 2 mask, 8 data | `qx`: `x` and `q` (16 bytes) |
| 704 | 88 | 8 | 2 mask, 1 exponent, 8 data | `qex`: `x`, `e` and `q` |

All widths follow the same rule. [FIFOs](../core/fifos.md) has what the FIFO instructions share, and how to read a stream.

## Operation

    n = bytes of the width
    count = the low 8 bits of r, read as -64..191
    buffer = FIFO (128 bytes), then 64 zeros
    if 0 <= count <= 64 + n:
        line = mem[(ptr + r) & 0xFFFFF & ~63][0:64]
        skip = ptr & 63 if r == 0 (all 32 bits) else 0
        for k in skip..63:  buffer[(count - skip + k) mod 256] = line[k], if that position is below 192
        count += 64 - skip
    else:
        zeros at the positions count .. count + 63 (mod 256) that are below 192
    out = buffer[0:n]
    FIFO = buffer[n:n+128], zeros past byte 191
    count -= n
    if count < 0: srFifo_uf = 1                       # otherwise unchanged
    # destination; B = n / blocks: the bytes of one block
    for i in 0..blocks-1:
        b = out[B * i : B * i + B]
        512:   x = b
        544:   e[2i] = e[2i+1] = b[0];                x[16i : 16i+16] = b[1:17]
        576:   e[i] = b[0];                           x[8i : 8i+8] = b[1:9]
        640:   q[2i : 2i+2] = b[0:2];                 x[8i : 8i+8] = b[2:10]
        704:   q[2i : 2i+2] = b[0:2];  e[i] = b[2];   x[8i : 8i+8] = b[3:11]
    # pointer (modulo 2**20) and position (all 32 bits written)
    [p, lf, r]         ptr += n;                      r = count mod 256
    [p, lf, r, mj]     ptr += n + mj;                 r = 0        # 1D: the register m0..m7, signed
    .2d, .3d           ptr += n + the step of padda.2d / padda.3d with dk (counters updated);   r = 0

`exN` is `xN` with `eN` (`elN` holds e[0..3], `ehN` e[4..7]), `qxN` is `xN` with `qN`, `qexN` all three.

The 1D, 2D and 3D forms jump to another place of memory, so they leave the position register at 0: the next access starts a
new stream at the new pointer.

## Control and status

No control register changes a pop. `srFifo_uf` is set when the FIFO held fewer bytes than the pop takes. It is sticky: only a
write to the register, such as a `mov`, clears it. A pop that sets it also raises core event 70 (sparsity overflow, see
[events](../core/events.md#events-of-the-flags)).

## Corner cases

- A pop loads one line at most. A stream that takes more than 64 bytes per pop therefore drains the FIFO: 544-bit pops take 4
  bytes more than they load, 576-bit pops 8, 640-bit pops 16 and 704-bit pops 24. [Fills](vld-fill.md) make up for it.
- With a count outside 0..64+n (too full or negative) the pop loads nothing. Zeros take the line's place: they go to the 64 positions from the count
  on, modulo 256, as far as these are below 192.
- A count that falls below -64 wraps: the next access reads it as `count + 256`, a positive number.
- Only the whole 32-bit position register being 0 drops the bytes below the pointer. A stream that empties the FIFO exactly
  also ends at 0, which is right: its pointer is then at the start of a line.
- `lfe` is not touched.
- A pop has a data path of its own into the FIFO. A load or a move that writes a FIFO register in the same cycle does not give it other data, as two
  of those do to each other ([vld](vld.md#corner-cases)).

## Timing

The pointer, the position register and the counters are read and written in cycle 1, the FIFO in cycle 7. The data is a result of cycle 8, one later
than that of a plain load. `srFifo_uf` can be read 2 cycles after the pop, one cycle earlier than llvm-aie's TableGen says; every other operand of
pops, fills, pushes and flushes is read or written in the cycle that the TableGen gives.

Fills and pops of one FIFO may follow each other in every cycle, although each needs the FIFO that the one before leaves. `vlda` on one FIFO and
`vldb` on the other can share a bundle.

A pop reads data memory only when it loads a line, with a count of 0..64+n. Only then can it meet a bank conflict, and only then does it raise
core event 38 (load).

Two loads of one bundle on the *same* FIFO both see it as it was before the bundle, and both data registers are right. Then the
FIFO keeps what the `lda` slot's instruction leaves, and the pointer and the position register get the bitwise OR of the two
results. So this is usable only when both do the same, for example two 512-bit pops that read one vector into two registers
([FIFOs](../core/fifos.md#two-loads-of-one-bundle-on-one-fifo)).

### A `vst` or `vmov` of the other stream's FIFO

`vlda.pop` and `vlda.fill` share the [ports of the FIFO registers](../core/fifos.md#the-fifo-registers-ports) with `vst` and `vmov`. An access to the
*other* stream's FIFO disturbs them at two distances. A half of one FIFO shares a port with the same half of the other one, `lfl0` with `lfl1` and
`lfh0` with `lfh1`:

- A `vst` of, or a `vmov` from, a half of the other FIFO issued 6 bundles after the pop or fill: the pop or fill takes that half
  in place of the same half of its own FIFO, so its data and the FIFO that it leaves are wrong. The `vst` or `vmov` is right.
- A `vmov` into a half of the other FIFO issued 5 bundles after the pop or fill: the pop or fill does not write the same half of its own FIFO,
  which keeps its old value. The `vmov` is right.

Accesses to `lfe`, `sfl` and `sfh` do not disturb them, and `vldb.pop` and `vldb.fill` are not affected. llvm-aie's TableGen reserves nothing
for the first case.

## Notes

To read a stream that starts at any byte address, with the instructions back to back or spaced:

    mov p0, start ; mov r24, #0
    vlda.fill.512 [p0, lf0, r24]
    # 512-bit elements
    loop:  vlda.pop.512 x, [p0, lf0, r24]
    # wider elements: one more fill before the first pop, then one after every k pops
    loop:  vlda.fill.512 [p0, lf0, r24]
           vlda.pop.576 ex, [p0, lf0, r24]      # k times

`k` is at most 16 (544 bits), 8 (576), 4 (640) or 2 (704). This is right at every start offset, and so is a fill before every pop, because a fill that
has no room loads nothing. The fill in front of the loop is needed. Without it, the first 512-bit pop underflows at every unaligned start, and the
first wider pop, which still has the fill of its loop, at a start with `(address & 63) > 128 - n`.

Strided elements (1D, 2D, 3D forms), where each pop starts a new stream:

    512 bits:       fill ; pop
    wider pops:     fill ; fill ; pop

With one fill the pop of an element of `n` bytes underflows when `(address & 63) > 128 - n`: offsets above 60 (544 bits), 56
(576), 48 (640), 40 (704).

The AIE API's block vector streams use one fill in both cases ([differences](../differences.md#aie-api)). Compiled with Peano,
`aie::block_vector_input_buffer_stream<bfp16ebs8, 64>` returns a wrong first element for start offsets 57..63, and
`pop_seek_byte` a wrong element wherever one lies at such an offset. Offsets that are multiples of 8 are safe for 576 bits.

A stream reads ahead: after a pop the loads have touched up to `192 - n` bytes past the last byte used (124 for 544 bits, 120 for 576). In the 512-bit
loop, which has no fills after the first, it is up to 64. [FIFOs](../core/fifos.md#reading-a-stream) explains these numbers.

Peano has neither a builtin nor a header function for `vlda.pop.640` and `vlda.pop.704`. llvm-aie's TableGen keeps a `vlda.pop` apart from a
load of `el`, `eh` or `q` whose result would land with the pop's, when the pop writes no part of that kind; the parts of the vector registers have
write lanes of their own and do not disturb each other ([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vld-pop.svg)

### `vlda.pop.512.2d`, `vlda.pop.544.2d`, `vlda.pop.576.2d`, `vlda.pop.640.2d`, `vlda.pop.704.2d`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vlda.pop.512.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDA_POP_512_2D` | `01 ptr[0] mod[2:0] 100 dst[3:0] 0010111` |
| `vlda.pop.544.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_544_2D` | `00 ptr[0] mod[2:0] 010 dst[3:0] 0010111` |
| `vlda.pop.576.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_576_2D` | `11 ptr[0] mod[2:0] 100 dst[3:0] 0010111` |
| `vlda.pop.640.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDA_POP_640_2D` | `00 ptr[0] mod[2:0] 001 dst[1:0] xx0010111` |
| `vlda.pop.704.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDA_POP_704_2D` | `10 ptr[0] mod[2:0] 001 dst[1:0] xx0010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.pop.512.3d`, `vlda.pop.544.3d`, `vlda.pop.576.3d`, `vlda.pop.640.3d`, `vlda.pop.704.3d`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vlda.pop.512.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDA_POP_512_3D` | `11 ptr[0] x mod[1:0] 000 dst[3:0] 0010111` |
| `vlda.pop.544.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_544_3D` | `10 ptr[0] x mod[1:0] 100 dst[3:0] 0010111` |
| `vlda.pop.576.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_576_3D` | `00 ptr[0] x mod[1:0] 100 dst[3:0] 0010111` |
| `vlda.pop.640.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDA_POP_640_3D` | `01 ptr[0] x mod[1:0] 110 dst[1:0] xx0010111` |
| `vlda.pop.704.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDA_POP_704_3D` | `11 ptr[0] x mod[1:0] 110 dst[1:0] xx0010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704` `dst, [ptr, fifo_reg, pos, mod]`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vlda.pop.512 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDA_POP_512_fifo_1d_pop` | `10 ptr[0] mod[2:0] 010 dst[3:0] 0010111` |
| `vlda.pop.544 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_544_fifo_1d_pop` | `11 ptr[0] mod[2:0] 010 dst[3:0] 0010111` |
| `vlda.pop.576 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDA_POP_576_fifo_1d_pop` | `01 ptr[0] mod[2:0] 010 dst[3:0] 0010111` |
| `vlda.pop.640 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDA_POP_640_fifo_1d_pop` | `01 ptr[0] mod[2:0] 001 dst[1:0] xx0010111` |
| `vlda.pop.704 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDA_POP_704_fifo_1d_pop` | `11 ptr[0] mod[2:0] 001 dst[1:0] xx0010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704` `dst, [ptr, fifo_reg, pos]`

Slot `lda`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vlda.pop.512 $dst, [$ptr, $fifo_reg, $pos]` | `x0`-`x11` | `VLDA_POP_512_normal_pop` | `00 ptr[0] xxx000 dst[3:0] 0010111` |
| `vlda.pop.544 $dst, [$ptr, $fifo_reg, $pos]` | `ex0`-`ex11` | `VLDA_POP_544_normal_pop` | `01 ptr[0] xxx000 dst[3:0] 0010111` |
| `vlda.pop.576 $dst, [$ptr, $fifo_reg, $pos]` | `ex0`-`ex11` | `VLDA_POP_576_normal_pop` | `10 ptr[0] xxx000 dst[3:0] 0010111` |
| `vlda.pop.640 $dst, [$ptr, $fifo_reg, $pos]` | `qx0`-`qx3` | `VLDA_POP_640_normal_pop` | `00 ptr[0] xxx110 dst[1:0] xx0010111` |
| `vlda.pop.704 $dst, [$ptr, $fifo_reg, $pos]` | `qex0`-`qex3` | `VLDA_POP_704_normal_pop` | `10 ptr[0] xxx110 dst[1:0] xx0010111` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.

### `vldb.pop.512.2d`, `vldb.pop.544.2d`, `vldb.pop.576.2d`, `vldb.pop.640.2d`, `vldb.pop.704.2d`

Slot `ldb`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vldb.pop.512.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDB_POP_512_2D` | `11 ptr[0] mod[2:0] 100 dst[3:0] 0101` |
| `vldb.pop.544.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_544_2D` | `10 ptr[0] mod[2:0] 010 dst[3:0] 0101` |
| `vldb.pop.576.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_576_2D` | `00 ptr[0] mod[2:0] 010 dst[3:0] 0101` |
| `vldb.pop.640.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDB_POP_640_2D` | `10 ptr[0] mod[2:0] 001 dst[1:0] xx0101` |
| `vldb.pop.704.2d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDB_POP_704_2D` | `01 ptr[0] mod[2:0] 001 dst[1:0] xx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `dc` | written | `dc0`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `d0`-`d7` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_ld_pop_2d_512_unaligned`, `__builtin_aie2p_fifo_ld_pop_2d_544_bfp16`, `__builtin_aie2p_fifo_ld_pop_2d_576_bfp16`.

### `vldb.pop.512.3d`, `vldb.pop.544.3d`, `vldb.pop.576.3d`, `vldb.pop.640.3d`, `vldb.pop.704.3d`

Slot `ldb`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vldb.pop.512.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDB_POP_512_3D` | `00 ptr[0] x mod[1:0] 100 dst[3:0] 0101` |
| `vldb.pop.544.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_544_3D` | `01 ptr[0] x mod[1:0] 100 dst[3:0] 0101` |
| `vldb.pop.576.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_576_3D` | `10 ptr[0] x mod[1:0] 100 dst[3:0] 0101` |
| `vldb.pop.640.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDB_POP_640_3D` | `11 ptr[0] x mod[1:0] 110 dst[1:0] xx0101` |
| `vldb.pop.704.3d $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDB_POP_704_3D` | `00 ptr[0] x mod[1:0] 001 dst[1:0] xx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `dcl` | written | `dc0`-`dc3`, goes with `mod` | 1 |
| `dch` | written | `dc4`-`dc7`, goes with `mod` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `d0`-`d3` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_ld_pop_3d_512_unaligned`, `__builtin_aie2p_fifo_ld_pop_3d_544_bfp16`, `__builtin_aie2p_fifo_ld_pop_3d_576_bfp16`.

### `vldb.pop.512`, `vldb.pop.544`, `vldb.pop.576`, `vldb.pop.640`, `vldb.pop.704` `dst, [ptr, fifo_reg, pos, mod]`

Slot `ldb`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vldb.pop.512 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `x0`-`x11` | `VLDB_POP_512_fifo_1d_pop` | `01 ptr[0] mod[2:0] 010 dst[3:0] 0101` |
| `vldb.pop.544 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_544_fifo_1d_pop` | `00 ptr[0] mod[2:0] 110 dst[3:0] 0101` |
| `vldb.pop.576 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `ex0`-`ex11` | `VLDB_POP_576_fifo_1d_pop` | `11 ptr[0] mod[2:0] 010 dst[3:0] 0101` |
| `vldb.pop.640 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qx0`-`qx3` | `VLDB_POP_640_fifo_1d_pop` | `11 ptr[0] mod[2:0] 001 dst[1:0] xx0101` |
| `vldb.pop.704 $dst, [$ptr, $fifo_reg, $pos, $mod]` | `qex0`-`qex3` | `VLDB_POP_704_fifo_1d_pop` | `00 ptr[0] mod[2:0] 101 dst[1:0] xx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `mod` | read | `m0`-`m7` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_ld_pop_1d_512_unaligned`, `__builtin_aie2p_fifo_ld_pop_1d_544_bfp16`, `__builtin_aie2p_fifo_ld_pop_1d_576_bfp16`.

### `vldb.pop.512`, `vldb.pop.544`, `vldb.pop.576`, `vldb.pop.640`, `vldb.pop.704` `dst, [ptr, fifo_reg, pos]`

Slot `ldb`.

| assembly | `dst` | definition | encoding |
|---|---|---|---|
| `vldb.pop.512 $dst, [$ptr, $fifo_reg, $pos]` | `x0`-`x11` | `VLDB_POP_512_normal_pop` | `00 ptr[0] xxx000 dst[3:0] 0101` |
| `vldb.pop.544 $dst, [$ptr, $fifo_reg, $pos]` | `ex0`-`ex11` | `VLDB_POP_544_normal_pop` | `11 ptr[0] xxx000 dst[3:0] 0101` |
| `vldb.pop.576 $dst, [$ptr, $fifo_reg, $pos]` | `ex0`-`ex11` | `VLDB_POP_576_normal_pop` | `01 ptr[0] xxx000 dst[3:0] 0101` |
| `vldb.pop.640 $dst, [$ptr, $fifo_reg, $pos]` | `qx0`-`qx3` | `VLDB_POP_640_normal_pop` | `10 ptr[0] xxx110 dst[1:0] xx0101` |
| `vldb.pop.704 $dst, [$ptr, $fifo_reg, $pos]` | `qex0`-`qex3` | `VLDB_POP_704_normal_pop` | `01 ptr[0] xxx110 dst[1:0] xx0101` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | see above | 8 |
| `ptr_out` | written | `p0`-`p1`, goes with `ptr` | 1 |
| `fifo_reg_out` | written | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos_out` | written | `r24`-`r25`, goes with `ptr` | 1 |
| `ptr` | read | `p0`-`p1` | 1 |
| `fifo_reg` | read | `lf0`-`lf1`, goes with `ptr` | 7 |
| `pos` | read | `r24`-`r25`, goes with `ptr` | 1 |
| `srFifo_uf` | bits are set, none is cleared | always | 2 (llvm-aie: 3) |

- Memory: reads data memory in cycle 5, 64 bytes.
- Events: `load`, those of the [flags](../core/events.md) it sets.
- Peano's builtins: `__builtin_aie2p_fifo_ld_pop_512_unaligned`, `__builtin_aie2p_fifo_ld_pop_544_bfp16`, `__builtin_aie2p_fifo_ld_pop_576_bfp16`.

### Conflicts

Of `vlda.pop.512.2d`, `vlda.pop.512.3d`, `vlda.pop.544.2d`, `vlda.pop.544.3d`, `vlda.pop.576.2d`, `vlda.pop.576.3d`, `vlda.pop.640.2d`, `vlda.pop.640.3d`, `vlda.pop.704.2d`, `vlda.pop.704.3d` and the forms `VLDA_POP_512_fifo_1d_pop`, `VLDA_POP_544_fifo_1d_pop`, `VLDA_POP_576_fifo_1d_pop`, `VLDA_POP_640_fifo_1d_pop`, `VLDA_POP_704_fifo_1d_pop` of `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm` | both |
| in the same bundle | `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 1 cycle later | `lda`, `lda.2d`, `lda.3d`, `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | this one |
| 4 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 5 cycles later | some forms of `vmov` | this one |
| 6 cycles later | `vconv.bf16.fp32`, `vfloor.s32.bf16`, `vpack`, some forms of `vmov`, `vst`, `vst.2d`, `vst.3d` | this one |

Of the forms `VLDA_POP_512_normal_pop`, `VLDA_POP_544_normal_pop`, `VLDA_POP_576_normal_pop`, `VLDA_POP_640_normal_pop`, `VLDA_POP_704_normal_pop` of `vlda.pop.512`, `vlda.pop.544`, `vlda.pop.576`, `vlda.pop.640`, `vlda.pop.704`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `paddxm`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` | this one |
| 1 cycle later | `lda`, `lda.2d`, `lda.3d`, `vlda.128`, `vlda.2d.128`, `vlda.3d.128`, some forms of `vlda`, `vlda.2d`, `vlda.3d`, `vmov` | this one |
| 4 cycles later | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` | this one |
| 5 cycles later | some forms of `vmov` | this one |
| 6 cycles later | `vconv.bf16.fp32`, `vfloor.s32.bf16`, `vpack`, some forms of `vmov`, `vst`, `vst.2d`, `vst.3d` | this one |

Of `vldb*`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| 1 cycle later | `vldb`, `vldb.128`, `vldb.2d*`, `vldb.3d*`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*`, `vldb.unpack`, `vunpack` | this one |

<!-- end table -->
