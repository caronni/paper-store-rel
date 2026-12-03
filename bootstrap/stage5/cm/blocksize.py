"""blocksize.py -- the decoder block's size: chars and lines between the markers, and
without the four seam lines (what e.py would carry), plus its lzma -9e size.

  blocksize.py [DEC]     default bootstrap/stage5/cm/dec_e.py
"""
import lzma
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
dec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'dec_e.py')
text = open(dec).read()
blk = text.split('# BEGIN DECODER\n', 1)[1].split('# END DECODER', 1)[0]
bare = ''.join(l for l in blk.splitlines(True) if l.strip() not in ('# CODER', '# /CODER'))
print(f'{os.path.basename(dec)}: block {len(blk):,} chars {blk.count(chr(10))} lines; '
      f'without the seams {len(bare):,} chars {bare.count(chr(10))} lines; '
      f'lzma -9e {len(lzma.compress(bare.encode(), format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}])):,} B raw')
