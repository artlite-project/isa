# The data

`aie2p/*.json`, UTF-8, one entry a line. The tables of the documentation are written from these files, and [art-tools](https://github.com/artlite-project/art-tools) encodes, decodes and
simulates with them.

| file | entries |
|---|---|
| `instructions.json` | 901 definitions: assembly, slot, encoding, operands with their cycles, memory, events, builtins |
| `classes.json` | what an operand can be: registers with their codes, or an immediate with its range |
| `registers.json` | the core's registers: assembler name, width, parts, value after a reset |
| `bundles.json` | the 77 bundle formats, and how the hardware tells them apart |
| `ports.json` | per definition, the shared ports and units that it uses, and in which cycle |
| `hazards.json` | per definition, with which others it disturbs a result, at which distance: what follows from `ports.json` |
| `builtins.json` | 250 builtins of Peano's clang and the instructions they become |
| `shuffle_modes.json` | the modes of `vshuffle` |
| `multiplier_modes.json` | the 42 modes of the vector multiplier: every product of every lane |
| `function_tables.json` | the segments of `inv`, `sqrt` and `invsqrt` |
| `tile_registers.json` | 1,947 registers of the core, memory and shim tiles |
| `tile_events.json` | the events of the four modules by number |
| `instruction_tests.json` | per definition, with how many inputs it was compared with the hardware |
| `sources.json` | the versions of the works that names, encodings and register maps come from, and that the documentation is compared with |
| `results/*.json` | the reports of `art-tools check`, one per chip: each part with its number of tests and what differed |

## instructions.json

The key is the definition's name in llvm-aie; the 21 definitions with `"hidden": true` are not in llvm-aie and have names of the same style.

| field | |
|---|---|
| `mnemonic`, `asm` | the assembly string, `$name` stands for an operand |
| `slot` | `lda`, `ldb`, `st`, `alu`, `mv`, `vec`, `lng` or `nop` |
| `page` | the page in `docs/aie2p/instructions/` |
| `encoding` | the slot's word from the highest bit down: `0`, `1`, `x` (any value), or `operand[bit]` |
| `operands` | `name`, `dir` (`in`, `out`), `class` (a key of `classes.json`), `cycle`, and as needed the fields below |
| `implicit` | the same for registers that the assembly does not name: `register` instead of `name` and `class`; `accumulates`: bits are set, never cleared |
| `memory` | `bytes`, and the cycle in which a `load` or a `store` uses the memory |
| `interval` | after how many cycles another one of the same kind can issue |
| `flags` | llvm-aie's properties of the instruction: `mayLoad`, `mayStore`, `hasSideEffects`, `hasDelaySlot`, `isSlotNOP` |
| `events` | the events of the core module that it raised in tests |
| `builtins` | the builtins of Peano that become this definition |
| `history` | the result depends on what an earlier instruction left in the data path |
| `hazards_tested` | `false`: not part of `hazards.json` |

The issue cycle is cycle 1. An operand of cycle u is read at t + u - 1, a result of cycle c is there for reads from t + c on. Further fields of an operand:

| field | |
|---|---|
| `network` | the result, or the operand, takes part in the forwarding of this slot: one cycle less between the two |
| `at_least` | the cycle is a lower bound (`true`, or for the listed registers) |
| `by` | `no effect`: the value changes nothing, so no cycle can be measured; `llvm-aie`: not measured, taken from there. Without it: measured |
| `llvm_cycle` | what llvm-aie has, where it differs |
| `tied`, `implied_by` | the operand is the same register as another one, or follows from it, and has no field in the encoding |

## ports.json

`{definition: [use, ...]}`. Two instructions disturb each other if they use one port in the same cycle, unless both use it for the same register. An empty list: the definition
shares nothing. What the two get is different for each port: `docs/aie2p/core/hazards.md`.

| field of a use | |
|---|---|
| `port` | the port or unit |
| `cycle` | the cycle in which it is used, 1: the issue cycle |
| `until` | the last cycle, if the use is longer than one |
| `operand`, `register` | the operand, or the implicit register, that goes through the port; without them the port is used whatever the registers are |
| `files` | the use is there only if the operand's register is in one of these files |

## hazards.json

`{definition: {"then": [...], "after": [...]}}`: what goes wrong when another instruction with independent registers issues `distance` cycles later (`then`) or before (`after`).

| field | |
|---|---|
| `distance` | cycles between the two, 0: one bundle |
| `with` | the other definitions; a kind of register in brackets means only the forms with that kind: the one that is written, or the source if it has the port |
| `kind` | the kind of register that this definition writes, if it matters |
| `wrong` | whose result is wrong: `this`, `other`, `both` |
| `llvm` | llvm-aie's scheduler keeps the two apart; without it: not compared |

## The other files

- `classes.json`: `registers` is `{name: code in the encoding's field}`, the code `null` where the register follows from another operand; `immediate` has `min`, `max` and `step`.
- `registers.json`: `parts` from the lowest bits up; `extended`: what a 32-bit read finds above the register's bits; `core_reset` and `new_context`: the value after a reset of the core and in a new
  hardware context, `kept` where the old value stays; without them: not measured.
- `bundles.json`: `formats` has the bits as `instructions.json` does, with `slot[bit]`; `decode` has, per length, patterns of the bits that the hardware looks at and the format it then takes
  (`null`: nothing executes).
- `multiplier_modes.json`: the key is `amode,bmode,variant`; `terms[lane]` lists `[element of x, element of y, bits of the sub mask that negate the product...]`; `x`, `y`, `acc` are widths, `sx`, `sy`:
  the operand can be signed; `split`: which operand is cut in two halves, with a sub mask bit for each; `sparse`: bytes per element of a compressed operand, 0 without one; `second`: the lanes L + 8 use its second half.
- `function_tables.json`: a segment is `[first mantissa, log2 of its width, C0, C1, C2]` of a quadratic; the page of `inv` has the formula.
- `tile_registers.json`: `offset` within a tile, `bytes` for a window of memory, `privileged`: only the driver's own columns can write it, `kept`: the bits that keep a written value.
- `shuffle_modes.json`: a mode of kind `t` transposes `rows` x `columns` lanes of `bits`; `half` chooses the half of a result of 1024 bits; `flip` reverses groups of `rows` lanes.
- `instruction_tests.json`: `states`: complete random states of the core, each compared bit by bit; `operand_choices`: different registers and immediates; `exhaustive`: what else was tried.
