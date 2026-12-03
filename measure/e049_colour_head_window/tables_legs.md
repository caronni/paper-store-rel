# e049_colour_head_window: M5, the held-out legs (2026-11-22)

Every head of M2 (the first n lane-1 windows in commit order, pilots only), M3 (the lane head with certificates, no fields) and M4 (the same with run A's plane fields): the held-out total, the word leg and the dust leg (`DetectorFit.heldout_loss`, `word_heldout_loss`, `dust_heldout_loss`: the QDA 8-state NLL, nats a cell, on the head's own held-out half; the total over every held-out known cell, certified ones included), read off the stage pickles (`read_lane.head_stats` kept them). Then the receiver's own three-way verdict, `color_region_head.improves(candidate, selected)`: total strictly better by 1e-09, word leg not worse, dust leg not worse. Made by:

```
cd $SC && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee $PY -P $M/export_fields.py $SC/fields_A.pkl
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M $PY -P $M/run_fields.py m4 4
cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee:$M $PY -P $M/tables_fields.py
```
with S = the placement-sawtooth-ea6003 worktree, M = this folder, SC = the session scratchpad's `window2/`, PY = the repo env's python (RUN.md).

**Caveat.** A head's legs are measured on its own held-out half. Two M2 heads' legs are therefore on different pilot populations: the n-window head's held-out half is the held-out pilots of its n windows, a subset of the next head's (the windows are a prefix of the commit order and the split is by the parity of a cell's page coordinates, `deterministic_fit_split`; an overlap cell's owner window, and so its sampled features, can change when a lower-ordinal window joins), so an M2 verdict compares two numbers taken on different cells. M3's variants share the pilots (every variant fits the same 354 windows, so the same owner and the same parity side for every pilot cell; the split's per-state repair moves at most one cell a state) and differ only in the certified cells added to both halves, which enter the total and neither leg. M4's two arms share the selection exactly (one `build_region_inputs`), so the gate's verdict is on the same cells.

| head | certificates | arm | held-out known cells | held-out total | word leg | dust leg |
|---|---|---|---|---|---|---|
| M2 n = 1 | pilots | base | 516 | 0.7430 | 0.7780 | 0.5550 |
| M2 n = 2 | pilots | base | 974 | 0.8206 | 0.8629 | 0.5987 |
| M2 n = 4 | pilots | base | 1747 | 0.7638 | 0.7950 | 0.5950 |
| M2 n = 7 | pilots | base | 3077 | 0.8115 | 0.8477 | 0.6208 |
| M2 n = 8 | pilots | base | 3508 | 0.8133 | 0.8484 | 0.6272 |
| M2 n = 16 | pilots | base | 6910 | 0.9501 | 0.9898 | 0.7399 |
| M2 n = 29 | pilots | base | 10681 | 0.9528 | 0.9806 | 0.8008 |
| M2 n = 32 | pilots | base | 11839 | 0.9330 | 0.9603 | 0.7850 |
| M2 n = 64 | pilots | base | 23159 | 0.9626 | 0.9837 | 0.8497 |
| M2 n = 128 | pilots | base | 45314 | 0.9805 | 0.9970 | 0.8937 |
| M2 n = 177 | pilots | base | 62541 | 0.9961 | 1.0113 | 0.9162 |
| M2 n = 256 | pilots | base | 89547 | 0.9919 | 1.0051 | 0.9230 |
| M2 n = 354 | pilots | base | 103331 | 0.9911 | 1.0055 | 0.9164 |
| M3 i_none | 0 | base | 103331 | 0.9911 | 1.0055 | 0.9164 |
| M3 ii_lt453 | 918 | base | 117275 | 0.9244 | 0.9814 | 0.9528 |
| M3 iii_lt798 | 1591 | base | 344199 | 0.6999 | 0.9848 | 1.0578 |
| M3 iv_all | 3398 | base | 1102460 | 0.7273 | 1.0402 | 0.9917 |
| M4 i_none | 0 | base (refused) | 103331 | 0.9911 | 1.0055 | 0.9164 |
| M4 i_none | 0 | corrected (adopted) | 103331 | 0.7521 | 0.7577 | 0.7226 |
| M4 ii_lt453 | 918 | base (refused) | 117275 | 0.9244 | 0.9814 | 0.9528 |
| M4 ii_lt453 | 918 | corrected (adopted) | 117275 | 0.7116 | 0.7426 | 0.7433 |
| M4 iii_lt798 | 1591 | base (refused) | 344199 | 0.6999 | 0.9848 | 1.0578 |
| M4 iii_lt798 | 1591 | corrected (adopted) | 344199 | 0.5955 | 0.7455 | 0.7873 |
| M4 iv_all | 3398 | base (refused) | 1102460 | 0.7273 | 1.0402 | 0.9917 |
| M4 iv_all | 3398 | corrected (adopted) | 1102460 | 0.5999 | 0.7802 | 0.7597 |

M2, each head of the doubling sequence against the previous one, `improves(head n, head n_prev)`; the deltas are n minus n_prev (negative is better):

| pair | d total | d word | d dust | verdict | conditions failing |
|---|---|---|---|---|---|
| 2 against 1 | 0.0775 | 0.0848 | 0.0437 | refuse | total, word, dust |
| 4 against 2 | -0.0567 | -0.0679 | -0.0037 | adopt | - |
| 8 against 4 | 0.0494 | 0.0534 | 0.0322 | refuse | total, word, dust |
| 16 against 8 | 0.1368 | 0.1414 | 0.1128 | refuse | total, word, dust |
| 32 against 16 | -0.0171 | -0.0295 | 0.0450 | refuse | dust |
| 64 against 32 | 0.0296 | 0.0234 | 0.0647 | refuse | total, word, dust |
| 128 against 64 | 0.0179 | 0.0133 | 0.0440 | refuse | total, word, dust |
| 256 against 128 | 0.0114 | 0.0080 | 0.0293 | refuse | total, word, dust |
| 354 against 256 | -0.0008 | 0.0004 | -0.0066 | refuse | word |

M3, each variant against (i), and M4's gate, the corrected arm against the base arm of the same variant:

| pair | d total | d word | d dust | verdict | conditions failing |
|---|---|---|---|---|---|
| M3 ii_lt453 against i_none | -0.0667 | -0.0241 | 0.0364 | refuse | dust |
| M3 iii_lt798 against i_none | -0.2913 | -0.0206 | 0.1414 | refuse | dust |
| M3 iv_all against i_none | -0.2638 | 0.0347 | 0.0753 | refuse | word, dust |
| M4 i_none: corrected against base (the gate itself) | -0.2391 | -0.2477 | -0.1938 | adopt | - |
| M4 ii_lt453: corrected against base (the gate itself) | -0.2128 | -0.2388 | -0.2095 | adopt | - |
| M4 iii_lt798: corrected against base (the gate itself) | -0.1044 | -0.2393 | -0.2705 | adopt | - |
| M4 iv_all: corrected against base (the gate itself) | -0.1274 | -0.2600 | -0.2320 | adopt | - |
