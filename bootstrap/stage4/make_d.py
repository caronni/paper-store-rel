"""make_d.py -- assemble d.py, stage 4's preamble, from d_template.py and d_decoder.py.

The template carries main(), the unpacker, the CRC and the LDPC table
generator; its line `# DECODER-BLOCK` is replaced by the decoder file's text
between `# BEGIN DECODER` and `# END DECODER` (the markers excluded),
less `# CODER` and `# /CODER` (with the markers, the four seam lines).
Nothing else is rewritten: the decoder file is written as d.py carries it
(no 'big', no other comment line), and make_d refuses one that is not.  Before assembling it checks the decoder
against derive.py's mould (derive.HEADS[1], a decoder form of derive.BUFS and
of derive.RETS, derive.DEC_CODER between the seams), so that pack_d.py still
derives the matching encoder from d.py itself.  After assembling it checks
that the block has no comment line left, that the text has no NUL and that
it compiles.  --decoder or --template give another file: that is how a model
arm becomes a d.py variant to measure (arms/run.py calls assemble() on a
work copy of the arm with derive.HEADS[1] in place of the HEAD with 'big';
make_d itself refuses 'big'). The comment check covers whole comment lines
in the block; e2e_d.py check tests the whole d.py for any #.

  env/bin/python bootstrap/stage4/make_d.py [--decoder PATH] [--template PATH] [--out PATH]
Writes bootstrap/build/stage4/d.py and prints its size, lines and sha256.
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'r3', 'arch'))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import derive      # noqa: E402
DECODER = os.path.join(HERE, 'd_decoder.py')
TEMPLATE = os.path.join(HERE, 'd_template.py')
OUT = os.path.join(ROOT, 'bootstrap', 'build', 'stage4', 'd.py')
SEAMS = ('# CODER', '# /CODER')


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--decoder', metavar='PATH', default=DECODER, help='default %(default)s')
    p.add_argument('--template', metavar='PATH', default=TEMPLATE, help='default %(default)s')
    p.add_argument('--out', metavar='PATH', default=OUT, help='default %(default)s')
    return p


def check_mould(block, path):
    assert derive.HEADS[0] not in block, \
        '%s: the HEAD carries \'big\'; the generator does not rewrite it, write the decoder without it' % path
    assert derive.HEADS[1] in block, '%s: no HEAD of derive.HEADS[1]' % path
    assert any(f in block for f, _ in derive.BUFS), '%s: no BUF of derive.BUFS' % path
    assert any(f in block for f, _ in derive.RETS), '%s: no RET of derive.RETS' % path
    m = re.findall(r'\n( *)# CODER\n(.*?\n) *# /CODER\n', block, re.S)
    assert len(m) == 1, '%s: not one # CODER .. # /CODER pair' % path
    ind, inner = m[0]
    assert inner == ''.join(ind + l + '\n' for l in derive.DEC_CODER.splitlines()), \
        '%s: the lines between the seams are not derive.DEC_CODER' % path


def assemble(template_path, decoder_path):
    template = open(template_path).read()
    dec = open(decoder_path).read()
    assert dec.count('# BEGIN DECODER\n') == 1 and dec.count('# END DECODER') == 1, \
        '%s: not one # BEGIN DECODER .. # END DECODER pair' % decoder_path
    block = dec.split('# BEGIN DECODER\n', 1)[1].split('# END DECODER', 1)[0]
    check_mould(block, decoder_path)
    assert template.count('# DECODER-BLOCK\n') == 1, '%s: not one # DECODER-BLOCK line' % template_path
    bare = ''.join(l + '\n' for l in block.splitlines() if l.strip() not in SEAMS)
    assert not any(l.lstrip().startswith('#') for l in bare.splitlines()), \
        '%s: a comment line is left in the block' % decoder_path
    text = template.replace('# DECODER-BLOCK\n', bare)
    assert '\0' not in text
    compile(text, decoder_path, 'exec')
    return text


def main():
    a = cli.parse(flags())
    decoder = os.path.abspath(a.decoder)
    template = os.path.abspath(a.template)
    out = os.path.abspath(a.out)
    text = assemble(template, decoder)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f:
        f.write(text)
    print('d.py: %d B, %d lines, sha256 %s, decoder %s -> %s' % (
        len(text.encode()), text.count('\n'), hashlib.sha256(text.encode()).hexdigest()[:12],
        os.path.relpath(decoder, ROOT), out))


if __name__ == '__main__':
    main()
