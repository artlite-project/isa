---
title: Hazards between instructions
summary: "Instructions with independent registers that disturb each other in a register port, a conversion unit or the store path: what results, and which instructions use which port."
---

A register file has fewer ports than the instruction slots can ask for, and some units serve several instructions. Two instructions with independent
registers and memory that need one port or unit in the same cycle disturb each other. The core has no interlock for this. A conflict never stalls and never
traps: both instructions run, and one or both read or leave a wrong value. Which value that is can be predicted bit for bit, by the rules below.

Not on this page: a register that is read before its new value has landed ([timing](timing.md#the-rule)), and the order of loads and stores
([memory](memory.md#order-of-loads-and-stores)). The only conflict that stalls the core is a busy [memory bank](memory.md#banks-and-stalls).

A compiler has to avoid all of these conflicts, and llvm-aie's instruction tables forbid nearly every case
([differences](../differences.md#llvm-aie-what-the-machine-description-misses)). The rules below are for hand-written code, code generators,
simulators and checkers. A checker that only has to reject such code can stop at "two results on one port in one cycle" and need not compute values.

## One rule for all conflicts

**Two instructions disturb each other if they use the same port or unit in the same cycle, for different registers.** There is no list of pairs to learn, and no
instruction is stronger than another one as such. What an instruction meets follows from its slot, its register files and its cycles, and what the two get is
a property of the port:

- On a **write port**, the result of the instruction issued last is right. The earlier one is lost or damaged.
- **The write to memory** is made of parts, its address, its width and its data, and each part is a port of its own ([the rule](memory.md#one-write-in-a-cycle)).
- In **one bundle** no one is last: the values are mostly ORed, and all of them can be wrong.
- A **read port**, a conversion unit and the address units have a rule each, on this page or linked from it.
- Two results for the **same register** do not follow this rule. There the ports have [fixed ranks](#two-results-for-one-register).

The cycle of a meeting is the time of issue plus the cycle in which the instruction uses the port. `mul` has its result in cycle 2 and `inv` in cycle 4, on one
write port. An `inv` that is issued 2 bundles before a `mul` therefore lands together with it, and the `inv` is lost. A `mova` has its result in cycle 1:
issued 1 bundle after the `mul`, it lands together with it, and now the `mul` is lost.

![An inv issued in cycle 1, a mul 2 bundles behind it and a mova 3 bundles behind it have their results in cycle 4, on one write port. Only r10, the register of the mova, which was issued last, gets its new value. r8 and r9 keep their old ones.](../figures/hazards-write-port.svg)

### The conflicts on an instruction's page

The page of each instruction ends with the ports and units that it shares. This is the table of [`mul`](../instructions/mul.md):

| port or unit | used for | in cycle | meets another user issued |
|---|---|---|---|
| [Write ports of the r registers](#write-ports-of-the-r-registers): loads, `mova`, slow `alu` results | `d0` | 2 | 1 cycle later; 2, 5 cycles before |

The last column has every distance at which some other instruction is on the port in that cycle: 1 cycle later a `mova`, 2 cycles before an `inv`, 5 cycles before
a load. Distances count issued bundles; [stall](timing.md#stalls) cycles do not count. [Who uses which port](#who-uses-which-port) has the instructions of each
port with their cycles. A row whose operand can be a register of several files holds for the registers of that port only: a `lda` into `r3` does not use the
ports of the address registers.

"None" means that the instruction shares nothing: it was run beside all others, up to 8 cycles before and after, and nothing was disturbed.

### In the data

- [`ports.json`](../../../data/aie2p/ports.json) has the ports of each definition with their cycles. With the rule above it is all that a scheduler or a checker
  needs.
- [`hazards.json`](../../../data/aie2p/hazards.json) has the pairs that were measured, with the distance and whose result is wrong. The rule gives exactly these
  pairs.

What was measured:

- Independent pairs: neither instruction reads what the other writes, they write no common register, and their memory is disjoint. Two results for one
  register have [rules of their own](#two-results-for-one-register). Pairs that both write a status register are included, but status registers were not
  compared: a [lost flag](timing.md#sticky-flags) is not a conflict here.
- Distances of 0 to 8 bundles.
- 900 of the 901 definitions, each run after every other one of them. The one left out is `done`: the core stands still after it.
- Not among them: two instructions that share something else than registers and data memory. These are two stream moves, two
  [lock instructions](locks.md#two-lock-instructions-close-together), two [jumps](control-flow.md#a-jump-in-a-delay-slot), and `paddxm` beside an access
  relative to `sp`.
- The cascade forms and `vmov` to and from the cascade ran with `crSCDEn` and `crMCDEn` = 0, where they need no neighbour. The word that they take or send
  was not watched. That a `vmov` from the cascade is lost to a `vmov.zero` 5 bundles later follows from the rule only: both results are 0 in this test.
- For 750 of the definitions the data also says whether llvm-aie's description knows the conflict. 26,442 combinations of a pair and a distance conflict
  both on the hardware and in llvm-aie's description. 42 pairs conflict only on the hardware, all in one bundle: a `vmov` from one [FIFO register](fifos.md#reads)
  and a plain `vst` of another.
- One choice of registers for each definition and each register file that its operands can name, with several sets of values. Within a port, the register
  numbers decide what the two get.

## Who uses which port

A mnemonic stands for those of its forms that have an operand of this kind: `lda` on a write port of the `r` registers is an `lda` into an `r` register. A `*` stands
for the rest of a mnemonic. Ports that no two different instructions can be on at once are left out.

<!-- table: ports -->

### Write ports of the r registers

Two that meet: the one issued last is written ([the rule](#files-with-one-register-per-port)).

| port or unit | in cycle | used by |
|---|---|---|
| loads, `mova`, slow `alu` results | 1 | `mova` |
| loads, `mova`, slow `alu` results | 2 | `mac`, `msc`, `mul`; `mov` with `.flt2fx`; `mov` with `.fx2flt` |
| loads, `mova`, slow `alu` results | 4 | `inv`, `invsqrt`, `sqrt` |
| loads, `mova`, slow `alu` results | 7 | `lda*`; `mov`, `mov.nb` from `ss` |
| `mv` and `lng` slots | 1 | `add.nc`, `mov`, `movxm` |
| `mv` and `lng` slots | 2 | `mov.d1`, `veqz*`, `vextract*`, `vge*`, `vlt*`; `mov` from `el` or `eh` |
| `mv` and `lng` slots | 3 | `mov.d2` |
| `mv` and `lng` slots | 4 | `mov.d3` |
| `mv` and `lng` slots | 5 | `mov.d4` |
| `mv` and `lng` slots | 6 | `mov.d5` |
| `mv` and `lng` slots | 7 | `mov.d6` |

### Write ports of the address registers

Two that meet: the one issued last is written; of one bundle, one register gets the OR ([the rule](#files-with-one-register-per-port)).

| port or unit | in cycle | used by |
|---|---|---|
| `p` | 1 | `add.nc`, `mov`, `mova`, `movxm` |
| `p` | 7 | `lda`, `lda.2d`, `lda.3d` |
| `m` | 1 | `add.nc`, `mov`, `mova`, `movs`, `movxm` |
| `m` | 7 | `lda`, `lda.2d`, `lda.3d` |
| `dn` | 1 | `add.nc`, `mov`, `mova`, `movs`, `movxm` |
| `dn` | 7 | `lda`, `lda.2d`, `lda.3d` |
| `dj` | 1 | `add.nc`, `mov`, `mova`, `movs`, `movxm` |
| `dj` | 7 | `lda`, `lda.2d`, `lda.3d` |
| `dc` | 1 | `add.nc`, `mov`, `mova`, `movxm` |
| `dc` | 7 | `lda`, `lda.2d`, `lda.3d` |

### Write ports of the sign registers

Two that meet: one register of the pair gets the OR ([the rule](#files-with-one-register-per-port)).

| port or unit | in cycle | used by |
|---|---|---|
| `srsSign0`, `srsSign1` | 1 | `add.nc`, `mov`, `movx`, `movxm` |
| `upsSign0`, `upsSign1` | 1 | `add.nc`, `mov`, `movx`, `movxm` |
| `packSign0`, `packSign1` | 1 | `add.nc`, `mov`, `movx`, `movxm` |
| `unpackSign0`, `unpackSign1` | 1 | `add.nc`, `mov`, `movx`, `movxm` |
| `vaddSign0`, `vaddSign1` | 1 | `add.nc`, `mov`, `movx`, `movxm` |

### Write ports of the vector registers

Two that meet: the one issued last is right, the other gets a part of it or keeps its old value ([the rule](#vector-registers)).

| port or unit | in cycle | used by |
|---|---|---|
| `x`, `lda` and `st` slots | 2 | `vconv.bf16.fp32`, `vfloor.s32.bf16`, `vpack` |
| `x`, `lda` and `st` slots | 4 | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32`, `vsrs*` |
| `x`, `lda` and `st` slots | 7 | `vlda`, `vlda.128`, `vlda.2d`, `vlda.2d.128`, `vlda.3d`, `vlda.3d.128`; `vmov` from `scd` |
| `x`, `lda` and `st` slots | 8 | `vlda.pop*` |
| `el`, `eh`, `lda` and `st` slots | 4 | `vconv.bfp16ebs16*`, `vconv.bfp16ebs8.fp32` |
| `el`, `eh`, `lda` and `st` slots | 7 | `lda`, `lda.2d`, `lda.3d` |
| `el`, `eh`, `lda` and `st` slots | 8 | `vlda.pop.544*`, `vlda.pop.576*`, `vlda.pop.704*` |
| `q`, `lda` and `st` slots | 7 | `lda`, `lda.2d`, `lda.3d` |
| `q`, `lda` and `st` slots | 8 | `vlda.pop.640*`, `vlda.pop.704*` |
| `x`, `ldb` slot | 7 | `vldb`, `vldb.128`, `vldb.2d*`, `vldb.3d*`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*`, `vldb.unpack`, `vunpack` |
| `x`, `ldb` slot | 8 | `vldb.pop*`, `vldb.popx.512` |

### Write port of the accumulators

Two that meet: the one issued last is right, the other gets a part of it or keeps its old value ([the rule](#accumulators)).

| in cycle | used by |
|---|---|
| 2 | `vbcstshfl*`, `vconv.fp32.bf16`, `vmov`, `vmov.bus`, `vmov.zero`, `vshuffle` |
| 3 | `vups*` |
| 7 | `vlda`, `vlda.2d`, `vlda.2d.conv.fp32.bf16`, `vlda.3d`, `vlda.3d.conv.fp32.bf16`, `vlda.conv.fp32.bf16`, `vmov.0`, `vmov.1`, `vmov.2`, `vmov.3`; `vmov` from `scd` |
| 9 | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` |

### Write port of the FIFO registers

Two that meet: the one issued last is right ([the rule](fifos.md#writes)).

| port or unit | in cycle | used by |
|---|---|---|
| data bus of loads and moves | 2 | `vmov`, `vmov.bus`, `vmov.zero` |
| data bus of loads and moves | 7 | `vlda`, `vlda.2d`, `vlda.3d` |
| `lfl0`, `lfl1` | 2 | `vmov`, `vmov.bus`, `vmov.zero` |
| `lfl0`, `lfl1` | 7 | `vlda`, `vlda.2d`, `vlda.3d`, `vlda.fill.512`, `vlda.pop*` |
| `lfh0`, `lfh1` | 2 | `vmov`, `vmov.bus`, `vmov.zero` |
| `lfh0`, `lfh1` | 7 | `vlda`, `vlda.2d`, `vlda.3d`, `vlda.fill.512`, `vlda.pop*` |

### Read bus of the address registers

Two that meet: all get the OR of one register of each file ([the rule](#address-registers-read-as-data)).

| in cycle | used by |
|---|---|
| 1 | `j`, `jl`, `jnzd`, `mov`, `mov.d1`, `mov.d2`, `mov.d3`, `mov.d4`, `mov.d5`, `mov.d6`, `mov.nb.tlast`, `mov.tlast`, `st`, `st.2d`, `st.3d`; `mov`, `mov.nb` to `ms` |

### Read port of the r registers

Two that meet: both get the register of the one issued last, in one bundle that of the `mv` slot ([the rule](#read-ports)).

| in cycle | used by |
|---|---|
| 1 | `add.nc`, `mov.cph*`, `mov.nb.tlast`, `mov.ph*`, `mov.tlast`, `movs`, `st`, `st.2d`, `st.3d`, `st.tm*`; `mov`, `mov.nb` to `ms` |
| 7 | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` |

### Read port of the x registers

Two that meet: lanes and banks ([the rule](#the-x-registers)).

| in cycle | used by |
|---|---|
| 1 | `vconv.bfp16ebs16.ebs8`, `vfloor.s32.bf16`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*`, `vpack`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.pack`, `vst.pack`, `vst.push.512`, `vst.push.544`, `vst.push.544.conv.bfp16ebs16.ebs8`, `vst.push.576`; `vmov` to `mcd` |
| 7 | `vunpack` |

### Read port of the accumulators

Two that meet: the `vec` instruction gets the later one's register ([the rule](#the-accumulators)).

| in cycle | used by |
|---|---|
| 1 | `vexp2`, `vmov`, `vtanh` |
| 4 | `vadd`, `vadd.f`, `vaddmac*`, `vaddmsc*`, `vsub`, `vsub.f` |

### Read port of the FIFO registers

Two that meet: both get the OR, or a pop works on the wrong half ([the rule](fifos.md#reads)).

| port or unit | in cycle | used by |
|---|---|---|
| bus of `vmov` and `vst` | 1 | `vmov`, `vst`, `vst.2d`, `vst.3d` |
| `lfl0`, `lfl1` | 1 | `vmov`, `vst`, `vst.2d`, `vst.3d` |
| `lfl0`, `lfl1` | 7 | `vlda.fill.512`, `vlda.pop*` |
| `lfh0`, `lfh1` | 1 | `vmov`, `vst`, `vst.2d`, `vst.3d` |
| `lfh0`, `lfh1` | 7 | `vlda.fill.512`, `vlda.pop*` |

### Units for conversions

Two that meet: the later one's settings are used for both ([the rule](#conversion-units)).

| port or unit | in cycle | used by |
|---|---|---|
| widening | 1 | `vups*` |
| widening | 7 | `vlda.2d.ups*`, `vlda.3d.ups*`, `vlda.ups*` |
| float to fixed | 1 | `mov` with `.flt2fx` |
| float to fixed | 4 | `inv`, `invsqrt`, `sqrt` with `.flt2fx` |

### Store pipeline

Two that meet: there is one write: the address of the one issued last, the width of the narrowest, and the data of the last one on that width's path; an `st.tm` counts for the address and the word, a `vmov` to `mcd` for the vector. Plain `st` and `vst` are listed at the write port only, since they share a slot with those two ([the rule](memory.md#one-write-in-a-cycle)).

| port or unit | in cycle | used by |
|---|---|---|
| write port of the memory | 5 | `st`, `st.2d`, `st.3d`, `vst`, `vst.128`, `vst.2d`, `vst.2d.128`, `vst.2d.conv.bf16.fp32`, `vst.2d.pack`, `vst.3d`, `vst.3d.128`, `vst.3d.conv.bf16.fp32`, `vst.3d.pack`, `vst.conv.bf16.fp32`, `vst.pack` |
| write port of the memory | 6 | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` |
| write port of the memory | 7 | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` |
| write port of the memory | 8 | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` |
| write port of the memory | 11 | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` |
| address of the write | 5 | `st.tm*` |
| address of the write | 6 | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` |
| address of the write | 7 | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` |
| address of the write | 8 | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` |
| address of the write | 11 | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` |
| vector data of the write | 5 | `vmov` to `mcd` |
| vector data of the write | 6 | `vst.flush.512`, `vst.flush.512.2d`, `vst.flush.512.3d`, `vst.push.512`, `vst.push.544`, `vst.push.576` |
| vector data of the write | 7 | `vst.2d.srs*`, `vst.3d.srs*`, `vst.srs*` |
| vector data of the write | 8 | `vst.flush.512.conv*`, `vst.push.544.conv*`, `vst.push.576.conv.bfp16ebs8.fp32` |
| late address stage | 4 | `vst.2d.srs*`, `vst.3d.srs*`, `vst.flush*`, `vst.push*`, `vst.srs*` |
| late address stage | 8 | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` |
| address of byte and halfword stores | 5 to 8 | `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8` |

### Address unit and load port of the lda slot

Two that meet: `paddxm` and the access use the OR of `sp` and the pointer; a load beside a `vldb.4x` gets the lines of the lookup ([the rule](../instructions/paddxm.md#corner-cases)).

| port or unit | in cycle | used by |
|---|---|---|
| address unit | 1 | `lda*`, `padda*`, `paddxm`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8`, `vlda*` |
| port to the memory | 1 | `lda`, `lda.2d*`, `lda.3d*`, `lda.s16`, `lda.s8`, `lda.u16`, `lda.u8`, `st.2d.s16`, `st.2d.s8`, `st.3d.s16`, `st.3d.s8`, `st.s16`, `st.s8`, `vlda*`, `vldb.4x16*`, `vldb.4x32*`, `vldb.4x64*` |

### Address lines of the tile registers

Two that meet: both use the OR of the two addresses ([the rule](../instructions/lda-tm.md#corner-cases)).

| in cycle | used by |
|---|---|
| 1 | `lda.tm*`, `st.tm*` |

<!-- end table -->

## Write ports

Two results meet when they land in the same cycle: for both, the time of issue plus the [cycle of the result](timing.md#results) is equal. Slow and fast
instructions therefore meet at a distance: a load and a `mova` 6 bundles later, a `mul` and a `mova` 1 bundle later.

This section is about results in **different** registers that share a port. Of two instructions in different bundles, **the one issued last is right**. The
earlier one's register keeps its old value or receives a part of the later one's data, depending on the register numbers. Results of one bundle can meet
only in the files `p`, `m`, `dn`, `dj`, `dc` and in the sign registers. There, one register gets the OR of both.

| registers | ports | two results on one port in one cycle |
|---|---|---|
| `r`, `l` | one port for loads, `lda.tm`, stream reads, `mova` and the `alu` results of cycles 2 and 4 (`mul`, `mac`, `msc`, `mov .flt2fx`, `mov .fx2flt`, `inv`, `sqrt`, `invsqrt`). A second for the results of the `mv` and `lng` slots whose destination the encoding names. Every other result has a port of its own: `alu` results of cycle 1, and results with a fixed register | [one register is written](#files-with-one-register-per-port) |
| `p`, `m`, `dn`, `dj`, `dc` | one per file for loads, `mov`, `movxm`, `mova`, and for `m`, `dn`, `dj` also `movs`. Pointer steps and counter steps have their own, and so has `movs` for `p` and `dc` | [one register is written](#files-with-one-register-per-port) |
| sign registers | one per pair: `srsSign0/1`, `upsSign0/1`, `packSign0/1`, `unpackSign0/1`, `vaddSign0/1` | [one register is written](#files-with-one-register-per-port) |
| other control registers | none shared | both results are written |
| `x`, `w`, `y` | one for the `lda` and `st` slots, one for the `ldb` slot, and one for the `mv` slot | [lanes and banks](#vector-registers) |
| `el`, `eh`, `ex`, `ey`, `q` | the same, with lanes and banks of their own | [lanes and banks](#vector-registers); the `x`, `e` and `q` parts never disturb each other |
| `bm`, `cm`, `dm` | one for the `lda` and `mv` slots; the `vec` slot has its own | [lanes and banks](#accumulators) |
| `lfl`, `lfh`, `lfe`, `sfl`, `sfh` | one for all slots but `ldb`; the `ldb` slot's results in `lfl` and `lfh` have their own | [one data bus and five banks](fifos.md#writes) |

### Files with one register per port

For `r`, `l`, `p`, `m`, `dn`, `dj`, `dc` and the sign registers:

- Of two results from different bundles, the one issued last is written. The other register keeps its old value.
- Two or three results of **one bundle** that meet on a port of `p`, `m`, `dn`, `dj`, `dc` or of a sign pair give their bitwise OR to one register:
  that of the `mv` or `lng` slot, else that of the `st` slot, else that of the `lda` or `alu` slot. The other destination registers keep their old
  values, so every one of these instructions can end up wrong.

Some cases that come up in hand-written code:

- `mov`, `add.nc`, `vextract`, `vlt`, `vge`, `veqz`, `movxm` and `mov.dN` with an `r` destination share the port of the `mv` and `lng` slots.
- So a `mov.dN` loses its value if a later instruction of these slots, another `mov.dM` included, writes any `r` register in the same cycle. The destination
  of the `mov.dN` keeps its old content.

### Vector registers

A write port of the `x` registers has two data lanes of 32 bytes and four banks: the lower halves of the even registers, the lower halves of the odd
ones, the upper halves of the even ones and the upper halves of the odd ones. `x0` uses the two even banks, `x1` the two odd ones, and `wl0` is in the lower
even bank.

- An `x` result drives both lanes: its lower half lane 0, its upper half lane 1. A `w` result drives lane 0 only.
- If two instructions drive one lane, it carries the data of the one issued last.
- Each bank keeps the register address of the last instruction that writes it, and takes what is on its lane at the end.
- The lower banks take lane 0. The upper banks take lane 1, or lane 0 if the last instruction that writes one of them has a `w` result.

From this follows:

- the later instruction's result always lands right;
- an earlier register that shares no bank with the later one gets a part of the later result. A `vlda x0` that meets a `vsrs x3` three bundles later:
  the banks differ, so `x0` receives the value of `x3`;
- an earlier register in the same banks keeps its old value: with `vsrs x2` in place of `vsrs x3`, `x0` keeps its old value;
- a `y` result writes all four banks, so every earlier register that meets it keeps its old value.

![Two results on the write port of the x registers. A vlda x0 and a vsrs x3 three bundles later: the even banks hold the address of x0, the odd ones that of x3, and all four take the data of the vsrs, so x3 is right and x0 gets the value of x3. With vsrs x2 instead, the even banks hold the address of x2 and the odd ones are idle, so x2 is right and x0 keeps its old value.](../figures/hazards-vector-port.svg)

The `el` and `eh` parts have lanes and banks of their own with the same rules, and so have the `q` registers. An `ex`, `ey`, `qx`, `qy`, `qex` or `qey` result
follows the rules of each part that it has.

### Accumulators

The accumulator port has four data lanes of 64 bytes and four banks, the quarters `ll`, `lh`, `hl`, `hh`. A `bm` result drives lane 0, a `cm` result
lanes 0 and 1, a `dm` result all four. As for the vector registers, each bank keeps the address of the last instruction that writes it.

- The `ll` and `hl` banks take lane 0.
- The `lh` and `hh` banks take lane 1, or lane 0 if the last instruction that writes one of them has a `bm` result.
- The `h` half of a `dm` result takes lanes 2 and 3 instead: `hl` lane 2, `hh` lane 3.

### FIFO registers

The FIFO registers have five banks on one data bus. A load or a move into one of them can replace the data of another, or take a bank from a fill or pop:
see [the FIFO registers' ports](fifos.md#writes).

## Two results for one register

When two results land in the **same** register in the same cycle, other rules apply. Of two results that come over **one port**, that of the instruction
issued last stays. Results of **different ports** are ORed with each other, but in some files one port has priority: its result stays, and the others are lost.
So a later instruction can lose its result.

| registers | the port with priority | the others, ORed with each other |
|---|---|---|
| `r` | the port of loads, `lda.tm`, stream reads, `mova`, `mul`, `mac`, `msc`, `inv`, `sqrt`, `invsqrt` and the scalar conversions | the other results of the `alu` slot; the port of the `mv` and `lng` slots; each result with a fixed register (`cmp` results of vector compares, `r31` of `divs`, `r24` .. `r26` of the FIFO instructions) |
| `x`, `w`, `y`, `ex`, `q` and their parts | the `lda` slot, and the `st` slot (`vsrs`, `vpack`, `vconv`, `vfloor`) | the `ldb` slot; the `mv` slot |
| `bm`, `cm`, `dm` | loads and the `mv` slot | the `vec` slot |
| `p`, `dc` | none | loads, `mova`, `mov`, `movxm` (one port: of different bundles the later one stays; of one bundle they are ORed); every pointer or counter step; `movs` |
| `m`, `dn`, `dj` | none | one port for all: two results of one bundle are ORed |
| `lfl0` / `lfh0`, `lfl1` / `lfh1` | the `lda` slot | the `ldb` slot |
| `lfe` | none | one port: the one issued last stays; two of one bundle are ORed |
| `sfl`, `sfh` | none | one port: a push or flush that is issued later than a load stays |
| control registers | none | a `movx` and a `mov` of one bundle |
| status registers, sticky or not | a `mov`, `movxm` or `add.nc` | [what the unit reports in that cycle is lost](timing.md#a-move-and-a-status-in-one-cycle) |
| `srCarry` | the arithmetic instruction: to the `alu` slot this register is an operand, not a status | a `mov` in its bundle is lost |
| the two registers of a sign pair | none | one port per pair: two moves of one bundle are ORed [into one of the two registers](#files-with-one-register-per-port) |

### The `r` registers

The results have fixed ranks, whatever the program order of the two instructions:

    mova  >  mul, mac, msc, mov .flt2fx, mov .fx2flt  >  inv, sqrt, invsqrt  >  loads, lda.tm, stream reads  >  the other alu, mv and lng results

The first four groups share one port. Among them, the rank is the order of issue: their results are of cycles 1, 2, 4 and 7, so of two that land together
the faster one was issued later. The results of the last group rank equally and are ORed.

- A later instruction can lose: `mul r8` followed by `add r8` in the next bundle leaves the product in `r8`. The `add` still writes its `srCarry`.
- An `alu` result of cycle 1 and a result of the `mv` slot are ORed, for example `add` with `mov` in one bundle, or `vextract` and an `add` in the next
  bundle. The quotient word of `divs` is one more input of this OR, so `divs` with `d0 = r31` leaves the OR of the remainder and the quotient word.
- Two results of the `mv` and `lng` slots share a port: of `vextract` followed by `mov`, `add.nc` or `movxm`, the later one stays.
- A load or a stream word beats a `mov` into the same register issued 6 bundles behind the load or the stream read: they land in one cycle.
- The OR can be used: `or r0, r1, r2 | mov r0, r3` in one bundle leaves the OR of three registers in `r0`.
- These ranks are for one register. A product and a sum that land in different registers in one cycle do not disturb each other, and results in
  different registers on one port follow the [rules above](#write-ports).

### Pointer and address registers

In a `p` or `dc` register, a step of the pointer or counter is ORed with anything else that lands with it, a load included, and so is the result of a `movs`.
A load that meets a later `mov`, `movxm` or `mova` is lost.

The `r31++` of a cascade instruction is a result like others. A `mov` into `r31` that lands in the same cycle leaves the bitwise OR of both values: that is
a `mov` 4 bundles behind a [`vmov` from `scd`](../instructions/vmov-scd-acc.md), or 1 bundle behind a
[cascade accumulator instruction](../instructions/vaddmac-cascade.md).

## Read ports

Two readers meet on a read port when [their operand cycles](timing.md#late-operands) fall together. One or all of them get data of another one's register.

| port | who shares it | what the readers get |
|---|---|---|
| `p`, `m`, `dn`, `dj`, `dc`, `sp` read as data | `mov` and `mov.dN`, the data of a scalar `st`, stream writes, the targets of `j p`, `jl p`, `jnzd` of one bundle | [the OR of one register per file](#address-registers-read-as-data) |
| `r`, second port | the second source of `add.nc` (cycle 1); the `r` operand of an instruction of the `st` slot: the data of `st`, `st.tm`, `movs` and the stream writes, the `id` of `mov.ph` and `mov.cph` (cycle 1); the data of `st.s8` and `st.s16` (cycle 7) | the register of the instruction issued last; in one bundle that of the `mv` slot |
| `x` | the data of the `st` slot (cycle 1), the index of `vldb.4x` (cycle 1), the source of `vunpack` (cycle 7) | [lanes and banks](#the-x-registers) |
| accumulators | `acc2` of the `vec` slot (cycle 4), and the source of an instruction of the `mv` slot that reads a `bm` or `cm` register (cycle 1, so 3 bundles later) | [the `vec` instruction gets the later register](#the-accumulators) |
| FIFO registers | `vmov` and `vst` of one bundle; a `vlda.pop` or `vlda.fill` and a `vmov` or `vst` 6 bundles later | [see FIFOs](fifos.md#reads) |

What a port gives is what the instruction works with, and what it passes on: the [vector read bus](../instructions/vmov.md#the-vector-read-bus) keeps the OR that a
conflict has put on it.

Two readers of one register do not disturb each other: `st dj1` beside a `mov` from `dj1` is right, beside a `mov` from `dj2` it is not. An operand that comes
over a [bypass](timing.md#forwarding) does not use a register read port, so nothing on that port disturbs it.

### Address registers read as data

All readers of one bundle get the value of one shared bus: the bitwise OR of one register of each file that they name. `mov r0, p1` beside `st m2, [..]`
gives both instructions `p1 | m2`. If two of them name registers of one file, only one is read: that of the `mov`, else that of the jump, else that of the
`st` slot. So `mov r0, dj2` beside `st dj1, [..]` stores `dj2`.

A register jump in such a bundle goes to the value of the bus. A `j p` must therefore not share a bundle with a `mov`, `st` or stream write of an address
register, unless that register is the jump's own pointer ([control flow](control-flow.md#a-register-jump-beside-a-move-or-a-store)). A pointer that is used
as an address is not affected, and `ret`, `movs` and the address of `mov.cph` do not use the bus.

### The `x` registers

The port has a lane for the lower banks and one for the upper banks, with the banks of the [write port](#vector-registers). Lane 0 carries the OR of the
lower banks that are read, lane 1 the OR of the upper ones.

A `vst` of an `x` or `w` register beside a `vldb.4x` in one bundle leaves both right only if the index is the stored `w` register or the lower half of
the stored `x` register. Otherwise:

- each bank gives the store's register if the store reads that bank, else the index's;
- so if the stored register and a `wl` index are both even or both odd, both instructions read the stored register: the store is right and the lookup takes
  its addresses from it. With one even and one odd, both read the OR of the two in the halves that the index has a part in;
- if one of the two reads a `wh` register, the upper banks are on lane 0 too. A `vst x2` beside a lookup with index `wh4`, or even `wh2`, stores
  `wl2 | wh2` in its lower half, and the lookup takes its addresses from `wl2 | wh2`; the upper half of the store is right;
- when the store's register is a `y` register, the odd banks have lanes 2 and 3 to themselves.

A `vunpack` issued 6 bundles before a `vldb.4x` or an instruction of the `st` slot that reads an `x` or `w` register reads its source in the same cycle. It
gets what the later bundle puts on the lanes in place of its own source. The upper half of its source stays right if no upper bank is read.

### The accumulators

The instructions of the `vec` slot with two accumulators (`vadd`, `vsub`, `vaddmac`, `vaddmsc`, integer and floating point) read `acc2` in cycle 4. A `vmov`,
`vexp2` or `vtanh` that reads a `bm` or `cm` register 3 bundles later uses the port in the same cycle. The later instruction reads the right value. The `vec`
instruction gets the later one's register in place of these quarters of its `acc2`:

- `ll`: always. It gets the later register, or its first quarter if that is a `cm` register;
- `lh`: if the later one reads an `lh` or `hh` quarter, or a `cm` register. It gets that quarter, or the second quarter of the `cm` register;
- `hl`: if the later one reads an `hl` quarter, alone or in a `cmh` register;
- `hh`: likewise for an `hh` quarter.

[`vadd`](../instructions/vadd-acc.md#timing) has examples.

The forms that take [the cascade](../instructions/vadd-cascade.md) in place of `acc2` do not read it and are safe behind the same `vmov`.

## Conversion units

| unit | the pair | what they get |
|---|---|---|
| widening (`ups`) | a `vlda.ups`, and a `vups` 6 bundles later | The factor, shift and sign are the `vups`'. The input's lower half is the `vups`' too, and so is the upper half if the `vups` source has 64 bytes; else it is the load's. The load's register takes the unit's outputs at its usual places: a `2x` load the first output of each half, a `4x` load both; if the `vups` is a `2x`, the second output of a half is 0. The `vups` result is right. `srUPS_of` shows the `vups`' overflow only; when a `4x` load of 32 bytes meets a `2x` `vups` of 64 bytes, only that of the `vups`' lower half |
| float to fixed | one of the six `.flt2fx` forms of `inv`, `sqrt` and `invsqrt` (with or without `.fx2flt`), and a `mov .flt2fx` 3 bundles later | The converter serves the `mov` in its cycle 1 and the other form in its cycle 4. Both destinations get the `mov`'s number, and the earlier instruction's flags in `srFPCnvFl2Fx` are not raised |

llvm-aie's instruction tables keep both kinds of pairs apart.

## Stores and loads

The store path and the load ports are shared too. The details are with the memory:

- [Stores that meet in the store pipeline](memory.md#stores-that-meet-in-the-store-pipeline) destroy each other whatever their addresses, among them
  [byte and halfword stores](memory.md#byte-and-halfword-stores), whose address waits in a register that all of them share. An integer `vst.srs` and a
  `vst.push` or `vst.flush` one bundle later always collide, and so do an `st.s8` or `st.s16` and a `vst.push.conv` or `vst.flush.conv` 4 bundles later.
- A load of the `lda` slot in the bundle of a `vldb.4x` gets the lines that the [lookup](memory.md#table-lookups) reads.

## Other pairs that disturb each other

| pair | where |
|---|---|
| two lock instructions on the locks of one tile less than 4 bundles apart | [locks](locks.md#two-lock-instructions-close-together) |
| a `rel` that wakes a core or a DMA, and a store that is issued too close before it or behind it | [locks](locks.md#a-release-and-the-stores-around-it) |
| `vmov` from `scd` and a cascade accumulator instruction close together take the same word, or the words in swapped order | [streams](streams.md#one-cascade-word-for-two-instructions) |
| `paddxm` and an instruction of the `lda` slot that has a pointer, in one bundle: one address unit for both | [paddxm](../instructions/paddxm.md#corner-cases) |
| a `jl` in delay slot 1 or 2 of a taken jump writes a wrong `lr` | [control flow](control-flow.md#a-jump-in-a-delay-slot) |

## Where llvm-aie keeps apart what need not be

llvm-aie's instruction tables name every register that an instruction accesses. Ports and units they describe as resources that an instruction reserves in
some of its cycles, and some of these reservations forbid more than the hardware needs. For the pairs of this table, every choice of registers was run and
none conflicts:

| unit | pairs without a conflict | register choices run |
|---|---|---|
| `L_RM_PORT` | two readers of `r` registers in one bundle, when one of them reads a fixed register (`divs`, `sel`, the FIFO stores) | 14,921 |
| `L_WM_PORT`, the part with a flag | a `mv`-slot write of an `r` register, that of a `mov.dN` included, landing with a fixed-register result (`r16` or `r17:r16` of `vmax_lt`, `vmin_ge`, `vsub_lt`, `vsub_ge`, `vmaxdiff_lt`, `vabs_gtz`, `vneg_gtz`, `vbneg_ltz`; `r31` of `divs`; `r26` of `vst.push` and `vst.flush`) | 17,184 |
| `CRRND_RS` | `vconv.bfp16ebs8.fp32`, `vconv.bfp16ebs16.fp32`, `vconv.bfp16ebs16.ebs8` or `vst.push.544.conv.bfp16ebs16.ebs8`, and one bundle later `vsrs`, `vconv.bf16.fp32`, `vst.srs` or `vst.conv.bf16` | 1,408 |
| `QEY_WA_L0_PORT` | results of the `lda` and `st` slots that land together in different parts of the vector registers: a load of `el`, `eh` or `q` with an `x` or `w` result of the `st` slot (`vsrs`, `vpack`, `vfloor`, `vconv.bf16.fp32`), a load of `q` with an `ex` result (`vconv.bfp16*`), a `vlda.pop` with a load of `el`, `eh` or `q` that writes no part of the kind that the pop writes | 1,728 |
| `QEY_RS_L0_PORT` | `vunpack`, and 6 bundles later a store of `el`, `eh` or `q` | 192 |

The reservations may be dropped for these pairs only. Whether a pair conflicts follows from [the ports](#who-uses-which-port), not from the unit:

- `QEY_WA_L0_PORT` and `QEY_RS_L0_PORT` stand for real conflicts elsewhere: `vsrs.4x` or `vconv.bfp16*` followed 2 cycles later by `vpack` or
  `vconv.bf16.fp32`; `lda el` or `lda eh` followed 3 cycles later by `vconv.bfp16*`; `vunpack` followed 6 cycles later by `vpack`.
- `L_WM_PORT` is real between instructions with an `r` destination in the encoding in the `mv` or `lng` slot (`mov`, `add.nc`, `vextract`, `vlt`,
  `vge`, `veqz`, `movxm`, `mov.dN`): they share one write port.
- The fixed-register results need no distance: in a loop of comparisons, a `vmax_lt` and a scalar `mov`, `add.nc` or `vextract` may land in
  the same cycle.

The accumulator instructions that take the cascade are reserved too widely as well. Their reservation of `L_RM_PORT` in
cycle 2 keeps reads of `r` registers out of the next bundle, but there is no conflict: `r31` has read and write ports of its own here. The reservation of
`L_WM_PORT` in cycle 2 by their `r31++` forms is needed only against another write of `r31`
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

Two real conflicts have no unit in llvm-aie: the [shared bus of the address registers](#address-registers-read-as-data) with registers of different
files, and the [read port of the FIFO registers](fifos.md#reads).
