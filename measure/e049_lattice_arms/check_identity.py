"""check_identity.py -- the annulus variant with no lines is pose.lattice_reciprocal, bit for bit.

The run (window_arms.py) asserts the same on every real crop it fits (annulus.assert_identity: the
reciprocal and the whole fit's pose); this check does it on synthetic lattices without reading a scan, so it
can be run alone:  PYTHONPATH=src:. env/bin/python measure/e049_lattice_arms/check_identity.py
It also shows the variant is not inert: with a per-axis centre 2 % off the prior on a lattice at that pitch,
the annulus's peak sits on the lattice's own line.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import annulus as AN  # noqa: E402
from arms_lib import pose  # noqa: E402


def lattice(shape, pitch_yx, angle_deg, rng, noise=0.3):
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float64)
    a = np.deg2rad(angle_deg)
    u = np.cos(a) * y - np.sin(a) * x
    v = np.sin(a) * y + np.cos(a) * x
    # random cells (a page's bits): the cell boundaries carry the gradient's fundamental at 1 / pitch
    iu = np.floor(u / pitch_yx[0]).astype(int); iv = np.floor(v / pitch_yx[1]).astype(int)
    bits = rng.integers(0, 2, (iu.max() - iu.min() + 1, iv.max() - iv.min() + 1))
    img = 70.0 + 120.0 * bits[iu - iu.min(), iv - iv.min()]
    return (img + noise * 60 * rng.standard_normal(shape)).astype(np.float32)


def main():
    rng = np.random.default_rng(20261121)
    n = 0
    for prior in (8.0, 4.0, 8.0 / 3.0, 2.0, 2.0408163265306123):
        for shape in ((int(200 * prior), int(200 * prior)), (int(170 * prior), int(201 * prior))):
            for truth in ((prior, prior), (prior * 0.98, prior * 0.978), (prior * 1.02, prior * 0.99)):
                img = lattice(shape, truth, rng.uniform(-1, 1), rng)
                a = pose.lattice_reciprocal(img, prior)
                b = AN.lattice_reciprocal_axes(img, prior, (prior, prior), (AN.POSE_BAND, AN.POSE_BAND))
                assert (a is None and b is None) or np.array_equal(a, b), (prior, shape, truth, a, b)
                f = np.diag([1.0 / prior, 1.0 / prior])
                a = pose.lattice_reciprocal(img, prior, prior_f=f)
                b = AN.lattice_reciprocal_axes(img, prior, (prior, prior), (AN.POSE_BAND, AN.POSE_BAND), prior_f=f)
                assert (a is None and b is None) or np.array_equal(a, b)
                n += 2
    # not inert: a lattice at 0.98 / 0.978 of the prior, annulus centred there with a 2 % half-width
    prior = 8.0
    img = lattice((1600, 1600), (prior * 0.98, prior * 0.978), 0.3, rng)
    f = AN.lattice_reciprocal_axes(img, prior, (prior * 0.98, prior * 0.978), (0.02, 0.022))
    py, px, _a, _o = pose.pose_metrics(pose.jacobian_from_reciprocal(f))
    assert abs(py / (prior * 0.98) - 1) < 0.002 and abs(px / (prior * 0.978) - 1) < 0.002, (py, px)
    print(f'identity: {n} reciprocal pairs equal bit for bit; per-axis annulus found {py:.4f} / {px:.4f} '
          f'on a lattice at {prior * 0.98:.4f} / {prior * 0.978:.4f}')


if __name__ == '__main__':
    main()
