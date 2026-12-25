#include <stdint.h>
#pragma once
#define F_STAND 0
#define F_WALK1 1
#define F_WALK3 2
#define F_WALK2 3
#define F_JUMP 4
#define F_TOP 5
#define F_FALL 6
#define F_SWIPE 7
#define F_SIT 8
#define F_SIT2 9
#define F_SLEEP 10
#define F_SKID 11
#define T_EYES 48
extern const uint8_t EYEX[12];
#define EYEX_N 12
#define EYEX_B 2
#define T_FISH 72
#define T_FISH2 76
#define T_SPRING0 80
#define T_SPRING1 82
#define T_SPRING2 84
#define T_BASKET 86
#define T_MOVER 94
#define T_Z 102
#define T_SPARK 104
#define T_LEAF 106
#define T_DROP 108
#define T_BIGC 110
#define T_BIGO 112
#define T_BIGL 114
#define T_BIGR 116
#define T_MOUSE1 0
#define T_MOUSE2 4
#define T_CROW1 8
#define T_CROW2 12
#define T_ROBO1 16
#define T_ROBO2 20
#define T_SPID1 24
#define T_SPID2 28
#define T_DOG1 32
#define T_DOG2 36
#define T_CRAB1 40
#define T_CRAB2 44
#define T_JUMP1 48
#define T_JUMP2 52
#define T_MILK 56
#define T_LIFE 60
#define T_PUFF1 64
#define T_PUFF2 68
#define T_CHEESE 72
#define T_FISHY 76
#define T_CROWN 80
#define T_HURT 128
#define T_SPIN 132
#define T_DAZE 136
#define T_DOGFLY 140
#define T_DOGTURN 144
#define T_DOGKO1 148
#define T_DOGKO2 152
#define T_BELL0 156
#define T_BELL1 160
#define T_BELL2 164
#define T_WAVE 168
#define K_STAND 0
#define K_STEP 1
#define K_CROUCH 2
#define K_JUMP 3
#define K_THROW 4
#define K_HURT 5
#define K_DIZZY 6
extern const uint8_t SPR2[672];
#define SPR2_N 672
#define SPR2_B 18
extern const uint8_t KINGT[2016];
#define KINGT_N 2016
#define KINGT_B 18
#define KING0 1376
extern const uint8_t KF[487];
#define KF_N 487
#define KF_B 11
extern const uint16_t KFAT[7];
#define KFAT_N 7
#define KFAT_B 11
extern const uint16_t KINGPAL[16];
#define KINGPAL_N 16
#define KINGPAL_B 18
#define T_FROG1 84
#define T_FROG2 88
#define T_BAT1 92
#define T_BAT2 96
#define T_BATH 100
#define T_SPIKE 104
#define T_FLAKE 106
#define T_SNOWMAN 108
#define T_COLL 116
#define T_THREAD 118
extern const uint8_t SPR0[1888];
#define SPR0_N 1888
#define SPR0_B 2
extern const uint8_t SPR1[1920];
#define SPR1_N 1920
#define SPR1_B 2
extern const uint16_t OBJPAL[32];
#define OBJPAL_N 32
#define OBJPAL_B 2
#define C_FRAME 51
#define C_HEART 44
#define C_NOHEART 45
#define C_GOLD 46
#define C_NOGOLD 47
#define C_CLOCK 48
#define C_FACE 49
#define C_ARROW 50
#define FONTSTR "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.-':,"
extern const uint8_t FONTT[944];
#define FONTT_N 944
#define FONTT_B 2
extern const uint16_t HUDPAL[4];
#define HUDPAL_N 4
#define HUDPAL_B 2
#define B_SNOWMAN 34
extern const uint8_t KINDS[35];
#define KINDS_N 35
#define KINDS_B 2
extern const uint8_t NEAR0[8192];
#define NEAR0_N 8192
#define NEAR0_B 4
extern const uint8_t FAR0[4096];
#define FAR0_N 4096
#define FAR0_B 4
extern const uint8_t TILES0[816];
#define TILES0_N 816
#define TILES0_B 4
extern const uint8_t META0[160];
#define META0_N 160
#define META0_B 4
extern const uint8_t MATT0[160];
#define MATT0_N 160
#define MATT0_B 4
extern const uint8_t ROWS0[48];
#define ROWS0_N 48
#define ROWS0_B 4
extern const uint16_t PAL0[28];
#define PAL0_N 28
#define PAL0_B 4
extern const uint8_t NEAR1[8192];
#define NEAR1_N 8192
#define NEAR1_B 5
extern const uint8_t FAR1[4096];
#define FAR1_N 4096
#define FAR1_B 5
extern const uint8_t TILES1[784];
#define TILES1_N 784
#define TILES1_B 5
extern const uint8_t META1[160];
#define META1_N 160
#define META1_B 5
extern const uint8_t MATT1[160];
#define MATT1_N 160
#define MATT1_B 5
extern const uint8_t ROWS1[48];
#define ROWS1_N 48
#define ROWS1_B 5
extern const uint16_t PAL1[28];
#define PAL1_N 28
#define PAL1_B 5
extern const uint8_t NEAR2[8192];
#define NEAR2_N 8192
#define NEAR2_B 6
extern const uint8_t FAR2[4096];
#define FAR2_N 4096
#define FAR2_B 6
extern const uint8_t TILES2[656];
#define TILES2_N 656
#define TILES2_B 6
extern const uint8_t META2[160];
#define META2_N 160
#define META2_B 6
extern const uint8_t MATT2[160];
#define MATT2_N 160
#define MATT2_B 6
extern const uint8_t ROWS2[48];
#define ROWS2_N 48
#define ROWS2_B 6
extern const uint16_t PAL2[28];
#define PAL2_N 28
#define PAL2_B 6
extern const uint8_t NEAR3[8192];
#define NEAR3_N 8192
#define NEAR3_B 7
extern const uint8_t FAR3[4096];
#define FAR3_N 4096
#define FAR3_B 7
#define WAVETILE 43
extern const uint8_t TILES3[720];
#define TILES3_N 720
#define TILES3_B 7
extern const uint8_t META3[160];
#define META3_N 160
#define META3_B 7
extern const uint8_t MATT3[160];
#define MATT3_N 160
#define MATT3_B 7
extern const uint8_t ROWS3[48];
#define ROWS3_N 48
#define ROWS3_B 7
extern const uint16_t PAL3[28];
#define PAL3_N 28
#define PAL3_B 7
extern const uint8_t NEAR4[8192];
#define NEAR4_N 8192
#define NEAR4_B 8
extern const uint8_t FAR4[4096];
#define FAR4_N 4096
#define FAR4_B 8
extern const uint8_t TILES4[624];
#define TILES4_N 624
#define TILES4_B 8
extern const uint8_t META4[160];
#define META4_N 160
#define META4_B 8
extern const uint8_t MATT4[160];
#define MATT4_N 160
#define MATT4_B 8
extern const uint8_t ROWS4[48];
#define ROWS4_N 48
#define ROWS4_B 8
extern const uint16_t PAL4[28];
#define PAL4_N 28
#define PAL4_B 8
extern const uint8_t NEAR5[8192];
#define NEAR5_N 8192
#define NEAR5_B 12
extern const uint8_t FAR5[4096];
#define FAR5_N 4096
#define FAR5_B 12
extern const uint8_t TILES5[800];
#define TILES5_N 800
#define TILES5_B 12
extern const uint8_t META5[160];
#define META5_N 160
#define META5_B 12
extern const uint8_t MATT5[160];
#define MATT5_N 160
#define MATT5_B 12
extern const uint8_t ROWS5[48];
#define ROWS5_N 48
#define ROWS5_B 12
extern const uint16_t PAL5[28];
#define PAL5_N 28
#define PAL5_B 12
extern const uint8_t NEAR6[1];
#define NEAR6_N 1
#define NEAR6_B 16
extern const uint8_t FAR6[1];
#define FAR6_N 1
#define FAR6_B 16
extern const uint8_t TILES6[656];
#define TILES6_N 656
#define TILES6_B 16
extern const uint8_t META6[160];
#define META6_N 160
#define META6_B 16
extern const uint8_t MATT6[160];
#define MATT6_N 160
#define MATT6_B 16
extern const uint8_t ROWS6[48];
#define ROWS6_N 48
#define ROWS6_B 16
extern const uint16_t PAL6[28];
#define PAL6_N 28
#define PAL6_B 16
extern const uint8_t HALLT[1776];
#define HALLT_N 1776
#define HALLT_B 18
extern const uint8_t HALLM[240];
#define HALLM_N 240
#define HALLM_B 18
extern const uint8_t HALLA[240];
#define HALLA_N 240
#define HALLA_B 18
extern const uint8_t FARL[4096];
#define FARL_N 4096
#define FARL_B 13
extern const uint8_t LONG0[16384];
#define LONG0_N 16384
#define LONG0_B 14
extern const uint8_t LONG1[16384];
#define LONG1_N 16384
#define LONG1_B 15
extern const uint8_t LONGHAS[85];
#define LONGHAS_N 85
#define LONGHAS_B 2
extern const uint8_t FARHAS[8];
#define FARHAS_N 8
#define FARHAS_B 2
extern const uint8_t WAVES[64];
#define WAVES_N 64
#define WAVES_B 2
extern const uint8_t LV0[293];
#define LV0_N 293
#define LV0_B 3
extern const uint8_t EN0[28];
#define EN0_N 28
#define EN0_B 3
extern const uint8_t LV1[403];
#define LV1_N 403
#define LV1_B 3
extern const uint8_t EN1[25];
#define EN1_N 25
#define EN1_B 3
extern const uint8_t LV2[403];
#define LV2_N 403
#define LV2_B 3
extern const uint8_t EN2[37];
#define EN2_N 37
#define EN2_B 3
extern const uint8_t LV3[459];
#define LV3_N 459
#define LV3_B 3
extern const uint8_t EN3[40];
#define EN3_N 40
#define EN3_B 3
extern const uint8_t LV4[437];
#define LV4_N 437
#define LV4_B 3
extern const uint8_t EN4[22];
#define EN4_N 22
#define EN4_B 3
extern const uint8_t LV5[533];
#define LV5_N 533
#define LV5_B 3
extern const uint8_t EN5[31];
#define EN5_N 31
#define EN5_B 3
extern const uint8_t LV6[429];
#define LV6_N 429
#define LV6_B 3
extern const uint8_t EN6[43];
#define EN6_N 43
#define EN6_B 3
extern const uint8_t LV7[513];
#define LV7_N 513
#define LV7_B 3
extern const uint8_t EN7[58];
#define EN7_N 58
#define EN7_B 3
extern const uint8_t LV8[433];
#define LV8_N 433
#define LV8_B 3
extern const uint8_t EN8[31];
#define EN8_N 31
#define EN8_B 3
extern const uint8_t LV9[539];
#define LV9_N 539
#define LV9_B 3
extern const uint8_t EN9[28];
#define EN9_N 28
#define EN9_B 3
extern const uint8_t LV10[427];
#define LV10_N 427
#define LV10_B 3
extern const uint8_t EN10[40];
#define EN10_N 40
#define EN10_B 3
extern const uint8_t LV11[495];
#define LV11_N 495
#define LV11_B 3
extern const uint8_t EN11[40];
#define EN11_N 40
#define EN11_B 3
extern const uint8_t LV12[49];
#define LV12_N 49
#define LV12_B 3
extern const uint8_t EN12[1];
#define EN12_N 1
#define EN12_B 3
#define NSTAGE 13
extern const uint8_t PAWS[256];
#define PAWS_N 256
#define PAWS_B 2
extern const uint16_t PAWPAL[28];
#define PAWPAL_N 28
#define PAWPAL_B 2
extern const uint8_t ROAD[796];
#define ROAD_N 796
#define ROAD_B 1
extern const uint16_t STOP[13];
#define STOP_N 13
#define STOP_B 1
extern const uint8_t WAYS[52];
#define WAYS_N 52
#define WAYS_B 1
#define NSONG 12
extern const uint8_t SONG0_0[55];
#define SONG0_0_N 55
#define SONG0_0_B 3
extern const uint8_t SONG0_1[33];
#define SONG0_1_N 33
#define SONG0_1_B 3
extern const uint8_t SONG0_2[33];
#define SONG0_2_N 33
#define SONG0_2_B 3
extern const uint8_t SONG0_3[129];
#define SONG0_3_N 129
#define SONG0_3_B 3
extern const uint8_t SONG1_0[111];
#define SONG1_0_N 111
#define SONG1_0_B 3
extern const uint8_t SONG1_1[129];
#define SONG1_1_N 129
#define SONG1_1_B 3
extern const uint8_t SONG1_2[129];
#define SONG1_2_N 129
#define SONG1_2_B 3
extern const uint8_t SONG1_3[129];
#define SONG1_3_N 129
#define SONG1_3_B 3
extern const uint8_t SONG2_0[99];
#define SONG2_0_N 99
#define SONG2_0_B 3
extern const uint8_t SONG2_1[129];
#define SONG2_1_N 129
#define SONG2_1_B 3
extern const uint8_t SONG2_2[129];
#define SONG2_2_N 129
#define SONG2_2_B 3
extern const uint8_t SONG2_3[129];
#define SONG2_3_N 129
#define SONG2_3_B 3
extern const uint8_t SONG3_0[103];
#define SONG3_0_N 103
#define SONG3_0_B 3
extern const uint8_t SONG3_1[129];
#define SONG3_1_N 129
#define SONG3_1_B 3
extern const uint8_t SONG3_2[129];
#define SONG3_2_N 129
#define SONG3_2_B 3
extern const uint8_t SONG3_3[129];
#define SONG3_3_N 129
#define SONG3_3_B 3
extern const uint8_t SONG4_0[99];
#define SONG4_0_N 99
#define SONG4_0_B 3
extern const uint8_t SONG4_1[129];
#define SONG4_1_N 129
#define SONG4_1_B 3
extern const uint8_t SONG4_2[129];
#define SONG4_2_N 129
#define SONG4_2_B 3
extern const uint8_t SONG4_3[129];
#define SONG4_3_N 129
#define SONG4_3_B 3
extern const uint8_t SONG5_0[103];
#define SONG5_0_N 103
#define SONG5_0_B 3
extern const uint8_t SONG5_1[129];
#define SONG5_1_N 129
#define SONG5_1_B 3
extern const uint8_t SONG5_2[129];
#define SONG5_2_N 129
#define SONG5_2_B 3
extern const uint8_t SONG5_3[129];
#define SONG5_3_N 129
#define SONG5_3_B 3
extern const uint8_t SONG6_0[77];
#define SONG6_0_N 77
#define SONG6_0_B 3
extern const uint8_t SONG6_1[129];
#define SONG6_1_N 129
#define SONG6_1_B 3
extern const uint8_t SONG6_2[129];
#define SONG6_2_N 129
#define SONG6_2_B 3
extern const uint8_t SONG6_3[129];
#define SONG6_3_N 129
#define SONG6_3_B 3
extern const uint8_t SONG7_0[119];
#define SONG7_0_N 119
#define SONG7_0_B 3
extern const uint8_t SONG7_1[129];
#define SONG7_1_N 129
#define SONG7_1_B 3
extern const uint8_t SONG7_2[129];
#define SONG7_2_N 129
#define SONG7_2_B 3
extern const uint8_t SONG7_3[129];
#define SONG7_3_N 129
#define SONG7_3_B 3
extern const uint8_t SONG8_0[21];
#define SONG8_0_N 21
#define SONG8_0_B 3
extern const uint8_t SONG8_1[33];
#define SONG8_1_N 33
#define SONG8_1_B 3
extern const uint8_t SONG8_2[33];
#define SONG8_2_N 33
#define SONG8_2_B 3
extern const uint8_t SONG8_3[33];
#define SONG8_3_N 33
#define SONG8_3_B 3
extern const uint8_t SONG9_0[15];
#define SONG9_0_N 15
#define SONG9_0_B 3
extern const uint8_t SONG9_1[9];
#define SONG9_1_N 9
#define SONG9_1_B 3
extern const uint8_t SONG9_2[9];
#define SONG9_2_N 9
#define SONG9_2_B 3
extern const uint8_t SONG9_3[33];
#define SONG9_3_N 33
#define SONG9_3_B 3
extern const uint8_t SONG10_0[51];
#define SONG10_0_N 51
#define SONG10_0_B 3
extern const uint8_t SONG10_1[129];
#define SONG10_1_N 129
#define SONG10_1_B 3
extern const uint8_t SONG10_2[33];
#define SONG10_2_N 33
#define SONG10_2_B 3
extern const uint8_t SONG10_3[129];
#define SONG10_3_N 129
#define SONG10_3_B 3
extern const uint8_t SONG11_0[51];
#define SONG11_0_N 51
#define SONG11_0_B 3
extern const uint8_t SONG11_1[65];
#define SONG11_1_N 65
#define SONG11_1_B 3
extern const uint8_t SONG11_2[65];
#define SONG11_2_N 65
#define SONG11_2_B 3
extern const uint8_t SONG11_3[65];
#define SONG11_3_N 65
#define SONG11_3_B 3
extern const uint16_t NOTE[61];
#define NOTE_N 61
#define NOTE_B 3
extern const uint8_t TITLE[5760];
#define TITLE_N 5760
#define TITLE_B 9
extern const uint8_t TITLE_A[360];
#define TITLE_A_N 360
#define TITLE_A_B 9
extern const uint16_t TITLE_P[28];
#define TITLE_P_N 28
#define TITLE_P_B 9
extern const uint8_t ENDPIC[5760];
#define ENDPIC_N 5760
#define ENDPIC_B 9
extern const uint8_t ENDPIC_A[360];
#define ENDPIC_A_N 360
#define ENDPIC_A_B 9
extern const uint16_t ENDPIC_P[32];
#define ENDPIC_P_N 32
#define ENDPIC_P_B 9
extern const uint8_t MAPPIC[5760];
#define MAPPIC_N 5760
#define MAPPIC_B 10
extern const uint8_t MAPPIC_A[360];
#define MAPPIC_A_N 360
#define MAPPIC_A_B 10
extern const uint16_t MAPPIC_P[28];
#define MAPPIC_P_N 28
#define MAPPIC_P_B 10
