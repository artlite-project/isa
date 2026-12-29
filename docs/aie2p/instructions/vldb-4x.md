---
title: Parallel table lookup
mnemonics: [vldb.4x16.lo, vldb.4x16.hi, vldb.4x32.lo, vldb.4x32.hi, vldb.4x64.lo, vldb.4x64.hi]
defs: ["VLDB_4x(16|32|64)_(lo|hi)"]
summary: Reads 8 bytes at each of four addresses taken from the lanes of a vector register, in one ldb instruction.
group: Vector loads
control: {}
status: {}
api: [load_4x16_lo, load_4x16_hi, load_4x32_lo, load_4x32_hi, load_4x64_lo, load_4x64_hi, load_lut_int8, load_lut_int16, load_lut_int32, load_lut_float, aie::parallel_lookup, aie::linear_approx]
see_also: [vld, vld-pop]
---
## Description

The source, a 256-bit `w` register, holds eight 32-bit addresses; `.lo` uses lanes 0..3, `.hi` lanes 4..7. Each of the four
lanes reads 8 bytes, and the results make the 256-bit destination in lane order. The width in the mnemonic (16, 32 or 64) is that of a table
element in bits, and decides which address bits pick the bytes. The lanes hold whole addresses: the program adds the table's base to its offsets
before the lookup.

## Operation

    size = width / 8                      # 2, 4 or 8 bytes
    for k in 0..3:
        lane = k + (4 if .hi else 0)
        a = address[lane] mod 2**20
        line = mem[a & ~63][0:64]
        half = 32 * (lane & 1)                       # even lanes read the line's lower half, odd lanes its upper half
        index = (a & 63) >> log2(2 * size)           # 4x16: bits 5..2;  4x32: bits 5..3;  4x64: bits 5..4
        at = half + index * size
        dst[8k : 8k + 8] = line[at : at + 8]         # bytes of line at half + 32 or above read as 0

For 4x16 the address bits 5..2 select one of 16 two-byte positions (and the 8 bytes from there on), for 4x32 the bits 5..3
one of 8 four-byte positions, for 4x64 the bits 5..4 one of 4 eight-byte positions. The bits below that are ignored.

![vldb.4x16.lo with the addresses 0x70008, 0x7000C, 0x74010 and 0x74038. Their bits 5..2 are 2, 3, 4 and 14. Lane 0 reads bytes 4 to 11 of line 0x70000, lane 1 bytes 38 to 45 of the same line, lane 2 bytes 8 to 15 of line 0x74000, and lane 3 bytes 60 to 63 of that line, followed by 4 zero bytes. The four lanes fill wl0 in order.](../figures/vldb-4x.svg)

## Corner cases

- A table for these loads holds every 32-byte group twice, once in each half of a line: the lane's parity, not the address,
  chooses the half. A step of one line in the address is therefore 32 bytes of table. Element `i` of a table of 2-, 4- or
  8-byte elements has the address `table + 4 i`, `table + 8 i` or `table + 16 i`.
- Each lane returns 8 bytes from its element on: four elements in the 4x16 forms, two in 4x32, one in 4x64.
- A read that runs over the end of its 32-byte half gives zeros for the bytes beyond: only the last 4x16 indices (13..15) and
  the last 4x32 index (7) are concerned.
- Address bits from bit 20 on have no effect. The source may be the destination.
- The lanes may lie in different memories, the neighbouring cores' included.
- In the bundle of a `vldb.4x`, a load of the lda slot, or the read of a part-word store (`st.s8`, `st.s16`), makes no memory request of its
  own. It gets the lines that the lookup reads, at its own low 6 address bits: bytes 0..31 of a line from the line of lane 0 (`.hi` forms: lane
  4), bytes 32..63 from the line of lane 1 (lane 5). The part-word store writes the word that it got this way, with its own byte or halfword in
  it, to its own address ([st-part](st-part.md)); no other load disturbs a part-word store at another address. The lookup is right.
- **A `vst` of an `x` or `w` register must not share the bundle**, unless the index is the stored `w` register or the lower half of the stored `x`
  register. Both read the register file through one port. With any other registers the lookup takes wrong addresses, those in the stored register or
  a bitwise OR of several registers, and the store can write such an OR too: [hazards](../core/hazards.md#the-x-registers) says which. Peano never
  forms such bundles.
- A `vunpack` issued 6 bundles before the lookup reads its source in the same cycle, and gets what the index puts on the port in place of its
  own source; the upper half of its source stays right if the index is a `wl` register ([vunpack](vunpack.md)).

## Timing

The destination can be read 7 cycles after issue, as after a plain load. Here lanes 0 to 3 are the four that the instruction looks up, lanes 4 to 7
of the source in the `.hi` forms.

The instruction uses both load ports of the core: lanes 0 and 1 go through one port, lanes 2 and 3 through the other. Each lane uses one memory bank,
the even lanes that of the first half of their line, the odd lanes that of the second half.

- **With the lanes in the core's own memory, the lookup costs one stall cycle if lanes 0 and 2, or lanes 1 and 3, are in the same 16 KB region**
  (address bits 15:14), and none otherwise. Lanes 0 and 1, which share a port, never disturb each other. This is why a lookup table has two copies in
  two regions, one for lanes 0 and 1, one for lanes 2 and 3 (`load_lut_*` in Peano's headers takes the two pointers in this order).
- With lanes in the neighbouring cores' memories, the lookup also waits whenever both ports go to the same neighbour, whatever the regions.
- When a neighbouring core or a channel of the tile's DMA is first at one of the lookup's banks, the lookup waits a cycle there, by the same turns as
  a plain load. An access to a bank that the lookup does not use costs it nothing. Each of the four DMA channels was tried alone; control packets
  and several channels on the same banks were not.

Each lane waits at its own bank, a bank that has served it does not serve it again, and the core goes on when all requests of the bundle are served
([memory](../core/memory.md#table-lookups)). Core event 23 (memory stall) is raised in each cycle in which the core waits.

## Notes

The bits of an address below the element are ignored (bits 1:0, 2:0 or 3:0), so an index in fixed point can be added to the
table's address with its fraction still in place: for 8-byte elements, 4 fraction bits.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/vldb-4x.svg)

### `vldb.4x16.hi`, `vldb.4x16.lo`, `vldb.4x32.hi`, `vldb.4x32.lo`, `vldb.4x64.hi`, `vldb.4x64.lo`

Slot `ldb`.

| assembly | definition | encoding |
|---|---|---|
| `vldb.4x16.hi $dst, $src` | `VLDB_4x16_hi` | `src[4:0] 1001 dst[4:0] 100` |
| `vldb.4x16.lo $dst, $src` | `VLDB_4x16_lo` | `src[4:0] 0001 dst[4:0] 100` |
| `vldb.4x32.hi $dst, $src` | `VLDB_4x32_hi` | `src[4:0] 1011 dst[4:0] 100` |
| `vldb.4x32.lo $dst, $src` | `VLDB_4x32_lo` | `src[4:0] 0011 dst[4:0] 100` |
| `vldb.4x64.hi $dst, $src` | `VLDB_4x64_hi` | `src[4:0] 1101 dst[4:0] 100` |
| `vldb.4x64.lo $dst, $src` | `VLDB_4x64_lo` | `src[4:0] 0101 dst[4:0] 100` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `dst` | written | `wh0`-`wh11`, `wl0`-`wl11` | 7 |
| `src` | read | `wh0`-`wh11`, `wl0`-`wl11` | 1 |

- Memory: reads data memory in cycle 5, 8 + 8 + 8 + 8 bytes.
- Events: `memory stall`, `load`.
- Peano's builtins: `__builtin_aie2p_load_4x16_hi`, `__builtin_aie2p_load_4x16_lo`, `__builtin_aie2p_load_4x32_hi`, `__builtin_aie2p_load_4x32_lo`, `__builtin_aie2p_load_4x64_hi`, `__builtin_aie2p_load_4x64_lo`.

### Conflicts

| the other issues | conflicts with | wrong result |
|---|---|---|
| 6 cycles before | `vunpack` | the other |
| 1 cycle before | `vldb.pop*`, `vldb.popx.512` | the other |
| in the same bundle | `vconv.bfp16ebs16.ebs8`, `vpack`, `vst.128`, `vst.2d.128`, `vst.2d.pack`, `vst.3d.128`, `vst.3d.pack`, `vst.pack`, some forms of `vfloor.s32.bf16`, `vst`, `vst.2d`, `vst.3d` | both |
| in the same bundle | `lda`, `lda.2d*`, `lda.3d*`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8`, `vlda*` | the other |
| in the same bundle | `vst.push.512`, `vst.push.544`, `vst.push.544.conv.bfp16ebs16.ebs8`, `vst.push.576`, some forms of `vmov` | this one |

<!-- end table -->
