#!/usr/bin/env python3
"""make_typed_fr.py -- stage1/make_typed.py unchanged, the reader it copies
into the build (--reader since 2026-11-08; READER_SRC, patched, before) pointed at the format-round text of FR_KIND
(record = r2reader/reader_lite_v1.py, v3 / v1 / v2 = format-round/reader/
reader_KIND_rw.py).  Same arguments as make_typed.py; give --build
build/format-round/stage1/KIND (stage1/e2e.py --build, through e2e_fr.py,
read that build and ran the copy it holds, reader_e2e.py; e2e_fr.py, retired
2026-11-06, left for the attic on 2026-11-09, ARCHIVE-INDEX-2026-11-09.md).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C   # noqa: E402

sys.path.insert(0, os.path.join(C.BOOT, 'stage1'))
import make_typed as M   # noqa: E402

KIND = os.environ['FR_KIND']

if __name__ == '__main__':
    assert '--build' in sys.argv, 'give --build (the default build/stage1/ is the paper-test set)'
    M.main(sys.argv[1:] + ['--reader', C.READER[KIND]])   # make_typed's Inputs (card 16, 2026-11-08)
