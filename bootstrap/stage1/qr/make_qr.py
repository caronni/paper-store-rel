"""make_qr.py -- the two QR codes of the for-print sheets (ruling 62): segno
encodes, zxingcpp decodes back to the exact bytes, the module matrices go to
OUT/qr-a.pbm and OUT/qr-d.pbm (1 pixel per module, no quiet zone; P4) and
their inputs' shas to OUT/qr.json, which stage1/print_sheets.py checks so
the sheets step itself needs no QR library:

  env/bin/python bootstrap/stage1/qr/make_qr.py [--s1 DIR] [--out DIR]

--s1 the stage-1 build (default bootstrap/paths.CHAIN, build/sheets/stage1),
its upper case read; --out the folder the codes are written to (default
this folder, bootstrap/stage1/qr/, the codes print_sheets.py reads by
default).
Since 2026-11-08 night (card 13 of PIPELINE-REVIEW-2026-11-08.md, finding
H3) segno (1.6.6) and zxing-cpp (3.1.1) are in env/ (requirements.txt, the
owner's "ok, add to requirements" of 2026-11-08 evening) and are imported
from there; until then they lived in a scratch folder named by
PYTHONPATH=QRLIBS and were imported after the flags.  Since the same night
it is a build step: stage1/chain_v2.py build runs it after the pages (into
OUT/qr/, the chain build's own folder, so build/sheets/stage1/qr/ by
default) and bootstrap/rebuild_v2.py after its chain build (into OUT/qr/,
which its sheets step reads), so the codes are made from the a.py and
data.txt they are printed with; --out is new with it.  Since 2026-11-09 no
build step writes this folder: the tracked stage1/qr/ stays the record of
the codes of the print, regenerated only by an explicit run of this script
with its default --out, which is a landing step (make_sheets_v2.py's
default --qr and print_sheets.load_qr's default read it).
Since 2026-11-08 the flags are bootstrap/cli.py's, so --help writes nothing.
Since 2026-11-08 (card 5) --s1's default is bootstrap/paths.CHAIN, the
upper folder is checked with paths.fresh before it is read (build.json's
files_sha256 against the files), and qr.json's source names the --s1 file
read, relative to bootstrap/ (it named build/sheets/stage1/upper/ whatever
--s1 was; the default run writes the same string).  Since 2026-11-08
(card 12) it also writes qr.prov.json beside qr.json (bootstrap/prov.py:
this script, the environment with segno's and zxing-cpp's versions, a.py
and data.txt by sha256, HEAD and the dirty flag, the two read-back checks).
Since 2026-11-09 qr.prov.json in the tracked folder is tracked with the
codes, as their record; a landing (stage1/converge.py's gate, or by hand)
runs this script with its default --out, then `bootstrap/run_sections.py
--write --section qr` (the README's table of the codes, a run section
generated from qr.json), and its commit includes the whole folder.
"""
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import segno      # since 2026-11-08 night from env/ (requirements.txt); until then from QRLIBS
import zxingcpp
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE1 = os.path.dirname(HERE)
BOOT = os.path.dirname(STAGE1)
sys.path.insert(0, STAGE1)
sys.path.insert(0, BOOT)
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import paths  # noqa: E402  (bootstrap/paths.py, 2026-11-08: CHAIN, fresh, rel)
import prov  # noqa: E402  (bootstrap/prov.py, 2026-11-08: qr.prov.json beside qr.json)
import print_sheets as PS  # noqa: E402

SOURCES = {'qr-a': 'a.py', 'qr-d': 'data.txt'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--s1', metavar='DIR', default=paths.CHAIN,
                   help='the stage-1 build, its upper case read; default %(default)s')
    p.add_argument('--out', metavar='DIR', default=HERE,
                   help='where qr-a.pbm, qr-d.pbm, qr.json and qr.prov.json go; default %(default)s, the codes '
                        'stage1/print_sheets.py reads by default (since 2026-11-08 night)')
    return p


def main():
    a = cli.parse(flags())
    s1, out = os.path.abspath(a.s1), os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    zxing = version('zxing-cpp')    # the module has no __version__
    upper = os.path.join(s1, 'upper')
    paths.fresh(upper)                         # a.py and data.txt are the build's (2026-11-08)
    meta = {}
    for name, data in PS.qr_inputs(upper).items():
        q = segno.make(data, error='l', mode='byte', boost_error=False, micro=False)
        dark = np.array(q.matrix, dtype=bool)
        n = 17 + 4 * q.version
        assert dark.shape == (n, n) and q.error == 'L' and q.mode == 'byte'
        p = os.path.join(out, name + '.pbm')
        Image.fromarray(~dark).save(p)
        back = ~np.array(Image.open(p).convert('1'))
        assert (back == dark).all()
        img = Image.fromarray(np.where(np.kron(np.pad(dark, 4), np.ones((4, 4), bool)), 0, 255).astype(np.uint8))
        res = zxingcpp.read_barcodes(img, formats=zxingcpp.BarcodeFormat.QRCode)
        assert len(res) == 1 and res[0].bytes == data, name
        src = os.path.join(upper, SOURCES[name])
        meta[name] = dict(name=name, source=paths.rel(src),
                          source_sha256=sha(open(src, 'rb').read()), input_bytes=len(data),
                          input_sha256=sha(data), version=q.version, error='L', mode='byte', mask=q.mask,
                          modules=n, pbm_sha256=sha(open(p, 'rb').read()),
                          decode=f'zxingcpp {zxing}: {len(res[0].bytes)} B, equal to the input',
                          encoder=f'segno {segno.__version__}')
        print(name, json.dumps(meta[name]))
    qj = os.path.join(out, 'qr.json')
    open(qj, 'w').write(json.dumps(meta, indent=1, sort_keys=True) + '\n')
    # since 2026-11-08 (card 12 of PIPELINE-REVIEW-2026-11-08.md): qr.prov.json beside it, from the same values
    prov.write(qj, os.path.abspath(__file__),
               [prov.entry(os.path.join(upper, SOURCES[k]), m['source_sha256'], role=k) for k, m in sorted(meta.items())],
               [prov.check(f'{k}: the pbm read back equals the matrix; zxingcpp reads the input back', True, m['decode'])
                for k, m in sorted(meta.items())],
               env=prov.environment(segno=segno.__version__, **{'zxing-cpp': zxing}))


if __name__ == '__main__':
    main()
