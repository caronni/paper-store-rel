<!-- env/bin/python measure/e044_colour_head_cmy/compare_cmy.py scratch/e044-cmy/ctxfit-A scratch/e044-cmy/M2 -->
## 1. Headline

| run | display_id | family | workers | captures | placements | accepted | jobs | cpu s | certified hi / lo / total | RunDone | sha16 | tiles both streams | repeat certifications (not counted) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ctxfit-A | c2-cmy-r0775x0700@53x37 | cmy | 18 | 1 | 922 | 922 | 30855 | 5115.9 | 1452 / 1689 / 3141 | verified | 8682fe0a85cdb83e | 1451 | 3 |
| M2 | c2-cmy-r0775x0700@53x37 | cmy | 8 | 1 | 922 | 922 | 66347 | 22058.4 | 1458 / 1677 / 3135 | verified | 8682fe0a85cdb83e | 1458 | 11 |

## 2. At placement marks (certificates hi / lo / total, cum cpu s, jobs)

| placements | ctxfit-A certs | ctxfit-A cpu | ctxfit-A jobs | M2 certs | M2 cpu | M2 jobs |
|---|---|---|---|---|---|---|
| 100 | 0 / 0 / 0 | 28 | 195 | 13 / 16 / 29 | 958 | 2657 |
| 200 | 0 / 0 / 0 | 34 | 342 | 25 / 29 / 54 | 1350 | 5466 |
| 300 | 6 / 6 / 12 | 77 | 1124 | 33 / 38 / 71 | 1779 | 8605 |
| 400 | 46 / 46 / 92 | 318 | 4347 | 36 / 41 / 77 | 2226 | 11897 |
| 500 | 86 / 83 / 169 | 493 | 6561 | 38 / 43 / 81 | 2673 | 15132 |
| 600 | 95 / 92 / 187 | 555 | 7468 | 46 / 51 / 97 | 3059 | 17887 |
| 700 | 98 / 97 / 195 | 677 | 8936 | 62 / 68 / 130 | 3519 | 21026 |
| 800 | 103 / 102 / 205 | 817 | 10409 | 87 / 90 / 177 | 3969 | 24044 |
| 900 | 106 / 105 / 211 | 876 | 11117 | 101 / 102 / 203 | 4390 | 26931 |
| at the last placement (922, 922) | 106 / 105 / 211 | 899 | 11140 | 101 / 102 / 203 | 4500 | 27650 |
| end of run (placements 922, 922) | 1452 / 1689 / 3141 | 5116 | 30855 | 1458 / 1677 / 3135 | 22058 | 66347 |

## 3. At cumulative cpu marks (certificates hi / lo / total, placements, jobs; the first JobDone at or past the mark)

| cpu s | ctxfit-A certs | ctxfit-A placed | ctxfit-A jobs | M2 certs | M2 placed | M2 jobs |
|---|---|---|---|---|---|---|
| 500 | 86 / 83 / 169 | 523 | 6668 | 0 / 0 / 0 | 13 | 21 |
| 1000 | 106 / 106 / 212 | 922 | 12249 | 14 / 17 / 31 | 108 | 2964 |
| 1500 | 120 / 121 / 241 | 922 | 16723 | 29 / 32 / 61 | 230 | 6608 |
| 2000 | 265 / 302 / 567 | 922 | 20357 | 34 / 39 / 73 | 348 | 10244 |
| 3000 | 722 / 991 / 1713 | 922 | 24587 | 46 / 51 / 97 | 578 | 17499 |
| 4000 | 1091 / 1356 / 2447 | 922 | 27596 | 87 / 90 / 177 | 809 | 24279 |
| 5000 | 1439 / 1679 / 3118 | 922 | 30674 | 113 / 113 / 226 | 922 | 30527 |
| 8000 |  |  |  | 329 / 394 / 723 | 922 | 46385 |
| 12000 |  |  |  | 825 / 1055 / 1880 | 922 | 54406 |
| 16000 |  |  |  | 1155 / 1428 / 2583 | 922 | 59769 |
| 20000 |  |  |  | 1421 / 1647 / 3068 | 922 | 64634 |

## 4. Per plugin (JobDone sums), checked against decode.log

### ctxfit-A

| plugin | jobs | cpu s | certs | poses | words | matches decode.log |
|---|---|---|---|---|---|---|
| color | 65 | 167.98 | 0 | 0 | 0 | yes |
| fields | 2 | 11.19 | 0 | 0 | 0 | yes |
| fields.collect | 2 | 38.05 | 0 | 0 | 0 | yes |
| place | 2040 | 151.28 | 0 | 922 | 17 | yes |
| refine.color | 7613 | 1375.07 | 0 | 907 | 0 | yes |
| survey | 1 | 8.27 | 0 | 0 | 0 | yes |
| tiles.cond | 1632 | 163.70 | 58 | 0 | 0 | yes |
| tiles.local | 2732 | 1877.12 | 2889 | 0 | 0 | yes |
| tiles.scan | 16768 | 1323.22 | 194 | 0 | 0 | yes |

decode.log plugin table reproduced: yes, every row

### M2

| plugin | jobs | cpu s | certs | poses | words | matches decode.log |
|---|---|---|---|---|---|---|
| color | 258 | 161.23 | 0 | 0 | 0 | yes |
| fields | 2 | 28.77 | 0 | 0 | 0 | yes |
| fields.collect | 2 | 60.12 | 0 | 0 | 0 | yes |
| place | 2130 | 804.49 | 0 | 922 | 8 | yes |
| refine.color | 11432 | 2886.95 | 0 | 888 | 0 | yes |
| survey | 1 | 11.84 | 0 | 0 | 0 | yes |
| tiles.cond | 1873 | 282.88 | 75 | 0 | 0 | yes |
| tiles.local | 9175 | 11734.54 | 2875 | 0 | 0 | yes |
| tiles.retry | 25575 | 4304.21 | 3 | 0 | 0 | yes |
| tiles.scan | 15899 | 1783.40 | 182 | 0 | 0 | yes |

decode.log plugin table reproduced: yes, every row

Side by side:

| plugin | ctxfit-A jobs | ctxfit-A cpu | ctxfit-A certs | M2 jobs | M2 cpu | M2 certs |
|---|---|---|---|---|---|---|
| color | 65 | 168.0 | 0 | 258 | 161.2 | 0 |
| fields | 2 | 11.2 | 0 | 2 | 28.8 | 0 |
| fields.collect | 2 | 38.1 | 0 | 2 | 60.1 | 0 |
| place | 2040 | 151.3 | 0 | 2130 | 804.5 | 0 |
| refine.color | 7613 | 1375.1 | 0 | 11432 | 2887.0 | 0 |
| survey | 1 | 8.3 | 0 | 1 | 11.8 | 0 |
| tiles.cond | 1632 | 163.7 | 58 | 1873 | 282.9 | 75 |
| tiles.local | 2732 | 1877.1 | 2889 | 9175 | 11734.5 | 2875 |
| tiles.retry |  |  |  | 25575 | 4304.2 | 3 |
| tiles.scan | 16768 | 1323.2 | 194 | 15899 | 1783.4 | 182 |

## 5. The colour lane

CalibrateAdopted reasons (reason, adopted):

| reason | adopted | ctxfit-A | M2 |
|---|---|---|---|
| accepted | True | 6 | 6 |
| accepted_growth | True | 11 | 0 |
| assembled | True | 48 | 252 |

### ctxfit-A

| lane capture/level/page | fires | fits | by reason | refit-priced fires (cost >= 160) | refit-priced fits | growth fits | lane cpu s |
|---|---|---|---|---|---|---|---|
| 2fd8430b3798/0/0 | 5 | 5 | accepted 2, accepted_growth 3 | 1 | 1 | 3 | 31.64 |
| 2fd8430b3798/1/0 | 36 | 6 | accepted 2, accepted_growth 4, assembled 30 | 1 | 1 | 4 | 48.81 |
| 2fd8430b3798/2/0 | 24 | 6 | accepted 2, accepted_growth 4, assembled 18 | 1 | 1 | 4 | 87.53 |

| lane | fit # | fire # | reason | cost | cpu s | lane-page placements at the fire's end | all placements | certs hi / lo before | cum cpu s (incl. this job) |
|---|---|---|---|---|---|---|---|---|---|
| 2fd8430b3798/0/0 | 1 | 1 | accepted | 15 | 0.08 | 3 | 3 | 0 / 0 | 10 |
| 2fd8430b3798/0/0 | 2 | 2 | accepted_growth | 15 | 0.20 | 50 | 50 | 0 / 0 | 24 |
| 2fd8430b3798/0/0 | 3 | 3 | accepted_growth | 15 | 1.92 | 262 | 281 | 0 / 0 | 42 |
| 2fd8430b3798/0/0 | 4 | 4 | accepted_growth | 15 | 11.99 | 262 | 325 | 9 / 11 | 116 |
| 2fd8430b3798/0/0 | 5 | 5 | accepted | 160 | 17.45 | 262 | 922 | 107 / 108 | 1142 |
| 2fd8430b3798/1/0 | 1 | 1 | accepted | 17 | 0.11 | 13 | 275 | 0 / 0 | 39 |
| 2fd8430b3798/1/0 | 2 | 2 | accepted_growth | 17 | 0.55 | 19 | 281 | 0 / 0 | 43 |
| 2fd8430b3798/1/0 | 3 | 5 | accepted_growth | 17 | 1.83 | 46 | 308 | 6 / 6 | 79 |
| 2fd8430b3798/1/0 | 4 | 10 | accepted_growth | 17 | 4.55 | 95 | 357 | 36 / 39 | 261 |
| 2fd8430b3798/1/0 | 5 | 19 | accepted_growth | 17 | 9.42 | 189 | 451 | 64 / 63 | 368 |
| 2fd8430b3798/1/0 | 6 | 36 | accepted | 162 | 21.07 | 330 | 922 | 107 / 108 | 1164 |
| 2fd8430b3798/2/0 | 1 | 1 | accepted | 19 | 0.83 | 11 | 603 | 95 / 92 | 566 |
| 2fd8430b3798/2/0 | 2 | 3 | accepted_growth | 19 | 2.21 | 43 | 635 | 96 / 93 | 588 |
| 2fd8430b3798/2/0 | 3 | 6 | accepted_growth | 19 | 4.54 | 79 | 671 | 97 / 95 | 624 |
| 2fd8430b3798/2/0 | 4 | 12 | accepted_growth | 19 | 11.00 | 163 | 755 | 98 / 97 | 714 |
| 2fd8430b3798/2/0 | 5 | 21 | accepted_growth | 19 | 20.90 | 315 | 907 | 106 / 105 | 898 |
| 2fd8430b3798/2/0 | 6 | 24 | accepted | 164 | 31.85 | 330 | 922 | 114 / 117 | 1309 |

### M2

| lane capture/level/page | fires | fits | by reason | refit-priced fires (cost >= 160) | refit-priced fits | growth fits | lane cpu s |
|---|---|---|---|---|---|---|---|
| 2fd8430b3798/0/0 | 75 | 2 | accepted 2, assembled 73 | 1 | 1 | 0 | 36.98 |
| 2fd8430b3798/1/0 | 101 | 2 | accepted 2, assembled 99 | 1 | 1 | 0 | 41.34 |
| 2fd8430b3798/2/0 | 82 | 2 | accepted 2, assembled 80 | 1 | 1 | 0 | 82.91 |

| lane | fit # | fire # | reason | cost | cpu s | lane-page placements at the fire's end | all placements | certs hi / lo before | cum cpu s (incl. this job) |
|---|---|---|---|---|---|---|---|---|---|
| 2fd8430b3798/0/0 | 1 | 1 | accepted | 15 | 0.18 | 7 | 7 | 0 / 0 | 316 |
| 2fd8430b3798/0/0 | 2 | 75 | accepted | 160 | 22.17 | 262 | 922 | 101 / 102 | 4597 |
| 2fd8430b3798/1/0 | 1 | 1 | accepted | 17 | 0.23 | 8 | 270 | 32 / 36 | 1659 |
| 2fd8430b3798/1/0 | 2 | 101 | accepted | 162 | 31.19 | 330 | 922 | 102 / 104 | 4642 |
| 2fd8430b3798/2/0 | 1 | 1 | accepted | 19 | 0.73 | 11 | 603 | 46 / 51 | 3060 |
| 2fd8430b3798/2/0 | 2 | 82 | accepted | 164 | 46.34 | 330 | 922 | 116 / 116 | 6356 |

## 6. Spatial: certified tile-streams

| tx | ctxfit-A hi | ctxfit-A lo | M2 hi | M2 lo |
|---|---|---|---|---|
| 0 | 8 | 13 | 7 | 16 |
| 1 | 12 | 18 | 15 | 18 |
| 2 | 17 | 22 | 16 | 21 |
| 3 | 21 | 27 | 18 | 25 |
| 4 | 17 | 26 | 18 | 24 |
| 5 | 20 | 28 | 21 | 27 |
| 6 | 45 | 48 | 42 | 48 |
| 7 | 41 | 48 | 39 | 45 |
| 8 | 46 | 52 | 43 | 51 |
| 9 | 48 | 50 | 50 | 51 |
| 10 | 47 | 50 | 48 | 51 |
| 11 | 38 | 48 | 41 | 48 |
| 12 | 38 | 49 | 40 | 48 |
| 13 | 49 | 53 | 48 | 53 |
| 14 | 51 | 53 | 52 | 53 |
| 15 | 51 | 52 | 51 | 52 |
| 16 | 51 | 51 | 51 | 52 |
| 17 | 51 | 53 | 51 | 52 |
| 18 | 47 | 52 | 46 | 52 |
| 19 | 40 | 49 | 40 | 48 |
| 20 | 24 | 47 | 22 | 43 |
| 21 | 34 | 50 | 34 | 49 |
| 22 | 37 | 52 | 34 | 51 |
| 23 | 46 | 52 | 48 | 52 |
| 24 | 50 | 52 | 50 | 52 |
| 25 | 36 | 48 | 39 | 50 |
| 26 | 43 | 47 | 39 | 44 |
| 27 | 36 | 48 | 37 | 51 |
| 28 | 44 | 51 | 44 | 51 |
| 29 | 44 | 50 | 47 | 50 |
| 30 | 49 | 51 | 50 | 51 |
| 31 | 48 | 52 | 47 | 51 |
| 32 | 39 | 48 | 41 | 49 |
| 33 | 51 | 52 | 50 | 50 |
| 34 | 51 | 52 | 51 | 51 |
| 35 | 40 | 50 | 44 | 51 |
| 36 | 42 | 45 | 44 | 46 |

| tile columns | ctxfit-A hi / lo / total | ctxfit-A of tile-streams | M2 hi / lo / total | M2 of tile-streams |
|---|---|---|---|---|
| tx 0-6 | 140 / 182 / 322 | 322 / 742 = 43.4 % | 137 / 179 / 316 | 316 / 742 = 42.6 % |
| tx 7-36 | 1312 / 1507 / 2819 | 2819 / 3180 = 88.6 % | 1321 / 1498 / 2819 | 2819 / 3180 = 88.6 % |
| tx 0-5 (044.4: 4-36 mm) | 95 / 134 / 229 | 229 / 636 = 36.0 % | 95 / 131 / 226 | 226 / 636 = 35.5 % |
| tx 6-18 (37-107 mm) | 603 / 659 / 1262 | 1262 / 1378 = 91.6 % | 602 / 656 / 1258 | 1258 / 1378 = 91.3 % |
| tx 19-22 (107-129 mm) | 135 / 198 / 333 | 333 / 424 = 78.5 % | 130 / 191 / 321 | 321 / 424 = 75.7 % |
| tx 23-36 (129-204 mm) | 619 / 698 / 1317 | 1317 / 1484 = 88.7 % | 631 / 699 / 1330 | 1330 / 1484 = 89.6 % |

| ty | ctxfit-A hi / lo / total | ctxfit-A of tile-streams | M2 hi / lo / total | M2 of tile-streams |
|---|---|---|---|---|
| 0-4 | 163 / 175 / 338 | 91.4 % | 155 / 173 / 328 | 88.6 % |
| 5-9 | 133 / 153 / 286 | 77.3 % | 124 / 153 / 277 | 74.9 % |
| 10-14 | 161 / 182 / 343 | 92.7 % | 158 / 178 / 336 | 90.8 % |
| 15-19 | 111 / 135 / 246 | 66.5 % | 118 / 132 / 250 | 67.6 % |
| 20-24 | 158 / 169 / 327 | 88.4 % | 166 / 176 / 342 | 92.4 % |
| 25-29 | 135 / 171 / 306 | 82.7 % | 134 / 162 / 296 | 80.0 % |
| 30-34 | 126 / 148 / 274 | 74.1 % | 129 / 147 / 276 | 74.6 % |
| 35-39 | 119 / 157 / 276 | 74.6 % | 120 / 154 / 274 | 74.1 % |
| 40-44 | 148 / 160 / 308 | 83.2 % | 149 / 162 / 311 | 84.1 % |
| 45-49 | 120 / 144 / 264 | 71.4 % | 127 / 150 / 277 | 74.9 % |
| 50-52 | 78 / 95 / 173 | 77.9 % | 78 / 90 / 168 | 75.7 % |

## 7. The close

| run | first non-open CloseCheck | its certified | its symbols_used | placements then | cum cpu s then | certs at RunDone hi / lo / total | placements | cum cpu s | RunDone.certified |
|---|---|---|---|---|---|---|---|---|---|
| ctxfit-A | verified | 3141 | 3141 | 922 | 5116 | 1452 / 1689 / 3141 | 922 | 5116 | 3141 |
| M2 | verified | 3135 | 3135 | 922 | 22058 | 1458 / 1677 / 3135 | 922 | 22058 | 3135 |

## 8. The page field: FieldSolved events (cumulative cpu s, placements, certificates then)

### ctxfit-A: 2 solves

| solve # | cum cpu s | placements | certified |
|---|---|---|---|
| 1 | 1703.2 | 922 | 243 |
| 2 | 1729.5 | 922 | 243 |

### M2: 2 solves

| solve # | cum cpu s | placements | certified |
|---|---|---|---|
| 1 | 6229.7 | 922 | 232 |
| 2 | 6286.8 | 922 | 232 |

## 9. Switches (PluginSwitched: what is off after the switch, and the certificates per plugin minted in each window)

### ctxfit-A: no PluginSwitched event

### M2: no PluginSwitched event

