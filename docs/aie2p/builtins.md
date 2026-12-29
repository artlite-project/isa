---
title: Builtins
summary: The builtins of Peano and the instructions they become.
---

The 250 builtins that Peano's clang offers for AIE2P, with the types they take and the instructions that a call of each compiles to. `int x 16` is a
vector of 16 `int`. The functions of `aie2pintrin.h` and of the AIE API are built on them.

<!-- table: builtins -->

| builtin | result and parameters | instructions |
|---|---|---|
| `__builtin_aie2p_ACC2048_accfloat_add_conf` | `accfloat x 64 (accfloat x 64, accfloat x 64, int)` | [`vadd.f`](instructions/vadd-f.md) |
| `__builtin_aie2p_ACC2048_accfloat_neg_conf` | `accfloat x 64 (accfloat x 64, int)` | [`vneg.f`](instructions/vadd-f.md) |
| `__builtin_aie2p_ACC2048_accfloat_sub_conf` | `accfloat x 64 (accfloat x 64, accfloat x 64, int)` | [`vsub.f`](instructions/vadd-f.md) |
| `__builtin_aie2p_ACC2048_add_conf` | `acc64 x 32 (acc64 x 32, acc64 x 32, int)` | [`vadd`](instructions/vadd-acc.md) |
| `__builtin_aie2p_ACC2048_neg_conf` | `acc64 x 32 (acc64 x 32, int)` | [`vneg`](instructions/vadd-acc.md) |
| `__builtin_aie2p_ACC2048_sub_conf` | `acc64 x 32 (acc64 x 32, acc64 x 32, int)` | [`vsub`](instructions/vadd-acc.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_addmac_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, accfloat x 64, accfloat x 64, int)` | [`vaddmac.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_addmsc_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, accfloat x 64, accfloat x 64, int)` | [`vaddmsc.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_mac_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, accfloat x 64, int)` | [`vmac.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_msc_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, accfloat x 64, int)` | [`vmsc.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_mul_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, int)` | [`vmul.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP1152_ACC2048_negmul_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 64, char x 8, char x 8, int)` | [`vnegmul.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_addmac_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, accfloat x 64, accfloat x 64, int)` | [`vaddmac.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_addmsc_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, accfloat x 64, accfloat x 64, int)` | [`vaddmsc.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_mac_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, accfloat x 64, int)` | [`vmac.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_msc_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, accfloat x 64, int)` | [`vmsc.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_mul_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, int)` | [`vmul.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_BFP576_BFP576_ACC2048_negmul_conf` | `accfloat x 64 (char x 64, char x 8, char x 64, char x 8, int)` | [`vnegmul.f`](instructions/vmac-bfp.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_addmac_conf` | `acc64 x 32 (int x 32, short x 64, acc64 x 32, acc64 x 32, int)` | [`vaddmac`](instructions/vaddmac.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_addmsc_conf` | `acc64 x 32 (int x 32, short x 64, acc64 x 32, acc64 x 32, int)` | [`vaddmsc`](instructions/vaddmac.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_addmac_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, accfloat x 64, accfloat x 64, int)` | [`vaddmac.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_addmsc_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, accfloat x 64, accfloat x 64, int)` | [`vaddmsc.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_mac_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, accfloat x 64, int)` | [`vmac.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_msc_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, accfloat x 64, int)` | [`vmsc.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_mul_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, int)` | [`vmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_bf_negmul_conf` | `accfloat x 64 (bfloat16 x 64, bfloat16 x 64, int)` | [`vnegmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_mac_conf` | `acc64 x 32 (int x 32, int x 32, acc64 x 32, int)` | [`vmac`](instructions/vmac.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_msc_conf` | `acc64 x 32 (int x 32, int x 32, acc64 x 32, int)` | [`vmsc`](instructions/vmac.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_mul_conf` | `acc64 x 32 (int x 32, int x 32, int)` | [`vmul`](instructions/vmul.md) |
| `__builtin_aie2p_I1024_I1024_ACC2048_negmul_conf` | `acc64 x 32 (int x 32, int x 32, int)` | [`vnegmul`](instructions/vmul.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_addmac_conf` | `acc64 x 32 (int x 32, short x 32, acc64 x 32, acc64 x 32, int)` | [`vaddmac`](instructions/vaddmac.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_addmsc_conf` | `acc64 x 32 (int x 32, short x 32, acc64 x 32, acc64 x 32, int)` | [`vaddmsc`](instructions/vaddmac.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_mac_conf` | `acc64 x 32 (int x 32, short x 32, acc64 x 32, int)` | [`vmac`](instructions/vmac.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_msc_conf` | `acc64 x 32 (int x 32, short x 32, acc64 x 32, int)` | [`vmsc`](instructions/vmac.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_mul_conf` | `acc64 x 32 (int x 32, short x 32, int)` | [`vmul`](instructions/vmul.md) |
| `__builtin_aie2p_I1024_I512_ACC2048_negmul_conf` | `acc64 x 32 (int x 32, short x 32, int)` | [`vnegmul`](instructions/vmul.md) |
| `__builtin_aie2p_I256_v16_acc32_srs` | `short x 16 (acc32 x 16, int, int)` | [`vsrs.2x`](instructions/vsrs.md) |
| `__builtin_aie2p_I256_v16_acc64_srs` | `short x 16 (acc64 x 16, int, int)` | [`vsrs.4x`](instructions/vsrs.md) |
| `__builtin_aie2p_I256_v32_acc32_srs` | `char x 32 (acc32 x 32, int, int)` | [`vsrs.4x`](instructions/vsrs.md) |
| `__builtin_aie2p_I256_v8_acc64_srs` | `int x 8 (acc64 x 8, int, int)` | [`vsrs.2x`](instructions/vsrs.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_addmac_conf` | `acc64 x 32 (int x 16, short x 64, acc64 x 32, acc64 x 32, int)` | [`vaddmac`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_addmsc_conf` | `acc64 x 32 (int x 16, short x 64, acc64 x 32, acc64 x 32, int)` | [`vaddmsc`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_mac_conf` | `acc64 x 32 (int x 16, short x 64, acc64 x 32, int)` | [`vmac`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_msc_conf` | `acc64 x 32 (int x 16, short x 64, acc64 x 32, int)` | [`vmsc`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_mul_conf` | `acc64 x 32 (int x 16, short x 64, int)` | [`vmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I1024_ACC2048_negmul_conf` | `acc64 x 32 (int x 16, short x 64, int)` | [`vnegmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I512_ACC1024_addmac_conf` | `acc64 x 16 (short x 32, short x 32, acc64 x 16, acc64 x 16, int)` | [`vaddmac`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I512_ACC1024_addmsc_conf` | `acc64 x 16 (short x 32, short x 32, acc64 x 16, acc64 x 16, int)` | [`vaddmsc`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_addmac_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, accfloat x 32, accfloat x 32, int)` | [`vaddmac.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_addmsc_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, accfloat x 32, accfloat x 32, int)` | [`vaddmsc.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_mac_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, accfloat x 32, int)` | [`vmac.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_msc_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, accfloat x 32, int)` | [`vmsc.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_mul_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, int)` | [`vmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_bf_negmul_conf` | `accfloat x 32 (bfloat16 x 32, bfloat16 x 32, int)` | [`vnegmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_I512_ACC1024_mac_conf` | `acc64 x 16 (short x 32, short x 32, acc64 x 16, int)` | [`vmac`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I512_ACC1024_msc_conf` | `acc64 x 16 (short x 32, short x 32, acc64 x 16, int)` | [`vmsc`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I512_ACC1024_mul_conf` | `acc64 x 16 (short x 32, short x 32, int)` | [`vmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I512_ACC1024_negmul_conf` | `acc64 x 16 (short x 32, short x 32, int)` | [`vnegmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I512_ACC2048_addmac_conf` | `acc64 x 32 (int x 16, short x 32, acc64 x 32, acc64 x 32, int)` | [`vaddmac`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I512_ACC2048_addmsc_conf` | `acc64 x 32 (int x 16, short x 32, acc64 x 32, acc64 x 32, int)` | [`vaddmsc`](instructions/vaddmac.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_addmac_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, accfloat x 64, accfloat x 64, int)` | [`vaddmac.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_addmsc_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, accfloat x 64, accfloat x 64, int)` | [`vaddmsc.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_mac_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, accfloat x 64, int)` | [`vmac.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_msc_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, accfloat x 64, int)` | [`vmsc.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_mul_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, int)` | [`vmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_bf_negmul_conf` | `accfloat x 64 (bfloat16 x 32, bfloat16 x 32, int)` | [`vnegmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_I512_ACC2048_mac_conf` | `acc64 x 32 (int x 16, short x 32, acc64 x 32, int)` | [`vmac`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I512_ACC2048_msc_conf` | `acc64 x 32 (int x 16, short x 32, acc64 x 32, int)` | [`vmsc`](instructions/vmac.md) |
| `__builtin_aie2p_I512_I512_ACC2048_mul_conf` | `acc64 x 32 (int x 16, short x 32, int)` | [`vmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I512_ACC2048_negmul_conf` | `acc64 x 32 (int x 16, short x 32, int)` | [`vnegmul`](instructions/vmul.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_addmac_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, accfloat x 16, accfloat x 16, int)` | [`vaddmac.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_addmsc_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, accfloat x 16, accfloat x 16, int)` | [`vaddmsc.f`](instructions/vaddmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_mac_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, accfloat x 16, int)` | [`vmac.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_msc_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, accfloat x 16, int)` | [`vmsc.f`](instructions/vmac-f.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_mul_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, int)` | [`vmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_I512_ACC512_bf_negmul_conf` | `accfloat x 16 (bfloat16 x 32, bfloat16 x 32, int)` | [`vnegmul.f`](instructions/vmul-f.md) |
| `__builtin_aie2p_I512_v16_acc64_srs` | `int x 16 (acc64 x 16, int, int)` | [`vsrs.2x`](instructions/vsrs.md) |
| `__builtin_aie2p_I512_v32_acc32_srs` | `short x 32 (acc32 x 32, int, int)` | [`vsrs.2x`](instructions/vsrs.md) |
| `__builtin_aie2p_I512_v32_acc64_srs` | `short x 32 (acc64 x 32, int, int)` | [`vsrs.4x`](instructions/vsrs.md) |
| `__builtin_aie2p_I512_v64_acc32_srs` | `char x 64 (acc32 x 64, int, int)` | [`vsrs.4x`](instructions/vsrs.md) |
| `__builtin_aie2p_acc32_v16_I256_ups` | `acc32 x 16 (short x 16, int, int)` | [`vups.2x`](instructions/vups.md) |
| `__builtin_aie2p_acc32_v32_I256_ups` | `acc32 x 32 (char x 32, int, int)` | [`vups.4x`](instructions/vups.md) |
| `__builtin_aie2p_acc32_v32_I512_ups` | `acc32 x 32 (short x 32, int, int)` | [`vups.2x`](instructions/vups.md) |
| `__builtin_aie2p_acc32_v64_I512_ups` | `acc32 x 64 (char x 64, int, int)` | [`vups.4x`](instructions/vups.md) |
| `__builtin_aie2p_acc64_v16_I256_ups` | `acc64 x 16 (short x 16, int, int)` | [`vups.4x`](instructions/vups.md) |
| `__builtin_aie2p_acc64_v16_I512_ups` | `acc64 x 16 (int x 16, int, int)` | [`vups.2x`](instructions/vups.md) |
| `__builtin_aie2p_acc64_v32_I512_ups` | `acc64 x 32 (short x 32, int, int)` | [`vups.4x`](instructions/vups.md) |
| `__builtin_aie2p_acc64_v8_I256_ups` | `acc64 x 8 (int x 8, int, int)` | [`vups.2x`](instructions/vups.md) |
| `__builtin_aie2p_acquire` | `void (unsigned, unsigned)` | [`acq`](instructions/acq.md) |
| `__builtin_aie2p_acquire_cond` | `void (unsigned, unsigned, int)` | [`acq.cond`](instructions/acq.md) |
| `__builtin_aie2p_acquire_cond_ptr` | `void (void, unsigned, unsigned, int)` | [`acq.cond`](instructions/acq.md) |
| `__builtin_aie2p_acquire_ptr` | `void (void, unsigned, unsigned)` | [`acq`](instructions/acq.md) |
| `__builtin_aie2p_add_2d` | `void * (void *, int, int, int, int &)` | [`paddb.2d`](instructions/padd-2d.md) |
| `__builtin_aie2p_add_3d` | `void * (void *, int, int, int, int, int &, int, int &)` | [`paddb.3d`](instructions/padd-3d.md) |
| `__builtin_aie2p_clb` | `unsigned (unsigned)` | [`clb`](instructions/count-bits.md) |
| `__builtin_aie2p_divstep` | `void (unsigned &, unsigned &, unsigned)` | [`divs`](instructions/divs.md) |
| `__builtin_aie2p_done` | `void ()` | [`done`](instructions/done.md) |
| `__builtin_aie2p_event` | `void (int)` | [`event.error`](instructions/event.md), [`event.warning`](instructions/event.md), [`event`](instructions/event.md) |
| `__builtin_aie2p_exp2` | `bfloat16 x 16 (accfloat x 16)` | [`vexp2`](instructions/vexp2.md) |
| `__builtin_aie2p_fifo_ld_fill` | `void (void *&, int x 32 &, int &)` | [`vldb.fill.512`](instructions/vld-fill.md) |
| `__builtin_aie2p_fifo_ld_fillx` | `void (void *&, int x 32 &, int &, int x 16 &, int)` | [`vldb.fillx.512`](instructions/vldb-fillx.md) |
| `__builtin_aie2p_fifo_ld_pop_1d_512_unaligned` | `char x 64 (void *&, int x 32 &, int &, int)` | [`vldb.pop.512`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_1d_544_bfp16` | `void (void *&, int x 32 &, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.544`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_1d_576_bfp16` | `void (void *&, int x 32 &, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.576`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_2d_512_unaligned` | `char x 64 (void *&, int x 32 &, int &, int, int, int &, int)` | [`vldb.pop.512.2d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_2d_544_bfp16` | `void (void *&, int x 32 &, int &, int, int, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.544.2d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_2d_576_bfp16` | `void (void *&, int x 32 &, int &, int, int, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.576.2d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_3d_512_unaligned` | `char x 64 (void *&, int x 32 &, int &, int, int, int &, int, int, int &, int)` | [`vldb.pop.512.3d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_3d_544_bfp16` | `void (void *&, int x 32 &, int &, int, int, int &, int, int, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.544.3d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_3d_576_bfp16` | `void (void *&, int x 32 &, int &, int, int, int &, int, int, int &, int, char x 64 &, char x 8 &)` | [`vldb.pop.576.3d`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_512_unaligned` | `char x 64 (void *&, int x 32 &, int &)` | [`vldb.pop.512`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_544_bfp16` | `void (void *&, int x 32 &, int &, char x 64 &, char x 8 &)` | [`vldb.pop.544`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_pop_576_bfp16` | `void (void *&, int x 32 &, int &, char x 64 &, char x 8 &)` | [`vldb.pop.576`](instructions/vld-pop.md) |
| `__builtin_aie2p_fifo_ld_popx` | `char x 64 (void *&, int x 32 &, int &, int x 16 &, int)` | [`vldb.popx.512`](instructions/vldb-fillx.md) |
| `__builtin_aie2p_fifo_st_flush` | `void (void *&, int x 32 &, int &)` | [`vst.flush.512`](instructions/vst-flush.md) |
| `__builtin_aie2p_fifo_st_flush_1d_byte` | `void (void *&, int x 32 &, int &, int)` | [`vst.flush.512`](instructions/vst-flush.md) |
| `__builtin_aie2p_fifo_st_flush_2d_byte` | `void (void *&, int x 32 &, int &, int, int, int &, int)` | [`vst.flush.512.conv.2d`](instructions/vst-push-conv.md) |
| `__builtin_aie2p_fifo_st_flush_3d_byte` | `void (void *&, int x 32 &, int &, int, int, int &, int, int, int &, int)` | [`vst.flush.512.3d`](instructions/vst-flush.md) |
| `__builtin_aie2p_fifo_st_flush_conv` | `void (void *&, int x 32 &, int &)` | [`vst.flush.512.conv`](instructions/vst-push-conv.md) |
| `__builtin_aie2p_fifo_st_flush_conv_1d_byte` | `void (void *&, int x 32 &, int &, int)` | [`vst.flush.512.conv`](instructions/vst-push-conv.md) |
| `__builtin_aie2p_fifo_st_flush_conv_2d_byte` | `void (void *&, int x 32 &, int &, int, int, int &, int)` | [`vst.flush.512.2d`](instructions/vst-flush.md) |
| `__builtin_aie2p_fifo_st_flush_conv_3d_byte` | `void (void *&, int x 32 &, int &, int, int, int &, int, int, int &, int)` | [`vst.flush.512.conv.3d`](instructions/vst-push-conv.md) |
| `__builtin_aie2p_fifo_st_push_512_bfp16` | `void (void *&, int x 16, int x 32 &, int &)` | [`vst.push.512`](instructions/vst-push.md) |
| `__builtin_aie2p_fifo_st_push_544_bfp16` | `void (void *&, char x 64, char x 8, int x 32 &, int &)` | [`vst.push.544`](instructions/vst-push.md) |
| `__builtin_aie2p_fifo_st_push_576_bfp16` | `void (void *&, char x 64, char x 8, int x 32 &, int &)` | [`vst.push.576`](instructions/vst-push.md) |
| `__builtin_aie2p_flt2fx` | `int (float, int)` | [`mov`](instructions/mov-float-fixed.md) |
| `__builtin_aie2p_fx2flt` | `float (int, int)` | [`mov`](instructions/mov-float-fixed.md) |
| `__builtin_aie2p_get_coreid` | `int ()` | [`mov`](instructions/mov.md) |
| `__builtin_aie2p_get_ctrl_reg` | `unsigned (unsigned)` | [`mov`](instructions/mov.md) |
| `__builtin_aie2p_get_ss` | `int (int &)` | [`mov`](instructions/stream-read.md) |
| `__builtin_aie2p_get_ss_nb` | `int (int &)` | [`mov.nb`](instructions/stream-read.md) |
| `__builtin_aie2p_get_status_reg` | `unsigned (unsigned)` | [`mov`](instructions/mov.md) |
| `__builtin_aie2p_inv` | `float (float)` | [`inv`](instructions/inv.md) |
| `__builtin_aie2p_invsqrt` | `float (float)` | [`invsqrt`](instructions/invsqrt.md) |
| `__builtin_aie2p_load_4x16_hi` | `int x 8 (int x 8)` | [`vldb.4x16.hi`](instructions/vldb-4x.md) |
| `__builtin_aie2p_load_4x16_lo` | `int x 8 (int x 8)` | [`vldb.4x16.lo`](instructions/vldb-4x.md) |
| `__builtin_aie2p_load_4x32_hi` | `int x 8 (int x 8)` | [`vldb.4x32.hi`](instructions/vldb-4x.md) |
| `__builtin_aie2p_load_4x32_lo` | `int x 8 (int x 8)` | [`vldb.4x32.lo`](instructions/vldb-4x.md) |
| `__builtin_aie2p_load_4x64_hi` | `int x 8 (int x 8)` | [`vldb.4x64.hi`](instructions/vldb-4x.md) |
| `__builtin_aie2p_load_4x64_lo` | `int x 8 (int x 8)` | [`vldb.4x64.lo`](instructions/vldb-4x.md) |
| `__builtin_aie2p_mcd_write_acc32` | `void (acc32 x 16, int)` | [`vmov`](instructions/vmov-mcd.md) |
| `__builtin_aie2p_mcd_write_vec` | `void (int x 16, int)` | [`vmov`](instructions/vmov-mcd.md) |
| `__builtin_aie2p_pack_I1024_I4_I8` | `char x 64 (char x 128, int)` | [`vpack`](instructions/vpack.md) |
| `__builtin_aie2p_pack_I1024_I8_I16` | `char x 64 (short x 64, int)` | [`vpack`](instructions/vpack.md) |
| `__builtin_aie2p_pack_I512_I4_I8` | `char x 32 (char x 64, int)` | [`vpack`](instructions/vpack.md) |
| `__builtin_aie2p_pack_I512_I8_I16` | `char x 32 (short x 32, int)` | [`vpack`](instructions/vpack.md) |
| `__builtin_aie2p_put_ms` | `void (int, int)` | [`mov`](instructions/stream-write.md) |
| `__builtin_aie2p_put_ms_nb` | `void (int, int, int &)` | [`mov.nb`](instructions/stream-write.md) |
| `__builtin_aie2p_read_tm` | `int (void *)` | [`lda.tm`](instructions/lda-tm.md) |
| `__builtin_aie2p_release` | `void (unsigned, int)` | [`rel`](instructions/rel.md) |
| `__builtin_aie2p_release_cond` | `void (unsigned, int, int)` | [`rel.cond`](instructions/rel.md) |
| `__builtin_aie2p_release_cond_ptr` | `void (void *, unsigned, int, int)` | [`rel.cond`](instructions/rel.md) |
| `__builtin_aie2p_release_ptr` | `void (void *, unsigned, int)` | [`rel`](instructions/rel.md) |
| `__builtin_aie2p_scd_ACC2048` | `acc32 x 64 (int, int)` | [`vmov.0`](instructions/vmov-scd-acc.md), [`vmov.1`](instructions/vmov-scd-acc.md), [`vmov.2`](instructions/vmov-scd-acc.md), [`vmov.3`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_ACC1024` | `acc32 x 32 (int, int)` | [`vmov`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_ACC1024_incr` | `acc32 x 32 (int, void *, int &)` | [`vmov`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_ACC2048` | `acc32 x 64 (int, int)` | [`vmov`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_ACC2048_incr` | `acc32 x 64 (int, void *, int &)` | [`vmov`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_hi` | `acc32 x 32 (int)` | [`vmov.1`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_expand_lo` | `acc32 x 32 (int)` | [`vmov.0`](instructions/vmov-scd-acc.md) |
| `__builtin_aie2p_scd_read_acc32` | `acc32 x 16 (int)` | [`vmov`](instructions/vmov-scd.md) |
| `__builtin_aie2p_scd_read_vec` | `int x 16 (int)` | [`vmov`](instructions/vmov-scd.md) |
| `__builtin_aie2p_sched_barrier` | `void ()` | a move or nothing |
| `__builtin_aie2p_set_ctrl_reg` | `void (unsigned, unsigned)` | [`mov`](instructions/mov-imm.md), [`mov`](instructions/mov.md) |
| `__builtin_aie2p_set_status_reg` | `void (unsigned, unsigned)` | [`mov`](instructions/mov.md) |
| `__builtin_aie2p_sqrtf` | `float (float)` | [`sqrt`](instructions/sqrt.md) |
| `__builtin_aie2p_tanh` | `bfloat16 x 16 (accfloat x 16)` | [`vtanh`](instructions/vtanh.md) |
| `__builtin_aie2p_unpack_I1024_I16_I8` | `short x 64 (char x 64, int)` | [`vunpack`](instructions/vunpack.md) |
| `__builtin_aie2p_unpack_I1024_I8_I4` | `char x 128 (char x 64, int)` | [`vunpack`](instructions/vunpack.md) |
| `__builtin_aie2p_unpack_I512_I16_I8` | `short x 32 (char x 32, int)` | [`vunpack`](instructions/vunpack.md) |
| `__builtin_aie2p_unpack_I512_I8_I4` | `char x 64 (char x 32, int)` | [`vunpack`](instructions/vunpack.md) |
| `__builtin_aie2p_v16accfloat_to_v16bf16` | `bfloat16 x 16 (accfloat x 16)` | [`vconv.bf16.fp32`](instructions/vconv-bf16-fp32.md) |
| `__builtin_aie2p_v16accfloat_to_v8float` | `float x 8 (accfloat x 16)` | Peano cannot compile it |
| `__builtin_aie2p_v16bf16_to_v16accfloat` | `accfloat x 16 (bfloat16 x 16)` | [`vconv.fp32.bf16`](instructions/vconv-fp32-bf16.md) |
| `__builtin_aie2p_v16bf16_to_v16i32` | `int x 16 (bfloat16 x 16, int)` | [`vfloor.s32.bf16`](instructions/vfloor.md) |
| `__builtin_aie2p_v16float_to_v32accfloat` | `accfloat x 32 (float x 16)` | Peano cannot compile it |
| `__builtin_aie2p_v32accfloat_to_v16float` | `float x 16 (accfloat x 32)` | Peano cannot compile it |
| `__builtin_aie2p_v32accfloat_to_v32bf16` | `bfloat16 x 32 (accfloat x 32)` | [`vconv.bf16.fp32`](instructions/vconv-bf16-fp32.md) |
| `__builtin_aie2p_v32bf16_to_v32accfloat` | `accfloat x 32 (bfloat16 x 32)` | [`vconv.fp32.bf16`](instructions/vconv-fp32-bf16.md) |
| `__builtin_aie2p_v64accfloat_to_v64bfp16ebs16` | `void (char x 64 &, char x 8 &, accfloat x 64)` | [`vconv.bfp16ebs16.fp32`](instructions/vconv-bfp-fp32.md) |
| `__builtin_aie2p_v64accfloat_to_v64bfp16ebs8` | `void (char x 64 &, char x 8 &, accfloat x 64)` | [`vconv.bfp16ebs8.fp32`](instructions/vconv-bfp-fp32.md) |
| `__builtin_aie2p_v64bfp16ebs8_to_v64bfp16ebs16` | `void (char x 64 &, char x 8 &, char x 64, char x 8)` | [`vconv.bfp16ebs16.ebs8`](instructions/vconv-bfp16ebs16-ebs8.md) |
| `__builtin_aie2p_v8float_to_v16accfloat` | `accfloat x 16 (float x 8)` | Peano cannot compile it |
| `__builtin_aie2p_vabs_gtz16` | `short x 32 (short x 32, int, unsigned &)` | [`vabs_gtz.16`](instructions/vabs.md) |
| `__builtin_aie2p_vabs_gtz32` | `int x 16 (int x 16, int, unsigned &)` | [`vabs_gtz.32`](instructions/vabs.md) |
| `__builtin_aie2p_vabs_gtz8` | `char x 64 (char x 64, int, int &)` | [`vabs_gtz.8`](instructions/vabs.md) |
| `__builtin_aie2p_vaddsub16` | `short x 32 (short x 32, short x 32, unsigned)` | [`vaddsub.16`](instructions/vaddsub.md) |
| `__builtin_aie2p_vaddsub32` | `int x 16 (int x 16, int x 16, unsigned)` | [`vaddsub.32`](instructions/vaddsub.md) |
| `__builtin_aie2p_vaddsub8` | `char x 64 (char x 64, char x 64, int x 2)` | [`vaddsub.8`](instructions/vaddsub.md) |
| `__builtin_aie2p_vbcst_shuffle16` | `int x 16 (int, unsigned)` | [`vbcstshfl.16`](instructions/vbcstshfl.md) |
| `__builtin_aie2p_vbcst_shuffle32` | `int x 16 (int, unsigned)` | [`vbcstshfl.32`](instructions/vbcstshfl.md) |
| `__builtin_aie2p_vbcst_shuffle64` | `int x 16 (int x 2, unsigned)` | [`vbcstshfl.64`](instructions/vbcstshfl.md) |
| `__builtin_aie2p_vbcst_shuffle8` | `int x 16 (int, unsigned)` | [`vbcstshfl.8`](instructions/vbcstshfl.md) |
| `__builtin_aie2p_vbneg_ltz16` | `short x 32 (short x 32, unsigned &)` | [`vbneg_ltz.s16`](instructions/vbneg.md) |
| `__builtin_aie2p_vbneg_ltz32` | `int x 16 (int x 16, unsigned &)` | [`vbneg_ltz.s32`](instructions/vbneg.md) |
| `__builtin_aie2p_vbneg_ltz8` | `char x 64 (char x 64, int &)` | [`vbneg_ltz.s8`](instructions/vbneg.md) |
| `__builtin_aie2p_vbroadcast_bf32_bf512` | `bfloat16 x 32 (bfloat16 x 2)` | [`vbcst.32`](instructions/vbcst.md) |
| `__builtin_aie2p_vbroadcast_bf64_bf512` | `bfloat16 x 32 (bfloat16 x 4)` | [`vbcst.64`](instructions/vbcst.md) |
| `__builtin_aie2p_vbroadcast_zero_acc1024` | `acc64 x 16 ()` | Peano cannot compile it |
| `__builtin_aie2p_veqz16` | `unsigned (short x 32)` | [`veqz.16`](instructions/veqz.md) |
| `__builtin_aie2p_veqz32` | `unsigned (int x 16)` | [`veqz.32`](instructions/veqz.md) |
| `__builtin_aie2p_veqz8` | `int x 2 (char x 64)` | [`veqz.8`](instructions/veqz.md) |
| `__builtin_aie2p_vextract_broadcast128_I512` | `int x 16 (int x 16, int)` | [`vextbcst.128`](instructions/vextbcst.md) |
| `__builtin_aie2p_vextract_broadcast_bf32_bf512` | `bfloat16 x 32 (bfloat16 x 32, int)` | [`vextbcst.32`](instructions/vextbcst.md) |
| `__builtin_aie2p_vextract_elem16_I512` | `int (short x 32, int, int)` | Peano cannot compile it |
| `__builtin_aie2p_vextract_elem32_I512` | `int (int x 16, int, int)` | Peano cannot compile it |
| `__builtin_aie2p_vextract_elem64_I512` | `int x 2 (int x 16, int, int)` | Peano cannot compile it |
| `__builtin_aie2p_vextract_elem8_I512` | `int (char x 64, int, int)` | Peano cannot compile it |
| `__builtin_aie2p_vge16` | `unsigned (short x 32, short x 32, int)` | [`vge.16`](instructions/vlt.md) |
| `__builtin_aie2p_vge32` | `unsigned (int x 16, int x 16, int)` | [`vge.32`](instructions/vlt.md) |
| `__builtin_aie2p_vge8` | `int x 2 (char x 64, char x 64, int)` | [`vge.8`](instructions/vlt.md) |
| `__builtin_aie2p_vgebf16` | `unsigned (bfloat16 x 32, bfloat16 x 32)` | [`vge.bf16`](instructions/vlt.md) |
| `__builtin_aie2p_vinsert32_accfloat` | `accfloat x 16 (accfloat x 16, int, float)` | [`vinsert.32`](instructions/vinsert.md) |
| `__builtin_aie2p_vinsert_bf32_bf512` | `bfloat16 x 32 (bfloat16 x 32, int, bfloat16 x 2)` | [`vinsert.32`](instructions/vinsert.md) |
| `__builtin_aie2p_vinsert_bf64_bf512` | `bfloat16 x 32 (bfloat16 x 32, int, bfloat16 x 4)` | [`vinsert.64`](instructions/vinsert.md) |
| `__builtin_aie2p_vlt16` | `unsigned (short x 32, short x 32, int)` | [`vlt.16`](instructions/vlt.md) |
| `__builtin_aie2p_vlt32` | `unsigned (int x 16, int x 16, int)` | [`vlt.32`](instructions/vlt.md) |
| `__builtin_aie2p_vlt8` | `int x 2 (char x 64, char x 64, int)` | [`vlt.8`](instructions/vlt.md) |
| `__builtin_aie2p_vltbf16` | `unsigned (bfloat16 x 32, bfloat16 x 32)` | [`vlt.bf16`](instructions/vlt.md) |
| `__builtin_aie2p_vmax_lt16` | `short x 32 (short x 32, short x 32, int, unsigned &)` | [`vmax_lt.16`](instructions/vmax.md) |
| `__builtin_aie2p_vmax_lt32` | `int x 16 (int x 16, int x 16, int, unsigned &)` | [`vmax_lt.32`](instructions/vmax.md) |
| `__builtin_aie2p_vmax_lt8` | `char x 64 (char x 64, char x 64, int, int &)` | [`vmax_lt.8`](instructions/vmax.md) |
| `__builtin_aie2p_vmax_ltbf16` | `bfloat16 x 32 (bfloat16 x 32, bfloat16 x 32, unsigned &)` | [`vmax_lt.bf16`](instructions/vmax.md) |
| `__builtin_aie2p_vmaxdiff_lt16` | `short x 32 (short x 32, short x 32, int, unsigned &)` | [`vmaxdiff_lt.16`](instructions/vmaxdiff.md) |
| `__builtin_aie2p_vmaxdiff_lt32` | `int x 16 (int x 16, int x 16, int, unsigned &)` | [`vmaxdiff_lt.32`](instructions/vmaxdiff.md) |
| `__builtin_aie2p_vmaxdiff_lt8` | `char x 64 (char x 64, char x 64, int, int &)` | [`vmaxdiff_lt.8`](instructions/vmaxdiff.md) |
| `__builtin_aie2p_vmin_ge16` | `short x 32 (short x 32, short x 32, int, unsigned &)` | [`vmin_ge.16`](instructions/vmax.md) |
| `__builtin_aie2p_vmin_ge32` | `int x 16 (int x 16, int x 16, int, unsigned &)` | [`vmin_ge.32`](instructions/vmax.md) |
| `__builtin_aie2p_vmin_ge8` | `char x 64 (char x 64, char x 64, int, int &)` | [`vmin_ge.8`](instructions/vmax.md) |
| `__builtin_aie2p_vmin_gebf16` | `bfloat16 x 32 (bfloat16 x 32, bfloat16 x 32, unsigned &)` | [`vmin_ge.bf16`](instructions/vmax.md) |
| `__builtin_aie2p_vneg_gtz16` | `short x 32 (short x 32, unsigned &)` | [`vneg_gtz.16`](instructions/vneg.md) |
| `__builtin_aie2p_vneg_gtz32` | `int x 16 (int x 16, unsigned &)` | [`vneg_gtz.32`](instructions/vneg.md) |
| `__builtin_aie2p_vneg_gtz8` | `char x 64 (char x 64, int &)` | [`vneg_gtz.8`](instructions/vneg.md) |
| `__builtin_aie2p_vsel16` | `short x 32 (short x 32, short x 32, unsigned)` | [`vsel.16`](instructions/vsel.md) |
| `__builtin_aie2p_vsel32` | `int x 16 (int x 16, int x 16, unsigned)` | [`vsel.32`](instructions/vsel.md) |
| `__builtin_aie2p_vsel8` | `char x 64 (char x 64, char x 64, int x 2)` | [`vsel.8`](instructions/vsel.md) |
| `__builtin_aie2p_vshift_I512_I512` | `int x 16 (int x 16, int x 16, int, int)` | [`vshift.align`](instructions/vshift-align.md) |
| `__builtin_aie2p_vshift_bf512_bf512` | `bfloat16 x 32 (bfloat16 x 32, bfloat16 x 32, int, int)` | [`vshift.align`](instructions/vshift-align.md) |
| `__builtin_aie2p_vshuffle` | `int x 16 (int x 16, int x 16, unsigned)` | [`vshuffle`](instructions/vshuffle.md) |
| `__builtin_aie2p_vshuffle_576_bfp16` | `void (char x 64, char x 8, char x 64, char x 8, int, char x 64 &, char x 8 &)` | [`vshuffle`](instructions/vshuffle.md) |
| `__builtin_aie2p_vsub_ge16` | `short x 32 (short x 32, short x 32, int, unsigned &)` | [`vsub_ge.16`](instructions/vsub-lt.md) |
| `__builtin_aie2p_vsub_ge32` | `int x 16 (int x 16, int x 16, int, unsigned &)` | [`vsub_ge.32`](instructions/vsub-lt.md) |
| `__builtin_aie2p_vsub_ge8` | `char x 64 (char x 64, char x 64, int, int &)` | [`vsub_ge.8`](instructions/vsub-lt.md) |
| `__builtin_aie2p_vsub_lt16` | `short x 32 (short x 32, short x 32, int, unsigned &)` | [`vsub_lt.16`](instructions/vsub-lt.md) |
| `__builtin_aie2p_vsub_lt32` | `int x 16 (int x 16, int x 16, int, unsigned &)` | [`vsub_lt.32`](instructions/vsub-lt.md) |
| `__builtin_aie2p_vsub_lt8` | `char x 64 (char x 64, char x 64, int, int &)` | [`vsub_lt.8`](instructions/vsub-lt.md) |
| `__builtin_aie2p_write_tm` | `void (int, void *)` | [`st.tm`](instructions/st-tm.md) |
| `__builtin_aiev2p_ext_I32_I64` | `int (int x 2, int)` | Peano cannot compile it |
| `__builtin_aiev2p_set_I64_I32` | `int x 2 (int, int)` | Peano cannot compile it |
| `__builtin_aiev2p_upd_I64_I32` | `int x 2 (int x 2, int, int)` | Peano cannot compile it |

<!-- end table -->
