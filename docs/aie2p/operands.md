---
title: Operand classes
summary: The registers and immediates each class of operands stands for.
---

The tables of the [instructions](instructions/index.md) name an operand's registers, or one of these classes where they are many.

## Registers

Under each class: the code of every register in the operand's field of the encoding.

<!-- table: operand classes -->

### mAguDst

`p0`-`p7`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`; in 1 definition.

    p0=4 p1=12 p2=20 p3=28 p4=36 p5=44 p6=52 p7=60 dc0=0 dc1=8 dc2=16 dc3=24 dc4=32 dc5=40 dc6=48
    dc7=56 dj0=1 dj1=9 dj2=17 dj3=25 dj4=33 dj5=41 dj6=49 dj7=57 dn0=2 dn1=10 dn2=18 dn3=26
    dn4=34 dn5=42 dn6=50 dn7=58 m0=3 m1=11 m2=19 m3=27 m4=35 m5=43 m6=51 m7=59

### mAguSrc

`r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7`; in 1 definition.

    r0=0 r1=4 r2=8 r3=12 r4=16 r5=20 r6=24 r7=28 r8=32 r9=36 r10=40 r11=44 r12=48 r13=52 r14=56
    r15=60 r16=64 r17=68 r18=72 r19=76 r20=80 r21=84 r22=88 r23=92 r24=96 r25=100 r26=104 r27=108
    r28=112 r29=116 r30=120 r31=124 dc0=1 dc1=17 dc2=33 dc3=49 dc4=65 dc5=81 dc6=97 dc7=113 dj0=5
    dj1=21 dj2=37 dj3=53 dj4=69 dj5=85 dj6=101 dj7=117 dn0=9 dn1=25 dn2=41 dn3=57 dn4=73 dn5=89
    dn6=105 dn7=121 m0=13 m1=29 m2=45 m3=61 m4=77 m5=93 m6=109 m7=125 p0=2 p1=18 p2=34 p3=50
    p4=66 p5=82 p6=98 p7=114

### mAluCg

`r0`-`r31`, `lc`; in 1 definition.

    r0=0 r1=2 r2=4 r3=6 r4=8 r5=10 r6=12 r7=14 r8=16 r9=18 r10=20 r11=22 r12=24 r13=26 r14=28
    r15=30 r16=32 r17=34 r18=36 r19=38 r20=40 r21=42 r22=44 r23=46 r24=48 r25=50 r26=52 r27=54
    r28=56 r29=58 r30=60 r31=62 lc=1

### mBMm

`bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4`; in 31 definitions.

    bmll0=0 bmll1=4 bmll2=8 bmll3=12 bmll4=16 bmlh0=1 bmlh1=5 bmlh2=9 bmlh3=13 bmlh4=17 bmhl0=2
    bmhl1=6 bmhl2=10 bmhl3=14 bmhl4=18 bmhh0=3 bmhh1=7 bmhh2=11 bmhh3=15 bmhh4=19

### mBMs

`bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4`; in 30 definitions.

    bmll0=0 bmll1=4 bmll2=8 bmll3=12 bmll4=16 bmlh0=1 bmlh1=5 bmlh2=9 bmlh3=13 bmlh4=17 bmhl0=2
    bmhl1=6 bmhl2=10 bmhl3=14 bmhl4=18 bmhh0=3 bmhh1=7 bmhh2=11 bmhh3=15 bmhh4=19

### mCMm

`cml0`-`cml4`, `cmh0`-`cmh4`; in 38 definitions.

    cml0=0 cml1=2 cml2=4 cml3=6 cml4=8 cmh0=1 cmh1=3 cmh2=5 cmh3=7 cmh4=9

### mCMs

`cml0`-`cml4`, `cmh0`-`cmh4`; in 35 definitions.

    cml0=0 cml1=2 cml2=4 cml3=6 cml4=8 cmh0=1 cmh1=3 cmh2=5 cmh3=7 cmh4=9

### mCRm

`crSat`, `crRnd`, `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask`, `crSRSMode`, `crUPSMode`, `crUnpackSize`, `crPackSize`, `srssign0`-`srssign1`, `upssign0`-`upssign1`, `packsign0`-`packsign1`, `unpacksign0`-`unpacksign1`, `vaddsign0`-`vaddsign1`, `crSCDEn`, `crMCDEn`; in 2 definitions.

    crSat=14 crRnd=10 crFPMask=6 crF2IMask=4 crF2FMask=2 crF2BMask=0 crSRSMode=12 crUPSMode=16
    crUnpackSize=18 crPackSize=8 srssign0=3 srssign1=19 upssign0=5 upssign1=21 packsign0=1
    packsign1=17 unpacksign0=7 unpacksign1=23 vaddsign0=9 vaddsign1=25 crSCDEn=27 crMCDEn=11

### mEXa

`ex0`-`ex11`; in 12 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXb

`ex0`-`ex11`; in 8 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXm

`ex0`-`ex11`; in 2 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXn

`ex0`-`ex11`; in 1 definition.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXs

`ex0`-`ex11`; in 4 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXv

`ex0`-`ex11`; in 30 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEXw

`ex0`-`ex11`; in 10 definitions.

    ex0=0 ex2=2 ex4=4 ex6=6 ex8=8 ex10=10 ex1=1 ex3=3 ex5=5 ex7=7 ex9=9 ex11=11

### mEhm

`eh0`-`eh11`; in 5 definitions.

    eh0=0 eh2=2 eh4=4 eh6=6 eh8=8 eh10=10 eh1=1 eh3=3 eh5=5 eh7=7 eh9=9 eh11=11

### mElm

`el0`-`el11`; in 5 definitions.

    el0=0 el2=2 el4=4 el6=6 el8=8 el10=10 el1=1 el3=3 el5=5 el7=7 el9=9 el11=11

### mFifoHLReg

`sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe`; in 14 definitions.

    sfh=6 sfl=3 lfh0=0 lfh1=4 lfl0=1 lfl1=5 lfe=2

### mFl2FxSrc_W

`wh0`-`wh11`, `wl0`-`wl11`; in 1 definition.

    wh0=0 wh2=4 wh4=8 wh6=12 wh8=16 wh10=20 wh1=2 wh3=6 wh5=10 wh7=14 wh9=18 wh11=22 wl0=1 wl2=5
    wl4=9 wl6=13 wl8=17 wl10=21 wl1=3 wl3=7 wl5=11 wl7=15 wl9=19 wl11=23

### mLdaCg

`p0`-`p7`, `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `lc`; in 1 definition.

    p0=13 p1=29 p2=45 p3=61 p4=77 p5=93 p6=109 p7=125 r0=0 r1=4 r2=8 r3=12 r4=16 r5=20 r6=24
    r7=28 r8=32 r9=36 r10=40 r11=44 r12=48 r13=52 r14=56 r15=60 r16=64 r17=68 r18=72 r19=76
    r20=80 r21=84 r22=88 r23=92 r24=96 r25=100 r26=104 r27=108 r28=112 r29=116 r30=120 r31=124
    dc0=14 dc1=30 dc2=46 dc3=62 dc4=78 dc5=94 dc6=110 dc7=126 dj0=10 dj1=26 dj2=42 dj3=58 dj4=74
    dj5=90 dj6=106 dj7=122 dn0=6 dn1=22 dn2=38 dn3=54 dn4=70 dn5=86 dn6=102 dn7=118 m0=2 m1=18
    m2=34 m3=50 m4=66 m5=82 m6=98 m7=114 lc=21

### mLdaScl

`p0`-`p7`, `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `el0`-`el11`, `eh0`-`eh11`, `lr`; in 7 definitions.

    p0=3 p1=19 p2=35 p3=51 p4=67 p5=83 p6=99 p7=115 r0=2 r1=6 r2=10 r3=14 r4=18 r5=22 r6=26 r7=30
    r8=34 r9=38 r10=42 r11=46 r12=50 r13=54 r14=58 r15=62 r16=66 r17=70 r18=74 r19=78 r20=82
    r21=86 r22=90 r23=94 r24=98 r25=102 r26=106 r27=110 r28=114 r29=118 r30=122 r31=126 dc0=12
    dc1=28 dc2=44 dc3=60 dc4=76 dc5=92 dc6=108 dc7=124 dj0=8 dj1=24 dj2=40 dj3=56 dj4=72 dj5=88
    dj6=104 dj7=120 dn0=4 dn1=20 dn2=36 dn3=52 dn4=68 dn5=84 dn6=100 dn7=116 m0=0 m1=16 m2=32
    m3=48 m4=64 m5=80 m6=96 m7=112 el0=5 el2=21 el4=37 el6=53 el8=69 el10=85 el1=13 el3=29 el5=45
    el7=61 el9=77 el11=93 eh0=1 eh2=17 eh4=33 eh6=49 eh8=65 eh10=81 eh1=9 eh3=25 eh5=41 eh7=57
    eh9=73 eh11=89 lr=7

### mMvBMXDst

`bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4`, `x0`-`x11`, `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe`; in 5 definitions.

    bmll0=0 bmll1=8 bmll2=16 bmll3=24 bmll4=32 bmlh0=2 bmlh1=10 bmlh2=18 bmlh3=26 bmlh4=34
    bmhl0=4 bmhl1=12 bmhl2=20 bmhl3=28 bmhl4=36 bmhh0=6 bmhh1=14 bmhh2=22 bmhh3=30 bmhh4=38 x0=1
    x2=9 x4=17 x6=25 x8=33 x10=41 x1=5 x3=13 x5=21 x7=29 x9=37 x11=45 sfh=51 sfl=27 lfh0=3
    lfh1=35 lfl0=11 lfl1=43 lfe=19

### mMvBMXSrc

`bmll0`-`bmll4`, `bmlh0`-`bmlh4`, `bmhl0`-`bmhl4`, `bmhh0`-`bmhh4`, `x0`-`x11`, `sfh`, `sfl`, `lfh0`-`lfh1`, `lfl0`-`lfl1`, `lfe`; in 1 definition.

    bmll0=0 bmll1=8 bmll2=16 bmll3=24 bmll4=32 bmlh0=2 bmlh1=10 bmlh2=18 bmlh3=26 bmlh4=34
    bmhl0=4 bmhl1=12 bmhl2=20 bmhl3=28 bmhl4=36 bmhh0=6 bmhh1=14 bmhh2=22 bmhh3=30 bmhh4=38 x0=1
    x2=9 x4=17 x6=25 x8=33 x10=41 x1=5 x3=13 x5=21 x7=29 x9=37 x11=45 sfh=51 sfl=27 lfh0=3
    lfh1=35 lfl0=11 lfl1=43 lfe=19

### mMvSclDst

`r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7`, `s0`-`s3`, `le`, `ls`, `lr`, `sp`, `crSat`, `crRnd`, `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask`, `crSRSMode`, `crUPSMode`, `crUnpackSize`, `crPackSize`, `srssign0`-`srssign1`, `upssign0`-`upssign1`, `packsign0`-`packsign1`, `unpacksign0`-`unpacksign1`, `vaddsign0`-`vaddsign1`, `crSCDEn`, `crMCDEn`, `srCarry`, `srSS0`, `srMS0`, `srSRS_of`, `srUPS_of`, `srFifo_of`, `srFifo_uf`, `srSparse_of`, `srFPFlags`, `srF2IFlags`, `srF2FFlags`, `srF2BFlags`, `srFPNlf`, `srFPCnvFx2Fl`, `srFPCnvFl2Fx`, `crFPNlfMask`, `crFPCnvFx2FlMask`, `crFPCnvFl2FxMask`, `lc`; in 3 definitions.

    r0=1 r1=5 r2=9 r3=13 r4=17 r5=21 r6=25 r7=29 r8=33 r9=37 r10=41 r11=45 r12=49 r13=53 r14=57
    r15=61 r16=65 r17=69 r18=73 r19=77 r20=81 r21=85 r22=89 r23=93 r24=97 r25=101 r26=105 r27=109
    r28=113 r29=117 r30=121 r31=125 dc0=12 dc1=28 dc2=44 dc3=60 dc4=76 dc5=92 dc6=108 dc7=124
    dj0=8 dj1=24 dj2=40 dj3=56 dj4=72 dj5=88 dj6=104 dj7=120 dn0=4 dn1=20 dn2=36 dn3=52 dn4=68
    dn5=84 dn6=100 dn7=116 m0=0 m1=16 m2=32 m3=48 m4=64 m5=80 m6=96 m7=112 p0=6 p1=22 p2=38 p3=54
    p4=70 p5=86 p6=102 p7=118 s0=14 s1=46 s2=78 s3=110 le=55 ls=15 lr=119 sp=79 crSat=39
    crRnd=123 crFPMask=107 crF2IMask=11 crF2FMask=115 crF2BMask=51 crSRSMode=71 crUPSMode=103
    crUnpackSize=23 crPackSize=59 srssign0=62 srssign1=126 upssign0=3 upssign1=67 packsign0=30
    packsign1=94 unpacksign0=35 unpacksign1=99 vaddsign0=19 vaddsign1=83 crSCDEn=7 crMCDEn=91
    srCarry=2 srSS0=98 srMS0=82 srSRS_of=90 srUPS_of=114 srFifo_of=66 srFifo_uf=74
    srSparse_of=106 srFPFlags=50 srF2IFlags=26 srF2FFlags=18 srF2BFlags=10 srFPNlf=58
    srFPCnvFx2Fl=42 srFPCnvFl2Fx=34 crFPNlfMask=27 crFPCnvFx2FlMask=43 crFPCnvFl2FxMask=75 lc=87

### mMvSclDstCg

`r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7`, `s0`-`s3`, `le`, `ls`, `lr`, `sp`, `crSat`, `crRnd`, `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask`, `crSRSMode`, `crUPSMode`, `crUnpackSize`, `crPackSize`, `srssign0`-`srssign1`, `upssign0`-`upssign1`, `packsign0`-`packsign1`, `unpacksign0`-`unpacksign1`, `vaddsign0`-`vaddsign1`, `crSCDEn`, `crMCDEn`, `srCarry`, `srSS0`, `srMS0`, `srSRS_of`, `srUPS_of`, `srFifo_of`, `srFifo_uf`, `srSparse_of`, `srFPFlags`, `srF2IFlags`, `srF2FFlags`, `srF2BFlags`, `srFPNlf`, `srFPCnvFx2Fl`, `srFPCnvFl2Fx`, `crFPNlfMask`, `crFPCnvFx2FlMask`, `crFPCnvFl2FxMask`, `lc`; in 2 definitions.

    r0=1 r1=5 r2=9 r3=13 r4=17 r5=21 r6=25 r7=29 r8=33 r9=37 r10=41 r11=45 r12=49 r13=53 r14=57
    r15=61 r16=65 r17=69 r18=73 r19=77 r20=81 r21=85 r22=89 r23=93 r24=97 r25=101 r26=105 r27=109
    r28=113 r29=117 r30=121 r31=125 dc0=12 dc1=28 dc2=44 dc3=60 dc4=76 dc5=92 dc6=108 dc7=124
    dj0=8 dj1=24 dj2=40 dj3=56 dj4=72 dj5=88 dj6=104 dj7=120 dn0=4 dn1=20 dn2=36 dn3=52 dn4=68
    dn5=84 dn6=100 dn7=116 m0=0 m1=16 m2=32 m3=48 m4=64 m5=80 m6=96 m7=112 p0=6 p1=22 p2=38 p3=54
    p4=70 p5=86 p6=102 p7=118 s0=14 s1=46 s2=78 s3=110 le=55 ls=15 lr=119 sp=79 crSat=39
    crRnd=123 crFPMask=107 crF2IMask=11 crF2FMask=115 crF2BMask=51 crSRSMode=71 crUPSMode=103
    crUnpackSize=23 crPackSize=59 srssign0=62 srssign1=126 upssign0=3 upssign1=67 packsign0=30
    packsign1=94 unpacksign0=35 unpacksign1=99 vaddsign0=19 vaddsign1=83 crSCDEn=7 crMCDEn=91
    srCarry=2 srSS0=98 srMS0=82 srSRS_of=90 srUPS_of=114 srFifo_of=66 srFifo_uf=74
    srSparse_of=106 srFPFlags=50 srF2IFlags=26 srF2FFlags=18 srF2BFlags=10 srFPNlf=58
    srFPCnvFx2Fl=42 srFPCnvFl2Fx=34 crFPNlfMask=27 crFPCnvFx2FlMask=43 crFPCnvFl2FxMask=75 lc=87

### mMvSclSrc

`r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7`, `s0`-`s3`, `le`, `ls`, `lr`, `sp`, `crSat`, `crRnd`, `crFPMask`, `crF2IMask`, `crF2FMask`, `crF2BMask`, `crSRSMode`, `crUPSMode`, `crUnpackSize`, `crPackSize`, `srssign0`-`srssign1`, `upssign0`-`upssign1`, `packsign0`-`packsign1`, `unpacksign0`-`unpacksign1`, `vaddsign0`-`vaddsign1`, `crSCDEn`, `crMCDEn`, `srCarry`, `srSS0`, `srMS0`, `srSRS_of`, `srUPS_of`, `srFifo_of`, `srFifo_uf`, `srSparse_of`, `srFPFlags`, `srF2IFlags`, `srF2FFlags`, `srF2BFlags`, `srFPNlf`, `srFPCnvFx2Fl`, `srFPCnvFl2Fx`, `crFPNlfMask`, `crFPCnvFx2FlMask`, `crFPCnvFl2FxMask`, `lc`, `core_id`; in 7 definitions.

    r0=1 r1=5 r2=9 r3=13 r4=17 r5=21 r6=25 r7=29 r8=33 r9=37 r10=41 r11=45 r12=49 r13=53 r14=57
    r15=61 r16=65 r17=69 r18=73 r19=77 r20=81 r21=85 r22=89 r23=93 r24=97 r25=101 r26=105 r27=109
    r28=113 r29=117 r30=121 r31=125 dc0=12 dc1=28 dc2=44 dc3=60 dc4=76 dc5=92 dc6=108 dc7=124
    dj0=8 dj1=24 dj2=40 dj3=56 dj4=72 dj5=88 dj6=104 dj7=120 dn0=4 dn1=20 dn2=36 dn3=52 dn4=68
    dn5=84 dn6=100 dn7=116 m0=0 m1=16 m2=32 m3=48 m4=64 m5=80 m6=96 m7=112 p0=6 p1=22 p2=38 p3=54
    p4=70 p5=86 p6=102 p7=118 s0=14 s1=46 s2=78 s3=110 le=119 ls=79 lr=15 sp=47 crSat=39
    crRnd=123 crFPMask=107 crF2IMask=11 crF2FMask=115 crF2BMask=51 crSRSMode=71 crUPSMode=103
    crUnpackSize=23 crPackSize=59 srssign0=62 srssign1=126 upssign0=3 upssign1=67 packsign0=30
    packsign1=94 unpacksign0=35 unpacksign1=99 vaddsign0=19 vaddsign1=83 crSCDEn=7 crMCDEn=91
    srCarry=2 srSS0=98 srMS0=82 srSRS_of=90 srUPS_of=114 srFifo_of=66 srFifo_uf=74
    srSparse_of=106 srFPFlags=50 srF2IFlags=26 srF2FFlags=18 srF2BFlags=10 srFPNlf=58
    srFPCnvFx2Fl=42 srFPCnvFl2Fx=34 crFPNlfMask=27 crFPCnvFx2FlMask=43 crFPCnvFl2FxMask=75 lc=55
    core_id=87

### mQEXsa

`qex0`-`qex3`; in 4 definitions.

    qex0=0 qex2=2 qex1=1 qex3=3

### mQEXsb

`qex0`-`qex3`; in 4 definitions.

    qex0=0 qex2=2 qex1=1 qex3=3

### mQEXsm

`qex0`-`qex3`; in 1 definition.

    qex0=0 qex2=2 qex1=1 qex3=3

### mQEXsw

`qex0`-`qex3`; in 10 definitions.

    qex0=0 qex2=2 qex1=1 qex3=3

### mQQsa

`q0`-`q3`; in 7 definitions.

    q0=0 q2=2 q1=1 q3=3

### mQQsm

`q0`-`q3`; in 3 definitions.

    q0=0 q2=2 q1=1 q3=3

### mQQss

`q0`-`q3`; in 7 definitions.

    q0=0 q2=2 q1=1 q3=3

### mQXsa

`qx0`-`qx3`; in 4 definitions.

    qx0=0 qx2=2 qx1=1 qx3=3

### mQXsb

`qx0`-`qx3`; in 4 definitions.

    qx0=0 qx2=2 qx1=1 qx3=3

### mQXsm

`qx0`-`qx3`; in 1 definition.

    qx0=0 qx2=2 qx1=1 qx3=3

### mQXsw

`qx0`-`qx3`; in 20 definitions.

    qx0=0 qx2=2 qx1=1 qx3=3

### mSclMS

`r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `p0`-`p7`; in 6 definitions.

    r0=0 r1=4 r2=8 r3=12 r4=16 r5=20 r6=24 r7=28 r8=32 r9=36 r10=40 r11=44 r12=48 r13=52 r14=56
    r15=60 r16=64 r17=68 r18=72 r19=76 r20=80 r21=84 r22=88 r23=92 r24=96 r25=100 r26=104 r27=108
    r28=112 r29=116 r30=120 r31=124 dc0=14 dc1=30 dc2=46 dc3=62 dc4=78 dc5=94 dc6=110 dc7=126
    dj0=10 dj1=26 dj2=42 dj3=58 dj4=74 dj5=90 dj6=106 dj7=122 dn0=6 dn1=22 dn2=38 dn3=54 dn4=70
    dn5=86 dn6=102 dn7=118 m0=2 m1=18 m2=34 m3=50 m4=66 m5=82 m6=98 m7=114 p0=13 p1=29 p2=45
    p3=61 p4=77 p5=93 p6=109 p7=125

### mSclSt

`p0`-`p7`, `r0`-`r31`, `dc0`-`dc7`, `dj0`-`dj7`, `dn0`-`dn7`, `m0`-`m7`, `el0`-`el11`, `eh0`-`eh11`, `lr`; in 7 definitions.

    p0=3 p1=19 p2=35 p3=51 p4=67 p5=83 p6=99 p7=115 r0=2 r1=6 r2=10 r3=14 r4=18 r5=22 r6=26 r7=30
    r8=34 r9=38 r10=42 r11=46 r12=50 r13=54 r14=58 r15=62 r16=66 r17=70 r18=74 r19=78 r20=82
    r21=86 r22=90 r23=94 r24=98 r25=102 r26=106 r27=110 r28=114 r29=118 r30=122 r31=126 dc0=12
    dc1=28 dc2=44 dc3=60 dc4=76 dc5=92 dc6=108 dc7=124 dj0=8 dj1=24 dj2=40 dj3=56 dj4=72 dj5=88
    dj6=104 dj7=120 dn0=4 dn1=20 dn2=36 dn3=52 dn4=68 dn5=84 dn6=100 dn7=116 m0=0 m1=16 m2=32
    m3=48 m4=64 m5=80 m6=96 m7=112 el0=5 el2=21 el4=37 el6=53 el8=69 el10=85 el1=13 el3=29 el5=45
    el7=61 el9=77 el11=93 eh0=1 eh2=17 eh4=33 eh6=49 eh8=65 eh10=81 eh1=9 eh3=25 eh5=41 eh7=57
    eh9=73 eh11=89 lr=7

### mShflBMDst

`bmll0`-`bmll3`, `bmlh0`-`bmlh3`, `bmhl0`-`bmhl3`, `bmhh0`-`bmhh3`; in 5 definitions.

    bmll0=0 bmll1=4 bmll2=8 bmll3=12 bmlh0=1 bmlh1=5 bmlh2=9 bmlh3=13 bmhl0=2 bmhl1=6 bmhl2=10
    bmhl3=14 bmhh0=3 bmhh1=7 bmhh2=11 bmhh3=15

### mShflXDst

`x0`-`x11`; in 9 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mWa

`wh0`-`wh11`, `wl0`-`wl11`; in 21 definitions.

    wh0=0 wh2=4 wh4=8 wh6=12 wh8=16 wh10=20 wh1=2 wh3=6 wh5=10 wh7=14 wh9=18 wh11=22 wl0=1 wl2=5
    wl4=9 wl6=13 wl8=17 wl10=21 wl1=3 wl3=7 wl5=11 wl7=15 wl9=19 wl11=23

### mWb

`wh0`-`wh11`, `wl0`-`wl11`; in 18 definitions.

    wh0=0 wh2=4 wh4=8 wh6=12 wh8=16 wh10=20 wh1=2 wh3=6 wh5=10 wh7=14 wh9=18 wh11=22 wl0=1 wl2=5
    wl4=9 wl6=13 wl8=17 wl10=21 wl1=3 wl3=7 wl5=11 wl7=15 wl9=19 wl11=23

### mWm

`wh0`-`wh11`, `wl0`-`wl11`; in 10 definitions.

    wh0=0 wh2=4 wh4=8 wh6=12 wh8=16 wh10=20 wh1=2 wh3=6 wh5=10 wh7=14 wh9=18 wh11=22 wl0=1 wl2=5
    wl4=9 wl6=13 wl8=17 wl10=21 wl1=3 wl3=7 wl5=11 wl7=15 wl9=19 wl11=23

### mWs

`wh0`-`wh11`, `wl0`-`wl11`; in 22 definitions.

    wh0=0 wh2=4 wh4=8 wh6=12 wh8=16 wh10=20 wh1=2 wh3=6 wh5=10 wh7=14 wh9=18 wh11=22 wl0=1 wl2=5
    wl4=9 wl6=13 wl8=17 wl10=21 wl1=3 wl3=7 wl5=11 wl7=15 wl9=19 wl11=23

### mXa

`x0`-`x11`; in 21 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXb

`x0`-`x11`; in 25 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXm

`x0`-`x11`; in 147 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXn

`x0`-`x11`; in 99 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXs

`x0`-`x11`; in 25 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXv

`x0`-`x11`; in 50 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### mXw

`x0`-`x11`; in 30 definitions.

    x0=0 x2=2 x4=4 x6=6 x8=8 x10=10 x1=1 x3=3 x5=5 x7=7 x9=9 x11=11

### eD

`d0`-`d7`; in 68 definitions.

    d0=0 d1=1 d2=2 d3=3 d4=4 d5=5 d6=6 d7=7

### eDC

`dc0`-`dc7`; in 68 definitions; it follows from another operand and has no field in the encoding.

### eDCH

`dc4`-`dc7`; in 68 definitions; it follows from another operand and has no field in the encoding.

### eDCL

`dc0`-`dc3`; in 68 definitions; it follows from another operand and has no field in the encoding.

### eDJ

`dj0`-`dj7`; in 53 definitions.

    dj0=0 dj1=1 dj2=2 dj3=3 dj4=4 dj5=5 dj6=6 dj7=7

### eDM

`dm0`-`dm4`; in 194 definitions.

    dm0=0 dm1=1 dm2=2 dm3=3 dm4=4

### eDS

`d0`-`d3`; in 68 definitions.

    d0=0 d1=1 d2=2 d3=3

### eEY

`ey0`-`ey5`; in 20 definitions.

    ey0=0 ey1=1 ey2=2 ey3=3 ey4=4 ey5=5

### eL

`r1:r0`, `r3:r2`, `r5:r4`, `r7:r6`, `r9:r8`, `r11:r10`, `r13:r12`, `r15:r14`, `r17:r16`, `r19:r18`, `r21:r20`, `r23:r22`, `r25:r24`, `r27:r26`, `r29:r28`, `r31:r30`; in 19 definitions.

    r1:r0=0 r3:r2=1 r5:r4=2 r7:r6=3 r9:r8=4 r11:r10=5 r13:r12=6 r15:r14=7 r17:r16=8 r19:r18=9
    r21:r20=10 r23:r22=11 r25:r24=12 r27:r26=13 r29:r28=14 r31:r30=15

### eLdFifoReg

`lf0`-`lf1`; in 44 definitions; it follows from another operand and has no field in the encoding.

### eM

`m0`-`m7`; in 75 definitions.

    m0=0 m1=1 m2=2 m3=3 m4=4 m5=5 m6=6 m7=7

### eP

`p0`-`p7`; in 333 definitions.

    p0=0 p1=1 p2=2 p3=3 p4=4 p5=5 p6=6 p7=7

### ePS

`p0`-`p1`; in 44 definitions.

    p0=0 p1=1

### eQEYs

`qey0`-`qey1`; in 10 definitions.

    qey0=0 qey1=1

### eQYs

`qy0`-`qy1`; in 20 definitions.

    qy0=0 qy1=1

### eR

`r0`-`r31`; in 334 definitions.

    r0=0 r1=1 r2=2 r3=3 r4=4 r5=5 r6=6 r7=7 r8=8 r9=9 r10=10 r11=11 r12=12 r13=13 r14=14 r15=15
    r16=16 r17=17 r18=18 r19=19 r20=20 r21=21 r22=22 r23=23 r24=24 r25=25 r26=26 r27=27 r28=28
    r29=29 r30=30 r31=31

### eRF2

`r24`-`r25`; in 44 definitions; it follows from another operand and has no field in the encoding.

### eRS16

`r16`-`r31`; in 16 definitions.

    r16=0 r17=1 r18=2 r19=3 r20=4 r21=5 r22=6 r23=7 r24=8 r25=9 r26=10 r27=11 r28=12 r29=13
    r30=14 r31=15

### eS

`s0`-`s3`; in 115 definitions.

    s0=0 s1=1 s2=2 s3=3

### eY

`y0`-`y5`; in 88 definitions.

    y0=0 y1=1 y2=2 y3=3 y4=4 y5=5

### mL8m

`r17:r16` only: no field in the encoding; in 14 definitions.

### mPfs

`p2` only: no field in the encoding; in 14 definitions.

### mR16_vcompare

`r16` only: no field in the encoding; in 30 definitions.

### mR26_fifo_st

`r26` only: no field in the encoding; in 14 definitions.

### mR26_lock

`r26` only: no field in the encoding; in 4 definitions.

### mR27_select

`r27` only: no field in the encoding; in 2 definitions.

### mR28_tlast

`r28` only: no field in the encoding; in 6 definitions.

### mR29_insert

`r29` only: no field in the encoding; in 16 definitions.

### mR30_fifo_step_e1

`r30` only: no field in the encoding; in 2 definitions.

### mR30_fifo_step_e7

`r30` only: no field in the encoding; in 2 definitions.

### mR30_shiftx

`r30` only: no field in the encoding; in 1 definition.

### mR31_divs

`r31` only: no field in the encoding; in 1 definition.

### mR31_scd

`r31` only: no field in the encoding; in 66 definitions.

### mS2

`s2` only: no field in the encoding; in 7 definitions.

### mS3

`s3` only: no field in the encoding; in 7 definitions.

### mStFifo

`sf` only: no field in the encoding; in 14 definitions.

<!-- end table -->

## Immediates

<!-- table: immediates -->

| class | values | multiples of |
|---|---|---|
| `c10s_step64` | -512 to 448 | 64 |
| `c11s` | -1024 to 1023 | 1 |
| `c12n_step4` | -2048 to -4 | 4 |
| `c14n_step16` | -8192 to -16 | 16 |
| `c15n_step32` | -16384 to -32 | 32 |
| `c16n_step64` | -32768 to -64 | 64 |
| `c19s_step64` | -262144 to 262080 | 64 |
| `c1u` | 0 to 1 | 1 |
| `c2u` | 0 to 3 | 1 |
| `c32s` | -2147483648 to 2147483647 | 1 |
| `c3u` | 0 to 7 | 1 |
| `c4s` | -8 to 7 | 1 |
| `c5s_step2` | -16 to 14 | 2 |
| `c5u` | 0 to 31 | 1 |
| `c6s_step4` | -32 to 28 | 4 |
| `c6u` | 0 to 63 | 1 |
| `c7s` | -64 to 63 | 1 |
| `c8s` | -128 to 127 | 1 |
| `c8s_step16` | -128 to 112 | 16 |
| `c9s_step32` | -256 to 224 | 32 |
| `cpmaddr` | 0 to 1048575 | 1 |

<!-- end table -->
