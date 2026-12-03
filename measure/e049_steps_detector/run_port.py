"""run_port.py: the port of the step detector (holo.sawtooth.detect) on whole captures, one
process per capture, N at once, each serial (OMP_NUM_THREADS=1), timed, with a 15-minute cap.

The pattern of scratch/e049-steps-port/run_p7.py: the capture read by memory map, read only (a TIFF
by tifffile, a PGM by numpy at its header's offset), the planes r, g, b of a colour capture or the
one plane of a grey one, `measure_profile(planes, k)` on the whole raster with k from the format,
the resolution tag, the sha256 (outside the timed span), `to_v2_lines` with the timing beside it.
Added: the verdict block (`port_verdict`: the profile's and each axis's measured / reason, the
axis's net sign and its reason, its notes, its device pitch, lines and joints by kind) and the
declared-pitch check applied after the fact (`holo.sawtooth.measure.held_to_declared` at the format's
cell pitch at the declared dpi), which the command runs and the library does not.  Not the command:
it measures each survey region on its crop; here the whole raster is one region.

Run from the worktree root:
    PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.run_port --set untouched --procs 4
    PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.run_port --names NAME [NAME ...] --procs 4
Writes scratch/e049-steps-detector/lists/NAME.port.lines.json, logs/port-NAME.log and
runs-LABEL.json (each child's rc, wall, timed out or not).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import pathlib
import resource
import subprocess
import sys
import time

from measure.e049_steps_detector import captures as CAP

CAP_S = 15 * 60          # the order's cap per capture


def read_planes(path: str):
    import numpy as np
    if path.endswith('.pgm'):
        with open(path, 'rb') as f:
            head = f.read(256)
        toks, i = [], 0
        # P5, optional comment lines, width, height, maxval, one whitespace byte
        while len(toks) < 4:
            while head[i:i + 1].isspace():
                i += 1
            if head[i:i + 1] == b'#':
                while head[i:i + 1] not in (b'\n', b'\r'):
                    i += 1
                continue
            j = i
            while not head[j:j + 1].isspace():
                j += 1
            toks.append(head[i:j].decode()); i = j
        assert toks[0] == 'P5' and int(toks[3]) == 255, toks
        w, h = int(toks[1]), int(toks[2])
        m = np.memmap(path, dtype=np.uint8, mode='r', offset=i + 1, shape=(h, w))
        return (m,), None
    import tifffile
    with tifffile.TiffFile(path) as tf:
        pg = tf.pages[0]
        res = None
        if 'XResolution' in pg.tags:
            xr = pg.tags['XResolution'].value; yr = pg.tags['YResolution'].value
            res = [xr[0] / xr[1], yr[0] / yr[1]]
    m = tifffile.memmap(path, mode='r')
    if m.ndim == 2:
        return (m,), res
    return tuple(m[:, :, c] for c in range(m.shape[2])), res


def _axis_verdict(A, kinds_line, kinds_joint) -> dict:
    lines_by_kind, joints_by_kind = {}, {}
    for ln in A.lines:
        kd = ln.kind or '?'
        lines_by_kind[kd] = lines_by_kind.get(kd, 0) + 1
    for j in A.joints:
        kd = j.kind or '?'
        joints_by_kind[kd] = joints_by_kind.get(kd, 0) + 1
    return dict(measured=bool(A.measured), reason=A.reason, net_sign=int(A.net_sign), net_reason=A.net_reason,
                device_pitch_px=float(A.device_pitch_px), line_pitch_px=float(A.line_pitch_px),
                lines=len(A.lines), joints=len(A.joints), lines_by_kind=lines_by_kind,
                joints_by_kind=joints_by_kind, notes=list(A.notes))


def verdict(prof) -> dict:
    import holo.sawtooth.detect as st
    return dict(measured=bool(prof.measured), reason=prof.reason, k=prof.k, n_planes=prof.n_planes,
                shape_hw=list(prof.shape_hw),
                axes={ax: _axis_verdict(prof.axis(ax), None, None) for ax in st.AXES})


def one(c: dict, outdir: pathlib.Path) -> int:
    import holo.sawtooth.detect as st
    from holo.sawtooth.detect import _axis
    from holo.receiver.format.identity import resolve_format_ref
    from holo.sawtooth import measure as row
    from holo.receiver.plugins.color_sites import cell_dots_of
    print('holo from', st.__file__, flush=True)
    fmt = resolve_format_ref(c['format'])
    k_fmt = cell_dots_of(fmt)
    assert k_fmt == c['k'], (c['name'], k_fmt, c['k'])
    planes, res_tag = read_planes(c['path'])
    print(f"{c['name']}: {c['path']} planes {len(planes)} x {tuple(planes[0].shape)}, k {c['k']} "
          f"({c['format']}), resolution tag {res_tag}, declared dpi {c['dpi']}", flush=True)
    band_s = {}
    orig = _axis.run_bands

    def timed_run_bands(planes_, axis, bands, k, p_global=None, *a, **kw):
        t = time.perf_counter(); r = orig(planes_, axis, bands, k, p_global, *a, **kw)
        key = (f'{axis} pass {"1" if p_global is None else "2"} ({len(bands)} bands)'
               + (f' {",".join(f"{n}={v}" for n, v in sorted(kw.items()))}' if kw else ''))
        band_s[key] = band_s.get(key, 0.0) + time.perf_counter() - t
        return r
    _axis.run_bands = timed_run_bands
    r0 = resource.getrusage(resource.RUSAGE_SELF)
    t0 = time.perf_counter()
    prof = st.measure_profile(planes, c['k'])
    wall = time.perf_counter() - t0
    r1 = resource.getrusage(resource.RUSAGE_SELF)
    cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
    rss = r1.ru_maxrss                       # bytes on darwin
    print(f'measure_profile wall {wall:.1f} s, cpu {cpu:.1f} s; band stages '
          f'{json.dumps({k_: round(v, 1) for k_, v in band_s.items()})}; peak RSS {rss / 2**30:.2f} GiB', flush=True)
    V = verdict(prof)
    for ax in st.AXES:
        for n in prof.axis(ax).notes:
            print('  ', n)
        A = prof.axis(ax)
        print(f'   {ax}: measured {A.measured} ({A.reason}); net {A.net_sign} ({A.net_reason}); '
              f'{len(A.lines)} lines, {len(A.joints)} joints', flush=True)
    declared_px = float(row.declared_pitch_px(type('Cap', (), {'dpi': c['dpi']})(), fmt.pitch_in))
    held = row.held_to_declared(prof, declared_px)
    V['declared_check'] = dict(declared_px=declared_px, tolerance=row.DECLARED_PITCH_TOLERANCE,
                               measured=bool(held.measured), reason=held.reason,
                               axes={ax: dict(measured=bool(held.axis(ax).measured), reason=held.axis(ax).reason,
                                              lines=len(held.axis(ax).lines), joints=len(held.axis(ax).joints))
                                     for ax in st.AXES})
    h = hashlib.sha256()
    with open(c['path'], 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    L = st.to_v2_lines(prof, scan=c['path'], scan_sha256=h.hexdigest(), resolution_tag_dpi=res_tag, runtime_s=wall)
    L['timing'] = dict(wall_s=wall, cpu_s=cpu, band_stage_s=band_s, peak_rss_bytes=rss, serial=True,
                       omp_num_threads=os.environ.get('OMP_NUM_THREADS'))
    L['port_verdict'] = V
    L['capture'] = dict(c)
    out = outdir / f"{c['name']}.port.lines.json"
    out.write_text(json.dumps(L, indent=1))
    print('wrote', out, flush=True)
    return 0


def launch(c: dict, outdir: pathlib.Path, logdir: pathlib.Path) -> dict:
    log = logdir / f"port-{c['name']}.log"
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1')
    cmd = [sys.executable, '-m', 'measure.e049_steps_detector.run_port', '--one', c['name'], '--outdir', str(outdir)]
    t0 = time.time()
    with open(log, 'w') as f:
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env)
        try:
            rc = p.wait(timeout=CAP_S); timed_out = False
        except subprocess.TimeoutExpired:
            p.kill(); rc = p.wait(); timed_out = True
    rec = dict(name=c['name'], rc=rc, timed_out=timed_out, child_wall_s=time.time() - t0, log=str(log),
               started=time.strftime('%F %T', time.localtime(t0)))
    print(json.dumps(rec), flush=True)
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--set', choices=sorted(CAP.SETS))
    ap.add_argument('--names', nargs='+')
    ap.add_argument('--one', help='run one capture in this process (the child)')
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--outdir', default=f'{CAP.OUT}/lists')
    ap.add_argument('--label')
    a = ap.parse_args(argv)
    outdir = pathlib.Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    if a.one:
        return one(CAP.ALL[a.one], outdir)
    jobs = list(CAP.SETS[a.set]) if a.set else [CAP.ALL[n] for n in a.names]
    logdir = pathlib.Path(CAP.OUT) / 'logs'; logdir.mkdir(parents=True, exist_ok=True)
    # the 2400 dpi captures first, so the long ones do not trail
    jobs.sort(key=lambda c: -os.path.getsize(c['path']))
    t0 = time.time()
    with cf.ThreadPoolExecutor(a.procs) as ex:
        recs = list(ex.map(lambda c: launch(c, outdir, logdir), jobs))
    label = a.label or a.set or 'names'
    S = dict(label=label, procs=a.procs, wall_s=time.time() - t0, runs=recs)
    (pathlib.Path(CAP.OUT) / f'runs-{label}.json').write_text(json.dumps(S, indent=1))
    print(f'{len(recs)} captures, {sum(r["rc"] != 0 for r in recs)} failed, '
          f'{sum(r["timed_out"] for r in recs)} timed out, {S["wall_s"]:.0f} s', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
