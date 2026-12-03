<!-- env/bin/python measure/e044_colour_head_cmy/compare_cmy.py scratch/e044-cmy/ctxfit-B scratch/e044-cmy/M3 -->
## 1. Headline

| run | display_id | family | workers | captures | placements | accepted | jobs | cpu s | certified hi / lo / total | RunDone | sha16 | tiles both streams | repeat certifications (not counted) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ctxfit-B | c3-cmy-r0850@35x24 | cmy | 18 | 2 | 880 | 880 | 31786 | 8869.0 | 840 / 840 / 1680 | verified | 3310f2171e2e79ee | 840 | 88 |
| M3 | c3-cmy-r0850@35x24 | cmy | 14 | 2 | 1009 | 1009 | 61091 | 12660.7 | 840 / 840 / 1680 | verified | 3310f2171e2e79ee | 840 | 37 |

## 2. At placement marks (certificates hi / lo / total, cum cpu s, jobs)

| placements | ctxfit-B certs | ctxfit-B cpu | ctxfit-B jobs | M3 certs | M3 cpu | M3 jobs |
|---|---|---|---|---|---|---|
| 100 | 1 / 2 / 3 | 48 | 678 | 47 / 58 / 105 | 219 | 2363 |
| 200 | 78 / 84 / 162 | 131 | 2048 | 114 / 129 / 243 | 438 | 4811 |
| 300 | 181 / 216 / 397 | 253 | 3810 | 145 / 144 / 289 | 665 | 7192 |
| 400 | 192 / 227 / 419 | 409 | 5530 | 167 / 173 / 340 | 934 | 9763 |
| 500 | 196 / 231 / 427 | 452 | 6049 | 189 / 194 / 383 | 1147 | 12009 |
| 600 | 242 / 277 / 519 | 669 | 8672 | 202 / 213 / 415 | 1402 | 14784 |
| 700 | 270 / 318 / 588 | 763 | 9954 | 203 / 226 / 429 | 1699 | 18060 |
| 800 | 823 / 832 / 1655 | 5282 | 26823 | 208 / 245 / 453 | 1974 | 21026 |
| 900 |  |  |  | 216 / 257 / 473 | 2316 | 24344 |
| at the last placement (880, 1009) | 825 / 832 / 1657 | 5469 | 27967 | 831 / 836 / 1667 | 11180 | 59811 |
| end of run (placements 880, 1009) | 840 / 840 / 1680 | 8869 | 31786 | 840 / 840 / 1680 | 12661 | 61091 |

## 3. At cumulative cpu marks (certificates hi / lo / total, placements, jobs; the first JobDone at or past the mark)

| cpu s | ctxfit-B certs | ctxfit-B placed | ctxfit-B jobs | M3 certs | M3 placed | M3 jobs |
|---|---|---|---|---|---|---|
| 500 | 215 / 250 / 465 | 580 | 6735 | 125 / 132 / 257 | 227 | 5480 |
| 1000 | 276 / 333 / 609 | 782 | 12683 | 180 / 182 / 362 | 434 | 10415 |
| 1500 | 291 / 344 / 635 | 782 | 16882 | 202 / 216 / 418 | 638 | 15941 |
| 2000 | 336 / 387 / 723 | 782 | 19682 | 209 / 245 / 454 | 813 | 21398 |
| 3000 | 568 / 594 / 1162 | 782 | 24435 | 244 / 285 / 529 | 970 | 29403 |
| 4000 | 777 / 805 / 1582 | 782 | 25613 | 261 / 310 / 571 | 970 | 37432 |
| 5000 | 817 / 832 / 1649 | 782 | 26239 | 268 / 316 / 584 | 970 | 45690 |
| 8000 | 838 / 837 / 1675 | 880 | 30883 | 731 / 754 / 1485 | 970 | 56714 |
| 12000 |  |  |  | 831 / 836 / 1667 | 1009 | 60533 |

## 4. Per plugin (JobDone sums), checked against decode.log

### ctxfit-B

| plugin | jobs | cpu s | certs | poses | words | matches decode.log |
|---|---|---|---|---|---|---|
| color | 211 | 1096.57 | 0 | 0 | 0 | yes |
| color.pooled_ctx | 75 | 225.02 | 0 | 0 | 0 | yes |
| fields | 19 | 23.49 | 0 | 0 | 0 | yes |
| fields.collect | 19 | 689.95 | 0 | 0 | 0 | yes |
| place | 2513 | 224.10 | 0 | 880 | 15 | yes |
| refine.color | 890 | 151.82 | 0 | 454 | 0 | yes |
| survey | 2 | 16.45 | 0 | 0 | 0 | yes |
| tiles.cond | 4397 | 410.11 | 146 | 0 | 0 | yes |
| tiles.local | 416 | 812.11 | 23 | 0 | 0 | yes |
| tiles.planek | 1611 | 2323.64 | 672 | 0 | 0 | yes |
| tiles.retry | 5036 | 509.71 | 0 | 0 | 0 | yes |
| tiles.scan | 11841 | 780.80 | 522 | 0 | 0 | yes |
| tiles.swim | 594 | 1301.75 | 296 | 0 | 0 | yes |
| tiles.union | 4162 | 303.48 | 21 | 0 | 0 | yes |

decode.log plugin table reproduced: yes, every row

### M3

| plugin | jobs | cpu s | certs | poses | words | matches decode.log |
|---|---|---|---|---|---|---|
| color | 200 | 538.38 | 0 | 0 | 0 | yes |
| color.pooled_ctx | 25 | 104.74 | 0 | 0 | 0 | yes |
| fields | 10 | 6.35 | 0 | 0 | 0 | yes |
| fields.collect | 11 | 592.14 | 0 | 0 | 0 | yes |
| place | 3717 | 327.99 | 0 | 1009 | 3 | yes |
| refine.color | 7211 | 1572.81 | 0 | 768 | 0 | yes |
| survey | 2 | 16.73 | 0 | 0 | 0 | yes |
| tiles.cond | 3106 | 335.27 | 131 | 0 | 0 | yes |
| tiles.local | 2188 | 3545.29 | 1034 | 0 | 0 | yes |
| tiles.planek | 426 | 792.14 | 16 | 0 | 0 | yes |
| tiles.retry | 26661 | 3084.50 | 11 | 0 | 0 | yes |
| tiles.scan | 11756 | 803.00 | 388 | 0 | 0 | yes |
| tiles.swim | 175 | 469.99 | 36 | 0 | 0 | yes |
| tiles.union | 5603 | 471.35 | 64 | 0 | 0 | yes |

decode.log plugin table reproduced: yes, every row

Side by side:

| plugin | ctxfit-B jobs | ctxfit-B cpu | ctxfit-B certs | M3 jobs | M3 cpu | M3 certs |
|---|---|---|---|---|---|---|
| color | 211 | 1096.6 | 0 | 200 | 538.4 | 0 |
| color.pooled_ctx | 75 | 225.0 | 0 | 25 | 104.7 | 0 |
| fields | 19 | 23.5 | 0 | 10 | 6.4 | 0 |
| fields.collect | 19 | 689.9 | 0 | 11 | 592.1 | 0 |
| place | 2513 | 224.1 | 0 | 3717 | 328.0 | 0 |
| refine.color | 890 | 151.8 | 0 | 7211 | 1572.8 | 0 |
| survey | 2 | 16.5 | 0 | 2 | 16.7 | 0 |
| tiles.cond | 4397 | 410.1 | 146 | 3106 | 335.3 | 131 |
| tiles.local | 416 | 812.1 | 23 | 2188 | 3545.3 | 1034 |
| tiles.planek | 1611 | 2323.6 | 672 | 426 | 792.1 | 16 |
| tiles.retry | 5036 | 509.7 | 0 | 26661 | 3084.5 | 11 |
| tiles.scan | 11841 | 780.8 | 522 | 11756 | 803.0 | 388 |
| tiles.swim | 594 | 1301.7 | 296 | 175 | 470.0 | 36 |
| tiles.union | 4162 | 303.5 | 21 | 5603 | 471.3 | 64 |

## 5. The colour lane

CalibrateAdopted reasons (reason, adopted):

| reason | adopted | ctxfit-B | M3 |
|---|---|---|---|
| accepted | True | 120 | 42 |
| accepted_growth | True | 21 | 0 |
| assembled | True | 38 | 138 |
| assembled_fully_certified | True | 19 | 0 |
| fully_certified_pruned | True | 11 | 14 |
| pooled_head | True | 2 | 6 |

The pooled context's CalibrateAdopted (pool, reason, adopted), counted apart, paired with no lane:

| pool | reason | adopted | ctxfit-B | M3 |
|---|---|---|---|---|
| page-0 | adopted:2lanes:107936rows | True | 1 | 0 |
| page-0 | adopted:2lanes:1110rows | True | 0 | 1 |
| page-0 | adopted:2lanes:117960rows | True | 4 | 0 |
| page-0 | adopted:2lanes:119535rows | True | 0 | 1 |
| page-0 | adopted:2lanes:119857rows | True | 1 | 0 |
| page-0 | adopted:2lanes:121020rows | True | 0 | 1 |
| page-0 | adopted:2lanes:121714rows | True | 2 | 0 |
| page-0 | adopted:2lanes:141249rows | True | 7 | 0 |
| page-0 | adopted:2lanes:145036rows | True | 1 | 0 |
| page-0 | adopted:2lanes:146893rows | True | 1 | 0 |
| page-0 | adopted:2lanes:148131rows | True | 1 | 0 |
| page-0 | adopted:2lanes:148732rows | True | 1 | 0 |
| page-0 | adopted:2lanes:150492rows | True | 1 | 0 |
| page-0 | adopted:2lanes:151566rows | True | 1 | 0 |
| page-0 | adopted:2lanes:152816rows | True | 0 | 1 |
| page-0 | adopted:2lanes:152851rows | True | 7 | 0 |
| page-0 | adopted:2lanes:152990rows | True | 1 | 0 |
| page-0 | adopted:2lanes:1541rows | True | 0 | 1 |
| page-0 | adopted:2lanes:154265rows | True | 1 | 0 |
| page-0 | adopted:2lanes:154885rows | True | 1 | 0 |
| page-0 | adopted:2lanes:156602rows | True | 0 | 1 |
| page-0 | adopted:2lanes:156638rows | True | 1 | 1 |
| page-0 | adopted:2lanes:1569rows | True | 0 | 1 |
| page-0 | adopted:2lanes:158467rows | True | 1 | 0 |
| page-0 | adopted:2lanes:158975rows | True | 1 | 0 |
| page-0 | adopted:2lanes:160091rows | True | 1 | 0 |
| page-0 | adopted:2lanes:160324rows | True | 1 | 0 |
| page-0 | adopted:2lanes:163890rows | True | 0 | 1 |
| page-0 | adopted:2lanes:163945rows | True | 0 | 1 |
| page-0 | adopted:2lanes:164172rows | True | 0 | 1 |
| page-0 | adopted:2lanes:167677rows | True | 0 | 1 |
| page-0 | adopted:2lanes:185737rows | True | 1 | 0 |
| page-0 | adopted:2lanes:198588rows | True | 0 | 1 |
| page-0 | adopted:2lanes:200396rows | True | 1 | 0 |
| page-0 | adopted:2lanes:207964rows | True | 1 | 0 |
| page-0 | adopted:2lanes:211868rows | True | 1 | 0 |
| page-0 | adopted:2lanes:222464rows | True | 1 | 0 |
| page-0 | adopted:2lanes:233602rows | True | 0 | 1 |
| page-0 | adopted:2lanes:233856rows | True | 0 | 1 |
| page-0 | adopted:2lanes:233986rows | True | 0 | 1 |
| page-0 | adopted:2lanes:257584rows | True | 1 | 0 |
| page-0 | adopted:2lanes:304491rows | True | 1 | 0 |
| page-0 | adopted:2lanes:304522rows | True | 1 | 0 |
| page-0 | adopted:2lanes:310394rows | True | 1 | 0 |
| page-0 | adopted:2lanes:329244rows | True | 1 | 0 |
| page-0 | adopted:2lanes:341120rows | True | 1 | 0 |
| page-0 | adopted:2lanes:342585rows | True | 1 | 0 |
| page-0 | adopted:2lanes:342998rows | True | 1 | 0 |
| page-0 | adopted:2lanes:354573rows | True | 1 | 0 |
| page-0 | adopted:2lanes:366614rows | True | 1 | 0 |
| page-0 | adopted:2lanes:367049rows | True | 1 | 0 |
| page-0 | adopted:2lanes:369411rows | True | 2 | 0 |
| page-0 | adopted:2lanes:375299rows | True | 1 | 0 |
| page-0 | adopted:2lanes:390445rows | True | 1 | 0 |
| page-0 | adopted:2lanes:518126rows | True | 1 | 0 |
| page-0 | adopted:2lanes:81777rows | True | 1 | 0 |
| page-0 | adopted:2lanes:84410rows | True | 0 | 1 |
| page-0 | adopted:2lanes:84527rows | True | 7 | 0 |
| page-0 | adopted:2lanes:86254rows | True | 1 | 0 |
| page-0 | adopted:2lanes:86292rows | True | 1 | 0 |
| page-0 | adopted:2lanes:87774rows | True | 0 | 1 |
| page-0 | adopted:2lanes:88271rows | True | 1 | 0 |
| page-0 | adopted:2lanes:90128rows | True | 1 | 0 |
| page-0 | region_gate_failed:2lanes:1016463rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:1090630rows | False | 1 | 0 |
| page-0 | region_gate_failed:2lanes:283755rows | False | 1 | 0 |
| page-0 | region_gate_failed:2lanes:36311rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:364922rows | False | 1 | 0 |
| page-0 | region_gate_failed:2lanes:3670rows | False | 1 | 0 |
| page-0 | region_gate_failed:2lanes:47279rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:482187rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:499288rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:589725rows | False | 1 | 0 |
| page-0 | region_gate_failed:2lanes:952179rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:952230rows | False | 0 | 1 |
| page-0 | region_gate_failed:2lanes:980531rows | False | 1 | 0 |

### ctxfit-B

| lane capture/level/page | fires | fits | by reason | refit-priced fires (cost >= 160) | refit-priced fits | growth fits | lane cpu s |
|---|---|---|---|---|---|---|---|
| 5dd6ff30b2bf/0/0 | 46 | 21 | accepted 18, accepted_growth 3, assembled 8, assembled_fully_certified 15, fully_certified_pruned 2 | 19 | 17 | 3 | 14.38 |
| 5dd6ff30b2bf/1/0 | 25 | 19 | accepted 16, accepted_growth 3, assembled 5, fully_certified_pruned 1 | 16 | 15 | 3 | 117.16 |
| 5dd6ff30b2bf/2/0 | 25 | 18 | accepted 14, accepted_growth 3, assembled 6, fully_certified_pruned 1, pooled_head 1 | 15 | 14 | 3 | 169.53 |
| 5dd6ff30b2bf/3/0 | 17 | 12 | accepted 8, accepted_growth 3, assembled 4, fully_certified_pruned 1, pooled_head 1 | 9 | 8 | 3 | 282.39 |
| aeeca25cfab0/0/0 | 26 | 20 | accepted 17, accepted_growth 3, assembled 2, assembled_fully_certified 3, fully_certified_pruned 1 | 17 | 16 | 3 | 92.64 |
| aeeca25cfab0/1/0 | 26 | 19 | accepted 16, accepted_growth 3, assembled 6, fully_certified_pruned 1 | 16 | 15 | 3 | 135.08 |
| aeeca25cfab0/2/0 | 26 | 18 | accepted 16, accepted_growth 2, assembled 6, assembled_fully_certified 1, fully_certified_pruned 1 | 16 | 15 | 2 | 141.95 |
| aeeca25cfab0/3/0 | 20 | 16 | accepted 15, accepted_growth 1, assembled 1, fully_certified_pruned 3 | 15 | 14 | 1 | 143.45 |

| lane | fit # | fire # | reason | cost | cpu s | lane-page placements at the fire's end | all placements | certs hi / lo before | cum cpu s (incl. this job) |
|---|---|---|---|---|---|---|---|---|---|
| 5dd6ff30b2bf/0/0 | 1 | 1 | accepted | 15 | 0.11 | 1 | 3 | 0 / 0 | 22 |
| 5dd6ff30b2bf/0/0 | 2 | 2 | accepted_growth | 15 | 0.16 | 6 | 55 | 0 / 0 | 32 |
| 5dd6ff30b2bf/0/0 | 3 | 3 | accepted_growth | 15 | 0.29 | 6 | 70 | 0 / 0 | 35 |
| 5dd6ff30b2bf/0/0 | 4 | 9 | accepted | 160 | 1.81 | 11 | 782 | 275 / 332 | 981 |
| 5dd6ff30b2bf/0/0 | 5 | 10 | accepted | 320 | 0.99 | 11 | 782 | 817 / 832 | 4949 |
| 5dd6ff30b2bf/0/0 | 6 | 16 | accepted_growth | 15 | 0.84 | 29 | 855 | 825 / 832 | 5421 |
| 5dd6ff30b2bf/0/0 | 7 | 30 | accepted | 480 | 1.72 | 48 | 880 | 826 / 833 | 5735 |
| 5dd6ff30b2bf/0/0 | 8 | 31 | accepted | 640 | 0.87 | 48 | 880 | 828 / 833 | 5949 |
| 5dd6ff30b2bf/0/0 | 9 | 32 | accepted | 800 | 0.79 | 48 | 880 | 831 / 836 | 6495 |
| 5dd6ff30b2bf/0/0 | 10 | 33 | accepted | 960 | 0.66 | 48 | 880 | 833 / 837 | 6949 |
| 5dd6ff30b2bf/0/0 | 11 | 34 | accepted | 1120 | 0.65 | 48 | 880 | 835 / 837 | 7128 |
| 5dd6ff30b2bf/0/0 | 12 | 35 | accepted | 1280 | 0.67 | 48 | 880 | 837 / 837 | 7290 |
| 5dd6ff30b2bf/0/0 | 13 | 36 | accepted | 1440 | 0.51 | 48 | 880 | 837 / 837 | 7413 |
| 5dd6ff30b2bf/0/0 | 14 | 37 | accepted | 1600 | 0.45 | 48 | 880 | 837 / 837 | 7837 |
| 5dd6ff30b2bf/0/0 | 15 | 38 | accepted | 1760 | 0.54 | 48 | 880 | 838 / 837 | 8048 |
| 5dd6ff30b2bf/0/0 | 16 | 39 | accepted | 1920 | 0.41 | 48 | 880 | 838 / 837 | 8139 |
| 5dd6ff30b2bf/0/0 | 17 | 40 | accepted | 2080 | 0.43 | 48 | 880 | 838 / 837 | 8430 |
| 5dd6ff30b2bf/0/0 | 18 | 41 | accepted | 2240 | 0.52 | 48 | 880 | 838 / 838 | 8632 |
| 5dd6ff30b2bf/0/0 | 19 | 42 | accepted | 2400 | 0.63 | 48 | 880 | 838 / 838 | 8676 |
| 5dd6ff30b2bf/0/0 | 20 | 43 | accepted | 2560 | 0.57 | 48 | 880 | 839 / 840 | 8744 |
| 5dd6ff30b2bf/0/0 | 21 | 44 | accepted | 2720 | 0.58 | 48 | 880 | 839 / 840 | 8760 |
| 5dd6ff30b2bf/1/0 | 1 | 1 | accepted | 17 | 0.17 | 10 | 11 | 0 / 0 | 25 |
| 5dd6ff30b2bf/1/0 | 2 | 2 | accepted_growth | 17 | 0.61 | 64 | 70 | 0 / 0 | 34 |
| 5dd6ff30b2bf/1/0 | 3 | 3 | accepted_growth | 17 | 3.15 | 94 | 104 | 1 / 2 | 51 |
| 5dd6ff30b2bf/1/0 | 4 | 8 | accepted_growth | 17 | 8.65 | 140 | 202 | 78 / 84 | 140 |
| 5dd6ff30b2bf/1/0 | 5 | 10 | accepted | 162 | 18.94 | 140 | 782 | 281 / 340 | 1125 |
| 5dd6ff30b2bf/1/0 | 6 | 11 | accepted | 322 | 11.50 | 140 | 782 | 818 / 832 | 5095 |
| 5dd6ff30b2bf/1/0 | 7 | 12 | accepted | 482 | 9.95 | 140 | 880 | 828 / 833 | 5891 |
| 5dd6ff30b2bf/1/0 | 8 | 13 | accepted | 642 | 7.84 | 140 | 880 | 829 / 834 | 6120 |
| 5dd6ff30b2bf/1/0 | 9 | 14 | accepted | 802 | 7.29 | 140 | 880 | 831 / 836 | 6747 |
| 5dd6ff30b2bf/1/0 | 10 | 15 | accepted | 962 | 5.59 | 140 | 880 | 834 / 837 | 7062 |
| 5dd6ff30b2bf/1/0 | 11 | 16 | accepted | 1122 | 5.16 | 140 | 880 | 836 / 837 | 7221 |
| 5dd6ff30b2bf/1/0 | 12 | 17 | accepted | 1282 | 4.97 | 140 | 880 | 837 / 837 | 7385 |
| 5dd6ff30b2bf/1/0 | 13 | 18 | accepted | 1442 | 3.94 | 140 | 880 | 837 / 837 | 7858 |
| 5dd6ff30b2bf/1/0 | 14 | 19 | accepted | 1602 | 4.53 | 140 | 880 | 838 / 837 | 8064 |
| 5dd6ff30b2bf/1/0 | 15 | 20 | accepted | 1762 | 4.11 | 140 | 880 | 838 / 837 | 8139 |
| 5dd6ff30b2bf/1/0 | 16 | 21 | accepted | 1922 | 4.76 | 140 | 880 | 838 / 837 | 8208 |
| 5dd6ff30b2bf/1/0 | 17 | 22 | accepted | 2082 | 4.94 | 140 | 880 | 838 / 837 | 8484 |
| 5dd6ff30b2bf/1/0 | 18 | 23 | accepted | 2242 | 5.00 | 140 | 880 | 838 / 838 | 8689 |
| 5dd6ff30b2bf/1/0 | 19 | 24 | accepted | 2402 | 4.52 | 140 | 880 | 840 / 840 | 8793 |
| 5dd6ff30b2bf/2/0 | 1 | 1 | accepted | 19 | 0.24 | 19 | 170 | 63 / 72 | 114 |
| 5dd6ff30b2bf/2/0 | 2 | 2 | accepted_growth | 19 | 1.46 | 35 | 186 | 63 / 72 | 119 |
| 5dd6ff30b2bf/2/0 | 3 | 4 | accepted_growth | 19 | 3.98 | 51 | 202 | 130 / 158 | 183 |
| 5dd6ff30b2bf/2/0 | 4 | 9 | accepted_growth | 19 | 10.31 | 140 | 305 | 181 / 216 | 265 |
| 5dd6ff30b2bf/2/0 | 5 | 11 | accepted | 164 | 25.54 | 140 | 782 | 285 / 343 | 1233 |
| 5dd6ff30b2bf/2/0 | 6 | 12 | accepted | 324 | 15.20 | 140 | 782 | 820 / 832 | 5164 |
| 5dd6ff30b2bf/2/0 | 7 | 13 | accepted | 484 | 12.24 | 140 | 880 | 828 / 833 | 5942 |
| 5dd6ff30b2bf/2/0 | 8 | 14 | accepted | 644 | 11.33 | 140 | 880 | 829 / 834 | 6183 |
| 5dd6ff30b2bf/2/0 | 9 | 15 | accepted | 804 | 10.42 | 140 | 880 | 832 / 837 | 6824 |
| 5dd6ff30b2bf/2/0 | 10 | 16 | accepted | 964 | 10.01 | 140 | 880 | 835 / 837 | 7181 |
| 5dd6ff30b2bf/2/0 | 11 | 17 | accepted | 1124 | 8.59 | 140 | 880 | 837 / 837 | 7326 |
| 5dd6ff30b2bf/2/0 | 12 | 18 | pooled_head | 1284 | 8.60 | 140 | 880 | 837 / 837 | 7462 |
| 5dd6ff30b2bf/2/0 | 13 | 19 | accepted | 1444 | 8.40 | 140 | 880 | 837 / 837 | 7939 |
| 5dd6ff30b2bf/2/0 | 14 | 20 | accepted | 1604 | 7.77 | 140 | 880 | 838 / 837 | 8104 |
| 5dd6ff30b2bf/2/0 | 15 | 21 | accepted | 1764 | 8.47 | 140 | 880 | 838 / 837 | 8246 |
| 5dd6ff30b2bf/2/0 | 16 | 22 | accepted | 1924 | 8.25 | 140 | 880 | 838 / 837 | 8581 |
| 5dd6ff30b2bf/2/0 | 17 | 23 | accepted | 2084 | 8.07 | 140 | 880 | 839 / 840 | 8742 |
| 5dd6ff30b2bf/2/0 | 18 | 24 | accepted | 2244 | 7.46 | 140 | 880 | 840 / 840 | 8833 |
| 5dd6ff30b2bf/3/0 | 1 | 1 | accepted | 21 | 2.39 | 14 | 305 | 182 / 216 | 287 |
| 5dd6ff30b2bf/3/0 | 2 | 3 | accepted_growth | 21 | 4.78 | 66 | 357 | 185 / 217 | 347 |
| 5dd6ff30b2bf/3/0 | 3 | 4 | accepted_growth | 21 | 10.30 | 103 | 394 | 191 / 225 | 381 |
| 5dd6ff30b2bf/3/0 | 4 | 7 | accepted_growth | 21 | 20.68 | 140 | 580 | 215 / 250 | 519 |
| 5dd6ff30b2bf/3/0 | 5 | 9 | accepted | 166 | 37.09 | 140 | 782 | 287 / 344 | 1403 |
| 5dd6ff30b2bf/3/0 | 6 | 10 | accepted | 326 | 30.07 | 140 | 811 | 823 / 832 | 5315 |
| 5dd6ff30b2bf/3/0 | 7 | 11 | accepted | 486 | 33.15 | 140 | 880 | 830 / 835 | 6389 |
| 5dd6ff30b2bf/3/0 | 8 | 12 | pooled_head | 646 | 30.90 | 140 | 880 | 833 / 837 | 7007 |
| 5dd6ff30b2bf/3/0 | 9 | 13 | accepted | 806 | 30.46 | 140 | 880 | 837 / 837 | 7492 |
| 5dd6ff30b2bf/3/0 | 10 | 14 | accepted | 966 | 24.73 | 140 | 880 | 838 / 837 | 8002 |
| 5dd6ff30b2bf/3/0 | 11 | 15 | accepted | 1126 | 28.12 | 140 | 880 | 838 / 837 | 8536 |
| 5dd6ff30b2bf/3/0 | 12 | 16 | accepted | 1286 | 24.36 | 140 | 880 | 840 / 840 | 8868 |
| aeeca25cfab0/0/0 | 1 | 1 | accepted | 15 | 0.09 | 14 | 445 | 196 / 231 | 448 |
| aeeca25cfab0/0/0 | 2 | 2 | accepted_growth | 15 | 1.51 | 57 | 488 | 196 / 231 | 452 |
| aeeca25cfab0/0/0 | 3 | 3 | accepted_growth | 15 | 6.12 | 118 | 549 | 199 / 233 | 468 |
| aeeca25cfab0/0/0 | 4 | 4 | accepted_growth | 15 | 13.73 | 119 | 580 | 221 / 256 | 611 |
| aeeca25cfab0/0/0 | 5 | 6 | accepted | 160 | 20.57 | 119 | 782 | 281 / 340 | 1145 |
| aeeca25cfab0/0/0 | 6 | 7 | accepted | 320 | 4.65 | 119 | 782 | 817 / 832 | 5007 |
| aeeca25cfab0/0/0 | 7 | 12 | accepted | 480 | 5.33 | 127 | 880 | 827 / 833 | 5773 |
| aeeca25cfab0/0/0 | 8 | 13 | accepted | 640 | 4.98 | 127 | 880 | 828 / 833 | 6025 |
| aeeca25cfab0/0/0 | 9 | 14 | accepted | 800 | 5.19 | 127 | 880 | 831 / 836 | 6565 |
| aeeca25cfab0/0/0 | 10 | 15 | accepted | 960 | 3.60 | 127 | 880 | 833 / 837 | 7023 |
| aeeca25cfab0/0/0 | 11 | 16 | accepted | 1120 | 2.59 | 127 | 880 | 835 / 837 | 7162 |
| aeeca25cfab0/0/0 | 12 | 17 | accepted | 1280 | 2.78 | 127 | 880 | 837 / 837 | 7355 |
| aeeca25cfab0/0/0 | 13 | 18 | accepted | 1440 | 2.12 | 127 | 880 | 837 / 837 | 7841 |
| aeeca25cfab0/0/0 | 14 | 19 | accepted | 1600 | 2.69 | 127 | 880 | 837 / 837 | 7869 |
| aeeca25cfab0/0/0 | 15 | 20 | accepted | 1760 | 2.68 | 127 | 880 | 838 / 837 | 8067 |
| aeeca25cfab0/0/0 | 16 | 21 | accepted | 1920 | 2.69 | 127 | 880 | 838 / 837 | 8169 |
| aeeca25cfab0/0/0 | 17 | 22 | accepted | 2080 | 2.83 | 127 | 880 | 838 / 837 | 8454 |
| aeeca25cfab0/0/0 | 18 | 23 | accepted | 2240 | 2.78 | 127 | 880 | 838 / 838 | 8655 |
| aeeca25cfab0/0/0 | 19 | 24 | accepted | 2400 | 2.78 | 127 | 880 | 839 / 839 | 8727 |
| aeeca25cfab0/0/0 | 20 | 25 | accepted | 2560 | 2.82 | 127 | 880 | 840 / 840 | 8785 |
| aeeca25cfab0/1/0 | 1 | 1 | accepted | 17 | 0.08 | 16 | 566 | 215 / 250 | 492 |
| aeeca25cfab0/1/0 | 2 | 2 | accepted_growth | 17 | 1.76 | 30 | 580 | 215 / 250 | 494 |
| aeeca25cfab0/1/0 | 3 | 4 | accepted_growth | 17 | 5.21 | 64 | 614 | 242 / 277 | 676 |
| aeeca25cfab0/1/0 | 4 | 9 | accepted_growth | 17 | 14.09 | 140 | 707 | 270 / 318 | 778 |
| aeeca25cfab0/1/0 | 5 | 11 | accepted | 162 | 24.75 | 140 | 782 | 285 / 343 | 1207 |
| aeeca25cfab0/1/0 | 6 | 12 | accepted | 322 | 10.02 | 140 | 782 | 818 / 832 | 5059 |
| aeeca25cfab0/1/0 | 7 | 13 | accepted | 482 | 7.07 | 140 | 880 | 827 / 833 | 5818 |
| aeeca25cfab0/1/0 | 8 | 14 | accepted | 642 | 8.50 | 140 | 880 | 829 / 834 | 6134 |
| aeeca25cfab0/1/0 | 9 | 15 | accepted | 802 | 8.73 | 140 | 880 | 832 / 837 | 6789 |
| aeeca25cfab0/1/0 | 10 | 16 | accepted | 962 | 5.99 | 140 | 880 | 834 / 837 | 7071 |
| aeeca25cfab0/1/0 | 11 | 17 | accepted | 1122 | 4.87 | 140 | 880 | 836 / 837 | 7226 |
| aeeca25cfab0/1/0 | 12 | 18 | accepted | 1282 | 5.40 | 140 | 880 | 837 / 837 | 7395 |
| aeeca25cfab0/1/0 | 13 | 19 | accepted | 1442 | 4.98 | 140 | 880 | 837 / 837 | 7880 |
| aeeca25cfab0/1/0 | 14 | 20 | accepted | 1602 | 5.04 | 140 | 880 | 838 / 837 | 8078 |
| aeeca25cfab0/1/0 | 15 | 21 | accepted | 1762 | 4.59 | 140 | 880 | 838 / 837 | 8145 |
| aeeca25cfab0/1/0 | 16 | 22 | accepted | 1922 | 5.29 | 140 | 880 | 838 / 837 | 8221 |
| aeeca25cfab0/1/0 | 17 | 23 | accepted | 2082 | 5.34 | 140 | 880 | 838 / 837 | 8498 |
| aeeca25cfab0/1/0 | 18 | 24 | accepted | 2242 | 5.29 | 140 | 880 | 838 / 838 | 8695 |
| aeeca25cfab0/1/0 | 19 | 25 | accepted | 2402 | 5.13 | 140 | 880 | 840 / 840 | 8801 |
| aeeca25cfab0/2/0 | 1 | 1 | accepted | 19 | 1.79 | 31 | 721 | 270 / 318 | 781 |
| aeeca25cfab0/2/0 | 2 | 3 | accepted_growth | 19 | 4.13 | 49 | 739 | 273 / 330 | 928 |
| aeeca25cfab0/2/0 | 3 | 7 | accepted_growth | 19 | 12.77 | 92 | 782 | 276 / 333 | 1023 |
| aeeca25cfab0/2/0 | 4 | 9 | accepted | 164 | 15.75 | 92 | 782 | 292 / 345 | 1648 |
| aeeca25cfab0/2/0 | 5 | 10 | accepted | 324 | 8.62 | 92 | 782 | 818 / 832 | 5045 |
| aeeca25cfab0/2/0 | 6 | 13 | accepted | 484 | 10.42 | 106 | 880 | 828 / 833 | 5960 |
| aeeca25cfab0/2/0 | 7 | 14 | accepted | 644 | 10.11 | 106 | 880 | 829 / 834 | 6168 |
| aeeca25cfab0/2/0 | 8 | 15 | accepted | 804 | 8.78 | 106 | 880 | 832 / 837 | 6807 |
| aeeca25cfab0/2/0 | 9 | 16 | accepted | 964 | 7.80 | 106 | 880 | 835 / 837 | 7145 |
| aeeca25cfab0/2/0 | 10 | 17 | accepted | 1124 | 6.37 | 106 | 880 | 836 / 837 | 7253 |
| aeeca25cfab0/2/0 | 11 | 18 | accepted | 1284 | 6.79 | 106 | 880 | 837 / 837 | 7420 |
| aeeca25cfab0/2/0 | 12 | 19 | accepted | 1444 | 6.64 | 106 | 880 | 837 / 837 | 7912 |
| aeeca25cfab0/2/0 | 13 | 20 | accepted | 1604 | 6.25 | 106 | 880 | 838 / 837 | 8091 |
| aeeca25cfab0/2/0 | 14 | 21 | accepted | 1764 | 6.18 | 106 | 880 | 838 / 837 | 8184 |
| aeeca25cfab0/2/0 | 15 | 22 | accepted | 1924 | 6.81 | 106 | 880 | 838 / 837 | 8394 |
| aeeca25cfab0/2/0 | 16 | 23 | accepted | 2084 | 6.63 | 106 | 880 | 838 / 837 | 8556 |
| aeeca25cfab0/2/0 | 17 | 24 | accepted | 2244 | 6.60 | 106 | 880 | 839 / 839 | 8724 |
| aeeca25cfab0/2/0 | 18 | 25 | accepted | 2404 | 6.20 | 106 | 880 | 840 / 840 | 8826 |
| aeeca25cfab0/3/0 | 1 | 3 | accepted | 21 | 3.09 | 30 | 826 | 825 / 832 | 5325 |
| aeeca25cfab0/3/0 | 2 | 4 | accepted_growth | 21 | 5.81 | 39 | 835 | 825 / 832 | 5355 |
| aeeca25cfab0/3/0 | 3 | 6 | accepted | 166 | 8.56 | 39 | 835 | 825 / 832 | 5395 |
| aeeca25cfab0/3/0 | 4 | 7 | accepted | 326 | 10.14 | 39 | 880 | 825 / 833 | 5621 |
| aeeca25cfab0/3/0 | 5 | 8 | accepted | 486 | 11.24 | 39 | 880 | 829 / 834 | 6097 |
| aeeca25cfab0/3/0 | 6 | 9 | accepted | 646 | 12.34 | 39 | 880 | 830 / 835 | 6333 |
| aeeca25cfab0/3/0 | 7 | 10 | accepted | 806 | 11.93 | 39 | 880 | 832 / 837 | 6844 |
| aeeca25cfab0/3/0 | 8 | 11 | accepted | 966 | 9.34 | 39 | 880 | 835 / 837 | 7194 |
| aeeca25cfab0/3/0 | 9 | 12 | accepted | 1126 | 9.27 | 39 | 880 | 837 / 837 | 7347 |
| aeeca25cfab0/3/0 | 10 | 13 | accepted | 1286 | 9.18 | 39 | 880 | 837 / 837 | 7521 |
| aeeca25cfab0/3/0 | 11 | 14 | accepted | 1446 | 9.11 | 39 | 880 | 838 / 837 | 7962 |
| aeeca25cfab0/3/0 | 12 | 15 | accepted | 1606 | 8.43 | 39 | 880 | 838 / 837 | 8131 |
| aeeca25cfab0/3/0 | 13 | 16 | accepted | 1766 | 9.12 | 39 | 880 | 838 / 837 | 8265 |
| aeeca25cfab0/3/0 | 14 | 17 | accepted | 1926 | 8.98 | 39 | 880 | 838 / 837 | 8592 |
| aeeca25cfab0/3/0 | 15 | 18 | accepted | 2086 | 8.68 | 39 | 880 | 839 / 840 | 8756 |
| aeeca25cfab0/3/0 | 16 | 19 | accepted | 2246 | 7.73 | 39 | 880 | 840 / 840 | 8842 |

### M3

| lane capture/level/page | fires | fits | by reason | refit-priced fires (cost >= 160) | refit-priced fits | growth fits | lane cpu s |
|---|---|---|---|---|---|---|---|
| 5dd6ff30b2bf/0/0 | 18 | 6 | accepted 6, assembled 9, fully_certified_pruned 3 | 8 | 5 | 0 | 4.17 |
| 5dd6ff30b2bf/1/0 | 27 | 6 | accepted 5, assembled 19, fully_certified_pruned 2, pooled_head 1 | 7 | 5 | 0 | 47.82 |
| 5dd6ff30b2bf/2/0 | 26 | 6 | accepted 5, assembled 19, fully_certified_pruned 1, pooled_head 1 | 6 | 5 | 0 | 64.67 |
| 5dd6ff30b2bf/3/0 | 23 | 6 | accepted 5, assembled 16, fully_certified_pruned 1, pooled_head 1 | 6 | 5 | 0 | 142.59 |
| aeeca25cfab0/0/0 | 28 | 6 | accepted 4, assembled 19, fully_certified_pruned 3, pooled_head 2 | 8 | 5 | 0 | 36.71 |
| aeeca25cfab0/1/0 | 29 | 6 | accepted 5, assembled 21, fully_certified_pruned 2, pooled_head 1 | 7 | 5 | 0 | 45.80 |
| aeeca25cfab0/2/0 | 25 | 6 | accepted 6, assembled 18, fully_certified_pruned 1 | 6 | 5 | 0 | 56.89 |
| aeeca25cfab0/3/0 | 24 | 6 | accepted 6, assembled 17, fully_certified_pruned 1 | 6 | 5 | 0 | 139.75 |

| lane | fit # | fire # | reason | cost | cpu s | lane-page placements at the fire's end | all placements | certs hi / lo before | cum cpu s (incl. this job) |
|---|---|---|---|---|---|---|---|---|---|
| 5dd6ff30b2bf/0/0 | 1 | 1 | accepted | 15 | 0.14 | 1 | 1 | 0 / 0 | 23 |
| 5dd6ff30b2bf/0/0 | 2 | 11 | accepted | 160 | 1.68 | 11 | 970 | 231 / 279 | 2764 |
| 5dd6ff30b2bf/0/0 | 3 | 12 | accepted | 320 | 0.48 | 43 | 1009 | 831 / 836 | 11204 |
| 5dd6ff30b2bf/0/0 | 4 | 13 | accepted | 480 | 0.51 | 43 | 1009 | 831 / 836 | 11582 |
| 5dd6ff30b2bf/0/0 | 5 | 14 | accepted | 640 | 0.47 | 43 | 1009 | 836 / 839 | 12331 |
| 5dd6ff30b2bf/0/0 | 6 | 15 | accepted | 800 | 0.46 | 43 | 1009 | 838 / 839 | 12510 |
| 5dd6ff30b2bf/1/0 | 1 | 1 | accepted | 17 | 0.19 | 9 | 14 | 0 / 0 | 25 |
| 5dd6ff30b2bf/1/0 | 2 | 21 | pooled_head | 162 | 21.58 | 140 | 970 | 231 / 279 | 2899 |
| 5dd6ff30b2bf/1/0 | 3 | 22 | accepted | 322 | 4.99 | 140 | 1009 | 831 / 836 | 11223 |
| 5dd6ff30b2bf/1/0 | 4 | 23 | accepted | 482 | 5.02 | 140 | 1009 | 831 / 836 | 11498 |
| 5dd6ff30b2bf/1/0 | 5 | 24 | accepted | 642 | 5.77 | 140 | 1009 | 837 / 839 | 12413 |
| 5dd6ff30b2bf/1/0 | 6 | 25 | accepted | 802 | 4.47 | 140 | 1009 | 840 / 840 | 12581 |
| 5dd6ff30b2bf/2/0 | 1 | 1 | accepted | 19 | 0.16 | 4 | 14 | 0 / 0 | 25 |
| 5dd6ff30b2bf/2/0 | 2 | 21 | pooled_head | 164 | 23.48 | 140 | 970 | 231 / 279 | 2923 |
| 5dd6ff30b2bf/2/0 | 3 | 22 | accepted | 324 | 8.84 | 140 | 1009 | 831 / 836 | 11262 |
| 5dd6ff30b2bf/2/0 | 4 | 23 | accepted | 484 | 9.13 | 140 | 1009 | 831 / 836 | 11562 |
| 5dd6ff30b2bf/2/0 | 5 | 24 | accepted | 644 | 8.87 | 140 | 1009 | 837 / 839 | 12444 |
| 5dd6ff30b2bf/2/0 | 6 | 25 | accepted | 804 | 6.95 | 140 | 1009 | 840 / 840 | 12595 |
| 5dd6ff30b2bf/3/0 | 1 | 1 | accepted | 21 | 2.07 | 13 | 304 | 146 / 146 | 693 |
| 5dd6ff30b2bf/3/0 | 2 | 18 | accepted | 166 | 32.80 | 140 | 970 | 244 / 285 | 3023 |
| 5dd6ff30b2bf/3/0 | 3 | 19 | accepted | 326 | 24.09 | 140 | 1009 | 831 / 836 | 11445 |
| 5dd6ff30b2bf/3/0 | 4 | 20 | accepted | 486 | 21.81 | 140 | 1009 | 831 / 836 | 11683 |
| 5dd6ff30b2bf/3/0 | 5 | 21 | accepted | 646 | 21.35 | 140 | 1009 | 831 / 836 | 11727 |
| 5dd6ff30b2bf/3/0 | 6 | 22 | pooled_head | 806 | 25.69 | 140 | 1009 | 840 / 840 | 12657 |
| aeeca25cfab0/0/0 | 1 | 1 | accepted | 15 | 0.10 | 2 | 433 | 180 / 181 | 1000 |
| aeeca25cfab0/0/0 | 2 | 21 | pooled_head | 160 | 19.52 | 119 | 970 | 231 / 279 | 2858 |
| aeeca25cfab0/0/0 | 3 | 22 | accepted | 320 | 3.29 | 126 | 1009 | 831 / 836 | 11211 |
| aeeca25cfab0/0/0 | 4 | 23 | pooled_head | 480 | 3.24 | 126 | 1009 | 831 / 836 | 11630 |
| aeeca25cfab0/0/0 | 5 | 24 | accepted | 640 | 2.61 | 126 | 1009 | 836 / 839 | 12364 |
| aeeca25cfab0/0/0 | 6 | 25 | accepted | 800 | 2.94 | 126 | 1009 | 838 / 839 | 12532 |
| aeeca25cfab0/1/0 | 1 | 1 | accepted | 17 | 0.06 | 8 | 558 | 200 / 207 | 1281 |
| aeeca25cfab0/1/0 | 2 | 23 | pooled_head | 162 | 18.21 | 140 | 970 | 231 / 279 | 2838 |
| aeeca25cfab0/1/0 | 3 | 24 | accepted | 322 | 5.62 | 140 | 1009 | 831 / 836 | 11229 |
| aeeca25cfab0/1/0 | 4 | 25 | accepted | 482 | 5.62 | 140 | 1009 | 831 / 836 | 11523 |
| aeeca25cfab0/1/0 | 5 | 26 | accepted | 642 | 5.50 | 140 | 1009 | 836 / 839 | 12406 |
| aeeca25cfab0/1/0 | 6 | 27 | accepted | 802 | 4.70 | 140 | 1009 | 840 / 840 | 12577 |
| aeeca25cfab0/2/0 | 1 | 1 | accepted | 19 | 0.14 | 2 | 692 | 203 / 224 | 1631 |
| aeeca25cfab0/2/0 | 2 | 20 | accepted | 164 | 19.76 | 140 | 970 | 231 / 279 | 2878 |
| aeeca25cfab0/2/0 | 3 | 21 | accepted | 324 | 8.27 | 140 | 1009 | 831 / 836 | 11253 |
| aeeca25cfab0/2/0 | 4 | 22 | accepted | 484 | 8.26 | 140 | 1009 | 831 / 836 | 11546 |
| aeeca25cfab0/2/0 | 5 | 23 | accepted | 644 | 8.17 | 140 | 1009 | 837 / 839 | 12455 |
| aeeca25cfab0/2/0 | 6 | 24 | accepted | 804 | 7.74 | 140 | 1009 | 840 / 840 | 12604 |
| aeeca25cfab0/3/0 | 1 | 1 | accepted | 21 | 1.85 | 10 | 840 | 209 / 249 | 2064 |
| aeeca25cfab0/3/0 | 2 | 19 | accepted | 166 | 29.91 | 140 | 970 | 268 / 316 | 4996 |
| aeeca25cfab0/3/0 | 3 | 20 | accepted | 326 | 28.00 | 140 | 1009 | 831 / 836 | 11493 |
| aeeca25cfab0/3/0 | 4 | 21 | accepted | 486 | 22.40 | 140 | 1009 | 831 / 836 | 11705 |
| aeeca25cfab0/3/0 | 5 | 22 | accepted | 646 | 21.81 | 140 | 1009 | 831 / 836 | 11749 |
| aeeca25cfab0/3/0 | 6 | 23 | accepted | 806 | 23.70 | 140 | 1009 | 840 / 840 | 12631 |

## 6. Spatial: certified tile-streams

| tx | ctxfit-B hi | ctxfit-B lo | M3 hi | M3 lo |
|---|---|---|---|---|
| 0 | 35 | 35 | 35 | 35 |
| 1 | 35 | 35 | 35 | 35 |
| 2 | 35 | 35 | 35 | 35 |
| 3 | 35 | 35 | 35 | 35 |
| 4 | 35 | 35 | 35 | 35 |
| 5 | 35 | 35 | 35 | 35 |
| 6 | 35 | 35 | 35 | 35 |
| 7 | 35 | 35 | 35 | 35 |
| 8 | 35 | 35 | 35 | 35 |
| 9 | 35 | 35 | 35 | 35 |
| 10 | 35 | 35 | 35 | 35 |
| 11 | 35 | 35 | 35 | 35 |
| 12 | 35 | 35 | 35 | 35 |
| 13 | 35 | 35 | 35 | 35 |
| 14 | 35 | 35 | 35 | 35 |
| 15 | 35 | 35 | 35 | 35 |
| 16 | 35 | 35 | 35 | 35 |
| 17 | 35 | 35 | 35 | 35 |
| 18 | 35 | 35 | 35 | 35 |
| 19 | 35 | 35 | 35 | 35 |
| 20 | 35 | 35 | 35 | 35 |
| 21 | 35 | 35 | 35 | 35 |
| 22 | 35 | 35 | 35 | 35 |
| 23 | 35 | 35 | 35 | 35 |

| tile columns | ctxfit-B hi / lo / total | ctxfit-B of tile-streams | M3 hi / lo / total | M3 of tile-streams |
|---|---|---|---|---|
| tx 0-5 (0-49 mm) | 210 / 210 / 420 | 420 / 420 = 100.0 % | 210 / 210 / 420 | 420 / 420 = 100.0 % |
| tx 6-11 (49-98 mm) | 210 / 210 / 420 | 420 / 420 = 100.0 % | 210 / 210 / 420 | 420 / 420 = 100.0 % |
| tx 12-17 (98-146 mm) | 210 / 210 / 420 | 420 / 420 = 100.0 % | 210 / 210 / 420 | 420 / 420 = 100.0 % |
| tx 18-23 (146-195 mm) | 210 / 210 / 420 | 420 / 420 = 100.0 % | 210 / 210 / 420 | 420 / 420 = 100.0 % |

| ty | ctxfit-B hi / lo / total | ctxfit-B of tile-streams | M3 hi / lo / total | M3 of tile-streams |
|---|---|---|---|---|
| 0-4 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 5-9 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 10-14 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 15-19 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 20-24 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 25-29 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |
| 30-34 | 120 / 120 / 240 | 100.0 % | 120 / 120 / 240 | 100.0 % |

## 7. The close

| run | first non-open CloseCheck | its certified | its symbols_used | placements then | cum cpu s then | certs at RunDone hi / lo / total | placements | cum cpu s | RunDone.certified |
|---|---|---|---|---|---|---|---|---|---|
| ctxfit-B | deferred | 2 | 0 | 70 | 36 | 840 / 840 / 1680 | 880 | 8869 | 1680 |
| M3 | deferred | 1 | 0 | 14 | 35 | 840 / 840 / 1680 | 1009 | 12661 | 1680 |

## 8. The page field: FieldSolved events (cumulative cpu s, placements, certificates then)

### ctxfit-B: 19 solves

| solve # | cum cpu s | placements | certified |
|---|---|---|---|
| 1 | 1789.2 | 782 | 637 |
| 2 | 1800.1 | 782 | 637 |
| 3 | 1896.6 | 782 | 637 |
| 4 | 1940.3 | 782 | 637 |
| 5 | 6736.2 | 880 | 1667 |
| 6 | 7833.2 | 880 | 1674 |
| 7 | 8051.7 | 880 | 1675 |
| 8 | 8094.9 | 880 | 1675 |
| 9 | 8133.2 | 880 | 1675 |
| 10 | 8169.1 | 880 | 1675 |
| 11 | 8402.0 | 880 | 1675 |
| 12 | 8566.1 | 880 | 1675 |
| 13 | 8632.2 | 880 | 1676 |
| 14 | 8659.0 | 880 | 1676 |
| 15 | 8676.3 | 880 | 1676 |
| 16 | 8774.6 | 880 | 1680 |
| 17 | 8792.6 | 880 | 1680 |
| 18 | 8808.1 | 880 | 1680 |
| 19 | 8818.7 | 880 | 1680 |

### M3: 10 solves

| solve # | cum cpu s | placements | certified |
|---|---|---|---|
| 1 | 4825.2 | 970 | 584 |
| 2 | 4917.6 | 970 | 584 |
| 3 | 4942.6 | 970 | 584 |
| 4 | 11939.1 | 1009 | 1667 |
| 5 | 12166.0 | 1009 | 1668 |
| 6 | 12416.4 | 1009 | 1676 |
| 7 | 12425.6 | 1009 | 1676 |
| 8 | 12526.6 | 1009 | 1677 |
| 9 | 12571.3 | 1009 | 1680 |
| 10 | 12585.8 | 1009 | 1680 |

## 9. Switches (PluginSwitched: what is off after the switch, and the certificates per plugin minted in each window)

### ctxfit-B: 9 switches

| switch # | cause | cum cpu s | placements | certified | jobs | off after the switch |
|---|---|---|---|---|---|---|
| 1 | operator | 467.6 | 549 | 432 | 6235 | tiles.local, tiles.planek |
| 2 | operator | 978.0 | 782 | 607 | 12442 | place, tiles.local, tiles.planek |
| 3 | operator | 1951.9 | 782 | 637 | 19577 | place, refine.color, tiles.local, tiles.planek |
| 4 | operator | 2216.0 | 782 | 897 | 20027 | place, refine.color, tiles.local, tiles.planek, tiles.swim |
| 5 | operator | 2584.1 | 782 | 904 | 23483 | place, refine.color, tiles.local, tiles.swim |
| 6 | operator | 4205.6 | 782 | 1605 | 25768 | place, refine.color, tiles.local |
| 7 | operator | 4239.9 | 782 | 1608 | 25786 | place, refine.color |
| 8 | operator | 5258.4 | 782 | 1655 | 26735 | place |
| 9 | operator | 5262.5 | 782 | 1655 | 26741 | (none) |

| window | tiles.cond | tiles.local | tiles.planek | tiles.scan | tiles.swim | tiles.union |
|---|---|---|---|---|---|---|
| start to switch 1 (468 s) | 66 | 0 | 0 | 366 | 0 | 0 |
| switch 1 (468 s) to switch 2 (978 s) | 23 | 0 | 0 | 134 | 0 | 18 |
| switch 2 (978 s) to switch 3 (1952 s) | 9 | 0 | 0 | 19 | 0 | 2 |
| switch 3 (1952 s) to switch 4 (2216 s) | 1 | 0 | 0 | 0 | 259 | 0 |
| switch 4 (2216 s) to switch 5 (2584 s) | 0 | 0 | 0 | 0 | 7 | 0 |
| switch 5 (2584 s) to switch 6 (4206 s) | 40 | 0 | 661 | 0 | 0 | 0 |
| switch 6 (4206 s) to switch 7 (4240 s) | 0 | 0 | 3 | 0 | 0 | 0 |
| switch 7 (4240 s) to switch 8 (5258 s) | 3 | 17 | 6 | 2 | 18 | 1 |
| switch 8 (5258 s) to switch 9 (5263 s) | 0 | 0 | 0 | 0 | 0 | 0 |
| switch 9 (5263 s) to end | 4 | 6 | 2 | 1 | 12 | 0 |

### M3: no PluginSwitched event

