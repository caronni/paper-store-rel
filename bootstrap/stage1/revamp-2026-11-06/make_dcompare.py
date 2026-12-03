"""Build dcompare.html: d() today, with the masks, and in Astra's two forms,
side by side with per-line character counts and the changed lines marked.
Texts: the build of record (today) and the forms measured by check_astra.py
and the stage-2 masks lab.  Numbers: astra-on-today.log (base 2,794) and
bootstrap/build/stage2-revamp/landD/masks/RESULTS.md (base 3,084)."""
import html
from pathlib import Path

S1 = Path('bootstrap/build/sheets/stage1/upper')
A = (S1 / 'a.py').read_text().strip()
TODAY = A[A.index('def d('):A.index('for t in')].rstrip()
MASKS = 'def d(y,r,o=(0,4278255360,255,65535,2**24-1,1099511562495)):\n' + TODAY.split('\n', 2)[2]
NESTED = '''def d(y,r,t=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while y:
  for x in range(8):
   z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in t]
   g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
   if m>i:h=r[i]>>7-x&1
   else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
   for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
   s+=s+h
  i+=1
 return s.to_bytes(i)[m:]'''
FLAT = '''def d(y,r,t=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while y|i%8:
  x=i%8
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in t]
  g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]'''
ASTRA = '''def d(y,p,r):
 m,s,u=len(r),0,{}
 for i in range((m+p)*8):
  x=i%8
  z=[u.setdefault((s&(1<<8*y+x)-1,x),[0,0])for y in(0,1,2,3,4,6)]
  g=[1+sum(c[y]<<q+(c[y^1]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[1-h]=min(c[1-h]//4+2,c[1-h])
  s+=s+h
 return s.to_bytes(m+p)[m:]'''

TODAY_LINES = set(TODAY.split('\n'))


def counts(src):
    return len(src), len(src.replace('\n', '')), src.count('\n') + 1


def block(src, ref=TODAY_LINES):
    rows = []
    for i, line in enumerate(src.split('\n'), 1):
        cls = ' class="chg"' if line not in ref else ''
        rows.append(f'<tr{cls}><td class="ln">{i}</td><td class="code">{html.escape(line).replace(" ", "<span class=sp>&middot;</span>")}</td><td class="cc">{len(line)}</td></tr>')
    return '<table class="code">' + ''.join(rows) + '</table>'


def section(anchor, title, src, facts, prose, ref=TODAY_LINES):
    b, c, l = counts(src)
    f = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in facts)
    return f'''<section id="{anchor}"><h2>{title}</h2>
<div class="facts"><table class="facts"><tr><th>d() bytes, with its line breaks</th><td>{b}</td></tr><tr><th>d() characters typed</th><td>{c}</td></tr><tr><th>lines</th><td>{l}</td></tr>{f}</table></div>
{block(src, ref)}
{prose}</section>'''


LEGEND = '''<p class="legend">Names: <b>y</b> the number being decoded (the rANS state), <b>r</b> the primer (a.py's own text), <b>t</b> the orders, <b>o</b> the masks, <b>m</b> the primer's length, <b>s</b> the history, <b>u</b> the table of counters, <b>i</b> the byte position, <b>k</b> the bits of the current byte behind a leading 1, <b>x</b> the bit index, <b>z</b> the counter pairs of this bit, <b>g</b> the two weights, <b>h</b> the bit, <b>a</b> and <b>n</b> the rANS division. Middle dots are spaces, as on the sheet; the right column counts the line's characters; a tinted line differs from today's text.</p>'''

HEAD = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>d() four ways</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mut:#6b6a66;--line:#d9d6ce;--chg:#fff3bf;--th:#efece4}
body{background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,"Helvetica Neue",Arial,sans-serif;margin:0;padding:0 16px 48px}
main{max-width:1040px;margin:0 auto}
h1{font-size:26px;margin:28px 0 6px}h2{font-size:21px;margin:40px 0 8px;border-top:1px solid var(--line);padding-top:18px}
p{max-width:72ch}p.legend{color:var(--mut);font-size:14px;max-width:none}
table{border-collapse:collapse}
table.summary{margin:14px 0 8px;font-size:15px}table.summary th,table.summary td{border:1px solid var(--line);padding:5px 9px;text-align:left;vertical-align:top}
table.summary th{background:var(--th)}table.summary td.n{text-align:right;font-variant-numeric:tabular-nums}
table.facts{margin:6px 0 12px;font-size:14px}table.facts th{text-align:left;color:var(--mut);font-weight:normal;padding:1px 14px 1px 0}table.facts td{padding:1px 0}
table.code{font:14.5px/1.42 Menlo,"SF Mono",Consolas,monospace;margin:8px 0 14px;border:1px solid var(--line);background:#fff}
table.code td{padding:1px 8px;white-space:pre}table.code td.ln{color:var(--mut);text-align:right;user-select:none;border-right:1px solid var(--line)}
table.code td.cc{color:var(--mut);text-align:right;border-left:1px solid var(--line)}
table.code tr.chg td{background:var(--chg)}span.sp{color:#b8b4aa}
nav a{margin-right:14px}code{font-family:Menlo,"SF Mono",Consolas,monospace;font-size:14px;background:#f1efe8;padding:0 3px}
.note{border-left:3px solid #c9b35a;padding:4px 12px;background:#fdf8e5;max-width:72ch}
</style></head><body><main>
<h1>d() today, with the masks, and in Astra's two forms</h1>
<p>Four readings of the same function, with their counts. Every typed total is on the build of record as it stands now (2,794 typed: a.py 786, 1,880 data glyphs on 32 lines, 128 check glyphs), except the masks, which were measured by the stage-2 lab on the earlier 3,084 text and have not been re-searched on today's b.py.</p>
<nav><a href="#today">today</a><a href="#masks">masks</a><a href="#nested">Astra, nested</a><a href="#flat">Astra, flat</a><a href="#astra">Astra's own text</a><a href="#compete">why they compete</a></nav>
<table class="summary"><tr><th>form</th><th>d() bytes</th><th>d() chars</th><th>lines</th><th>a.py chars</th><th>data glyphs / lines</th><th>typed total</th><th>change</th><th>how verified</th></tr>
<tr><td>today</td><td class=n>413</td><td class=n>400</td><td class=n>14</td><td class=n>786</td><td class=n>1,880 / 32</td><td class=n>2,794</td><td class=n>&mdash;</td><td>the build of record</td></tr>
<tr><td>with the masks</td><td class=n>421</td><td class=n>409</td><td class=n>13</td><td class=n>795</td><td class=n>on the 3,084 text: &minus;27 glyphs</td><td class=n>3,066 of 3,084</td><td class=n>&minus;18 there; today unmeasured</td><td>the lab's own round trip on the 3,084 text; a 20 s search is needed for today's b.py</td></tr>
<tr><td>Astra, nested loop</td><td class=n>380</td><td class=n>369</td><td class=n>12</td><td class=n>755</td><td class=n>1,884 / 32</td><td class=n>2,767</td><td class=n>&minus;27</td><td>same predictions as today on 24 cases; the reader, the R2 payload and the stage-4 block decode byte-exact</td></tr>
<tr><td>Astra, flat loop</td><td class=n>372</td><td class=n>362</td><td class=n>11</td><td class=n>748</td><td class=n>1,893 / 32</td><td class=n>2,769</td><td class=n>&minus;25</td><td>the same checks</td></tr>
<tr><td>Astra's own text</td><td class=n>371</td><td class=n>361</td><td class=n>11</td><td class=n>&mdash;</td><td class=n>&mdash;</td><td class=n>&mdash;</td><td class=n>not usable as written</td><td>same predictions; decodes the reader with a count</td></tr>
</table>
<p>For scale: the counter update Astra also proposed is worth 3 on today's text, and the masks and Astra's form cannot be added together (last section).</p>
''' + LEGEND

TODAY_P = '''<p>The 413-byte text of record since 2026-11-03. The history <b>s</b> holds the finished bytes; the bits of the byte being decoded sit in <b>k</b> behind a leading 1. A context is <code>(s&amp;mask, k)</code>: the last <i>order</i> bytes and the partial byte. The six masks are computed once from the six orders in line 2.</p>'''

MASKS_P = '''<p>Only the first two lines change. The signature carries six masks as plain integers instead of six orders, and the line that made masks out of orders goes. The loop, the key <code>(s&amp;mask, k)</code>, the weights and the update are untouched: a mask that selects bytes 2 and 4 back is just a different integer in the same place.</p>
<table class="summary"><tr><th>position (= weight)</th><th>mask</th><th>bytes back it selects</th><th>today's counterpart</th></tr>
<tr><td class=n>0</td><td class=n>0</td><td>none</td><td>order 0</td></tr>
<tr><td class=n>1</td><td class=n>4278255360 = 0xFF00FF00</td><td>2 and 4</td><td>new, sparse</td></tr>
<tr><td class=n>2</td><td class=n>255</td><td>1</td><td>order 1</td></tr>
<tr><td class=n>3</td><td class=n>65535</td><td>1&ndash;2</td><td>order 2</td></tr>
<tr><td class=n>4</td><td class=n>2**24-1</td><td>1&ndash;3</td><td>order 3</td></tr>
<tr><td class=n>5</td><td class=n>1099511562495 = 0xFFFFFF00FF</td><td>1, 3, 4, 5</td><td>new, sparse (order 4 with byte 2 skipped); orders 4 and 6 are gone</td></tr></table>
<p>What it buys, on the text it was searched for: a.py grows by 9 characters, the data loses 27 glyphs, net &minus;18 (lower case &minus;16); the R2 payload shrinks by 60 bytes. The catch: the six masks are fitted to b.py's exact text, so they are re-searched (about 20 seconds) after every change of b.py, and the gain on today's b.py is not yet measured. Free per-mask weights were tried too and gain about 6 bits, which does not pay for their spelling. On the stage-3 side, c.py today hands d() the orders from the stage-4 header as bytes; with masks in the signature it would build the masks itself, <code>[256**s-1 for s in ...]</code>, 20 more characters of c.py against 5,060 bytes spare on the pages.</p>'''

NESTED_P = '''<p>Astra's idea, kept inside today's shape. The history <b>s</b> now holds every bit seen so far, the partial byte included: <code>s+=s+h</code> after each bit replaces both <code>k+=k+h</code> and the per-byte <code>s=s&lt;&lt;8|k%256</code>. The key becomes "the last 8&middot;order+x bits of s, and the bit position x": <code>(s&amp;(1&lt;&lt;8*q+x)-1, x)</code>. The masks line goes because the mask is computed in place from the order. The orders stay a parameter, so c.py's call is unchanged, and the byte loop is still <code>while y:</code>, which stage 4's packer checks for.</p>
<p>It is a relabeling, not a new model. Example: after the byte <code>A</code> (65) and the three bits 0,1,0 of the next byte, today's order-1 key is <code>(65, 0b1010)</code> = (65, 10); the new key is <code>(65&middot;8+2, 3)</code> = (522, 3). Each old key maps to exactly one new key and back, so the same counters are found and updated, and the sharing of counters across orders through zero bytes is kept. Checked on 24 cases including the a.py and reader pair of record, and on the three real blocks.</p>
<p>Cost: 27 typed characters fewer today. The text that primes the data changes, so the data gains 4 glyphs back. Decoding is a little slower (one big-integer add per bit instead of one shift per byte): the R2 payload in 2.5 s instead of 1.8. Nothing changes for c.py, the stage-4 header or the known-answer vectors; the numbers on the pages stay valid, only the primer-dependent encodings re-roll, as they do at every convergence.</p>'''

FLAT_P = '''<p>The same relabeling with the byte loop and the bit loop merged into one loop over bits, as Astra wrote it: <b>i</b> counts bits, <b>x=i%8</b> is the bit index, the primer byte is <code>r[i//8]</code>. The zero-state stop needs the loop to end only at a byte boundary, hence <code>while y|i%8:</code>. Seven characters fewer in a.py than the nested form, but its text primes the reader a little worse (9 glyphs more), so the typed total is 2 higher; and stage 4's packer, which checks for the exact text <code>while State:</code>, would need its check changed.</p>'''

ASTRA_P = '''<p>Astra's text as sent, for reference. It counts the bytes to decode (<b>p</b>) instead of stopping when the state reaches zero, and it inlines the orders, so it cannot be called from c.py, which passes the stage-4 header's orders. Its base was the chain before the zero-state decoder (3,289 typed), where it measured 3,263 with the same model and 3,258 with the counter update.</p>'''

COMPETE = '''<section id="compete"><h2>Why the masks and Astra's form compete</h2>
<p>Both changes earn their keep from the same place: the line <code>o=[256**s-1 for s in t]</code> and what surrounds it. The masks delete it by moving six integers into the signature; Astra's form deletes it by computing the mask inside the key. Once Astra's form is in, there is no masks line left for the masks to delete. Putting masks on top of Astra's form then costs the full price of the literals: 33 more characters in the signature than the order tuple, plus 3 in the key (<code>(s&amp;(M&lt;&lt;x|(1&lt;&lt;x)-1),x)</code> instead of <code>(s&amp;(1&lt;&lt;8*q+x)-1,x)</code>), against about 25 glyphs of data. On today's numbers that is roughly:</p>
<table class="summary"><tr><th>choice</th><th>typed total, estimate</th><th>remarks</th></tr>
<tr><td>Astra's form, nested</td><td class=n>2,767 (measured)</td><td>no search, no fitting, no c.py change</td></tr>
<tr><td>the masks alone</td><td class=n>about 2,778 (estimate from the 3,084 measurement)</td><td>fitted to b.py; re-searched every cycle; c.py builds the masks from the orders</td></tr>
<tr><td>both</td><td class=n>about 2,778 (estimate)</td><td>the masks give back the 11 the signature costs</td></tr></table>
<p>So it is one or the other. The exact number for the masks on today's text takes the lab's 20-second search; the exact number for both would need a mask search under Astra's key, which does not exist yet. Unless a cheaper spelling of a sparse mask under the bit-level key is found, Astra's form wins on the numbers in hand and needs no re-search when b.py moves.</p></section>'''

doc = HEAD
doc += section('today', 'Today: the text of record', TODAY, [('a.py characters', '786'), ('typed total', '2,794')], TODAY_P)
doc += section('masks', 'With the masks in the signature', MASKS, [('a.py characters', '795 (+9)'), ('typed total', 'on the 3,084 text: 3,066 (&minus;18); today: not measured')], MASKS_P)
doc += section('nested', "Astra's bit-level history, nested loop", NESTED, [('a.py characters', '755 (&minus;31)'), ('typed total', '2,767 (&minus;27)')], NESTED_P)
doc += section('flat', "Astra's bit-level history, flat loop", FLAT, [('a.py characters', '748 (&minus;38)'), ('typed total', '2,769 (&minus;25)')], FLAT_P)
doc += section('astra', "Astra's own text, for reference", ASTRA, [('call', 'd(number, count, primer)'), ('usable in the chain', 'no: counted, no orders parameter')], ASTRA_P)
doc += COMPETE
doc += '</main></body></html>\n'
out = Path(__file__).parent / 'dcompare.html'
out.write_text(doc)
print(out, len(doc), 'bytes')
for n, s in (('today', TODAY), ('masks', MASKS), ('nested', NESTED), ('flat', FLAT), ('astra', ASTRA)):
    print(n, counts(s))
