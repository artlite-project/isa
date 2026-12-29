---
title: All instruction forms
summary: Every form of every instruction in one table, with its slot, the cycle of its result and the memory it touches.
---

A definition is one form of an instruction, with the name it has in llvm-aie (the names of forms that llvm-aie does not know follow the same
scheme). `${operand}` stands for a register or an immediate.

<!-- table: instructions -->

| assembly | definition | slot | result in cycle | memory, bytes |
|---|---|---|---|---|
| [`abs $d0, $s0`](abs.md) | `ABS` | alu | 1 | - |
| [`acq #$id, $s1`](acq.md) | `ACQ_mLockId_imm` | alu | - | - |
| [`acq $id, $s1`](acq.md) | `ACQ_mLockId_reg` | alu | - | - |
| [`acq.cond #$id, $s1, r26`](acq.md) | `ACQ_COND_mLockId_imm` | alu | - | - |
| [`acq.cond $id, $s1, r26`](acq.md) | `ACQ_COND_mLockId_reg` | alu | - | - |
| [`adc $d0, $s0, $s1`](add-sub.md) | `ADC` | alu | 1 | - |
| [`add $d0, $s0, #$imm`](add-immediate.md) | `ADD_add_r_ri` | alu | 1 | - |
| [`add $d0, $s0, $s1`](add-sub.md) | `ADD_alu_r_rr` | alu | 1 | - |
| [`add.nc $dst, $s0, #$imm`](add-nc.md) | `ADD_NC_mv_add_ri` | mv | 1 | - |
| [`add.nc $dst, $s0, $s1`](add-nc.md) | `ADD_NC_mv_add_rr` | mv | 1 | - |
| [`and $d0, $s0, $s1`](logic.md) | `AND` | alu | 1 | - |
| [`ashl $d0, $s0, $s1`](shift.md) | `ASHL` | alu | 1 | - |
| [`clb $d0, $s0`](count-bits.md) | `CLB` | alu | 1 | - |
| [`clz $d0, $s0`](count-bits.md) | `CLZ` | alu | 1 | - |
| [`divs $d0, r31, $s0, $s1`](divs.md) | `DIVS` | alu | 1 | - |
| [`done`](done.md) | `DONE` | alu | - | - |
| [`eq $d0, $s0, $s1`](compare.md) | `EQ` | alu | 1 | - |
| [`eqz $d0, $s0`](compare.md) | `EQZ` | alu | 1 | - |
| [`event #0`](event.md) | `EVENT_event0` | alu | - | - |
| [`event #1`](event.md) | `EVENT_event1` | alu | - | - |
| [`event.error`](event.md) | `EVENT_ERROR` | alu | - | - |
| [`event.warning`](event.md) | `EVENT_WARNING` | alu | - | - |
| [`extend.s16 $d0, $s0`](extend.md) | `EXTEND_s16` | alu | 1 | - |
| [`extend.s8 $d0, $s0`](extend.md) | `EXTEND_s8` | alu | 1 | - |
| [`extend.u16 $d0, $s0`](extend.md) | `EXTEND_u16` | alu | 1 | - |
| [`extend.u8 $d0, $s0`](extend.md) | `EXTEND_u8` | alu | 1 | - |
| [`ge $d0, $s0, $s1`](compare.md) | `GE` | alu | 1 | - |
| [`geu $d0, $s0, $s1`](compare.md) | `GEU` | alu | 1 | - |
| [`inv ${d0}.flt2fx, s3, $s0`](inv.md) | `INV_mOptConvDel_mRx` | alu | 4 | - |
| [`inv ${d0}.flt2fx, s3, ${s0}.fx2flt, s2`](inv.md) | `INV_mOptConvDel_mRx_mOptConv` | alu | 4 | - |
| [`inv $d0, $s0`](inv.md) | `INV_mRx` | alu | 4 | - |
| [`inv $d0, ${s0}.fx2flt, s2`](inv.md) | `INV_mRx_mOptConv` | alu | 4 | - |
| [`invsqrt ${d0}.flt2fx, s3, $s0`](invsqrt.md) | `INVSQRT_mOptConvDel_mRx` | alu | 4 | - |
| [`invsqrt ${d0}.flt2fx, s3, ${s0}.fx2flt, s2`](invsqrt.md) | `INVSQRT_mOptConvDel_mRx_mOptConv` | alu | 4 | - |
| [`invsqrt $d0, $s0`](invsqrt.md) | `INVSQRT_mRx` | alu | 4 | - |
| [`invsqrt $d0, ${s0}.fx2flt, s2`](invsqrt.md) | `INVSQRT_mRx_mOptConv` | alu | 4 | - |
| [`j $a`](j.md) | `J_alumv_or` | alu | - | - |
| [`j #$i`](j.md) | `J_lng` | lng | - | - |
| [`jl $a`](jl.md) | `JL_alumv_or` | alu | - | - |
| [`jl #$i`](jl.md) | `JL_lng` | lng | - | - |
| [`jnz $s0, #$i`](jcond.md) | `JNZ` | lng | - | - |
| [`jnzd $d0, $s0, $a`](jnzd.md) | `JNZD` | alu | 1 | - |
| [`jz $s0, #$i`](jcond.md) | `JZ` | lng | - | - |
| [`lda $dst, [$ptr, $dj]`](lda-scalar.md) | `LDA_dms_lda_idx` | lda | 7 | load 4 |
| [`lda $dst, [$ptr, #$imm]`](lda-scalar.md) | `LDA_dms_lda_idx_imm` | lda | 7 | load 4 |
| [`lda $dst, [$ptr], $mod`](lda-scalar.md) | `LDA_dms_lda_pstm_nrm` | lda | 7 | load 4 |
| [`lda $dst, [$ptr], #$imm`](lda-scalar.md) | `LDA_dms_lda_pstm_nrm_imm` | lda | 7 | load 4 |
| [`lda $dst, [sp, #$imm]`](lda-scalar.md) | `LDA_dms_lda_spill` | lda | 7 | load 4 |
| [`lda $dst, [$ptr, $dj]`](lda-scalar.md) | `LDA_dmv_lda_q_idx` | lda | 7 | load 16 |
| [`lda $dst, [$ptr, #$imm]`](lda-scalar.md) | `LDA_dmv_lda_q_idx_imm` | lda | 7 | load 16 |
| [`lda $dst, [$ptr], $mod`](lda-scalar.md) | `LDA_dmv_lda_q_pstm_nrm` | lda | 7 | load 16 |
| [`lda $dst, [$ptr], #$imm`](lda-scalar.md) | `LDA_dmv_lda_q_pstm_nrm_imm` | lda | 7 | load 16 |
| [`lda $dst, [sp, #$imm]`](lda-scalar.md) | `LDA_dmv_lda_q_spill` | lda | 7 | load 16 |
| [`lda.2d $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_dms_lda` | lda | 7 | load 4 |
| [`lda.2d $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_dmv_lda_q` | lda | 7 | load 16 |
| [`lda.2d.s16 $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_s16` | lda | 7 | load 2 |
| [`lda.2d.s8 $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_s8` | lda | 7 | load 1 |
| [`lda.2d.u16 $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_u16` | lda | 7 | load 2 |
| [`lda.2d.u8 $dst, [$ptr], $mod`](lda-2d.md) | `LDA_2D_u8` | lda | 7 | load 1 |
| [`lda.3d $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_dms_lda` | lda | 7 | load 4 |
| [`lda.3d $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_dmv_lda_q` | lda | 7 | load 16 |
| [`lda.3d.s16 $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_s16` | lda | 7 | load 2 |
| [`lda.3d.s8 $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_s8` | lda | 7 | load 1 |
| [`lda.3d.u16 $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_u16` | lda | 7 | load 2 |
| [`lda.3d.u8 $dst, [$ptr], $mod`](lda-3d.md) | `LDA_3D_u8` | lda | 7 | load 1 |
| [`lda.s16 $dst, [$ptr, $dj]`](lda-ext.md) | `LDA_s16_idx` | lda | 7 | load 2 |
| [`lda.s16 $dst, [$ptr, #$imm]`](lda-ext.md) | `LDA_s16_idx_imm` | lda | 7 | load 2 |
| [`lda.s16 $dst, [$ptr], $mod`](lda-ext.md) | `LDA_s16_pstm_nrm` | lda | 7 | load 2 |
| [`lda.s16 $dst, [$ptr], #$imm`](lda-ext.md) | `LDA_s16_pstm_nrm_imm` | lda | 7 | load 2 |
| [`lda.s8 $dst, [$ptr, $dj]`](lda-ext.md) | `LDA_s8_idx` | lda | 7 | load 1 |
| [`lda.s8 $dst, [$ptr, #$imm]`](lda-ext.md) | `LDA_s8_idx_imm` | lda | 7 | load 1 |
| [`lda.s8 $dst, [$ptr], $mod`](lda-ext.md) | `LDA_s8_pstm_nrm` | lda | 7 | load 1 |
| [`lda.s8 $dst, [$ptr], #$imm`](lda-ext.md) | `LDA_s8_pstm_nrm_imm` | lda | 7 | load 1 |
| [`lda.tm $dst, [$ptr, $dj]`](lda-tm.md) | `LDA_TM_idx` | lda | 7 | - |
| [`lda.tm $dst, [$ptr, #$imm]`](lda-tm.md) | `LDA_TM_idx_imm` | lda | 7 | - |
| [`lda.tm $dst, [$ptr], $mod`](lda-tm.md) | `LDA_TM_pstm_nrm` | lda | 7 | - |
| [`lda.tm $dst, [$ptr], #$imm`](lda-tm.md) | `LDA_TM_pstm_nrm_imm` | lda | 7 | - |
| [`lda.tm.2d $dst, [$ptr], $mod`](lda-tm.md) | `LDA_TM_2D` | lda | 7 | - |
| [`lda.tm.3d $dst, [$ptr], $mod`](lda-tm.md) | `LDA_TM_3D` | lda | 7 | - |
| [`lda.u16 $dst, [$ptr, $dj]`](lda-ext.md) | `LDA_u16_idx` | lda | 7 | load 2 |
| [`lda.u16 $dst, [$ptr, #$imm]`](lda-ext.md) | `LDA_u16_idx_imm` | lda | 7 | load 2 |
| [`lda.u16 $dst, [$ptr], $mod`](lda-ext.md) | `LDA_u16_pstm_nrm` | lda | 7 | load 2 |
| [`lda.u16 $dst, [$ptr], #$imm`](lda-ext.md) | `LDA_u16_pstm_nrm_imm` | lda | 7 | load 2 |
| [`lda.u8 $dst, [$ptr, $dj]`](lda-ext.md) | `LDA_u8_idx` | lda | 7 | load 1 |
| [`lda.u8 $dst, [$ptr, #$imm]`](lda-ext.md) | `LDA_u8_idx_imm` | lda | 7 | load 1 |
| [`lda.u8 $dst, [$ptr], $mod`](lda-ext.md) | `LDA_u8_pstm_nrm` | lda | 7 | load 1 |
| [`lda.u8 $dst, [$ptr], #$imm`](lda-ext.md) | `LDA_u8_pstm_nrm_imm` | lda | 7 | load 1 |
| [`lshl $d0, $s0, $s1`](shift.md) | `LSHL` | alu | 1 | - |
| [`lt $d0, $s0, $s1`](compare.md) | `LT` | alu | 1 | - |
| [`ltu $d0, $s0, $s1`](compare.md) | `LTU` | alu | 1 | - |
| [`mac $d0, $a0, $s0, $s1`](mul.md) | `MAC` | alu | 2 | - |
| [`mov $d0, ${s0}.flt2fx, s3`](mov-float-fixed.md) | `MOV_alu_mv_alu_flt2fx` | alu | 2 | - |
| [`mov $d0, ${s0}.fx2flt, s2`](mov-float-fixed.md) | `MOV_alu_mv_alu_fx2flt` | alu | 2 | - |
| [`mov $dst, #$i`](mov-imm.md) | `MOV_alu_mv_mv_mv_cg` | mv | 1 | - |
| [`mov $dst, cntr`](mov-cntr.md) | `MOV_alu_mv_mv_mv_cntr2l` | mv | 1 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_eh_to_eh` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_eh_to_el` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_eh_to_r` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_el_to_eh` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_el_to_el` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_el_to_r` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_r_to_eh` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_e_mv_r_to_el` | mv | 2 | - |
| [`mov $dst, $src`](mov.md) | `MOV_alu_mv_mv_mv_scl` | mv | 1 | - |
| [`mov $dst, ss`](stream-read.md) | `MOV_lda` | lda | 7 | - |
| [`mov ms, $src`](stream-write.md) | `MOV_st_mMStream_tlast_imm` | st | - | - |
| [`mov ms, $src, r28`](stream-write.md) | `MOV_st_mMStream_tlast_reg` | st | - | - |
| [`mov.cph ms, $addr, #$nw, #$op, $id`](mov-control-header.md) | `MOV_CPH_mMStream_tlast_imm` | st | - | - |
| [`mov.cph ms, $addr, #$nw, #$op, $id, r28`](mov-control-header.md) | `MOV_CPH_mMStream_tlast_reg` | st | - | - |
| [`mov.cph.nb ms, $addr, #$nw, #$op, $id`](mov-control-header.md) | `MOV_CPH_nb_mMStream_tlast_imm` | st | - | - |
| [`mov.cph.nb ms, $addr, #$nw, #$op, $id, r28`](mov-control-header.md) | `MOV_CPH_nb_mMStream_tlast_reg` | st | - | - |
| [`mov.cph.nb.tlast ms, $addr, #$nw, #$op, $id`](mov-control-header.md) | `MOV_CPH_nb_tlast` | st | - | - |
| [`mov.cph.tlast ms, $addr, #$nw, #$op, $id`](mov-control-header.md) | `MOV_CPH_tlast` | st | - | - |
| [`mov.d1 $dst, $src`](mov-delayed.md) | `MOV_d1` | mv | 2 | - |
| [`mov.d2 $dst, $src`](mov-delayed.md) | `MOV_d2` | mv | 3 | - |
| [`mov.d3 $dst, $src`](mov-delayed.md) | `MOV_d3` | mv | 4 | - |
| [`mov.d4 $dst, $src`](mov-delayed.md) | `MOV_d4` | mv | 5 | - |
| [`mov.d5 $dst, $src`](mov-delayed.md) | `MOV_d5` | mv | 6 | - |
| [`mov.d6 $dst, $src`](mov-delayed.md) | `MOV_d6` | mv | 7 | - |
| [`mov.nb $dst, ss`](stream-read.md) | `MOV_nb_lda` | lda | 7 | - |
| [`mov.nb ms, $src`](stream-write.md) | `MOV_nb_st_mMStream_tlast_imm` | st | - | - |
| [`mov.nb ms, $src, r28`](stream-write.md) | `MOV_nb_st_mMStream_tlast_reg` | st | - | - |
| [`mov.nb.tlast ms, $src`](stream-write.md) | `MOV_nb_tlast` | st | - | - |
| [`mov.ph ms, $id, #$pcktType`](mov-packet-header.md) | `MOV_PH_mMStream_tlast_imm` | st | - | - |
| [`mov.ph ms, $id, #$pcktType, r28`](mov-packet-header.md) | `MOV_PH_mMStream_tlast_reg` | st | - | - |
| [`mov.ph.nb ms, $id, #$pcktType`](mov-packet-header.md) | `MOV_PH_nb_mMStream_tlast_imm` | st | - | - |
| [`mov.ph.nb ms, $id, #$pcktType, r28`](mov-packet-header.md) | `MOV_PH_nb_mMStream_tlast_reg` | st | - | - |
| [`mov.ph.nb.tlast ms, $id, #$pcktType`](mov-packet-header.md) | `MOV_PH_nb_tlast` | st | - | - |
| [`mov.ph.tlast ms, $id, #$pcktType`](mov-packet-header.md) | `MOV_PH_tlast` | st | - | - |
| [`mov.tlast ms, $src`](stream-write.md) | `MOV_tlast` | st | - | - |
| [`mova $dst, #$i`](mov-imm.md) | `MOVA` | lda | 1 | - |
| [`movs $dst, $src`](movs.md) | `MOVS` | st | 1 | - |
| [`movx $dst, #$i`](mov-imm.md) | `MOVX_alu_cg` | alu | 1 | - |
| [`movx $dst, #$src`](movx-cr.md) | `MOVX_mvx_cr_imm` | alu | 1 | - |
| [`movx $dst, $src`](movx-cr.md) | `MOVX_mvx_cr_r` | alu | 1 | - |
| [`movxm $dst, #$i`](mov-imm.md) | `MOVXM` | lng | 1 | - |
| [`msc $d0, $a0, $s0, $s1`](mul.md) | `MSC` | alu | 2 | - |
| [`mul $d0, $s0, $s1`](mul.md) | `MUL` | alu | 2 | - |
| [`ne $d0, $s0, $s1`](compare.md) | `NE` | alu | 1 | - |
| [`nez $d0, $s0`](compare.md) | `NEZ` | alu | 1 | - |
| [`nop`](nop.md) | `NOP` | nop | - | - |
| [`nopa`](nop.md) | `NOPA` | lda | - | - |
| [`nopb`](nop.md) | `NOPB` | ldb | - | - |
| [`nopm`](nop.md) | `NOPM` | mv | - | - |
| [`nops`](nop.md) | `NOPS` | st | - | - |
| [`nopv`](nop.md) | `NOPV` | vec | - | - |
| [`nopx`](nop.md) | `NOPX` | alu | - | - |
| [`nopxm`](nop.md) | `NOPXM` | lng | - | - |
| [`or $d0, $s0, $s1`](logic.md) | `OR` | alu | 1 | - |
| [`padda [$ptr], $mod`](padd.md) | `PADDA_pstm_nrm` | lda | - | - |
| [`padda [$ptr], #$imm`](padd.md) | `PADDA_pstm_nrm_imm` | lda | - | - |
| [`padda.2d [$ptr], $mod`](padd-2d.md) | `PADDA_2D` | lda | - | - |
| [`padda.3d [$ptr], $mod`](padd-3d.md) | `PADDA_3D` | lda | - | - |
| [`paddb [$ptr], $mod`](padd.md) | `PADDB_pstm_nrm` | ldb | - | - |
| [`paddb [$ptr], #$imm`](padd.md) | `PADDB_pstm_nrm_imm` | ldb | - | - |
| [`paddb.2d [$ptr], $mod`](padd-2d.md) | `PADDB_2D` | ldb | - | - |
| [`paddb.3d [$ptr], $mod`](padd-3d.md) | `PADDB_3D` | ldb | - | - |
| [`padds [$ptr], $mod`](padd.md) | `PADDS_pstm_nrm` | st | - | - |
| [`padds [$ptr], #$imm`](padd.md) | `PADDS_pstm_nrm_imm` | st | - | - |
| [`padds.2d [$ptr], $mod`](padd-2d.md) | `PADDS_2D` | st | - | - |
| [`padds.3d [$ptr], $mod`](padd-3d.md) | `PADDS_3D` | st | - | - |
| [`paddxm [sp], $mod`](paddxm.md) | `PADDXM_pstm_sp` | lng | - | - |
| [`paddxm [sp], #$imm`](paddxm.md) | `PADDXM_pstm_sp_imm` | lng | - | - |
| [`popcount $d0, $s0`](count-bits.md) | `POPCOUNT` | alu | 1 | - |
| [`rel #$id, $s1`](rel.md) | `REL_mLockId_imm` | alu | - | - |
| [`rel $id, $s1`](rel.md) | `REL_mLockId_reg` | alu | - | - |
| [`rel.cond #$id, $s1, r26`](rel.md) | `REL_COND_mLockId_imm` | alu | - | - |
| [`rel.cond $id, $s1, r26`](rel.md) | `REL_COND_mLockId_reg` | alu | - | - |
| [`ret lr`](ret.md) | `RET` | alu | - | - |
| [`sbc $d0, $s0, $s1`](add-sub.md) | `SBC` | alu | 1 | - |
| [`sel.eqz $d0, $s0, $s1, r27`](select.md) | `SEL_EQZ` | alu | 1 | - |
| [`sel.nez $d0, $s0, $s1, r27`](select.md) | `SEL_NEZ` | alu | 1 | - |
| [`sqrt ${d0}.flt2fx, s3, $s0`](sqrt.md) | `SQRT_mOptConvDel_mRx` | alu | 4 | - |
| [`sqrt ${d0}.flt2fx, s3, ${s0}.fx2flt, s2`](sqrt.md) | `SQRT_mOptConvDel_mRx_mOptConv` | alu | 4 | - |
| [`sqrt $d0, $s0`](sqrt.md) | `SQRT_mRx` | alu | 4 | - |
| [`sqrt $d0, ${s0}.fx2flt, s2`](sqrt.md) | `SQRT_mRx_mOptConv` | alu | 4 | - |
| [`st $src, [$ptr, $dj]`](st-scalar.md) | `ST_dms_sts_idx` | st | - | store 4 |
| [`st $src, [$ptr, #$imm]`](st-scalar.md) | `ST_dms_sts_idx_imm` | st | - | store 4 |
| [`st $src, [$ptr], $mod`](st-scalar.md) | `ST_dms_sts_pstm_nrm` | st | - | store 4 |
| [`st $src, [$ptr], #$imm`](st-scalar.md) | `ST_dms_sts_pstm_nrm_imm` | st | - | store 4 |
| [`st $src, [sp, #$imm]`](st-scalar.md) | `ST_dms_sts_spill` | st | - | store 4 |
| [`st $src, [$ptr, $dj]`](st-scalar.md) | `ST_dmv_sts_q_idx` | st | - | store 16 |
| [`st $src, [$ptr, #$imm]`](st-scalar.md) | `ST_dmv_sts_q_idx_imm` | st | - | store 16 |
| [`st $src, [$ptr], $mod`](st-scalar.md) | `ST_dmv_sts_q_pstm_nrm` | st | - | store 16 |
| [`st $src, [$ptr], #$imm`](st-scalar.md) | `ST_dmv_sts_q_pstm_nrm_imm` | st | - | store 16 |
| [`st $src, [sp, #$imm]`](st-scalar.md) | `ST_dmv_sts_q_spill` | st | - | store 16 |
| [`st.2d $src, [$ptr], $mod`](st-2d.md) | `ST_2D_dms_sts` | st | - | store 4 |
| [`st.2d $src, [$ptr], $mod`](st-2d.md) | `ST_2D_dmv_sts_q` | st | - | store 16 |
| [`st.2d.s16 $src, [$ptr], $mod`](st-2d.md) | `ST_2D_s16` | lda | - | load 2 store 2 |
| [`st.2d.s8 $src, [$ptr], $mod`](st-2d.md) | `ST_2D_s8` | lda | - | load 1 store 1 |
| [`st.3d $src, [$ptr], $mod`](st-3d.md) | `ST_3D_dms_sts` | st | - | store 4 |
| [`st.3d $src, [$ptr], $mod`](st-3d.md) | `ST_3D_dmv_sts_q` | st | - | store 16 |
| [`st.3d.s16 $src, [$ptr], $mod`](st-3d.md) | `ST_3D_s16` | lda | - | load 2 store 2 |
| [`st.3d.s8 $src, [$ptr], $mod`](st-3d.md) | `ST_3D_s8` | lda | - | load 1 store 1 |
| [`st.s16 $src, [$ptr, $dj]`](st-part.md) | `ST_s16_idx` | lda | - | load 2 store 2 |
| [`st.s16 $src, [$ptr, #$imm]`](st-part.md) | `ST_s16_idx_imm` | lda | - | load 2 store 2 |
| [`st.s16 $src, [$ptr], $mod`](st-part.md) | `ST_s16_pstm_nrm` | lda | - | load 2 store 2 |
| [`st.s16 $src, [$ptr], #$imm`](st-part.md) | `ST_s16_pstm_nrm_imm` | lda | - | load 2 store 2 |
| [`st.s8 $src, [$ptr, $dj]`](st-part.md) | `ST_s8_idx` | lda | - | load 1 store 1 |
| [`st.s8 $src, [$ptr, #$imm]`](st-part.md) | `ST_s8_idx_imm` | lda | - | load 1 store 1 |
| [`st.s8 $src, [$ptr], $mod`](st-part.md) | `ST_s8_pstm_nrm` | lda | - | load 1 store 1 |
| [`st.s8 $src, [$ptr], #$imm`](st-part.md) | `ST_s8_pstm_nrm_imm` | lda | - | load 1 store 1 |
| [`st.tm $src, [$ptr, $dj]`](st-tm.md) | `ST_TM_idx` | st | - | - |
| [`st.tm $src, [$ptr, #$imm]`](st-tm.md) | `ST_TM_idx_imm` | st | - | - |
| [`st.tm $src, [$ptr], $mod`](st-tm.md) | `ST_TM_pstm_nrm` | st | - | - |
| [`st.tm $src, [$ptr], #$imm`](st-tm.md) | `ST_TM_pstm_nrm_imm` | st | - | - |
| [`st.tm.2d $src, [$ptr], $mod`](st-tm.md) | `ST_TM_2D` | st | - | - |
| [`st.tm.3d $src, [$ptr], $mod`](st-tm.md) | `ST_TM_3D` | st | - | - |
| [`sub $d0, $s0, $s1`](add-sub.md) | `SUB` | alu | 1 | - |
| [`vabs_gtz.16 $d, r16, $s2, vaddsign0`](vabs.md) | `VABS_GTZ_16_vaddSign0` | mv | 2 | - |
| [`vabs_gtz.16 $d, r16, $s2, vaddsign1`](vabs.md) | `VABS_GTZ_16_vaddSign1` | mv | 2 | - |
| [`vabs_gtz.32 $d, r16, $s2, vaddsign0`](vabs.md) | `VABS_GTZ_32_vaddSign0` | mv | 2 | - |
| [`vabs_gtz.32 $d, r16, $s2, vaddsign1`](vabs.md) | `VABS_GTZ_32_vaddSign1` | mv | 2 | - |
| [`vabs_gtz.8 $d, r17:r16, $s2, vaddsign0`](vabs.md) | `VABS_GTZ_8_vaddSign0` | mv | 2 | - |
| [`vabs_gtz.8 $d, r17:r16, $s2, vaddsign1`](vabs.md) | `VABS_GTZ_8_vaddSign1` | mv | 2 | - |
| [`vabs_gtz.sz3 $d, $s2, vaddsign0`](vabs.md) | `VABS_GTZ_sz3_vaddSign0` | mv | 2 | - |
| [`vabs_gtz.sz3 $d, $s2, vaddsign1`](vabs.md) | `VABS_GTZ_sz3_vaddSign1` | mv | 2 | - |
| [`vadd $dst, $acc1, $acc2, $acc`](vadd-acc.md) | `VADD_vmac_cm2_add_reg` | vec | 6 | - |
| [`vadd $dst, $acc1, scd[r31], $acc`](vadd-cascade.md) | `VADD_vmac_cm2_add_scd` | vec | 6 | - |
| [`vadd $dst, $acc1, scd[r31++], $acc`](vadd-cascade.md) | `VADD_vmac_cm2_add_scd_incr` | vec | 6 | - |
| [`vadd.16 $d, $s1, $s2`](vadd.md) | `VADD_16` | mv | 2 | - |
| [`vadd.32 $d, $s1, $s2`](vadd.md) | `VADD_32` | mv | 2 | - |
| [`vadd.8 $d, $s1, $s2`](vadd.md) | `VADD_8` | mv | 2 | - |
| [`vadd.f $dst, $acc1, $acc2, $acc`](vadd-f.md) | `VADD_f_vmac_cm2_add_reg` | vec | 6 | - |
| [`vadd.f $dst, $acc1, scd[r31], $acc`](vadd-cascade.md) | `VADD_f_vmac_cm2_add_scd` | vec | 6 | - |
| [`vadd.f $dst, $acc1, scd[r31++], $acc`](vadd-cascade.md) | `VADD_f_vmac_cm2_add_scd_incr` | vec | 6 | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmac $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMAC_vmac_cm2_add_reg_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmac $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMAC_vmac_cm2_add_scd_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vaddmac-f.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vaddmac-f.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmac.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMAC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, $acc2, $s1, $s2,$acc`](vaddmac.md) | `VADDMSC_vmac_cm2_add_reg_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31++], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_incr_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_X_Y` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_QX` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_QY` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_X` | vec | - | - |
| [`vaddmsc $dst, $acc1, scd[r31], $s1, $s2,$acc`](vaddmac-cascade.md) | `VADDMSC_vmac_cm2_add_scd_vmul_cm_core_Y_Y` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vaddmac-f.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vaddmac-f.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_reg_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_incr_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_X_X` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bf_vmac_cm2_add_scd_vmul_bf_core_Y_Y` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, $acc2, $s1, $s2, $acc`](vmac-bfp.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_reg_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31++], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_incr_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EX` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_EY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EX_QEY` | vec | - | - |
| [`vaddmsc.f $dst, $acc1, scd[r31], $s1, $s2, $acc`](vaddmac-cascade.md) | `VADDMSC_f_vaddmac_bfp_vmac_cm2_add_scd_vmul_bfp_core_EY_QEX` | vec | - | - |
| [`vaddsub.16 $d, $s1, $s2, $sel`](vaddsub.md) | `VADDSUB_16` | mv | 2 | - |
| [`vaddsub.32 $d, $s1, $s2, $sel`](vaddsub.md) | `VADDSUB_32` | mv | 2 | - |
| [`vaddsub.8 $d, $s1, $s2, $sel`](vaddsub.md) | `VADDSUB_8` | mv | 2 | - |
| [`vaddsub.sz3 $d, $s1, $s2`](vaddsub.md) | `VADDSUB_sz3` | mv | 2 | - |
| [`vband $d, $s1, $s2`](vbitwise.md) | `VBAND` | mv | 2 | - |
| [`vbcst.16 $dst, $src`](vbcst.md) | `VBCST_16` | mv | 2 | - |
| [`vbcst.32 $dst, $src`](vbcst.md) | `VBCST_32` | mv | 2 | - |
| [`vbcst.64 $dst, $src`](vbcst.md) | `VBCST_64` | mv | 2 | - |
| [`vbcst.8 $dst, $src`](vbcst.md) | `VBCST_8` | mv | 2 | - |
| [`vbcstshfl.16 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_16_vec_broadcast_shuffle_bm` | mv | 2 | - |
| [`vbcstshfl.16 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_16_vec_broadcast_shuffle_x` | mv | 2 | - |
| [`vbcstshfl.32 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_32_vec_broadcast_shuffle_bm` | mv | 2 | - |
| [`vbcstshfl.32 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_32_vec_broadcast_shuffle_x` | mv | 2 | - |
| [`vbcstshfl.64 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_64_vec_broadcast_shuffle_bm` | mv | 2 | - |
| [`vbcstshfl.64 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_64_vec_broadcast_shuffle_x` | mv | 2 | - |
| [`vbcstshfl.8 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_8_vec_broadcast_shuffle_bm` | mv | 2 | - |
| [`vbcstshfl.8 $dst, $src, r29`](vbcstshfl.md) | `VBCSTSHFL_8_vec_broadcast_shuffle_x` | mv | 2 | - |
| [`vbneg_ltz.s16 $d, r16, $s2`](vbneg.md) | `VBNEG_LTZ_s16` | mv | 2 | - |
| [`vbneg_ltz.s32 $d, r16, $s2`](vbneg.md) | `VBNEG_LTZ_s32` | mv | 2 | - |
| [`vbneg_ltz.s8 $d, r17:r16, $s2`](vbneg.md) | `VBNEG_LTZ_s8` | mv | 2 | - |
| [`vbneg_ltz.sz3 $d, $s2`](vbneg.md) | `VBNEG_LTZ_sz3` | mv | 2 | - |
| [`vbor $d, $s1, $s2`](vbitwise.md) | `VBOR` | mv | 2 | - |
| [`vclr $dst`](vclr.md) | `VCLR` | vec | 6 | - |
| [`vconv.bf16.fp32 $dst, $src`](vconv-bf16-fp32.md) | `VCONV_bf16_fp32_mv_w_srs_bf` | st | 2 | - |
| [`vconv.bf16.fp32 $dst, $src`](vconv-bf16-fp32.md) | `VCONV_bf16_fp32_mv_x_srs_bf` | st | 2 | - |
| [`vconv.bfp16ebs16.ebs8 $dst, $src`](vconv-bfp16ebs16-ebs8.md) | `VCONV_bfp16ebs16_ebs8` | st | 4 | - |
| [`vconv.bfp16ebs16.fp32 $dst, $src`](vconv-bfp-fp32.md) | `VCONV_bfp16ebs16_fp32` | st | 4 | - |
| [`vconv.bfp16ebs16.last $dst`](vconv-bfp16ebs16-ebs8.md) | `VCONV_bfp16ebs16_last` | st | 4 | - |
| [`vconv.bfp16ebs8.fp32 $dst, $src`](vconv-bfp-fp32.md) | `VCONV_bfp16ebs8_fp32` | st | 4 | - |
| [`vconv.fp32.bf16 $dst, $src`](vconv-fp32-bf16.md) | `VCONV_fp32_bf16_mv_ups_wbf` | mv | 2 | - |
| [`vconv.fp32.bf16 $dst, $src`](vconv-fp32-bf16.md) | `VCONV_fp32_bf16_mv_ups_xbf` | mv | 2 | - |
| [`veqz.16 $cmp, $s2`](veqz.md) | `VEQZ_16` | mv | 2 | - |
| [`veqz.32 $cmp, $s2`](veqz.md) | `VEQZ_32` | mv | 2 | - |
| [`veqz.8 $cmp, $s2`](veqz.md) | `VEQZ_8` | mv | 2 | - |
| [`vexp2 $dst, $src`](vexp2.md) | `VEXP2` | mv | 2 | - |
| [`vextbcst.128 $dst, $s1, #$idx`](vextbcst.md) | `VEXTBCST_128_vec_extract_broadcast_imm` | mv | 2 | - |
| [`vextbcst.128 $dst, $s1, $idx`](vextbcst.md) | `VEXTBCST_128_vec_extract_broadcast_r` | mv | 2 | - |
| [`vextbcst.16 $dst, $s1, #$idx`](vextbcst.md) | `VEXTBCST_16_vec_extract_broadcast_imm` | mv | 2 | - |
| [`vextbcst.16 $dst, $s1, $idx`](vextbcst.md) | `VEXTBCST_16_vec_extract_broadcast_r` | mv | 2 | - |
| [`vextbcst.32 $dst, $s1, #$idx`](vextbcst.md) | `VEXTBCST_32_vec_extract_broadcast_imm` | mv | 2 | - |
| [`vextbcst.32 $dst, $s1, $idx`](vextbcst.md) | `VEXTBCST_32_vec_extract_broadcast_r` | mv | 2 | - |
| [`vextbcst.64 $dst, $s1, #$idx`](vextbcst.md) | `VEXTBCST_64_vec_extract_broadcast_imm` | mv | 2 | - |
| [`vextbcst.64 $dst, $s1, $idx`](vextbcst.md) | `VEXTBCST_64_vec_extract_broadcast_r` | mv | 2 | - |
| [`vextbcst.8 $dst, $s1, #$idx`](vextbcst.md) | `VEXTBCST_8_vec_extract_broadcast_imm` | mv | 2 | - |
| [`vextbcst.8 $dst, $s1, $idx`](vextbcst.md) | `VEXTBCST_8_vec_extract_broadcast_r` | mv | 2 | - |
| [`vextbcstshfl.128 $dst, $s1, $idx, r29`](vextbcstshfl.md) | `VEXTBCSTSHFL_128` | mv | 2 | - |
| [`vextbcstshfl.16 $dst, $s1, $idx, r29`](vextbcstshfl.md) | `VEXTBCSTSHFL_16` | mv | 2 | - |
| [`vextbcstshfl.32 $dst, $s1, $idx, r29`](vextbcstshfl.md) | `VEXTBCSTSHFL_32` | mv | 2 | - |
| [`vextbcstshfl.64 $dst, $s1, $idx, r29`](vextbcstshfl.md) | `VEXTBCSTSHFL_64` | mv | 2 | - |
| [`vextract.16 $dst, $s1, #$idx, vaddsign0`](vextract.md) | `VEXTRACT_16_vec_extract_imm_vaddSign0` | mv | 2 | - |
| [`vextract.16 $dst, $s1, #$idx, vaddsign1`](vextract.md) | `VEXTRACT_16_vec_extract_imm_vaddSign1` | mv | 2 | - |
| [`vextract.16 $dst, $s1, $idx, vaddsign0`](vextract.md) | `VEXTRACT_16_vec_extract_r_vaddSign0` | mv | 2 | - |
| [`vextract.16 $dst, $s1, $idx, vaddsign1`](vextract.md) | `VEXTRACT_16_vec_extract_r_vaddSign1` | mv | 2 | - |
| [`vextract.32 $dst, $s1, #$idx, vaddsign0`](vextract.md) | `VEXTRACT_32_vec_extract_imm_vaddSign0` | mv | 2 | - |
| [`vextract.32 $dst, $s1, #$idx, vaddsign1`](vextract.md) | `VEXTRACT_32_vec_extract_imm_vaddSign1` | mv | 2 | - |
| [`vextract.32 $dst, $s1, $idx, vaddsign0`](vextract.md) | `VEXTRACT_32_vec_extract_r_vaddSign0` | mv | 2 | - |
| [`vextract.32 $dst, $s1, $idx, vaddsign1`](vextract.md) | `VEXTRACT_32_vec_extract_r_vaddSign1` | mv | 2 | - |
| [`vextract.64 $dst, $s1, #$idx, vaddsign0`](vextract.md) | `VEXTRACT_64_vec_extract_imm_vaddSign0` | mv | 2 | - |
| [`vextract.64 $dst, $s1, #$idx, vaddsign1`](vextract.md) | `VEXTRACT_64_vec_extract_imm_vaddSign1` | mv | 2 | - |
| [`vextract.64 $dst, $s1, $idx, vaddsign0`](vextract.md) | `VEXTRACT_64_vec_extract_r_vaddSign0` | mv | 2 | - |
| [`vextract.64 $dst, $s1, $idx, vaddsign1`](vextract.md) | `VEXTRACT_64_vec_extract_r_vaddSign1` | mv | 2 | - |
| [`vextract.8 $dst, $s1, #$idx, vaddsign0`](vextract.md) | `VEXTRACT_8_vec_extract_imm_vaddSign0` | mv | 2 | - |
| [`vextract.8 $dst, $s1, #$idx, vaddsign1`](vextract.md) | `VEXTRACT_8_vec_extract_imm_vaddSign1` | mv | 2 | - |
| [`vextract.8 $dst, $s1, $idx, vaddsign0`](vextract.md) | `VEXTRACT_8_vec_extract_r_vaddSign0` | mv | 2 | - |
| [`vextract.8 $dst, $s1, $idx, vaddsign1`](vextract.md) | `VEXTRACT_8_vec_extract_r_vaddSign1` | mv | 2 | - |
| [`vfloor.s32.bf16 $dst, $src[$imm], $shft`](vfloor.md) | `VFLOOR_s32_bf16_mv_float_to_int_bm` | st | 2 | - |
| [`vfloor.s32.bf16 $dst, $src, $shft`](vfloor.md) | `VFLOOR_s32_bf16_mv_float_to_int_w` | st | 2 | - |
| [`vge.16 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VGE_16_vaddSign0` | mv | 2 | - |
| [`vge.16 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VGE_16_vaddSign1` | mv | 2 | - |
| [`vge.32 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VGE_32_vaddSign0` | mv | 2 | - |
| [`vge.32 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VGE_32_vaddSign1` | mv | 2 | - |
| [`vge.8 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VGE_8_vaddSign0` | mv | 2 | - |
| [`vge.8 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VGE_8_vaddSign1` | mv | 2 | - |
| [`vge.bf16 $cmp, $s1, $s2`](vlt.md) | `VGE_bf16` | mv | 2 | - |
| [`vinsert.16 $dst, $s1, #0, $src`](vinsert.md) | `VINSERT_16_mIdxImm0` | mv | 2 | - |
| [`vinsert.16 $dst, $s1, r29, $src`](vinsert.md) | `VINSERT_16_mR29_insert` | mv | 2 | - |
| [`vinsert.32 $dst, $s1, #0, $src`](vinsert.md) | `VINSERT_32_mIdxImm0` | mv | 2 | - |
| [`vinsert.32 $dst, $s1, r29, $src`](vinsert.md) | `VINSERT_32_mR29_insert` | mv | 2 | - |
| [`vinsert.64 $dst, $s1, #0, $src`](vinsert.md) | `VINSERT_64_mIdxImm0` | mv | 2 | - |
| [`vinsert.64 $dst, $s1, r29, $src`](vinsert.md) | `VINSERT_64_mR29_insert` | mv | 2 | - |
| [`vinsert.8 $dst, $s1, #0, $src`](vinsert.md) | `VINSERT_8_mIdxImm0` | mv | 2 | - |
| [`vinsert.8 $dst, $s1, r29, $src`](vinsert.md) | `VINSERT_8_mR29_insert` | mv | 2 | - |
| [`vlda $dst, [$ptr, $dj]`](vld.md) | `VLDA_dmw_lda_w_idx` | lda | 7 | load 32 |
| [`vlda $dst, [$ptr, #$imm]`](vld.md) | `VLDA_dmw_lda_w_idx_imm` | lda | 7 | load 32 |
| [`vlda $dst, [$ptr], $mod`](vld.md) | `VLDA_dmw_lda_w_pstm_nrm` | lda | 7 | load 32 |
| [`vlda $dst, [$ptr], #$imm`](vld.md) | `VLDA_dmw_lda_w_pstm_nrm_imm` | lda | 7 | load 32 |
| [`vlda $dst, [sp, #$imm]`](vld.md) | `VLDA_dmw_lda_w_spill` | lda | 7 | load 32 |
| [`vlda $dst, [$ptr, $dj]`](vld.md) | `VLDA_dmx_lda_bm_idx` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr, #$imm]`](vld.md) | `VLDA_dmx_lda_bm_idx_imm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], $mod`](vld.md) | `VLDA_dmx_lda_bm_pstm_nrm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], #$imm`](vld.md) | `VLDA_dmx_lda_bm_pstm_nrm_imm` | lda | 7 | load 64 |
| [`vlda $dst, [sp, #$imm]`](vld.md) | `VLDA_dmx_lda_bm_spill` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr, $dj]`](vld.md) | `VLDA_dmx_lda_fifohl_idx` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr, #$imm]`](vld.md) | `VLDA_dmx_lda_fifohl_idx_imm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], $mod`](vld.md) | `VLDA_dmx_lda_fifohl_pstm_nrm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], #$imm`](vld.md) | `VLDA_dmx_lda_fifohl_pstm_nrm_imm` | lda | 7 | load 64 |
| [`vlda $dst, [sp, #$imm]`](vld.md) | `VLDA_dmx_lda_fifohl_spill` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr, $dj]`](vld.md) | `VLDA_dmx_lda_x_idx` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr, #$imm]`](vld.md) | `VLDA_dmx_lda_x_idx_imm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], $mod`](vld.md) | `VLDA_dmx_lda_x_pstm_nrm` | lda | 7 | load 64 |
| [`vlda $dst, [$ptr], #$imm`](vld.md) | `VLDA_dmx_lda_x_pstm_nrm_imm` | lda | 7 | load 64 |
| [`vlda $dst, [sp, #$imm]`](vld.md) | `VLDA_dmx_lda_x_spill` | lda | 7 | load 64 |
| [`vlda.128 $dst, [$ptr, $dj]`](vld.md) | `VLDA_128_dmv_lda_w_idx` | lda | 7 | load 16 |
| [`vlda.128 $dst, [$ptr, #$imm]`](vld.md) | `VLDA_128_dmv_lda_w_idx_imm` | lda | 7 | load 16 |
| [`vlda.128 $dst, [$ptr], $mod`](vld.md) | `VLDA_128_dmv_lda_w_pstm_nrm` | lda | 7 | load 16 |
| [`vlda.128 $dst, [$ptr], #$imm`](vld.md) | `VLDA_128_dmv_lda_w_pstm_nrm_imm` | lda | 7 | load 16 |
| [`vlda.128 $dst, [sp, #$imm]`](vld.md) | `VLDA_128_dmv_lda_w_spill` | lda | 7 | load 16 |
| [`vlda.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_2D_dmw_lda_w` | lda | 7 | load 32 |
| [`vlda.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_2D_dmx_lda_bm` | lda | 7 | load 64 |
| [`vlda.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_2D_dmx_lda_fifohl` | lda | 7 | load 64 |
| [`vlda.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_2D_dmx_lda_x` | lda | 7 | load 64 |
| [`vlda.2d.128 $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_2D_128` | lda | 7 | load 16 |
| [`vlda.2d.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_2D_CONV_fp32_bf16_dmw_lda_ups_bf` | lda | 7 | load 32 |
| [`vlda.2d.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_2D_CONV_fp32_bf16_dmx_lda_ups_bf` | lda | 7 | load 64 |
| [`vlda.2d.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_2x_dmw_lda_ups_w2b_upsSign0` | lda | 9 | load 32 |
| [`vlda.2d.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_2x_dmw_lda_ups_w2b_upsSign1` | lda | 9 | load 32 |
| [`vlda.2d.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_2x_dmx_lda_ups_x2c_upsSign0` | lda | 9 | load 64 |
| [`vlda.2d.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_2x_dmx_lda_ups_x2c_upsSign1` | lda | 9 | load 64 |
| [`vlda.2d.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_4x_dmw_lda_ups_w2c_upsSign0` | lda | 9 | load 32 |
| [`vlda.2d.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_4x_dmw_lda_ups_w2c_upsSign1` | lda | 9 | load 32 |
| [`vlda.2d.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_4x_dmx_lda_ups_x2d_upsSign0` | lda | 9 | load 64 |
| [`vlda.2d.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_2D_UPS_4x_dmx_lda_ups_x2d_upsSign1` | lda | 9 | load 64 |
| [`vlda.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_3D_dmw_lda_w` | lda | 7 | load 32 |
| [`vlda.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_3D_dmx_lda_bm` | lda | 7 | load 64 |
| [`vlda.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_3D_dmx_lda_fifohl` | lda | 7 | load 64 |
| [`vlda.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_3D_dmx_lda_x` | lda | 7 | load 64 |
| [`vlda.3d.128 $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDA_3D_128` | lda | 7 | load 16 |
| [`vlda.3d.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_3D_CONV_fp32_bf16_dmw_lda_ups_bf` | lda | 7 | load 32 |
| [`vlda.3d.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_3D_CONV_fp32_bf16_dmx_lda_ups_bf` | lda | 7 | load 64 |
| [`vlda.3d.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_2x_dmw_lda_ups_w2b_upsSign0` | lda | 9 | load 32 |
| [`vlda.3d.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_2x_dmw_lda_ups_w2b_upsSign1` | lda | 9 | load 32 |
| [`vlda.3d.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_2x_dmx_lda_ups_x2c_upsSign0` | lda | 9 | load 64 |
| [`vlda.3d.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_2x_dmx_lda_ups_x2c_upsSign1` | lda | 9 | load 64 |
| [`vlda.3d.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_4x_dmw_lda_ups_w2c_upsSign0` | lda | 9 | load 32 |
| [`vlda.3d.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_4x_dmw_lda_ups_w2c_upsSign1` | lda | 9 | load 32 |
| [`vlda.3d.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_4x_dmx_lda_ups_x2d_upsSign0` | lda | 9 | load 64 |
| [`vlda.3d.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_3D_UPS_4x_dmx_lda_ups_x2d_upsSign1` | lda | 9 | load 64 |
| [`vlda.conv.fp32.bf16 $op, [$ptr, $dj]`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx` | lda | 7 | load 32 |
| [`vlda.conv.fp32.bf16 $op, [$ptr, #$imm]`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_idx_imm` | lda | 7 | load 32 |
| [`vlda.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm` | lda | 7 | load 32 |
| [`vlda.conv.fp32.bf16 $op, [$ptr], #$imm`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmw_lda_ups_bf_pstm_nrm_imm` | lda | 7 | load 32 |
| [`vlda.conv.fp32.bf16 $op, [$ptr, $dj]`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx` | lda | 7 | load 64 |
| [`vlda.conv.fp32.bf16 $op, [$ptr, #$imm]`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_idx_imm` | lda | 7 | load 64 |
| [`vlda.conv.fp32.bf16 $op, [$ptr], $mod`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm` | lda | 7 | load 64 |
| [`vlda.conv.fp32.bf16 $op, [$ptr], #$imm`](vlda-conv.md) | `VLDA_CONV_fp32_bf16_dmx_lda_ups_bf_pstm_nrm_imm` | lda | 7 | load 64 |
| [`vlda.fill.512 [$ptr, $fifo_reg, $pos]`](vld-fill.md) | `VLDA_FILL_512` | lda | - | load 64 |
| [`vlda.pop.512 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_512_fifo_1d_pop` | lda | 8 | load 64 |
| [`vlda.pop.512 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDA_POP_512_normal_pop` | lda | 8 | load 64 |
| [`vlda.pop.512.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_512_2D` | lda | 8 | load 64 |
| [`vlda.pop.512.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_512_3D` | lda | 8 | load 64 |
| [`vlda.pop.544 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_544_fifo_1d_pop` | lda | 8 | load 64 |
| [`vlda.pop.544 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDA_POP_544_normal_pop` | lda | 8 | load 64 |
| [`vlda.pop.544.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_544_2D` | lda | 8 | load 64 |
| [`vlda.pop.544.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_544_3D` | lda | 8 | load 64 |
| [`vlda.pop.576 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_576_fifo_1d_pop` | lda | 8 | load 64 |
| [`vlda.pop.576 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDA_POP_576_normal_pop` | lda | 8 | load 64 |
| [`vlda.pop.576.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_576_2D` | lda | 8 | load 64 |
| [`vlda.pop.576.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_576_3D` | lda | 8 | load 64 |
| [`vlda.pop.640 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_640_fifo_1d_pop` | lda | 8 | load 64 |
| [`vlda.pop.640 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDA_POP_640_normal_pop` | lda | 8 | load 64 |
| [`vlda.pop.640.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_640_2D` | lda | 8 | load 64 |
| [`vlda.pop.640.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_640_3D` | lda | 8 | load 64 |
| [`vlda.pop.704 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_704_fifo_1d_pop` | lda | 8 | load 64 |
| [`vlda.pop.704 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDA_POP_704_normal_pop` | lda | 8 | load 64 |
| [`vlda.pop.704.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_704_2D` | lda | 8 | load 64 |
| [`vlda.pop.704.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDA_POP_704_3D` | lda | 8 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_imm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_idx_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_imm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_2x_dmw_lda_ups_w2b_pstm_nrm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_imm_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_idx_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_imm_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.2x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_2x_dmx_lda_ups_x2c_pstm_nrm_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_imm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_idx_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_imm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign0` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_4x_dmw_lda_ups_w2c_pstm_nrm_upsSign1` | lda | 9 | load 32 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr, #$imm]`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_imm_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr, $dj]`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_idx_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr], #$imm`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_imm_upsSign1` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign0, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign0` | lda | 9 | load 64 |
| [`vlda.ups.4x $dst, $su, upssign1, [$ptr], $mod`](vlda-ups.md) | `VLDA_UPS_4x_dmx_lda_ups_x2d_pstm_nrm_upsSign1` | lda | 9 | load 64 |
| [`vldb $dst, [$ptr, $dj]`](vld.md) | `VLDB_dmw_ldb_idx` | ldb | 7 | load 32 |
| [`vldb $dst, [$ptr, #$imm]`](vld.md) | `VLDB_dmw_ldb_idx_imm` | ldb | 7 | load 32 |
| [`vldb $dst, [$ptr], $mod`](vld.md) | `VLDB_dmw_ldb_pstm_nrm` | ldb | 7 | load 32 |
| [`vldb $dst, [$ptr], #$imm`](vld.md) | `VLDB_dmw_ldb_pstm_nrm_imm` | ldb | 7 | load 32 |
| [`vldb $dst, [$ptr, $dj]`](vld.md) | `VLDB_dmx_ldb_x_idx` | ldb | 7 | load 64 |
| [`vldb $dst, [$ptr, #$imm]`](vld.md) | `VLDB_dmx_ldb_x_idx_imm` | ldb | 7 | load 64 |
| [`vldb $dst, [$ptr], $mod`](vld.md) | `VLDB_dmx_ldb_x_pstm_nrm` | ldb | 7 | load 64 |
| [`vldb $dst, [$ptr], #$imm`](vld.md) | `VLDB_dmx_ldb_x_pstm_nrm_imm` | ldb | 7 | load 64 |
| [`vldb.128 $dst, [$ptr, $dj]`](vld.md) | `VLDB_128_idx` | ldb | 7 | load 16 |
| [`vldb.128 $dst, [$ptr, #$imm]`](vld.md) | `VLDB_128_idx_imm` | ldb | 7 | load 16 |
| [`vldb.128 $dst, [$ptr], $mod`](vld.md) | `VLDB_128_pstm_nrm` | ldb | 7 | load 16 |
| [`vldb.128 $dst, [$ptr], #$imm`](vld.md) | `VLDB_128_pstm_nrm_imm` | ldb | 7 | load 16 |
| [`vldb.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_2D_dmw_ldb` | ldb | 7 | load 32 |
| [`vldb.2d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_2D_dmx_ldb_x` | ldb | 7 | load 64 |
| [`vldb.2d.128 $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_2D_128` | ldb | 7 | load 16 |
| [`vldb.2d.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_2D_UNPACK_dmw_ldb_unpack_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.2d.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_2D_UNPACK_dmw_ldb_unpack_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.2d.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_2D_UNPACK_dmx_ldb_unpack_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.2d.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_2D_UNPACK_dmx_ldb_unpack_unpackSign1` | ldb | 7 | load 64 |
| [`vldb.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_3D_dmw_ldb` | ldb | 7 | load 32 |
| [`vldb.3d $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_3D_dmx_ldb_x` | ldb | 7 | load 64 |
| [`vldb.3d.128 $dst, [$ptr], $mod`](vld-2d-3d.md) | `VLDB_3D_128` | ldb | 7 | load 16 |
| [`vldb.3d.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_3D_UNPACK_dmw_ldb_unpack_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.3d.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_3D_UNPACK_dmw_ldb_unpack_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.3d.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_3D_UNPACK_dmx_ldb_unpack_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.3d.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_3D_UNPACK_dmx_ldb_unpack_unpackSign1` | ldb | 7 | load 64 |
| [`vldb.4x16.hi $dst, $src`](vldb-4x.md) | `VLDB_4x16_hi` | ldb | 7 | load 8+8+8+8 |
| [`vldb.4x16.lo $dst, $src`](vldb-4x.md) | `VLDB_4x16_lo` | ldb | 7 | load 8+8+8+8 |
| [`vldb.4x32.hi $dst, $src`](vldb-4x.md) | `VLDB_4x32_hi` | ldb | 7 | load 8+8+8+8 |
| [`vldb.4x32.lo $dst, $src`](vldb-4x.md) | `VLDB_4x32_lo` | ldb | 7 | load 8+8+8+8 |
| [`vldb.4x64.hi $dst, $src`](vldb-4x.md) | `VLDB_4x64_hi` | ldb | 7 | load 8+8+8+8 |
| [`vldb.4x64.lo $dst, $src`](vldb-4x.md) | `VLDB_4x64_lo` | ldb | 7 | load 8+8+8+8 |
| [`vldb.fill.512 [$ptr, $fifo_reg, $pos]`](vld-fill.md) | `VLDB_FILL_512` | ldb | - | load 64 |
| [`vldb.fillx.512 [$ptr, $fifo_reg, $pos]`](vldb-fillx.md) | `VLDB_FILLX_512` | ldb | - | load 64 |
| [`vldb.pop.512 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_512_fifo_1d_pop` | ldb | 8 | load 64 |
| [`vldb.pop.512 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDB_POP_512_normal_pop` | ldb | 8 | load 64 |
| [`vldb.pop.512.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_512_2D` | ldb | 8 | load 64 |
| [`vldb.pop.512.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_512_3D` | ldb | 8 | load 64 |
| [`vldb.pop.544 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_544_fifo_1d_pop` | ldb | 8 | load 64 |
| [`vldb.pop.544 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDB_POP_544_normal_pop` | ldb | 8 | load 64 |
| [`vldb.pop.544.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_544_2D` | ldb | 8 | load 64 |
| [`vldb.pop.544.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_544_3D` | ldb | 8 | load 64 |
| [`vldb.pop.576 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_576_fifo_1d_pop` | ldb | 8 | load 64 |
| [`vldb.pop.576 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDB_POP_576_normal_pop` | ldb | 8 | load 64 |
| [`vldb.pop.576.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_576_2D` | ldb | 8 | load 64 |
| [`vldb.pop.576.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_576_3D` | ldb | 8 | load 64 |
| [`vldb.pop.640 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_640_fifo_1d_pop` | ldb | 8 | load 64 |
| [`vldb.pop.640 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDB_POP_640_normal_pop` | ldb | 8 | load 64 |
| [`vldb.pop.640.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_640_2D` | ldb | 8 | load 64 |
| [`vldb.pop.640.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_640_3D` | ldb | 8 | load 64 |
| [`vldb.pop.704 $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_704_fifo_1d_pop` | ldb | 8 | load 64 |
| [`vldb.pop.704 $dst, [$ptr, $fifo_reg, $pos]`](vld-pop.md) | `VLDB_POP_704_normal_pop` | ldb | 8 | load 64 |
| [`vldb.pop.704.2d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_704_2D` | ldb | 8 | load 64 |
| [`vldb.pop.704.3d $dst, [$ptr, $fifo_reg, $pos, $mod]`](vld-pop.md) | `VLDB_POP_704_3D` | ldb | 8 | load 64 |
| [`vldb.popx.512 $dst, [$ptr, $fifo_reg, $pos]`](vldb-fillx.md) | `VLDB_POPX_512` | ldb | 8 | load 64 |
| [`vldb.unpack $dst, unpacksign0, [$ptr, #$imm]`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_idx_imm_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign1, [$ptr, #$imm]`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_idx_imm_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign0, [$ptr, $dj]`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_idx_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign1, [$ptr, $dj]`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_idx_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign0, [$ptr], #$imm`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_imm_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign1, [$ptr], #$imm`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_imm_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_unpackSign0` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_UNPACK_dmw_ldb_unpack_pstm_nrm_unpackSign1` | ldb | 7 | load 32 |
| [`vldb.unpack $dst, unpacksign0, [$ptr, #$imm]`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_idx_imm_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign1, [$ptr, #$imm]`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_idx_imm_unpackSign1` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign0, [$ptr, $dj]`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_idx_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign1, [$ptr, $dj]`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_idx_unpackSign1` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign0, [$ptr], #$imm`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_imm_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign1, [$ptr], #$imm`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_imm_unpackSign1` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign0, [$ptr], $mod`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_unpackSign0` | ldb | 7 | load 64 |
| [`vldb.unpack $dst, unpacksign1, [$ptr], $mod`](vldb-unpack.md) | `VLDB_UNPACK_dmx_ldb_unpack_pstm_nrm_unpackSign1` | ldb | 7 | load 64 |
| [`vlt.16 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VLT_16_vaddSign0` | mv | 2 | - |
| [`vlt.16 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VLT_16_vaddSign1` | mv | 2 | - |
| [`vlt.32 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VLT_32_vaddSign0` | mv | 2 | - |
| [`vlt.32 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VLT_32_vaddSign1` | mv | 2 | - |
| [`vlt.8 $cmp, $s1, $s2, vaddsign0`](vlt.md) | `VLT_8_vaddSign0` | mv | 2 | - |
| [`vlt.8 $cmp, $s1, $s2, vaddsign1`](vlt.md) | `VLT_8_vaddSign1` | mv | 2 | - |
| [`vlt.bf16 $cmp, $s1, $s2`](vlt.md) | `VLT_bf16` | mv | 2 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_X_QX` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_X_QY` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_X_X` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_X_Y` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_Y_QX` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_Y_QY` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_Y_X` | vec | 6 | - |
| [`vmac $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMAC_vmul_cm_core_Y_Y` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-f.md) | `VMAC_f_vmac_bf_vmul_bf_core_X_X` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-f.md) | `VMAC_f_vmac_bf_vmul_bf_core_Y_Y` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_EX` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_EY` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMAC_f_vmac_bfp_vmul_bfp_core_EX_QEY` | vec | 6 | - |
| [`vmac.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMAC_f_vmac_bfp_vmul_bfp_core_EY_QEX` | vec | 6 | - |
| [`vmax_lt.16 $d, r16, $s1, $s2, vaddsign0`](vmax.md) | `VMAX_LT_16_vaddSign0` | mv | 2 | - |
| [`vmax_lt.16 $d, r16, $s1, $s2, vaddsign1`](vmax.md) | `VMAX_LT_16_vaddSign1` | mv | 2 | - |
| [`vmax_lt.32 $d, r16, $s1, $s2, vaddsign0`](vmax.md) | `VMAX_LT_32_vaddSign0` | mv | 2 | - |
| [`vmax_lt.32 $d, r16, $s1, $s2, vaddsign1`](vmax.md) | `VMAX_LT_32_vaddSign1` | mv | 2 | - |
| [`vmax_lt.8 $d, r17:r16, $s1, $s2, vaddsign0`](vmax.md) | `VMAX_LT_8_vaddSign0` | mv | 2 | - |
| [`vmax_lt.8 $d, r17:r16, $s1, $s2, vaddsign1`](vmax.md) | `VMAX_LT_8_vaddSign1` | mv | 2 | - |
| [`vmax_lt.bf16 $d, r16, $s1, $s2`](vmax.md) | `VMAX_LT_bf16` | mv | 2 | - |
| [`vmax_lt.sz3 $d, $s1, $s2, vaddsign0`](vmax.md) | `VMAX_LT_sz3_vaddSign0` | mv | 2 | - |
| [`vmax_lt.sz3 $d, $s1, $s2, vaddsign1`](vmax.md) | `VMAX_LT_sz3_vaddSign1` | mv | 2 | - |
| [`vmaxdiff_lt.16 $d, r16, $s1, $s2, vaddsign0`](vmaxdiff.md) | `VMAXDIFF_LT_16_vaddSign0` | mv | 2 | - |
| [`vmaxdiff_lt.16 $d, r16, $s1, $s2, vaddsign1`](vmaxdiff.md) | `VMAXDIFF_LT_16_vaddSign1` | mv | 2 | - |
| [`vmaxdiff_lt.32 $d, r16, $s1, $s2, vaddsign0`](vmaxdiff.md) | `VMAXDIFF_LT_32_vaddSign0` | mv | 2 | - |
| [`vmaxdiff_lt.32 $d, r16, $s1, $s2, vaddsign1`](vmaxdiff.md) | `VMAXDIFF_LT_32_vaddSign1` | mv | 2 | - |
| [`vmaxdiff_lt.8 $d, r17:r16, $s1, $s2, vaddsign0`](vmaxdiff.md) | `VMAXDIFF_LT_8_vaddSign0` | mv | 2 | - |
| [`vmaxdiff_lt.8 $d, r17:r16, $s1, $s2, vaddsign1`](vmaxdiff.md) | `VMAXDIFF_LT_8_vaddSign1` | mv | 2 | - |
| [`vmaxdiff_lt.sz3 $d, $s1, $s2, vaddsign0`](vmaxdiff.md) | `VMAXDIFF_LT_sz3_vaddSign0` | mv | 2 | - |
| [`vmaxdiff_lt.sz3 $d, $s1, $s2, vaddsign1`](vmaxdiff.md) | `VMAXDIFF_LT_sz3_vaddSign1` | mv | 2 | - |
| [`vmin_ge.16 $d, r16, $s1, $s2, vaddsign0`](vmax.md) | `VMIN_GE_16_vaddSign0` | mv | 2 | - |
| [`vmin_ge.16 $d, r16, $s1, $s2, vaddsign1`](vmax.md) | `VMIN_GE_16_vaddSign1` | mv | 2 | - |
| [`vmin_ge.32 $d, r16, $s1, $s2, vaddsign0`](vmax.md) | `VMIN_GE_32_vaddSign0` | mv | 2 | - |
| [`vmin_ge.32 $d, r16, $s1, $s2, vaddsign1`](vmax.md) | `VMIN_GE_32_vaddSign1` | mv | 2 | - |
| [`vmin_ge.8 $d, r17:r16, $s1, $s2, vaddsign0`](vmax.md) | `VMIN_GE_8_vaddSign0` | mv | 2 | - |
| [`vmin_ge.8 $d, r17:r16, $s1, $s2, vaddsign1`](vmax.md) | `VMIN_GE_8_vaddSign1` | mv | 2 | - |
| [`vmin_ge.bf16 $d, r16, $s1, $s2`](vmax.md) | `VMIN_GE_bf16` | mv | 2 | - |
| [`vmin_ge.sz3 $d, $s1, $s2, vaddsign0`](vmax.md) | `VMIN_GE_sz3_vaddSign0` | mv | 2 | - |
| [`vmin_ge.sz3 $d, $s1, $s2, vaddsign1`](vmax.md) | `VMIN_GE_sz3_vaddSign1` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_cm` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_ex` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_q` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_q_to_w` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_qex` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_qx` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_w` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_w_to_q` | mv | 2 | - |
| [`vmov $dst, $src`](vmov.md) | `VMOV_alu_mv_mv_x` | mv | 2 | - |
| [`vmov $dst, scd`](vmov-scd.md) | `VMOV_lda_mv_scd_bm` | lda | 7 | - |
| [`vmov $dst, scd, r31++`](vmov-scd-acc.md) | `VMOV_lda_mv_scd_dm_dyn` | lda | 7 | - |
| [`vmov $dst, scd, r31`](vmov-scd-acc.md) | `VMOV_lda_mv_scd_dm_reg` | lda | 7 | - |
| [`vmov $dst, scd`](vmov-scd.md) | `VMOV_lda_mv_scd_x` | lda | 7 | - |
| [`vmov mcd, $src`](vmov-mcd.md) | `VMOV_st_mv_mcd_bm` | st | - | - |
| [`vmov mcd, $src`](vmov-mcd.md) | `VMOV_st_mv_mcd_x` | st | - | - |
| [`vmov.0 $dst, scd`](vmov-scd-acc.md) | `VMOV_0_mv_scd_cm` | lda | 7 | - |
| [`vmov.0 $dst, scd`](vmov-scd-acc.md) | `VMOV_0_mv_scd_dm_imm` | lda | 7 | - |
| [`vmov.1 $dst, scd`](vmov-scd-acc.md) | `VMOV_1_mv_scd_cm` | lda | 7 | - |
| [`vmov.1 $dst, scd`](vmov-scd-acc.md) | `VMOV_1_mv_scd_dm_imm` | lda | 7 | - |
| [`vmov.2 $dst, scd`](vmov-scd-acc.md) | `VMOV_2` | lda | 7 | - |
| [`vmov.3 $dst, scd`](vmov-scd-acc.md) | `VMOV_3` | lda | 7 | - |
| [`vmov.bus $dst`](vmov.md) | `VMOV_alu_mv_mv_bus0` | mv | 2 | - |
| [`vmov.bus $dst`](vmov.md) | `VMOV_alu_mv_mv_bus1` | mv | 2 | - |
| [`vmov.bus $dst`](vmov.md) | `VMOV_alu_mv_mv_bus2` | mv | 2 | - |
| [`vmov.d $dst, $acc1`](vmov-acc.md) | `VMOV_D` | vec | 6 | - |
| [`vmov.zero $dst`](vmov.md) | `VMOV_alu_mv_mv_zero` | mv | 2 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_X_QX` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_X_QY` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_X_X` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_X_Y` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_Y_QX` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_Y_QY` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_Y_X` | vec | 6 | - |
| [`vmsc $dst, $acc1, $s1, $s2,$acc`](vmac.md) | `VMSC_vmul_cm_core_Y_Y` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-f.md) | `VMSC_f_vmac_bf_vmul_bf_core_X_X` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-f.md) | `VMSC_f_vmac_bf_vmul_bf_core_Y_Y` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_EX` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_EY` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMSC_f_vmac_bfp_vmul_bfp_core_EX_QEY` | vec | 6 | - |
| [`vmsc.f $dst, $acc1, $s1, $s2, $acc`](vmac-bfp.md) | `VMSC_f_vmac_bfp_vmul_bfp_core_EY_QEX` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_X_QX` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_X_QY` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_X_X` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_X_Y` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_Y_QX` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_Y_QY` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_Y_X` | vec | 6 | - |
| [`vmul $dst, $s1, $s2,$acc`](vmul.md) | `VMUL_vmul_cm_core_Y_Y` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmul-f.md) | `VMUL_f_vmul_bf_vmul_bf_core_X_X` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmul-f.md) | `VMUL_f_vmul_bf_vmul_bf_core_Y_Y` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_EX` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_EY` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VMUL_f_vmul_bfp_vmul_bfp_core_EX_QEY` | vec | 6 | - |
| [`vmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VMUL_f_vmul_bfp_vmul_bfp_core_EY_QEX` | vec | 6 | - |
| [`vneg $dst, $acc1, $acc`](vadd-acc.md) | `VNEG` | vec | 6 | - |
| [`vneg.f $dst, $acc1, $acc`](vadd-f.md) | `VNEG_f` | vec | 6 | - |
| [`vneg_gtz.16 $d, r16, $s2`](vneg.md) | `VNEG_GTZ_16` | mv | 2 | - |
| [`vneg_gtz.32 $d, r16, $s2`](vneg.md) | `VNEG_GTZ_32` | mv | 2 | - |
| [`vneg_gtz.8 $d, r17:r16, $s2`](vneg.md) | `VNEG_GTZ_8` | mv | 2 | - |
| [`vneg_gtz.sz3 $d, $s2`](vneg.md) | `VNEG_GTZ_sz3` | mv | 2 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_X_QX` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_X_QY` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_X_X` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_X_Y` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_Y_QX` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_Y_QY` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_Y_X` | vec | 6 | - |
| [`vnegmul $dst, $s1, $s2,$acc`](vmul.md) | `VNEGMUL_vmul_cm_core_Y_Y` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmul-f.md) | `VNEGMUL_f_vmul_bf_vmul_bf_core_X_X` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmul-f.md) | `VNEGMUL_f_vmul_bf_vmul_bf_core_Y_Y` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_EX` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_EY` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EX_QEY` | vec | 6 | - |
| [`vnegmul.f $dst, $s1, $s2, $acc`](vmac-bfp.md) | `VNEGMUL_f_vmul_bfp_vmul_bfp_core_EY_QEX` | vec | 6 | - |
| [`vpack $dst, $src, packsign0`](vpack.md) | `VPACK_mv_pack_w_packSign0` | st | 2 | - |
| [`vpack $dst, $src, packsign1`](vpack.md) | `VPACK_mv_pack_w_packSign1` | st | 2 | - |
| [`vpack $dst, $src, packsign0`](vpack.md) | `VPACK_mv_pack_x_packSign0` | st | 2 | - |
| [`vpack $dst, $src, packsign1`](vpack.md) | `VPACK_mv_pack_x_packSign1` | st | 2 | - |
| [`vpush.hi.16 $d, $s1, $s2`](vpush.md) | `VPUSH_hi_16` | mv | 2 | - |
| [`vpush.hi.32 $d, $s1, $s2`](vpush.md) | `VPUSH_hi_32` | mv | 2 | - |
| [`vpush.hi.64 $d, $s1, $s2`](vpush.md) | `VPUSH_hi_64` | mv | 2 | - |
| [`vpush.hi.8 $d, $s1, $s2`](vpush.md) | `VPUSH_hi_8` | mv | 2 | - |
| [`vpush.lo.16 $d, $s1, $s2`](vpush.md) | `VPUSH_lo_16` | mv | 2 | - |
| [`vpush.lo.32 $d, $s1, $s2`](vpush.md) | `VPUSH_lo_32` | mv | 2 | - |
| [`vpush.lo.64 $d, $s1, $s2`](vpush.md) | `VPUSH_lo_64` | mv | 2 | - |
| [`vpush.lo.8 $d, $s1, $s2`](vpush.md) | `VPUSH_lo_8` | mv | 2 | - |
| [`vsel.16 $d, $s1, $s2, $sel`](vsel.md) | `VSEL_16` | mv | 2 | - |
| [`vsel.32 $d, $s1, $s2, $sel`](vsel.md) | `VSEL_32` | mv | 2 | - |
| [`vsel.8 $d, $s1, $s2, $sel`](vsel.md) | `VSEL_8` | mv | 2 | - |
| [`vsel.sz3 $d, $s1, $s2`](vsel.md) | `VSEL_sz3` | mv | 2 | - |
| [`vshift $d, $s1, $s2, $shift`](vshift.md) | `VSHIFT` | mv | 2 | - |
| [`vshift.align $d, $s1, $pre, $s2, r30`](vshift-align.md) | `VSHIFT_ALIGN` | mv | 2 | - |
| [`vshuffle $dst, $s1, $s2, $mod`](vshuffle.md) | `VSHUFFLE_vec_shuffle_bm` | mv | 2 | - |
| [`vshuffle $dst, $s1, $s2, $mod`](vshuffle.md) | `VSHUFFLE_vec_shuffle_ex` | mv | 2 | - |
| [`vshuffle $dst, $s1, $s2, $mod`](vshuffle.md) | `VSHUFFLE_vec_shuffle_x` | mv | 2 | - |
| [`vsrs.2x $dst, $src, $su, srssign0`](vsrs.md) | `VSRS_2x_mv_w_srs_bm_srsSign0` | st | 4 | - |
| [`vsrs.2x $dst, $src, $su, srssign1`](vsrs.md) | `VSRS_2x_mv_w_srs_bm_srsSign1` | st | 4 | - |
| [`vsrs.2x $dst, $src, $su, srssign0`](vsrs.md) | `VSRS_2x_mv_x_srs_cm_srsSign0` | st | 4 | - |
| [`vsrs.2x $dst, $src, $su, srssign1`](vsrs.md) | `VSRS_2x_mv_x_srs_cm_srsSign1` | st | 4 | - |
| [`vsrs.4x $dst, $src, $su, srssign0`](vsrs.md) | `VSRS_4x_mv_w_srs_cm_srsSign0` | st | 4 | - |
| [`vsrs.4x $dst, $src, $su, srssign1`](vsrs.md) | `VSRS_4x_mv_w_srs_cm_srsSign1` | st | 4 | - |
| [`vsrs.4x $dst, $src, $su, srssign0`](vsrs.md) | `VSRS_4x_mv_x_srs_dm_srsSign0` | st | 4 | - |
| [`vsrs.4x $dst, $src, $su, srssign1`](vsrs.md) | `VSRS_4x_mv_x_srs_dm_srsSign1` | st | 4 | - |
| [`vst $src, [$ptr, $dj]`](vst.md) | `VST_dmw_sts_w_idx` | st | - | store 32 |
| [`vst $src, [$ptr, #$imm]`](vst.md) | `VST_dmw_sts_w_idx_imm` | st | - | store 32 |
| [`vst $src, [$ptr], $mod`](vst.md) | `VST_dmw_sts_w_pstm_nrm` | st | - | store 32 |
| [`vst $src, [$ptr], #$imm`](vst.md) | `VST_dmw_sts_w_pstm_nrm_imm` | st | - | store 32 |
| [`vst $src, [sp, #$imm]`](vst.md) | `VST_dmw_sts_w_spill` | st | - | store 32 |
| [`vst $src, [$ptr, $dj]`](vst.md) | `VST_dmx_sts_bm_idx` | st | - | store 64 |
| [`vst $src, [$ptr, #$imm]`](vst.md) | `VST_dmx_sts_bm_idx_imm` | st | - | store 64 |
| [`vst $src, [$ptr], $mod`](vst.md) | `VST_dmx_sts_bm_pstm_nrm` | st | - | store 64 |
| [`vst $src, [$ptr], #$imm`](vst.md) | `VST_dmx_sts_bm_pstm_nrm_imm` | st | - | store 64 |
| [`vst $src, [sp, #$imm]`](vst.md) | `VST_dmx_sts_bm_spill` | st | - | store 64 |
| [`vst $src, [$ptr, $dj]`](vst.md) | `VST_dmx_sts_fifohl_idx` | st | - | store 64 |
| [`vst $src, [$ptr, #$imm]`](vst.md) | `VST_dmx_sts_fifohl_idx_imm` | st | - | store 64 |
| [`vst $src, [$ptr], $mod`](vst.md) | `VST_dmx_sts_fifohl_pstm_nrm` | st | - | store 64 |
| [`vst $src, [$ptr], #$imm`](vst.md) | `VST_dmx_sts_fifohl_pstm_nrm_imm` | st | - | store 64 |
| [`vst $src, [sp, #$imm]`](vst.md) | `VST_dmx_sts_fifohl_spill` | st | - | store 64 |
| [`vst $src, [$ptr, $dj]`](vst.md) | `VST_dmx_sts_x_idx` | st | - | store 64 |
| [`vst $src, [$ptr, #$imm]`](vst.md) | `VST_dmx_sts_x_idx_imm` | st | - | store 64 |
| [`vst $src, [$ptr], $mod`](vst.md) | `VST_dmx_sts_x_pstm_nrm` | st | - | store 64 |
| [`vst $src, [$ptr], #$imm`](vst.md) | `VST_dmx_sts_x_pstm_nrm_imm` | st | - | store 64 |
| [`vst $src, [sp, #$imm]`](vst.md) | `VST_dmx_sts_x_spill` | st | - | store 64 |
| [`vst.128 $src, [$ptr, $dj]`](vst.md) | `VST_128_dmv_sts_w_idx` | st | - | store 16 |
| [`vst.128 $src, [$ptr, #$imm]`](vst.md) | `VST_128_dmv_sts_w_idx_imm` | st | - | store 16 |
| [`vst.128 $src, [$ptr], $mod`](vst.md) | `VST_128_dmv_sts_w_pstm_nrm` | st | - | store 16 |
| [`vst.128 $src, [$ptr], #$imm`](vst.md) | `VST_128_dmv_sts_w_pstm_nrm_imm` | st | - | store 16 |
| [`vst.128 $src, [sp, #$imm]`](vst.md) | `VST_128_dmv_sts_w_spill` | st | - | store 16 |
| [`vst.2d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_2D_dmw_sts_w` | st | - | store 32 |
| [`vst.2d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_2D_dmx_sts_bm` | st | - | store 64 |
| [`vst.2d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_2D_dmx_sts_fifohl` | st | - | store 64 |
| [`vst.2d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_2D_dmx_sts_x` | st | - | store 64 |
| [`vst.2d.128 $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_2D_128` | st | - | store 16 |
| [`vst.2d.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_2D_CONV_bf16_fp32_dmw_sts_srs_bf` | st | - | store 32 |
| [`vst.2d.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_2D_CONV_bf16_fp32_dmx_sts_srs_bf` | st | - | store 64 |
| [`vst.2d.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_2D_PACK_dmw_sts_pack_packSign0` | st | - | store 32 |
| [`vst.2d.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_2D_PACK_dmw_sts_pack_packSign1` | st | - | store 32 |
| [`vst.2d.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_2D_PACK_dmx_sts_pack_packSign0` | st | - | store 64 |
| [`vst.2d.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_2D_PACK_dmx_sts_pack_packSign1` | st | - | store 64 |
| [`vst.2d.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_2x_dm_sts_srs_cm_srsSign0` | st | - | store 64 |
| [`vst.2d.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_2x_dm_sts_srs_cm_srsSign1` | st | - | store 64 |
| [`vst.2d.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_2x_dmw_sts_srs_bm_srsSign0` | st | - | store 32 |
| [`vst.2d.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_2x_dmw_sts_srs_bm_srsSign1` | st | - | store 32 |
| [`vst.2d.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_4x_dm_sts_srs_cm_srsSign0` | st | - | store 32 |
| [`vst.2d.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_4x_dm_sts_srs_cm_srsSign1` | st | - | store 32 |
| [`vst.2d.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_4x_dmx_sts_srs_dm_srsSign0` | st | - | store 64 |
| [`vst.2d.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_2D_SRS_4x_dmx_sts_srs_dm_srsSign1` | st | - | store 64 |
| [`vst.3d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_3D_dmw_sts_w` | st | - | store 32 |
| [`vst.3d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_3D_dmx_sts_bm` | st | - | store 64 |
| [`vst.3d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_3D_dmx_sts_fifohl` | st | - | store 64 |
| [`vst.3d $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_3D_dmx_sts_x` | st | - | store 64 |
| [`vst.3d.128 $src, [$ptr], $mod`](vst-2d-3d.md) | `VST_3D_128` | st | - | store 16 |
| [`vst.3d.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_3D_CONV_bf16_fp32_dmw_sts_srs_bf` | st | - | store 32 |
| [`vst.3d.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_3D_CONV_bf16_fp32_dmx_sts_srs_bf` | st | - | store 64 |
| [`vst.3d.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_3D_PACK_dmw_sts_pack_packSign0` | st | - | store 32 |
| [`vst.3d.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_3D_PACK_dmw_sts_pack_packSign1` | st | - | store 32 |
| [`vst.3d.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_3D_PACK_dmx_sts_pack_packSign0` | st | - | store 64 |
| [`vst.3d.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_3D_PACK_dmx_sts_pack_packSign1` | st | - | store 64 |
| [`vst.3d.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_2x_dm_sts_srs_cm_srsSign0` | st | - | store 64 |
| [`vst.3d.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_2x_dm_sts_srs_cm_srsSign1` | st | - | store 64 |
| [`vst.3d.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_2x_dmw_sts_srs_bm_srsSign0` | st | - | store 32 |
| [`vst.3d.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_2x_dmw_sts_srs_bm_srsSign1` | st | - | store 32 |
| [`vst.3d.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_4x_dm_sts_srs_cm_srsSign0` | st | - | store 32 |
| [`vst.3d.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_4x_dm_sts_srs_cm_srsSign1` | st | - | store 32 |
| [`vst.3d.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_4x_dmx_sts_srs_dm_srsSign0` | st | - | store 64 |
| [`vst.3d.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_3D_SRS_4x_dmx_sts_srs_dm_srsSign1` | st | - | store 64 |
| [`vst.conv.bf16.fp32 $src, [$ptr, $dj]`](vst-conv.md) | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_idx` | st | - | store 32 |
| [`vst.conv.bf16.fp32 $src, [$ptr, #$imm]`](vst-conv.md) | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_idx_imm` | st | - | store 32 |
| [`vst.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_pstm_nrm` | st | - | store 32 |
| [`vst.conv.bf16.fp32 $src, [$ptr], #$imm`](vst-conv.md) | `VST_CONV_bf16_fp32_dmw_sts_srs_bf_pstm_nrm_imm` | st | - | store 32 |
| [`vst.conv.bf16.fp32 $src, [$ptr, $dj]`](vst-conv.md) | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_idx` | st | - | store 64 |
| [`vst.conv.bf16.fp32 $src, [$ptr, #$imm]`](vst-conv.md) | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_idx_imm` | st | - | store 64 |
| [`vst.conv.bf16.fp32 $src, [$ptr], $mod`](vst-conv.md) | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_pstm_nrm` | st | - | store 64 |
| [`vst.conv.bf16.fp32 $src, [$ptr], #$imm`](vst-conv.md) | `VST_CONV_bf16_fp32_dmx_sts_srs_bf_pstm_nrm_imm` | st | - | store 64 |
| [`vst.flush.512 [p2, sf, r26, $mod]`](vst-flush.md) | `VST_FLUSH_512_fifo_1d_flush` | st | - | store 64 |
| [`vst.flush.512 [p2, sf, r26]`](vst-flush.md) | `VST_FLUSH_512_normal_flush` | st | - | store 64 |
| [`vst.flush.512.2d [p2, sf, r26, $mod]`](vst-flush.md) | `VST_FLUSH_512_2D` | st | - | store 64 |
| [`vst.flush.512.3d [p2, sf, r26, $mod]`](vst-flush.md) | `VST_FLUSH_512_3D` | st | - | store 64 |
| [`vst.flush.512.conv [p2, sf, r26, $mod]`](vst-push-conv.md) | `VST_FLUSH_512_CONV_fifo_1d_flush` | st | - | store 64 |
| [`vst.flush.512.conv [p2, sf, r26]`](vst-push-conv.md) | `VST_FLUSH_512_CONV_normal_flush` | st | - | store 64 |
| [`vst.flush.512.conv.2d [p2, sf, r26, $mod]`](vst-push-conv.md) | `VST_FLUSH_512_CONV_2D` | st | - | store 64 |
| [`vst.flush.512.conv.3d [p2, sf, r26, $mod]`](vst-push-conv.md) | `VST_FLUSH_512_CONV_3D` | st | - | store 64 |
| [`vst.pack $src, packsign0, [$ptr, #$imm]`](vst-pack.md) | `VST_PACK_dmw_sts_pack_idx_imm_packSign0` | st | - | store 32 |
| [`vst.pack $src, packsign1, [$ptr, #$imm]`](vst-pack.md) | `VST_PACK_dmw_sts_pack_idx_imm_packSign1` | st | - | store 32 |
| [`vst.pack $src, packsign0, [$ptr, $dj]`](vst-pack.md) | `VST_PACK_dmw_sts_pack_idx_packSign0` | st | - | store 32 |
| [`vst.pack $src, packsign1, [$ptr, $dj]`](vst-pack.md) | `VST_PACK_dmw_sts_pack_idx_packSign1` | st | - | store 32 |
| [`vst.pack $src, packsign0, [$ptr], #$imm`](vst-pack.md) | `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign0` | st | - | store 32 |
| [`vst.pack $src, packsign1, [$ptr], #$imm`](vst-pack.md) | `VST_PACK_dmw_sts_pack_pstm_nrm_imm_packSign1` | st | - | store 32 |
| [`vst.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_PACK_dmw_sts_pack_pstm_nrm_packSign0` | st | - | store 32 |
| [`vst.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_PACK_dmw_sts_pack_pstm_nrm_packSign1` | st | - | store 32 |
| [`vst.pack $src, packsign0, [$ptr, #$imm]`](vst-pack.md) | `VST_PACK_dmx_sts_pack_idx_imm_packSign0` | st | - | store 64 |
| [`vst.pack $src, packsign1, [$ptr, #$imm]`](vst-pack.md) | `VST_PACK_dmx_sts_pack_idx_imm_packSign1` | st | - | store 64 |
| [`vst.pack $src, packsign0, [$ptr, $dj]`](vst-pack.md) | `VST_PACK_dmx_sts_pack_idx_packSign0` | st | - | store 64 |
| [`vst.pack $src, packsign1, [$ptr, $dj]`](vst-pack.md) | `VST_PACK_dmx_sts_pack_idx_packSign1` | st | - | store 64 |
| [`vst.pack $src, packsign0, [$ptr], #$imm`](vst-pack.md) | `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign0` | st | - | store 64 |
| [`vst.pack $src, packsign1, [$ptr], #$imm`](vst-pack.md) | `VST_PACK_dmx_sts_pack_pstm_nrm_imm_packSign1` | st | - | store 64 |
| [`vst.pack $src, packsign0, [$ptr], $mod`](vst-pack.md) | `VST_PACK_dmx_sts_pack_pstm_nrm_packSign0` | st | - | store 64 |
| [`vst.pack $src, packsign1, [$ptr], $mod`](vst-pack.md) | `VST_PACK_dmx_sts_pack_pstm_nrm_packSign1` | st | - | store 64 |
| [`vst.push.512 $src, [p2, sf, r26]`](vst-push.md) | `VST_PUSH_512` | st | - | store 64 |
| [`vst.push.544 $src, [p2, sf, r26]`](vst-push.md) | `VST_PUSH_544` | st | - | store 64 |
| [`vst.push.544.conv.bfp16ebs16.ebs8 $src, [p2, sf, r26]`](vst-push-conv.md) | `VST_PUSH_544_CONV_bfp16ebs16_ebs8` | st | - | store 64 |
| [`vst.push.544.conv.bfp16ebs16.fp32 $src, [p2, sf, r26]`](vst-push-conv.md) | `VST_PUSH_544_CONV_bfp16ebs16_fp32` | st | - | store 64 |
| [`vst.push.576 $src, [p2, sf, r26]`](vst-push.md) | `VST_PUSH_576` | st | - | store 64 |
| [`vst.push.576.conv.bfp16ebs8.fp32 $src, [p2, sf, r26]`](vst-push-conv.md) | `VST_PUSH_576_CONV_bfp16ebs8_fp32` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_idx_imm_srsSign0` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_idx_imm_srsSign1` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_idx_srsSign0` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_idx_srsSign1` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_imm_srsSign0` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_imm_srsSign1` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_srsSign0` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_SRS_2x_dm_sts_srs_cm_pstm_nrm_srsSign1` | st | - | store 64 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_idx_imm_srsSign0` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_idx_imm_srsSign1` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_idx_srsSign0` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_idx_srsSign1` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_imm_srsSign0` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_imm_srsSign1` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_srsSign0` | st | - | store 32 |
| [`vst.srs.2x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_SRS_2x_dmw_sts_srs_bm_pstm_nrm_srsSign1` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_idx_imm_srsSign0` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_idx_imm_srsSign1` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_idx_srsSign0` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_idx_srsSign1` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_imm_srsSign0` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_imm_srsSign1` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_srsSign0` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_SRS_4x_dm_sts_srs_cm_pstm_nrm_srsSign1` | st | - | store 32 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_idx_imm_srsSign0` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr, #$imm]`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_idx_imm_srsSign1` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_idx_srsSign0` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr, $dj]`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_idx_srsSign1` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_imm_srsSign0` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr], #$imm`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_imm_srsSign1` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign0, [$ptr], $mod`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_srsSign0` | st | - | store 64 |
| [`vst.srs.4x $src, $su, srssign1, [$ptr], $mod`](vst-srs.md) | `VST_SRS_4x_dmx_sts_srs_dm_pstm_nrm_srsSign1` | st | - | store 64 |
| [`vsub $dst, $acc1, $acc2, $acc`](vadd-acc.md) | `VSUB_vmac_cm2_add_reg` | vec | 6 | - |
| [`vsub $dst, $acc1, scd[r31], $acc`](vadd-cascade.md) | `VSUB_vmac_cm2_add_scd` | vec | 6 | - |
| [`vsub $dst, $acc1, scd[r31++], $acc`](vadd-cascade.md) | `VSUB_vmac_cm2_add_scd_incr` | vec | 6 | - |
| [`vsub.16 $d, $s1, $s2`](vsub.md) | `VSUB_16` | mv | 2 | - |
| [`vsub.32 $d, $s1, $s2`](vsub.md) | `VSUB_32` | mv | 2 | - |
| [`vsub.8 $d, $s1, $s2`](vsub.md) | `VSUB_8` | mv | 2 | - |
| [`vsub.f $dst, $acc1, $acc2, $acc`](vadd-f.md) | `VSUB_f_vmac_cm2_add_reg` | vec | 6 | - |
| [`vsub.f $dst, $acc1, scd[r31], $acc`](vadd-cascade.md) | `VSUB_f_vmac_cm2_add_scd` | vec | 6 | - |
| [`vsub.f $dst, $acc1, scd[r31++], $acc`](vadd-cascade.md) | `VSUB_f_vmac_cm2_add_scd_incr` | vec | 6 | - |
| [`vsub_ge.16 $d, r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_GE_16_vaddSign0` | mv | 2 | - |
| [`vsub_ge.16 $d, r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_GE_16_vaddSign1` | mv | 2 | - |
| [`vsub_ge.32 $d, r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_GE_32_vaddSign0` | mv | 2 | - |
| [`vsub_ge.32 $d, r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_GE_32_vaddSign1` | mv | 2 | - |
| [`vsub_ge.8 $d, r17:r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_GE_8_vaddSign0` | mv | 2 | - |
| [`vsub_ge.8 $d, r17:r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_GE_8_vaddSign1` | mv | 2 | - |
| [`vsub_ge.sz3 $d, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_GE_sz3_vaddSign0` | mv | 2 | - |
| [`vsub_ge.sz3 $d, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_GE_sz3_vaddSign1` | mv | 2 | - |
| [`vsub_lt.16 $d, r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_LT_16_vaddSign0` | mv | 2 | - |
| [`vsub_lt.16 $d, r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_LT_16_vaddSign1` | mv | 2 | - |
| [`vsub_lt.32 $d, r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_LT_32_vaddSign0` | mv | 2 | - |
| [`vsub_lt.32 $d, r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_LT_32_vaddSign1` | mv | 2 | - |
| [`vsub_lt.8 $d, r17:r16, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_LT_8_vaddSign0` | mv | 2 | - |
| [`vsub_lt.8 $d, r17:r16, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_LT_8_vaddSign1` | mv | 2 | - |
| [`vsub_lt.sz3 $d, $s1, $s2, vaddsign0`](vsub-lt.md) | `VSUB_LT_sz3_vaddSign0` | mv | 2 | - |
| [`vsub_lt.sz3 $d, $s1, $s2, vaddsign1`](vsub-lt.md) | `VSUB_LT_sz3_vaddSign1` | mv | 2 | - |
| [`vtanh $dst, $src`](vtanh.md) | `VTANH` | mv | 2 | - |
| [`vunpack $dst, $src, unpacksign0`](vunpack.md) | `VUNPACK_mv_unpack_w_unpackSign0` | ldb | 7 | - |
| [`vunpack $dst, $src, unpacksign1`](vunpack.md) | `VUNPACK_mv_unpack_w_unpackSign1` | ldb | 7 | - |
| [`vunpack $dst, $src, unpacksign0`](vunpack.md) | `VUNPACK_mv_unpack_x_unpackSign0` | ldb | 7 | - |
| [`vunpack $dst, $src, unpacksign1`](vunpack.md) | `VUNPACK_mv_unpack_x_unpackSign1` | ldb | 7 | - |
| [`vups.2x $dst, $src, $su, upssign0`](vups.md) | `VUPS_2x_mv_ups_w2b_upsSign0` | mv | 3 | - |
| [`vups.2x $dst, $src, $su, upssign1`](vups.md) | `VUPS_2x_mv_ups_w2b_upsSign1` | mv | 3 | - |
| [`vups.2x $dst, $src, $su, upssign0`](vups.md) | `VUPS_2x_mv_ups_x2c_upsSign0` | mv | 3 | - |
| [`vups.2x $dst, $src, $su, upssign1`](vups.md) | `VUPS_2x_mv_ups_x2c_upsSign1` | mv | 3 | - |
| [`vups.4x $dst, $src, $su, upssign0`](vups.md) | `VUPS_4x_mv_ups_w2c_upsSign0` | mv | 3 | - |
| [`vups.4x $dst, $src, $su, upssign1`](vups.md) | `VUPS_4x_mv_ups_w2c_upsSign1` | mv | 3 | - |
| [`vups.4x $dst, $src, $su, upssign0`](vups.md) | `VUPS_4x_mv_ups_x2d_upsSign0` | mv | 3 | - |
| [`vups.4x $dst, $src, $su, upssign1`](vups.md) | `VUPS_4x_mv_ups_x2d_upsSign1` | mv | 3 | - |
| [`xor $d0, $s0, $s1`](logic.md) | `XOR` | alu | 1 | - |

<!-- end table -->
