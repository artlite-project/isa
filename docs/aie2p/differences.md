---
title: Differences from other sources
summary: "Where llvm-aie, the AIE API, AMD's manuals, the register headers and public instruction lists say something else than the hardware does."
---

Each entry says what a source has, what the hardware does, and which page has the facts. The lists hold the differences that the measurements showed.
They are not a complete audit of any source.

## Sources and versions

| source | what it is | version compared |
|---|---|---|
| llvm-aie (Peano) | the LLVM compiler for these cores: instruction tables (TableGen), assembler, headers, builtins | commit `a4c2bbf4fdaff89a184e392cc5132ce492a3235c` (wheel 23.0.0.2026122301) |
| AIE API | AMD's C++ library of `aie::` functions | `Xilinx/aie_api`, commit `4b0abcc41499082de953a112d0ab4a389ee303b3` |
| AM020, AM025 | architecture manual and register reference of AIE-ML, the generation before this core | 1.5, 1.2 |
| AM027, AM029 | architecture manual and register reference of AIE-ML v2, the generation after | 1.1, 1.1 |
| UG1079 | AI Engine Kernel and Graph Programming Guide | 2025.2 |
| aie-rt | AMD's driver library, with the register header `xaie2pgbl_params.h` | commit `8849e208bdcc533b20a0ed3f95c1ce961dee9c3a` |
| aie-codegen | a later version of the same register header | commit `95342426953e6bb3b4e5ae8cb1aa5018cf78ae51` |

## llvm-aie: what the machine description misses

The instruction tables of llvm-aie are a good base. They declare every register access, and one operand cycle differs from the hardware
(`srFifo_uf`, in the [next section](#llvm-aie-where-it-is-stricter-than-the-hardware)). The delay that llvm-aie keeps after an acquire is right.
Of the measured collisions of register ports and conversion units, the tables forbid all but two: the first two rows below.
[Coverage](coverage.md#agreement-with-llvm-aies-tables) lists where the tables and the hardware were found to agree.

Code that is scheduled by the tables alone can compute wrong values in the first two rows. The third and the last row change only the time.

| llvm-aie has | the hardware | page |
|---|---|---|
| no unit for the bus that reads `p`, `m`, `dn`, `dj`, `dc` and `sp` registers as data. A `mov`, a scalar `st`, a stream write and a register jump of one bundle may name registers of different files, and the assembler accepts such bundles | All these readers of the bundle get one value, the bitwise OR of one register per file: the moved value, the stored or sent word and the jump target. A register jump may share a bundle with such a reader only if that one reads the jump's own pointer | [hazards](core/hazards.md#address-registers-read-as-data), [control flow](core/control-flow.md#a-register-jump-beside-a-move-or-a-store), [`j`](instructions/j.md#corner-cases) |
| no unit for the read port of the FIFO registers (`sfl`, `sfh`, `lfl`, `lfh`, `lfe`) | A `vmov` from one of them and a plain `vst` of another in one bundle both get the OR of the two registers, or both the register of the `vmov` if the two are the same half of `lf0` and `lf1`. This concerns 42 pairs of definitions. Peano does not form such bundles today, although nothing in the tables forbids them. A `vmov` or `vst` of a half of the other stream's FIFO, 6 bundles after a `vlda.pop` or `vlda.fill`, corrupts that pop or fill | [FIFOs](core/fifos.md#reads), [`vmov`](instructions/vmov.md#timing), [`vst`](instructions/vst.md#corner-cases) |
| no cost for a lock instruction beyond its bundle | The core stalls one cycle for each lock instruction, between the third and the fourth bundle after it, also when the lock is free | [locks](core/locks.md#timing), [`acq`](instructions/acq.md#timing), [`rel`](instructions/rel.md#timing) |
| no operand for the cascade link; only `hasSideEffects` orders the receives | A receive by an accumulator instruction has to stay 4 bundles behind a `vmov` receive to get the word after it. Peano's scheduler would leave 1. This cannot happen as long as Peano emits no receive by an accumulator instruction | [streams](core/streams.md#one-cascade-word-for-two-instructions) |
| no forwarding for `vmov` of `q`, `qx` and `qex` registers, or between `w` and `q` | The forwarding of the `mv` slot covers these moves too, so their latency to another `mv`-slot instruction is 1, not 2 | [timing](core/timing.md#forwarding), [`vmov`](instructions/vmov.md#timing) |

The tables also say nothing about these things, which a simulator needs:

- where a core waits: for streams and the cascade they give operand cycles only ([streams](core/streams.md#where-the-core-stops)),
- which value results when two instructions collide ([hazards](core/hazards.md)),
- the memory banks ([memory](core/memory.md#banks-and-stalls)),
- which locks disturb each other: they treat all alike ([locks](core/locks.md#two-lock-instructions-close-together)),
- 21 instruction forms that execute ([below](#other-instruction-lists-and-emulators)).

## llvm-aie: where it is stricter than the hardware

These entries cost cycles or freedom in a schedule. Code that follows the tables is right.

| llvm-aie has | the hardware | page |
|---|---|---|
| `srFifo_uf` ready 3 cycles after a pop, in the 40 definitions of `vlda.pop` and `vldb.pop` | It can be read after 2 cycles. This is the only operand cycle that differs, and a simulator has to use 2 | [`vld.pop`](instructions/vld-pop.md#timing), [FIFOs](core/fifos.md#flags-and-events) |
| `vldb.popx` writes `srFifo_uf` | It never writes it | [`vldb.fillx`](instructions/vldb-fillx.md#corner-cases) |
| `vextract.32` and `.64` read `vaddSign0` or `vaddSign1` | Their result does not depend on them. For the 8- and 16-bit forms the tables are right | [`vextract`](instructions/vextract.md#notes) |
| `vst.flush.512.conv [p2, sf, r26]` writes `p2` | `p2` does not change: the output is a false dependence | [converting pushes](instructions/vst-push-conv.md#notes) |
| 7 bundles of 16 bytes between a loop's set-up and its end (`getZOLSupport`) | In code of 16-byte bundles, the 16-byte window of `le` has to lie 96 bytes after the window of the instruction that writes the loop register, and 80 bytes if the bundle after that one ends in the same window. The set-up can be one or two bundles closer | [control flow](core/control-flow.md#zero-overhead-loops), [loops](instructions/loops.md#timing) |
| 4 cycles between any two lock instructions of a core (`LCKREQ`) | Only two locks of one memory module need the distance. A lock of the own tile and one of a neighbour need none, and then cost one stall cycle together instead of two | [locks](core/locks.md#two-lock-instructions-close-together) |
| every load, every store of the `st` slot and every further byte or halfword store 7 cycles away from an `st.s8` or `st.s16` (`IsPartWordStore`, `AvoidPartWordStore`) | Only accesses to the same word need up to 7 cycles. At other addresses a load needs no distance (a `vldb.4x` must not share the bundle) and a byte or halfword store needs 4 cycles. A store of the `st` slot only has to avoid the distance of 6 cycles (`st`, `vst`, `vst.pack`, `vst.conv.bf16`), 4 (`vst.srs`), 4 and 5 (`vst.push`, `vst.flush`), or 3 and 4 (pushes and flushes with a conversion) | [memory](core/memory.md#byte-and-halfword-stores), [part-word stores](instructions/st-part.md#timing) |
| `L_RM_PORT` in cycle 2 of the 64 accumulator instructions that take the cascade input: the next bundle cannot read an `r` register through that port (all `mv`-slot reads of an `r` register, `sel`, `vst.push` and others) | There is no conflict: `r31` has a read port of its own here | [`vaddmac` from the cascade](instructions/vaddmac-cascade.md#notes), [`vadd` from the cascade](instructions/vadd-cascade.md) |
| `L_WM_PORT` in cycle 2 of their `r31++` forms: no other scalar result can land in that cycle | There is no conflict, unless both instructions write `r31` | [`vaddmac` from the cascade](instructions/vaddmac-cascade.md#notes) |
| the cascade input (`SCD`) reserved in cycle 4 by these accumulator instructions and in cycle 7 by a `vmov` from `scd` | The difference of 3 cycles is right; the stages themselves are not visible to a program. But the reservations forbid an accumulator instruction 3 bundles after the `vmov`, the distance at which the two share one cascade word | [streams](core/streams.md#one-cascade-word-for-two-instructions) |

### Units reserved without a conflict

llvm-aie reserves five units for some pairs of instructions that do not conflict, whatever their registers are:

| unit | what it forbids without need |
|---|---|
| `L_RM_PORT` | two readers of `r` registers in one bundle, when one of them reads a fixed register, as `divs`, `sel` and the FIFO stores do |
| `L_WM_PORT`, the part with a flag | a `mv`-slot write of an `r` register that lands together with a result in a fixed register, such as the mask of `vmax_lt` |
| `CRRND_RS` | a block floating point conversion, and one bundle later a `vsrs`, a `vconv.bf16.fp32` or one of their stores; both read `crRnd` |
| `QEY_WA_L0_PORT` | results of the `lda` and `st` slots that land together in different parts of the vector registers, which have write lanes of their own |
| `QEY_RS_L0_PORT` | `vunpack`, and 6 bundles later a store of `el`, `eh` or `q` |

[Hazards](core/hazards.md#where-llvm-aie-keeps-apart-what-need-not-be) lists the instructions of each row. A scheduler may drop the reservations for these
pairs only: the same units stand for real conflicts between other instructions.

## Peano's headers, compiler and assembler: wrong results

| source | what it does | what follows | page |
|---|---|---|---|
| `get_scd_v64acc32_0` to `_3` (`selectCascadeStreamInsn`) | takes the number of the quarter as the enable: the code is `vmov.k dm, scd` with a `mov crSCDEn, #k` 3 bundles behind it | `_0` and `_2` receive zeros and leave the word in the link; `_1` and `_3` receive even if their argument `en` is 0. llvm-aie's test `cascade-stream.ll` expects this code | [`vmov` from the cascade](instructions/vmov-scd-acc.md#notes) |
| `shuffle(v64bfp16ebs8, v64bfp16ebs8, mode)` | passes the mode number through. The `T*` constants have zeros in bits 15 to 8, which select the exponents | `shuffle(a, b, T64_8x2_lo)` moves the mantissas and keeps the exponents of `a` | [`vshuffle`](instructions/vshuffle.md#notes) |
| `T8_8x16_hilo` = -1, `T8_16x8_hilo` = -2 (`aie2p_enums.h`) | are names of modes that do not exist | they select the reserved modes 63 and 62 | [`vshuffle`](instructions/vshuffle.md#notes) |
| fp32 `min_abs`, `max_abs`, `ge_abs`, `lt_abs` | take the integer absolute value of the second operand. llvm-aie's test `aie-vadd-intrinsics.cpp` expects this | they are wrong for negative floats: `vabs_gtz.32` of 0xBF800000 (-1.0) with signed lanes is 0x40800000 (4.0) | [`vabs`](instructions/vabs.md#notes) |
| `eq` and `ne` of bf16 vectors | are `le & ge` and `lt \| gt` | `eq` is false for -0.0 and +0.0, and `ne` is false for a NaN. The bf16 comparison is not IEEE 754's: -0.0 is less than +0.0, and denormals are compared by value. (This follows from the header and the measured comparison; the compiled functions were not run.) | [`vlt`](instructions/vlt.md#notes), [bf16 comparisons](core/arithmetic.md#bf16-comparisons) |
| `neg_gtz` of unsigned types | returns the mask of the signed comparison | an unsigned lane with its top bit set counts as negative | [`vneg`](instructions/vneg.md#notes) |
| `broadcast_elem(v32bfloat16, i)` | is `vextbcst.32` | it repeats the pair of lanes `2i` and `2i + 1`, not lane `i` | [`vextbcst`](instructions/vextbcst.md) |
| `fptrunc` from `float` to `bfloat`, a cast in C++ | is `vconv.bf16.fp32`, which rounds as `crRnd` says | LLVM defines the operation as rounding to nearest even. Code that sets another `crRnd` for integer shifts changes its casts to bf16 | [`vconv.bf16.fp32`](instructions/vconv-bf16-fp32.md) |
| the tables let `divs` take `r31` as its destination `d0`, and the assembler accepts `divs r31, r31, r0, r1` | gives the two results of `divs` one register | `r31` holds the OR of the remainder and the quotient word. A register allocator must not form this | [`divs`](instructions/divs.md) |

### Names and comments that mislead

- The comments of `dims_3d_t::count1` and `count2` (`aie2p_addr.h`) say that the counters of 2D and 3D addressing count down and act at 0. They
  [count up from 0](instructions/padd-3d.md). `dims_2d_from_steps` in the same header passes size - 1 as the size, which fits the hardware
  ([2D pointer add](instructions/padd-2d.md)).
- `clb(unsigned)` of `aie2p_scalar.h` is `__builtin_clz`. Only `clb(int)` is the [`clb`](instructions/count-bits.md) instruction.
- The mnemonics `vneg_gtz` and `vbneg_ltz` read as conditional operations. Both change every lane, and only the mask depends on the sign
  ([`vneg`](instructions/vneg.md), [`vbneg`](instructions/vbneg.md)).

## Peano: what does not compile or is not there

| what | detail | page |
|---|---|---|
| 12 of the 250 builtins | do not compile: moves between fp32 accumulators and vectors, the 32-bit halves of an `l` register pair, a zero `v16acc64`, `vextract_elem*_I512` | [builtins](builtins.md) |
| a load of a `v128int8_sparse` | the compiler stops with "cannot select ... (s128) = G_LOAD" at the load of the 128-bit mask | [`vmul`](instructions/vmul.md#notes) |
| sparse block floating point | no intrinsic or builtin takes a `qex` operand: these modes need assembly | [block floating point MACs](instructions/vmac-bfp.md#compressed-operands) |
| `vlda.pop.640`, `vlda.pop.704` | have neither a builtin nor a header function | [`vld.pop`](instructions/vld-pop.md#notes) |
| `mov.ph`, `mov.cph` | have no intrinsic | [packet header](instructions/mov-packet-header.md), [control header](instructions/mov-control-header.md) |
| the 64 accumulator instructions that take the cascade input | no pattern or intrinsic selects them, and `llvm-mc -triple=aie2p` rejects `scd[r31]` and `scd[r31++]` ("unexpected operand"), although the TableGen files have them as the assembly strings | [`vaddmac` from the cascade](instructions/vaddmac-cascade.md#notes) |

## Peano: slower code than the instructions allow

| source code | Peano emits | the instructions allow | page |
|---|---|---|---|
| `int` to `float` (`sitofp`) | a call of a library function | one `mov .fx2flt` with `s2` = 0 | [fixed and float](instructions/mov-float-fixed.md#notes) |
| the converting forms of `inv`, `sqrt`, `invsqrt`, for example `inv(int, sft1, sft2)` of `aie2p_nlf.h` | three instructions, 8 cycles; none of the nine converting definitions is ever formed | one instruction, 4 cycles | [`inv`](instructions/inv.md), [`sqrt`](instructions/sqrt.md), [`invsqrt`](instructions/invsqrt.md) |
| 64-bit add and subtract | 4 instructions | 2, with `adc` or `sbc` | [add and subtract](instructions/add-sub.md#notes) |
| a rotation, `x << n \| x >> (32 - n)` | 9 instructions | 4 instructions | [shifts](instructions/shift.md#notes) |
| `__builtin_clrsb` | `ashl`, `xor`, `clz`, `add` | `clb` and one `add` | [bit counts](instructions/count-bits.md#notes) |
| `aie::vector::push` | `vbcst` and `vshift`, and the constant 62 (int16 x 32) or 60 (int32 x 16) in a register | one `vpush.lo`; Peano has patterns for `vpush.hi` only | [`vpush`](instructions/vpush.md#notes) |
| `shuffle(broadcast, zeros, mode)` | a broadcast, a zero vector and a `vshuffle` | one `vextbcstshfl` or `vbcstshfl`. Peano selects the first only when the second input is undefined, the second only for the `shuffle_s8` family of intrinsics | [`vbcstshfl`](instructions/vbcstshfl.md), [`vextbcstshfl`](instructions/vextbcstshfl.md) |
| the `bxor` intrinsic, `aie::bit_xor` | five instructions | three, `(a \| b) - (a & b)`, which Peano emits for the operator `^` | [bitwise](instructions/vbitwise.md) |
| the int8 x int4 matrix product | no pattern selects it | one `vmul`, on Strix Halo only: it gives other results on Krackan | [`vmul`](instructions/vmul.md#modes-that-no-intrinsic-uses) |

## AIE API

| the AIE API has | the hardware | page |
|---|---|---|
| a note at `to_vector` (`aie.hpp`): on AIE-ML the shifts -4, -3 and -2 are unsafe with saturation | On AIE2P they are exact | [`vsrs`](instructions/vsrs.md#notes) |
| three saturation modes: 0, 1 and 3 of `crSat` | 2 is a mode too, see [UG1079](#ug1079) | [arithmetic](core/arithmetic.md) |
| `aie::block_vector_input_buffer_stream` does one fill before the first pop, one before each strided pop, and, compiled with Peano, one before every pop of a loop that is not unrolled | With elements of `n` bytes (68 or 72), a pop that starts more than 128 - `n` bytes behind a 64-byte boundary runs out of data. Compiled with Peano, 64 x `bfp16ebs8` blocks read one after another have a wrong first element at the start offsets 57 to 63. Read 128 bytes apart, every element at such an offset is wrong. Two fills at the start give right data at every offset | [FIFOs](core/fifos.md#reading-a-stream), [`vld.pop`](instructions/vld-pop.md#notes) |
| `push_seek` and `push_seek_byte` of the strided output streams are one push and one seeking flush | A 72-byte block at offset 60 of a 64-byte line loses its last 4 bytes; a plain flush between the two would save them. `push_seek` steps by whole blocks and reaches this offset only in a buffer that starts at an odd multiple of 4. `push_seek_byte` reaches it in any buffer | [FIFOs](core/fifos.md#seeking-flushes), [`vst.flush`](instructions/vst-flush.md#notes) |
| `fifo_st_push`, the function of Peano's headers that the API's output streams use, takes a pointer to any element | A stream that starts at a pointer `p` with `p & 3` not 0 lands `p & 3` bytes early | [FIFOs](core/fifos.md#start-address-and-alignment), [`vst.push`](instructions/vst-push.md#corner-cases) |
| `aie::make_unaligned_vector_output_buffer_stream` | It does not compile for 512-bit integer vectors: `unroll_times` is not declared in the specialization that uses the FIFO (`detail/aie2p/array_helpers.hpp`) | [`vst.push`](instructions/vst-push.md#notes) |
| sparse `mmul`, which calls `mul_8x16_16x8T` and its family | Peano's `aie2p_aie_api_compat.h` declares these functions, no header defines them, and no builtin is a sparse multiply: the call is an undefined symbol. The instructions exist | [`vmul`](instructions/vmul.md#notes) |
| `mmul` of cint16 x cint16, which calls the `mul_elem_16_2` family | The call is an undefined symbol too | [`vmul`](instructions/vmul.md#notes) |
| a flush after every push of a dense block floating point stream, so 2 store bundles per vector | One flush every 8 pushes of 576 bits, or every 16 of 544 bits, is enough: 1.125 or 1.0625 store bundles per vector. The API's code is right, only slower | [FIFOs](core/fifos.md#writing-a-stream), [converting pushes](instructions/vst-push-conv.md#notes) |

## AM027

AM027 is the manual of AIE-ML v2, the generation after this core. A difference is not always an error of the manual.

| AM027 says | the hardware (AIE2P) | page |
|---|---|---|
| "Sparsity is supported for all integer and floating point modes except for MX block floating point" | Block floating point has it: `vmul.f` with a `qex` or `qey` operand expands the compressed mantissas and multiplies them with their block exponents, 16 elements a block. Among the integer modes, int32 x int16 and 16-bit elements into 32-bit lanes have none | [block floating point MACs](instructions/vmac-bfp.md#compressed-operands), [`vmul`](instructions/vmul.md#notes) |
| "512x 4-bit x 4-bit" among the precisions, and in a footnote of its table that 4-bit x 4-bit "can be emulated" | The footnote is right: no mode reads 4-bit elements in the first operand | [`vmul`](instructions/vmul.md#notes) |
| a FIFO of two 512-bit words at the output and at the input of the cascade, "four values" between two cores | The link between two cores holds two 512-bit words in total | [streams](core/streams.md#cascade) |
| floating-point additions align all mantissas to the largest exponent with 23 fraction bits | This holds for accumulators. A product enters with its unnormalized exponent, and the grid is then 2 or 3 bits finer. `vmac.f` of `acc` = 2^-22 (1 + 2^-8) (0x34808000) and 2.0 x 2.0 gives 0x40800000, where 23 fraction bits at the exponent of 4.0 give 0x40800001 | [arithmetic](core/arithmetic.md#floating-point-accumulation), [`vmac.f`](instructions/vmac-f.md#the-adder) |
| conversions to and from `bfloat8`, `float8` and `float16`, and between MX blocks and fp32 | None of these is on this core or in llvm-aie's tables for it. Its only conversions to block floating point are from fp32 and from `bfp16ebs8` to `bfp16ebs16`, and none leads back to fp32 | [fp32 to block floating point](instructions/vconv-bfp-fp32.md#notes), [`ebs8` to `ebs16`](instructions/vconv-bfp16ebs16-ebs8.md) |
| special registers `F` and `G` | They do not exist here | [registers](registers.md#state-that-no-instruction-names) |
| "A one bit operand to the shift operation indicates whether a positive or negative shift is required" | `lshl` and `ashl` have no such operand: the direction is bit 31 of the amount register | [shifts](instructions/shift.md) |
| compare modes x > y and x <= y | No instruction has them: they are `vlt` and `vge` with the operands exchanged | [`vlt`](instructions/vlt.md#notes) |
| the vector add / compare unit has "limited support for 16-bit and 8-bit floating point formats" | There is no 8-bit float form, only comparisons, minimum and maximum of bf16 | [`vlt`](instructions/vlt.md#notes), [`vmax`](instructions/vmax.md) |

What it leaves out:

- The accumulator instructions that take the cascade input `scd`. AM027 describes the cascade as moving accumulator data between cores
  ([`vaddmac`](instructions/vaddmac-cascade.md), [`vadd`](instructions/vadd-cascade.md)).
- In its table of precisions, int8 x int4 (a 4 x 16 x 16 matrix product into int32, 1024 products per instruction) and int16 x int8 (256 products)
  ([`vmul`](instructions/vmul.md)).
- That `vshuffle` of exponent registers takes the permutation of the exponents from a second selector, in bits 15 to 8 of the mode. AM027 says only
  that the unit shuffles exponents ([`vshuffle`](instructions/vshuffle.md)).
- The accuracy of the inverse, square root and inverse square root hardware. None of `inv`, `sqrt`, `invsqrt`, `vexp2` and `vtanh` is correctly rounded
  or IEEE arithmetic ([approximations](core/arithmetic.md#approximations)).
- How a data memory bank arbitrates. AM027 says "hierarchical, with accessors arranged into fixed groups". There are two levels: the upper one chooses
  between five groups of masters, the lower one inside a group ([memory](core/memory.md#two-levels-of-arbitration)).

## AM029, AM025 and AM020

| the manual says | the hardware (AIE2P) | page |
|---|---|---|
| AM029 (`Core_CR3`, `Core_SR1`): one flag for the conversion to block floating point, "Conversion results in invalid output" | `crF2BMask` and `srF2BFlags` keep 5 bits. Only bit 4 is ever raised, and finite inputs raise it too: exponent 254 with a mantissa that rounds to 128 | [fp32 to block floating point](instructions/vconv-bfp-fp32.md), [registers](registers.md#control-and-status) |
| AM029 and AM027: the core module's trace unit has the modes 0 (event-time) and 1 (event-PC) | Mode 2, the execution trace that AM020 and AM025 describe for AIE-ML, works too (register 0x340D0, bits 1:0) | [trace](tile/trace.md#the-execution-trace) |
| AM025: the offsets of the core registers, for example 0x31100 for `Core_PC` | These are AIE-ML's. Here `Core_PC` is at 0x30F00, and 0x31100 is `r16` | [registers of the core module](tile/registers-core.md) |
| AM020: "four values" in the FIFOs of the cascade, the one-bit operand of a shift, and additions aligned with 23 fraction bits | As for the same sentences of [AM027](#am027) | [streams](core/streams.md#cascade), [shifts](instructions/shift.md), [arithmetic](core/arithmetic.md#floating-point-accumulation) |

## UG1079

| UG1079 says | the hardware | page |
|---|---|---|
| there are three saturation modes: none, saturate and symmetric (0, 1 and 3 of `crSat`) | The value 2 means three things. In a shift-round-saturate it is symmetric saturation (as 3), in a pack of signed lanes no saturation (as 0), and in a pack of unsigned lanes saturation (as 1) | [arithmetic](core/arithmetic.md#moves-between-accumulators-and-vectors), [`vsrs`](instructions/vsrs.md), [`vpack`](instructions/vpack.md) |
| no range for the shift of a shift-round-saturate (AM027 gives none either) | The shifts are -4 to 59, not 0 to 63. The values 60 to 63 shift left by 4 to 1, exactly, and saturation and `srSRS_of` see the true value | [arithmetic](core/arithmetic.md#moves-between-accumulators-and-vectors), [`vsrs`](instructions/vsrs.md) |

## Register headers

| the header of aie-rt has | the hardware | page |
|---|---|---|
| 21 core registers 0x100 too low: `CORE_E0` to `CORE_E11`, `CORE_PC`, `CORE_FC`, `CORE_SP`, `CORE_LR`, `CORE_LS`, `CORE_LE`, `CORE_LC`, `CORE_CR1`, `CORE_CR2` | `CORE_E0` is at 0x30E00 (the header: 0x30D00) and `CORE_PC` at 0x30F00 (the header: 0x30E00), and so on | [registers of the core module](tile/registers-core.md) |
| no entry for 32 registers of the core module | The registers of the load and store FIFOs (0x30C40 to 0x30DFF), `CORE_CR3`, `CORE_SR1`, `CORE_SR2` and `CORE_LCI` exist | [registers of the core module](tile/registers-core.md) |

The register tables of this documentation follow the header of aie-codegen, which has all of these. Reads on the hardware confirm its addresses for
`CORE_PC`, `CORE_FC`, `CORE_LS`, `CORE_LE`, `CORE_LC`, `CORE_LCI` and the words `CORE_CR1` to `CORE_CR3`, `CORE_SR1` and `CORE_SR2`.

## Other instruction lists and emulators

The public instruction lists and emulators that were looked at take their names and encodings from llvm-aie. What this page says of llvm-aie's tables
therefore applies to what they copy from its AIE2P part.

| project | commit | core |
|---|---|---|
| Loom (`ROCm/hrx-system`) | `5fbb30ba84` | AIE2P |
| peacemaker-npu (`warpfront/hipfire`) | `c1061ff001` | AIE2P |
| `scalable-analyses/xdna` | `8db6999ae2` | AIE2P and AIE2, a subset |
| xdna-emu (`FIM43-Redeye/xdna-emu`) | `08380e15bf` | AIE2, the generation before |

| source | the hardware | page |
|---|---|---|
| llvm-aie has 880 definitions; no source has more | 21 further forms execute. Five are source codes of `vmov` (`x` form) and `vconv.bfp16ebs16.ebs8` that name no register: four read a value that stays in the data path, and the fifth, `vmov.zero`, reads 0. The other 16 are forms of the vector add / compare unit with size code 3, in the `mv` slot | [undocumented instructions](core/undocumented.md#the-21-instructions) |
| xdna-emu sets `srSRS_of` by the rounded value at both ends of a saturation | The upper end tests the rounded value, the lower end the value before rounding. So -0.25 flags an unsigned result under every rounding mode, and -32768.25 flags a signed 16-bit result under ceil | [`vsrs`](instructions/vsrs.md#control-and-status) |
