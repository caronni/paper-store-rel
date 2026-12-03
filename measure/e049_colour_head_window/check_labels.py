"""Check M3's labels: the bits build_window_rows takes as known from run
A's certificates (every certificate, every lane-1 window), against page
7's truth, per plane; and, per certificate source, the share of its
tiles' known bits that disagree.  One process, tree 1ad387ee.

usage: PYTHONPATH=<tree 1ad387ee>:<this folder> <env>/bin/python -P check_labels.py"""
from __future__ import annotations

import collections
import pickle

import numpy as np

import run as R


def main() -> None:
    R.init_worker()
    G = R.G
    CR = G['CR']
    certs = G['all_certs']
    by_tile: dict = collections.defaultdict(set)
    for k, c in certs.items():
        by_tile[(k[1], k[2])].add((k[3], c.source))
    memo: dict = {}
    tot = np.zeros(3, np.int64); bad = np.zeros(3, np.int64)
    per_src: dict = collections.defaultdict(lambda: np.zeros(2, np.int64))
    for w in G['wids']:
        rows = CR.build_window_rows(G['row'], G['geom'], G['wins'][w], certs, memo)
        cells = np.asarray(rows.page_cells_yx, np.int64)
        kinds = np.asarray(rows.furniture_kind)
        pay = kinds < 0
        sel = pay & rows.known_component_mask.any(axis=1)
        c = cells[sel]
        kb = rows.known_component_bits[sel]; km = rows.known_component_mask[sel]
        g = G['gt'][:, c[:, 0], c[:, 1]].T
        wrong = (kb != g) & km
        tot += km.sum(0); bad += wrong.sum(0)
        ty = c[:, 0] // 64; tx = c[:, 1] // 64
        for p, s in enumerate('CMY'):
            for (a, b), cnt_bad, cnt in zip(*_group(ty, tx, wrong[:, p], km[:, p])):
                srcs = [sv for st, sv in by_tile[(a, b)] if st == s]
                if srcs:
                    per_src[srcs[0]] += (cnt_bad, cnt)
    print('known payload bits from certificates (counted once per window row):', tot.tolist(),
          'disagreeing with the truth:', bad.tolist())
    for s, (b, n) in sorted(per_src.items()):
        print(f'  source {s:18s} known bits {n:9d} disagreeing {b:7d} ({b / max(n, 1):.5f})')


def _group(ty: np.ndarray, tx: np.ndarray, wrong: np.ndarray, known: np.ndarray) -> tuple:
    keys = ty * 36 + tx
    out_k, out_b, out_n = [], [], []
    for k in np.unique(keys[known]):
        m = (keys == k) & known
        out_k.append(divmod(int(k), 36)); out_b.append(int(wrong[m].sum())); out_n.append(int(m.sum()))
    return out_k, out_b, out_n


if __name__ == '__main__':
    main()
