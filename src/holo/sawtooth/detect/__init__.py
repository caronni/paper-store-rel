"""The step profile of a capture: the print's dropped or repeated dot lines (D) and the scanner's
joints (S), measured from the native planes alone (STEP-TERMS-PLAN.md section 1, "The profile",
and section 10, row F5).

The detector is the blind one of `measure/e049_blind_steps/blind.py` (README of that directory:
the method, its limits, its tables), ported with its method intact and its constants named with
their provenance (`_params`): the bands of 32 cells, the gradient, the sheared projection, the
demodulation, the k-th power profile for the device pitch, the coherence loss, the lattice and
the scan frames, the tracks, the pooled lines, the per-band measurement, the joints, and the
channels' combination referenced to the circular mean of their phases.  `band_job` is the
per-band stage as one function; each pass runs its list of bands one after the other, or on a pool
of `workers` threads that share the planes (`_band.run_bands`), with the same result.  No clock,
no dpi, no line list.

    profile = measure_profile(planes, k)          # planes: native 2-D arrays, k: format's dots per cell
    profile = measure_profile(planes, k, workers=4)              # the same profile, bands on 4 threads
    lines_json = to_v2_lines(profile, scan=...)   # the lab's version-2 list, which compare.py scores
    profile = from_v2_lines(lines_json)
    verdict = suspect_axis(planes, axis, k)                   # pass 1 alone: a schedule or not
    profile = measure_profile(planes, k, schedule_only=True)     # lines only where a schedule is

The schedule gate (STEP-TERMS-PLAN section 1, 2026-11-23; `_params`, "the schedule gate"):
`suspect_axis` is pass 1 alone with its verdict, the per-band ratio of the plain line's pitch to
the device pitch, its median and spread; `analyse_axis` runs it as its own pass 1, so the default
profile is unchanged by it.

Coordinates are blind.py's, so that the version-2 list is its to the bit: a position ALONG an
axis (a line's END, a joint's position, the field) is in px-edge coordinates, px i spanning
[i, i + 1) (`_signal.project` puts px i's centre at i + 0.5), so the boundary between px E - 1 and
E reads E; the CROSS coordinate of a polyline point (a band's centre) is a px index.  In the
receiver's native px by centre (STEP-TERMS-PLAN section 1, the frames) an along position is
`PX_EDGE_TO_CENTRE` = -0.5 px away (the fixtures measure the detector against an edge-coordinate
truth to a few hundredths of a px; inf.: the half px is part of the axis constant blind.py's README
measures against the lab's END, +0.65 px on rows and +0.20 on columns on page 7).

Generalised from blind.py where the plan says (each reduces to blind.py's arithmetic at k = 2,
so page 7 of e049 reproduces): k from the format; joints on both scan axes; the sign a field with
its reader (`_profile`'s doc: for any k and for every joint the content, `_sign`, the repetition
test in the raw planes at the measured step, which decides wherever it reads; where it does not,
for k >= 3, the widths; the net pitch ratio per axis is recorded and decides no line).
Only the sign fields and a repeated line's END (moved to its fattened cell's end by the reading)
depend on the readers: every other position, class, step and pitch is the detector's, so a page
read all losses (page 7 of e049) keeps blind.py's list to the bit but for `sign`, `sign_reader`
and the content reader's own keys (`_v2`'s doc).
"""
from __future__ import annotations

from ._axis import (VERDICT_NONE, VERDICT_REFUSED, VERDICT_SCHEDULE, VERDICT_UNCONFIRMED,
                    suspect_axis)
from ._band import AXES, band_job
from ._profile import (KIND_JOINT, KIND_LINE, KIND_LINE_JOINT, SIGN_GAIN, SIGN_LOSS, SIGN_UNKNOWN,
                       AxisProfile, Joint, StepLine, StepProfile, measure_profile)
from ._v2 import VERSION, from_v2_lines, to_v2_lines

#: An along position of the profile (px-edge coordinates) plus this is the same position in the
#: receiver's native px by centre (module doc).
PX_EDGE_TO_CENTRE: float = -0.5

__all__ = ('AXES', 'band_job', 'KIND_JOINT', 'KIND_LINE', 'KIND_LINE_JOINT', 'SIGN_GAIN', 'SIGN_LOSS',
           'SIGN_UNKNOWN', 'AxisProfile', 'Joint', 'StepLine', 'StepProfile', 'measure_profile',
           'VERSION', 'from_v2_lines', 'to_v2_lines', 'PX_EDGE_TO_CENTRE', 'VERDICT_NONE',
           'VERDICT_REFUSED', 'VERDICT_SCHEDULE', 'VERDICT_UNCONFIRMED', 'suspect_axis')
