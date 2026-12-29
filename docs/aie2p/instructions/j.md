---
title: Jump
mnemonics: [j]
defs: ["J_(lng|alumv_or)"]
summary: Continues at an immediate address or at the address in a pointer register, after five delay slots.
group: Control flow and synchronization
control: {}
status: {}
api: []
see_also: [jl, jcond, jnzd, ret, loops]
---
## Description

`j #i` continues at program address `i`, `j p` at the address in a pointer register (`p0`..`p7`). The five bundles that
follow the jump in program order, its delay slots, run first. Program addresses count bytes and have 20 bits; the program
memory has 16 KB.

The same rules hold for `jl`, `jz`, `jnz`, `jnzd` and `ret`.

## Operation

    run the 5 bundles after the jump
    continue at target                      # i, or the value of p when the jump issues

The fetch unit reads program memory in windows of 16 bytes and a jump starts it at the target's window:

    decoding starts at byte  target & 0x3FF0  of program memory
    the program counter is   target           (all 20 bits)

## Control and status

No flag and no register changes. A `j` raises none of the core events that instructions raise; only `jl` (call, 35) and `ret` (return, 36) count as
program flow.

## Corner cases

* The low 4 bits of a target select no bytes. A jump to an address that is not a multiple of 16 runs the bytes from the start of its window, so the
  bytes before the target execute, while the program counter is ahead by the low bits, and a later `jl` gives a wrong `lr`. So every target has to be
  a multiple of 16. Hand-written assembly marks jump and loop targets with `.p2align 4`; without it the core runs from the aligned address below the
  target, and nothing reports it.
* Bits 14 and up of a target select no bytes either: the 16 KB of program memory repeat. The program counter keeps them, and `lr` of a later `jl`
  shows them. The end test of a [loop](loops.md) compares all 20 bits too.
* `j p` reads `p` when it issues. A write of `p` in a delay slot does not change the target.
* A jump may stand in a delay slot of another. Each taken jump takes effect five bundles after itself: for a second jump in
  delay slot k of the first, the five slots of the first run, then k bundles of its target, then the second target. The
  `lr` of a `jl` in such a place can be wrong ([jl](jl.md#corner-cases)).
* The fetch unit runs ahead of the bundle that issues, past a taken jump too, and the loop test is made there. A jump out of a zero-overhead loop can
  therefore count `lc` down for windows that never execute ([loops](loops.md#corner-cases)).

### Another read of an address register in the bundle

**A `mov`, `st` or stream write of an address register in the bundle of a register jump changes the target.** These operands share one read bus if
they are `p`, `m`, `dn`, `dj`, `dc` or `sp` registers:

- the target of `j p`, `jl p` and `jnzd`,
- the source of `mov` and of `mov.d1` to `mov.d6`,
- the data of a scalar `st` and of a stream write (`mov ms, src`).

The bus carries the bitwise OR of one register per file, and each of these instructions gets that value:

    in each of the files p, m, dn, dj, dc, sp:  take the mov's source, else the jump's pointer, else the data of the st or stream write
    bus = OR of the registers taken
    jump target = mov result = stored or sent word = bus

| bundle | the jump goes to | the other instruction |
|---|---|---|
| `j p2; mov r0, p3` | `p3` | `r0` = `p3` |
| `j p2; mov r0, m2` | `p2 \| m2` | `r0` = `p2 \| m2` |
| `j p2; st dj1, [p5]` | `p2 \| dj1` | stores `p2 \| dj1` |
| `j p2; st p4, [p5]` | `p2` | stores `p2` |

So a register jump must not share a bundle with a `mov`, `st` or stream write of an address register, unless that register is the jump's pointer
itself. Moves and stores of other registers (`r`, `lr`, `lc`, `ls`, `le`, control registers), the addresses of loads and stores, `movs` and the
address of `mov.cph` do not use the bus. Peano's assembler accepts the bundles of the table
([hazards](../core/hazards.md#address-registers-read-as-data), [differences](../differences.md#llvm-aie-what-the-machine-description-misses)).

## Timing

A jump costs no cycle beyond its own bundle and the five slots, whatever their sizes, taken or not. The delay slots are the
whole price: an unused slot is a `nop`, one cycle.

A pointer written by a one-cycle instruction (`mov`, `movxm`, the post-increment of a load or store) is seen by a `j p` in the
next bundle. One loaded by `lda` is seen from the seventh bundle after the load, as by every instruction.

## Notes

- Straight code that runs past the last window of program memory continues at address 0, with the program counter at 0x4000.
- Stalls (a bank conflict, a wait at a lock) hold the jump and its slots; they change neither the path nor `lc`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/j.svg)

### `j` `a`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `j $a` | `J_alumv_or` | `xxxxx100xx a[2:0] 0000000` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `a` | read | `p0`-`p7` | 1 |

### `j` `i`

Slot `lng`.

| assembly | definition | encoding |
|---|---|---|
| `j #$i` | `J_lng` | `xxxxx i[19:0] xxxxxxxxxxxxxx010` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `i` | read | 0 to 1048575 | - |

### Conflicts

Of the form `J_alumv_or` of `j`:

| the other issues | conflicts with | wrong result |
|---|---|---|
| in the same bundle | `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6`, some forms of `mov`, `st`, `st.2d`, `st.3d` | both |

Of the form `J_lng` of `j`: none, with any instruction up to 8 cycles before or after.

<!-- end table -->
