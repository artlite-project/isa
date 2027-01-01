---
title: Instruction timing
summary: "When an instruction reads its operands and writes its results, which results are forwarded, when control and status registers act, and what a stall stops."
---

The pipeline is exposed. No instruction waits for the result of an earlier one. The program, or its compiler, has to place every reader far enough
behind its writer. The cycle of every operand is in the operand table of the instruction's page. This page has the rules behind those numbers and what
several instructions share. Where llvm-aie's instruction tables have other cycles is on
[differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware).

## The rule

The issue cycle of an instruction is its cycle 1. For an instruction issued at time `t`:

- an operand of cycle `u` is read at time `t + u - 1`;
- a result of cycle `c` is there for reads from time `t + c` on.

The *latency* from a result of cycle `c` to an operand of cycle `u` is `c - u + 1`. It is the number of bundles from the writer to the first reader that
sees the new value. Time counts issued bundles: a [stall](#stalls) stretches the time between two bundles, and no distance counted in bundles changes.

A read that comes before the result has landed gets the old value. This is not an error and not a stall. A schedule can rely on it: for a few cycles, a
register holds the old value for early readers while the new one is on its way.

    mul r0, r1, r2        # issued at t: r0 is a result of cycle 2
    add r3, r0, r4        # t + 1: reads the old r0
    add r5, r0, r4        # t + 2: reads the product

The result of a load is one of cycle 7, so a reader has to stand 7 bundles behind it:

![A load of r0 issued in cycle 1 uses the memory in cycle 5 and gives its result in cycle 7. r0 holds the old value up to cycle 7 and the new one from cycle 8 on: an add 6 bundles behind the load reads the old value, one 7 bundles behind it the new one.](../figures/timing-latency.svg)

An operand's cycle does not depend on which register it names. If one register is two operands of an instruction, the instruction can read it in two
different cycles:

- `msc r1, r1, r1, r2` reads its accumulator in cycle 2 and its factors in cycle 1. When a result lands in `r1` between the two, the instruction sees
  the old and the new value of one register.
- [`vldb.fillx` and `vldb.popx`](../instructions/vldb-fillx.md) read `r30` twice: the mask in cycle 1 and the step in cycle 7.
- A [cascade accumulator instruction](../instructions/vaddmac-cascade.md) can take `r31` as its configuration (cycle 1) and as its cascade index
  (cycle 2).

Two instructions with independent registers can still disturb each other in a port or a unit that they share: see [hazards](hazards.md).

## Results

Most operands are read in cycle 1. For them, the cycle of a result is also its latency.

| result in cycle | instructions |
|---|---|
| 1 | scalar arithmetic, logic, shifts, comparisons, `sel`, `divs`; moves and constants into scalar, address and control registers; pointers, counters and the FIFO instructions' position registers (`r24` .. `r26`) |
| 2 | `mul`, `mac`, `msc`, `mov .flt2fx`, `mov .fx2flt`; `mov` from or into `el` and `eh`; vector operations of the `mv` slot (add, compare, shuffle, shift, broadcast, insert, extract, `vmov`, `vexp2`, `vtanh`, `vconv.fp32.bf16`); `vpack`, `vconv.bf16.fp32`, `vfloor`; the FIFO register of `vst.push` and `vst.flush`; the `r31++` of a cascade accumulator instruction |
| 3 | `vups` |
| 4 | `inv`, `sqrt`, `invsqrt`, `vsrs`, the block floating point conversions `vconv.bfp16*`; `lr` of `jl`; the FIFO register of `vst.push` and `vst.flush` with a conversion |
| 5 | the `r31++` of a cascade receive with `vmov` |
| 6 | the accumulator results of the `vec` slot: multiplications, multiply-accumulates, accumulator additions, `vclr`, `vmov.d` |
| 7 | loads of the `lda` and `ldb` slots, `lda.tm`, `vldb.4x`, `vlda.conv`, `vldb.unpack`, `vunpack`, stream reads, a cascade receive with `vmov`; the FIFO register of fills and pops |
| 8 | the data of `vlda.pop`, `vldb.pop` and `vldb.popx` |
| 9 | `vlda.ups` |
| N + 1 | [`mov.dN`](../instructions/mov-delayed.md), N = 1 .. 6 |

The flags in status registers have [a table of their own](#when-a-status-flag-is-written). A new value of `sp` is available in the next bundle, whichever
instruction wrote it. A load from a neighbour tile's memory is as fast as one from the own memory ([memory](memory.md#the-four-data-memories)).

## Late operands

Every operand that is not in this table is read in cycle 1. Control registers that an instruction reads without naming them have
[a table of their own](#when-a-control-register-is-read). Instructions that are issued behind the reader can still change a late operand: a `mov` into a
scalar register, a result of cycle 1, changes an operand of cycle `u` if it is issued up to `u - 2` bundles behind the instruction.

| operand | read in cycle |
|---|---|
| the accumulator of `mac` and `msc` | 2 |
| `r31` as cascade index and `crSCDEn` of a cascade accumulator instruction (`vadd`, `vsub`, `vaddmac`, `vaddmsc` with `scd`) | 2 |
| the FIFO register that `vst.push` and `vst.flush` read and write | 2; with a conversion 4 |
| the accumulator inputs `acc1`, `acc2` of the `vec` slot | 4 |
| the shift `s3` of the `.flt2fx` forms of `inv`, `sqrt`, `invsqrt` | 4 |
| `r31` and `crSCDEn` of `vmov` from `scd` | 5 |
| the source of `st.s8` and `st.s16` | 7 |
| the shift of `vlda.ups` | 7 |
| the source of `vunpack` | 7 |
| the step `r30` of `vldb.fillx` and `vldb.popx` | 7 |
| the FIFO registers that fills and pops read and write | 7 |

From this follows, for example:

- `mac` and `msc` see a `mov` to their accumulator in their own bundle. All other sources of the integer arithmetic, `srCarry` included, are
  read in cycle 1.
- The source of an `st.s8` or `st.s16` can still be written up to 5 bundles behind the store. All other scalar stores read their source in cycle 1.
- A `mov` to `r31` or `crSCDEn` up to 3 bundles behind a `vmov` from `scd` changes what the `vmov` does, also whether it waits. One 4 bundles behind it
  does not.
- A cascade accumulator instruction reads its configuration in cycle 1, its index and `crSCDEn` in cycle 2, and `acc1` in cycle 4. Its result is one of
  cycle 6, and the flags in `srFPFlags` are one of cycle 7.

## Forwarding

Two bypass networks give a result to its readers one cycle earlier. Each works only between its own instructions. The operand tables of the instruction
pages mark the results and the operands that are on one as *MV network* and *VEC network*; the bypass works if both sides have the same mark.

| network | results | readers | latency |
|---|---|---|---|
| MV | vector results that an instruction of the `mv` slot writes into a vector register (`x`, `w`, `el`, `eh`, `ex`, `q`, `qx`, `qex`): add, compare, shuffle, shift, broadcast, insert, `vmov`, `mov` into `el` or `eh`, and others | the vector-register sources of `mv`-slot instructions | 1 instead of 2 |
| VEC | accumulators written by the *integer* instructions of the `vec` slot (`vmul`, `vnegmul`, `vmac`, `vmsc`, `vaddmac`, `vaddmsc`, `vadd`, `vsub`, `vneg`, `vclr`, `vmov.d`) | `acc1` and `acc2` of every `vec`-slot instruction, integer or float | 2 instead of 3 |

- The MV network includes `vmov` on `q`, `qx` and `qex` registers and between `w` and `q`, which
  [llvm-aie does not have](../differences.md#llvm-aie-what-the-machine-description-misses).
- Not on the MV network are results in accumulator, FIFO and general registers, and the sources of `vups` and `vextbcstshfl`.
- **A floating-point result of the `vec` slot has no bypass.** It takes 3 cycles to any accumulator input, whatever instruction reads it: `vmac.f`
  after `vmac.f` on one accumulator needs 3 cycles, where integer `vmac` after `vmac` needs 2. This holds for every pair of a writer and a reader.
- A forwarded operand does not come through a register read port, so another instruction on that port does not disturb it
  ([hazards](hazards.md#read-ports)).

![A vmul issued in cycle 1 gives dm0 in cycle 6. A vmac issued 2 bundles behind it reads its accumulator in its cycle 4, which is that cycle 6, and gets the new value from the VEC network. A vst does not use the network: 5 bundles behind the vmul it still stores the old value, 6 bundles behind the new one.](../figures/timing-forwarding.svg)

The most used latencies, for readers whose operand is one of cycle 1 unless the table names a late one:

| from | to | latency |
|---|---|---|
| a vector result of the `mv` slot | a vector source of the `mv` slot | 1 |
| the same | any other instruction | 2 |
| an integer result of the `vec` slot | `acc1`, `acc2` | 2 |
| a floating-point result of the `vec` slot | `acc1`, `acc2` | 3 |
| any accumulator result of the `vec` slot | `vsrs`, `vmov`, a store | 6 |
| `mac`, `msc` | the accumulator of the next `mac`, `msc` | 1 |
| `mul`, `mac`, `msc` | any other instruction | 2 |
| a load | any instruction | 7 |
| the data of a pop | any instruction | 8 |

The latencies of the integer multiply-accumulate instructions do not depend on the configuration word.

## Memory accesses and fused forms

An instruction that accesses memory uses its bank in a fixed cycle: loads and plain stores in cycle 5, the other stores in cycles 6 to 8, and a byte or
halfword store reads its word in cycle 5 and writes it back in cycle 11. [Memory](memory.md#when-an-access-uses-its-bank) has the table, and
[the order of loads and stores](memory.md#order-of-loads-and-stores) that follows from it.

The fused forms, loads and stores with a conversion built in, give the same values as the conversion and the plain load or store. They differ only in time.
Beside a register and a slot, the fused form saves:

| instruction | cycles saved against the two instructions |
|---|---|
| `vlda.ups` | 1 |
| `vldb.unpack` | 1 |
| `vlda.conv` | 2 |
| `vst.srs`, `vst.pack`, `vst.conv`, the converting pushes | 2 |

The converting loads read their control registers when the data arrives, not when they are issued:
[when a control register is read](#when-a-control-register-is-read).

The [FIFO instructions](fifos.md#timing) follow the rule of all others: pointers and position registers are results of cycle 1, and `srFifo_uf` can be read 2
cycles after any pop.

## Control and status registers

### When a control register is read

A `mov`, `movx`, `movxm` or `mova` writes a control register in its cycle 1. Such a write, issued `k` bundles after an instruction, applies to that
instruction if `k <= u - 2`, where `u` is the cycle in which the instruction reads the register:

- `u = 1`: the write has to be at least one bundle before the instruction;
- `u = 2`: a write in the same bundle still applies;
- `u = 7`: a write up to 5 bundles behind the instruction still applies.

The table has every read of a control register by an instruction that does not name it. A `mov` from a control register reads it in cycle 1.

| register | read in cycle 1 by | read later by |
|---|---|---|
| `crSat` | `vups`, `vsrs`, `vst.srs`, `vpack`, `vst.pack` | `vlda.ups`: 7 |
| `upsSign0`, `upsSign1` | `vups` | `vlda.ups`: 7 |
| `crUPSMode` | | `vups`: 2; `vlda.ups`: 8 |
| `crSRSMode`, `srsSign0`, `srsSign1` | `vsrs`, `vst.srs` | |
| `crPackSize`, `packSign0`, `packSign1` | `vpack`, `vst.pack` | |
| `crUnpackSize`, `unpackSign0`, `unpackSign1` | | `vunpack`, `vldb.unpack`: 7 |
| `vaddSign0`, `vaddSign1` | integer comparisons `vlt` and `vge`, minimum, maximum, `vsub_lt`, `vsub_ge`, `vmaxdiff_lt`, `vabs_gtz`, `vextract` | |
| `crRnd` | `vsrs`, `vst.srs`, `vconv.bf16.fp32`, `vst.conv.bf16` | `vconv.bfp16*`, `vst.push.*.conv`: 2 |
| `crF2FMask` | `vconv.bf16.fp32`, `vst.conv.bf16` | |
| `crF2IMask` | | `vfloor`: 2 |
| `crF2BMask` | | `vconv.bfp16*`, `vst.push.*.conv`: 3 |
| `crFPMask` | | the floating-point instructions of the `vec` slot: 7 |
| `crFPNlfMask` | | `inv`, `sqrt`, `invsqrt`: 4 |
| `crFPCnvFl2FxMask` | `mov .flt2fx` | the `.flt2fx` forms of `inv`, `sqrt`, `invsqrt`: 4 |
| `crFPCnvFx2FlMask` | `mov .fx2flt`, the `.fx2flt` forms of `inv`, `sqrt`, `invsqrt` | |
| `crSCDEn` | | cascade accumulator instructions: 2; `vmov` from `scd`: 5 |
| `crMCDEn` | cascade sends | |

In the table and in the next one, `vlda.ups`, `vst.srs`, `vst.pack` and `vst.conv` stand for their 2D and 3D forms too. `vconv.bfp16*` does not include the
[undocumented](undocumented.md) `vconv.bfp16ebs16.last`, which reads no control register and raises no flag.

For example:

- `crUPSMode` may be written in the bundle of the `vups` that needs it. Every other control register of `vups` has to be written before it.
- `vst.push.*.conv` takes a `movx` to `crRnd` in its own bundle.
- `vlda.ups` follows `crSat`, the sign register or its shift register written up to 5 bundles behind it, and `crUPSMode` written up to 6 bundles
  behind it.
- `vunpack` and `vldb.unpack` read `crUnpackSize` and the sign register in cycle 7, and `vunpack` its source too: instructions issued after them can
  still change them.

`vups` reads its shift register in cycle 1 or 2 ([`instructions.json`](../../../data/aie2p/instructions.json) has 1). No program can tell which: every
instruction that writes an `s` register is in the `mv` or `lng` slot, writes it in cycle 1 and cannot share the bundle of the `vups`.

### When a status flag is written

A flag follows the rule of all results: a `mov` that is issued `c` or more bundles after the instruction reads it.

| status register | written by | in cycle `c` |
|---|---|---|
| `srCarry` | `add`, `adc`, `sub`, `sbc`, `abs`, `jnzd` | 1 |
| `srFPCnvFx2Fl` | `mov .fx2flt`, the `.fx2flt` forms of `inv`, `sqrt`, `invsqrt` | 1 |
| `srFPCnvFl2Fx` | `mov .flt2fx` | 1 |
| | the `.flt2fx` forms of `inv`, `sqrt`, `invsqrt` | 4 |
| `srSparse_of` | sparse multiplications | 2 |
| `srFifo_uf`, `srFifo_of` | pops; pushes and flushes | 2 |
| `srF2FFlags` | `vconv.bf16.fp32`, `vst.conv.bf16` | 2 |
| `srF2IFlags` | `vfloor` | 3 |
| `srF2BFlags` | `vconv.bfp16*`, `vst.push.*.conv` | 3 |
| `srMS0` | stream writes | 3 |
| `srUPS_of` | `vups` | 3 |
| | `vlda.ups` | 9 |
| `srSRS_of` | `vsrs`, `vst.srs` | 4 |
| `srFPNlf` | `inv`, `sqrt`, `invsqrt` | 4 |
| `srFPFlags` | the floating-point instructions of the `vec` slot | 7 |
| `srSS0` | stream reads | 8 |

### A move and a status in one cycle

**A `mov`, `movxm` or `add.nc` that names a status register beats the status that a unit reports there in the same cycle.** It is the one that is `c - 1` bundles behind
the instruction.
This holds for the sticky flags and for the registers that every use of their unit writes anew (`srFifo_of`, `srMS0`, `srSS0`). `srCarry` is the other way round, an
arithmetic instruction beats a `mov` in its bundle: for the `alu` slot this register is an operand like an `r` register.

### Sticky flags

The flags of the arithmetic instructions are sticky: `srSRS_of`, `srUPS_of`, `srSparse_of`, `srFPFlags`, `srFPNlf`, `srF2FFlags`, `srF2IFlags`, `srF2BFlags`,
`srFPCnvFx2Fl` and `srFPCnvFl2Fx`. An instruction ORs its flags into the register in the cycle of the result and never clears one. It does not read the
register when it starts and write it back later. For a `mov` into the register, issued `k` bundles after the instruction, this gives:

| `k` | what the register holds |
|---|---|
| less than `c - 1` | the moved value with the instruction's flags ORed in |
| `c - 1` | the moved value: the two land in one cycle, the `mov` wins and the flags are lost |
| more than `c - 1` | the moved value: it replaces the flags |

A `mov` that is meant to clear the flags of the instruction before it therefore has to be `c - 1` or more bundles behind it. That is 1 bundle for
`vconv.bf16.fp32` (`c` = 2) and 2 bundles for `vfloor` and the block floating point conversions (`c` = 3); for `mov .flt2fx` and `mov .fx2flt` (`c` = 1) the
same bundle is enough. If the `mov` is closer, the flags land after it and stay in the register.

## Stalls

A stall stops the core: no bundle issues while it lasts. It costs clock cycles and changes no distance that is counted in bundles. The fetch unit stops
with the core, so no stall changes which writes of `lc`, `ls` and `le` a [loop](control-flow.md#zero-overhead-loops) sees.

**A core has one way to stand, whatever it waits for.** In every cycle it issues the next bundle if nothing holds it, and else it stands:

- no bundle is issued, no result reaches a register, and no word is [taken from a link](streams.md#when-a-word-goes-and-when-it-comes) before the last cycle of the stall;
- a word that is to go out does not wait for the stall: if its link has room it goes at the end of the cycle of its write or send, else in the first cycle in which there is;
- accesses that have left the core [go on to the memory](#what-goes-on-during-a-stall), unless a bank conflict holds the core: that stops all of them;
- the [cycle counter](../instructions/mov-cntr.md) counts the cycle;
- causes that overlap cost each cycle once: the core stands from the first cycle of the first one to the last cycle of the last one.

From these rules the issue cycle of every bundle follows for any mix of the causes below.

| cause | cycles | remarks |
|---|---|---|
| more than one request at a [memory bank](memory.md#stall-cycles) | the longest queue of a bank - 1 | |
| a [lock instruction](locks.md#timing) | 1, between the third and the fourth bundle after it, also when the lock is free | |
| a [lock](locks.md) that is not granted | until it is | |
| a [stream or cascade](streams.md#waiting) access without a word or without room | until there is one | depending on the instruction, 0 to 5 more bundles issue before the core stops |
| [`lda.tm`](../instructions/lda-tm.md#timing) that meets a register read of the host in the same tile | 1 or 2 | without such a read it never stalls, even at an address that no register answers; `st.tm` never stalls at all |

### What goes on during a stall

An access leaves the core with a bundle and reaches its bank 4 cycles later. A load or a plain store leaves with its own bundle, an access of cycle `c`
with the bundle `c - 5` behind it. The accesses of the last four bundles are therefore always on their way, in a line: one bundle's behind the other's, with
a gap for a bundle that has none. Not every stall stops this line:

| during | register results on their way | accesses on their way to memory |
|---|---|---|
| a bank conflict | stand | stand |
| a lock wait | stand | go on, one bundle's accesses per cycle ([what follows from it](locks.md#what-goes-on-while-a-core-waits-for-a-lock)) |
| a stream or cascade wait | stand: a load that is on its way lands the same number of bundles later | go on, as in a lock wait ([which ones are on their way](streams.md#loads-and-stores-during-a-wait)) |

An access that has not left the core when it stops waits with it. The accesses stay in the order of their bundles, so
[distances between loads and stores](memory.md#order-of-loads-and-stores) count bundles, whatever stalls lie between them.

### A bank conflict during a wait

The accesses that go on can meet at a bank while the core waits. **Cycles in which both hold the core cost it only once:** a conflict that ends before the
wait costs nothing, and one that goes on after it holds the core until the conflict's last cycle. If the accesses reach their bank in cycle `t` and need
`x` more cycles there:

    the next bundle is issued in cycle max(w, t + x)        # w: the cycle in which it would be issued without the conflict

![A mov dst, ss issued in cycle 1 whose word comes at the end of cycle 9, so that the core stands in cycles 7 to 9. In the first case the loads 2 bundles behind it meet at a bank in cycles 7 and 8, the accesses behind them come one cycle later, and the sixth bundle is issued in cycle 10, as without the conflict. In the second case the loads 5 bundles behind it meet in cycles 10 and 11, and the sixth bundle is issued in cycle 11, one cycle later.](../figures/wait-conflict.svg)

* **The conflict stops the line.** The accesses behind it come `x` cycles later, also during the wait, so a second conflict behind the first one can reach
  beyond the end of the wait.
* It concerns the last four bundles that are issued before the core stops: those from 2 to 5 bundles behind a `mov dst, ss`, from the bundle of an `acq` to
  the third behind it, from 3 bundles in front of a `mov ms` to its own.
* A conflict of an earlier bundle holds the core before it stops. The word or the lock that it waits for is then `x` cycles nearer.
* A bank conflict also decides [when a word is taken](streams.md#when-a-word-goes-and-when-it-comes).

The stalls of a lock instruction, of a bank conflict and of a link hide each other in the same way ([lock timing](locks.md#timing)): the stall cycle of a free
lock that falls into a wait for a word costs nothing. The
[core events](events.md#when-a-trace-shows-an-event) show in which cycles the core stood, and [both events](events.md#counting) are active where two stalls
overlap.

## What costs nothing and what limits the rate

- A jump costs its bundle and the five [delay slots](control-flow.md#jumps), taken or not, and nothing more. A
  [zero-overhead loop](control-flow.md#zero-overhead-loops) costs nothing per pass.
- Every instruction can issue in every cycle (memory bank stalls apart), with two exceptions: a byte or halfword store can issue every 4 cycles
  ([st-part](../instructions/st-part.md)), and lock instructions on the locks of one tile every 4 bundles, which take 5 cycles with the stall.
