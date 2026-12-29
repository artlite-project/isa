---
title: Bundles
summary: "How the instructions of one cycle are packed into 2 to 16 bytes: slots, lengths, formats, and the bits that the decoder looks at."
---

The instructions that issue in one cycle are packed into a *bundle* of 2 to 16 bytes. A bundle's lowest bits give its length, and its format says which
slots it holds and where each slot's word lies.

## Slots and lengths

A slot's instruction is a word of fixed length, the same in every format: `lda`, `st` and `alu` 20 bits, `ldb` 17, `mv` 22, `vec` 26, `lng` 42. Which
instruction a word is, and its operands, depends on the slot and the word alone. `lng` takes the place of `alu` and `mv`.

Bundles are little-endian: the byte at the lowest address holds the bundle's lowest bits. These give the length:

| lowest bits | bytes |
|---|---|
| `0000` | 2 |
| `1000` | 4 |
| `100` (bit 3 is free) | 6 |
| `0010` | 8 |
| `1010` | 10 |
| `0110` | 12 |
| `1110` | 14 |
| `1` (bits 3 to 1 are free) | 16 |

So a decoder finds the next bundle without knowing the instructions. A bundle can start at every even address and cross the borders of the 16-byte windows
in which program memory is read. Only the targets of jumps, return addresses, and the start (`ls`) and the last window (`le`) of loops have to be
multiples of 16 ([jump targets](core/control-flow.md#targets), [loops](instructions/loops.md)).

For example, the bytes `e4 1a 12 10 46 10` are the bundle `add r1, r2, r3; vadd.8 x0, x1, x2`. As a little-endian number they are 0x104610121AE4:

- The lowest bits are `100`: the bundle has 6 bytes.
- The bits 6 to 3 are `1100`. In the [table for 6 bytes](#which-bits-the-decoder-looks-at) this is the format of `alu` and `mv`, whose
  [layout](#formats) is alu mv `100100`.
- The bits 47 to 28 are the word of the `alu` slot, 0x10461: `add r1, r2, r3`. The bits 27 to 6 are the word of the `mv` slot, 0x00486B:
  `vadd.8 x0, x1, x2`.

## Rules

* A bundle has at most one instruction per slot. A slot that the format has and the program does not need holds the slot's own
  [`nop`](instructions/nop.md). A word of zeros is a `nop` in the `alu` and `lng` slots only; in the others it is another instruction.
* All slots issue in the same cycle. An operand that is read in cycle 1 has the value from before the bundle. An operand that is read in a later cycle
  `u` also sees what another slot of the same bundle writes in a cycle before `u`: `vups` reads `crUPSMode` in cycle 2, so a `movx` to it in the same
  bundle counts ([time](notation.md#time)).
* The length changes no result and no cycle: the core runs one bundle per cycle at every length and in every mix of lengths. It counts for
  the 16 KB of program memory, and for the [distance between a loop's set-up and its end](core/control-flow.md#zero-overhead-loops).
* An instruction fetch takes 16 bytes. Straight code of 2-byte bundles fetches every 8th cycle, straight code of 16-byte bundles every cycle
  ([program memory](tile/program-memory.md)).
* `nop` alone takes 2 bytes; a halfword of zeros is one. All 4,096 halfwords with the low bits `0000` are 2-byte NOPs.
* A set of slots without a format of its own takes the next larger one: `lda`, `st`, `lng`, `vec` needs 16 bytes, with a `nop` in `ldb`.
* Within a slot's word, the [bits that llvm-aie's tables call don't-care](core/undocumented.md#dont-care-bits) change nothing. A word that matches no
  instruction is a [NOP](core/undocumented.md#undefined-instruction-words); of the undefined words of the `lng` slot only a sample was run.

## Formats

Each layout goes from the highest bit to the lowest. A slot's name stands for its whole word, constant bits are written out, and `x` is free.

![Where each slot's word lies in the 77 formats](figures/bundles.svg)

<!-- table: bundle formats -->

| bytes | slots | layout |
|---|---|---|
| 2 | nop | `xxxxxxxxxxxx0000` |
| 4 | lda | `00000` lda `0011000` |
| 4 | ldb | `00111` ldb `0000011000` |
| 4 | st | `00001` st `0011000` |
| 4 | alu | `00010` alu `0011000` |
| 4 | mv | `00011` mv `11000` |
| 4 | vec | vec `001000` |
| 6 | lng | lng `000100` |
| 6 | lda, ldb | lda ldb `00000111100` |
| 6 | lda, st | lda st `00001100` |
| 6 | lda, alu | lda alu `00101100` |
| 6 | lda, mv | lda mv `010100` |
| 6 | ldb, st | ldb `000` st `01001100` |
| 6 | ldb, alu | ldb `000` alu `00011100` |
| 6 | ldb, mv | ldb `000` mv `110100` |
| 6 | st, alu | st alu `01011100` |
| 6 | alu, mv | alu mv `100100` |
| 8 | lda, vec | lda `000000000100` vec `100010` |
| 8 | ldb, vec | `00000` ldb `0000000000` vec `100010` |
| 8 | st, mv | st `0000000000` mv `000000000010` |
| 8 | st, vec | st `000000000010` vec `100010` |
| 8 | alu, vec | `0000000000` alu `01` vec `100010` |
| 8 | mv, vec | `00000` mv `00110` vec `100010` |
| 8 | lda, ldb, st | lda ldb st `0110010` |
| 8 | lda, ldb, alu | lda ldb alu `0010010` |
| 8 | ldb, st, alu | st ldb alu `1010010` |
| 10 | lda, lng | lda `000000` lng `000010111010` |
| 10 | ldb, lng | `0000` ldb `00000` lng `000000111010` |
| 10 | st, lng | st `000000` lng `000100111010` |
| 10 | lng, vec | `00000` lng `0` vec `011010` |
| 10 | lda, ldb, mv | lda `0` ldb `00000000` mv `111010111010` |
| 10 | lda, ldb, vec | lda `0` ldb `0000011101` vec `001010` |
| 10 | lda, st, alu | lda `0` st `000000000000` alu `1111010` |
| 10 | lda, st, mv | lda `0` st `00000` mv `001010111010` |
| 10 | lda, st, vec | lda `0` st `0001001` vec `001010` |
| 10 | lda, alu, mv | lda `000000` alu mv `100010111010` |
| 10 | lda, alu, vec | lda `000000` alu `00` vec `101010` |
| 10 | lda, mv, vec | lda `0` mv `00010` vec `001010` |
| 10 | ldb, st, mv | st `0` ldb `00000000` mv `011010111010` |
| 10 | ldb, st, vec | st `0` ldb `0000000001` vec `001010` |
| 10 | ldb, alu, mv | `0000` ldb `00000` alu mv `100000111010` |
| 10 | ldb, alu, vec | `0000` ldb `00000` alu `10` vec `101010` |
| 10 | ldb, mv, vec | `0000` ldb mv `00110` vec `001010` |
| 10 | st, alu, mv | st `000000` alu mv `100100111010` |
| 10 | st, alu, vec | st `000000` alu `01` vec `101010` |
| 10 | st, mv, vec | st `0` mv `00100` vec `001010` |
| 10 | alu, mv, vec | `00000` alu mv `1` vec `011010` |
| 12 | lda, ldb, lng | lda ldb `00000` lng `000010110110` |
| 12 | lda, st, lng | lda `0` st `0` lng `000001110110` |
| 12 | lda, lng, vec | lda `0` lng `0` vec `000110` |
| 12 | ldb, st, lng | st ldb `00000` lng `000000110110` |
| 12 | ldb, lng, vec | ldb lng `01010` vec `100110` |
| 12 | st, lng, vec | st `0` lng `0` vec `010110` |
| 12 | lda, ldb, st, alu | lda ldb `00000` alu st `00000100110110` |
| 12 | lda, ldb, st, mv | lda ldb st `00000` mv `000011110110` |
| 12 | lda, ldb, st, vec | lda ldb `0` st `001110` vec `100110` |
| 12 | lda, ldb, alu, mv | lda ldb `00000` alu mv `100010110110` |
| 12 | lda, ldb, alu, vec | lda ldb `00000` alu `11` vec `100110` |
| 12 | lda, ldb, mv, vec | lda ldb mv `00010` vec `100110` |
| 12 | lda, st, alu, mv | lda `0` st `0` alu mv `100001110110` |
| 12 | lda, st, alu, vec | lda `0` st `0` alu `00` vec `100110` |
| 12 | lda, alu, mv, vec | lda `0` alu mv `1` vec `000110` |
| 12 | ldb, st, alu, mv | st ldb `00000` alu mv `100000110110` |
| 12 | ldb, st, alu, vec | st ldb `00000` alu `01` vec `100110` |
| 12 | ldb, st, mv, vec | st ldb mv `00110` vec `100110` |
| 12 | ldb, alu, mv, vec | ldb alu mv `11010` vec `100110` |
| 12 | st, alu, mv, vec | st `0` alu mv `1` vec `010110` |
| 14 | lda, ldb, st, lng | lda ldb lng `0` st `000001111110` |
| 14 | lda, ldb, lng, vec | lda ldb lng `0` vec `001110` |
| 14 | lda, st, mv, vec | lda st `000000000000000001` mv vec `101110` |
| 14 | ldb, st, lng, vec | st ldb lng `0` vec `011110` |
| 14 | lda, ldb, st, alu, mv | lda ldb alu mv `1` st `000001111110` |
| 14 | lda, ldb, st, alu, vec | lda ldb alu `00` st `0` vec `101110` |
| 14 | lda, ldb, alu, mv, vec | lda ldb alu mv `1` vec `001110` |
| 14 | ldb, st, alu, mv, vec | st ldb alu mv `1` vec `011110` |
| 16 | lda, ldb, st, lng, vec | lda ldb st `0` lng `0` vec `1` |
| 16 | lda, ldb, st, alu, mv, vec | lda ldb st `0` alu mv `1` vec `1` |

<!-- end table -->

## Which bits the decoder looks at

The constant bits above are what an encoder writes. To find the format, the decoder looks at only a few of them and at nothing else. The tables below
name these bits for each length, and the values that they have for each set of slots (`x`: this bit does not matter). The slots are then where the
format's layout has them, and the other constant bits are ignored. These tables explain every word that was run and left a result
([coverage](coverage.md#encodings-and-undefined-words)).

In each length from 4 bytes on, some patterns of the format bits have no format in llvm-aie. Such a pattern is one of two things:

- One of the documented formats of its length, because the bits in which it differs are not looked at. It gives no new set of slots and no new place of
  a slot.
- A bundle in which **no slot executes and which takes 16 bytes, whatever its lowest bits say** (the rows *nothing*). A program that contains such a word
  goes on 16 bytes after the word's start, in the middle of what an assembler took for the following bundles.

No word traps or hangs the core because of its format. In a 2-byte bundle all 12 upper bits are free: every one is a `nop`.

An assembler should write the full constants of the [formats](#formats), because another chip can give the ignored bits a meaning. A simulator or a
disassembler of arbitrary bytes needs these tables:

| 4 bytes | bits 30, 29, 28, 27, 4 |
|---|---|
| lda | `00001` |
| ldb | `x1111` |
| st | `00011` |
| alu | `00101` |
| mv | `00111` |
| vec | `xxxx0` |
| nothing | `10xx1`, `x10x1`, `x1101` |

| 6 bytes | bits 6, 5, 4, 3 |
|---|---|
| lda, ldb | `0111` |
| lda, st | `0001` |
| lda, alu | `0101` |
| lda, mv | `x010` |
| ldb, st | `1001` |
| ldb, alu | `0011` |
| ldb, mv | `x110` |
| st, alu | `1011` |
| alu, mv | `x100` |
| lng | `x000` |
| nothing | `11x1` |

| 8 bytes | bits 34, 33, 32, 6, 5, 4 |
|---|---|
| lda, ldb, st | `xxxx11` |
| lda, ldb, alu | `xxx001` |
| lda, vec | `100x10` |
| ldb, st, alu | `xxx101` |
| ldb, vec | `000x10` |
| st, mv | `xxx000` |
| st, vec | `010x10` |
| alu, vec | `x01x10` |
| mv, vec | `110x10` |
| nothing | `x11x10`, `xxx100` |

| 10 bytes | bits 79, 36, 35, 34, 33, 32, 11, 10, 9, 8, 7, 6, 5, 4 |
|---|---|
| lda, ldb, mv | `xxxxxx11101011` |
| lda, ldb, vec | `x11101xxxxxx00` |
| lda, st, alu | `xxxxxxxxxxx111` |
| lda, st, mv | `xxxxxxx0101011` |
| lda, st, vec | `xx1001xxxxxx00` |
| lda, alu, mv | `xxxxxx1x001011` |
| lda, alu, vec | `xxxx00xxxxxx10` |
| lda, mv, vec | `xxx010xxxxxx00` |
| lda, lng | `xxxxxx0x001011` |
| ldb, st, mv | `xxxxxx01101011` |
| ldb, st, vec | `xx0001xxxxxx00` |
| ldb, alu, mv | `xxxxxx1xx00011` |
| ldb, alu, vec | `xxxx10xxxxxx10` |
| ldb, mv, vec | `xxx110xxxxxx00` |
| ldb, lng | `xxxxxx0xx00011` |
| st, alu, mv | `xxxxxx1xx10011` |
| st, alu, vec | `xxxx01xxxxxx10` |
| st, mv, vec | `xxx100xxxxxx00` |
| st, lng | `xxxxxx0xx10011` |
| alu, mv, vec | `0xxxx1xxxxxx01` |
| lng, vec | `0xxxx0xxxxxx01` |
| nothing | `1xxxxxxxxxxx01`, `x0x101xxxxxx00`, `x10101xxxxxx00`, `xxx000xxxxxx00`, `xxxx11xxxxxxx0`, `xxxxxxxxx11011` |

| 12 bytes | bits 36, 35, 34, 33, 32, 11, 8, 7, 6, 5, 4 |
|---|---|
| lda, ldb, st, alu | `xxxxxx10011` |
| lda, ldb, st, mv | `xxxxxx01111` |
| lda, ldb, st, vec | `x1110xxxx10` |
| lda, ldb, alu, mv | `xxxxx101011` |
| lda, ldb, alu, vec | `xxx11xxxx10` |
| lda, ldb, mv, vec | `x0010xxxx10` |
| lda, ldb, lng | `xxxxx001011` |
| lda, st, alu, mv | `xxxxx100111` |
| lda, st, alu, vec | `xxx00xxxx10` |
| lda, st, lng | `xxxxx000111` |
| lda, alu, mv, vec | `xxxx1xxxx00` |
| lda, lng, vec | `xxxx0xxxx00` |
| ldb, st, alu, mv | `xxxxx100011` |
| ldb, st, alu, vec | `xxx01xxxx10` |
| ldb, st, mv, vec | `x0110xxxx10` |
| ldb, st, lng | `xxxxx000011` |
| ldb, alu, mv, vec | `11010xxxx10` |
| ldb, lng, vec | `01010xxxx10` |
| st, alu, mv, vec | `xxxx1xxxx01` |
| st, lng, vec | `xxxx0xxxx01` |
| nothing | `xxxxxx11011`, `xxxxxx1x111` |

| 14 bytes | bits 54, 32, 7, 6, 5, 4 |
|---|---|
| lda, ldb, st, alu, mv | `x10111` |
| lda, ldb, st, alu, vec | `0xxx10` |
| lda, ldb, st, lng | `x00111` |
| lda, ldb, alu, mv, vec | `x1xx00` |
| lda, ldb, lng, vec | `x0xx00` |
| lda, st, mv, vec | `1xxx10` |
| ldb, st, alu, mv, vec | `x1xx01` |
| ldb, st, lng, vec | `x0xx01` |
| nothing | `xx1111`, `xxx011` |

| 16 bytes | bit 27 |
|---|---|
| lda, ldb, st, alu, mv, vec | `1` |
| lda, ldb, st, lng, vec | `0` |
