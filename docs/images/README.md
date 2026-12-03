# docs/images: the pictures on the front page

Every picture here is derived from the published evidence release
`paper-store-evidence-holo-2026-10` (`docs/evidence-archive/TORRENTS.md`),
rendered by this tree, or drawn for the page; the source and the transform
are given so that each can be remade. Sizes are kept small for the page; the sources are the record.

| file | source (release path, sha256 prefix) | transform |
|---|---|---|
| `sheet-h-altalink-canon1200.jpg` | `033-xerox-rung-experiments/H/captures/H-canon-1200rgb-a.tiff.jxl` (`af580c3cf54f2648`): experiment 033's sheet H, a Xerox AltaLink C8245 print, scanned on the Canon flatbed at 1200 dpi RGB | unpacked with the release's `tools/unpack.sh`, resampled to 700 px on the long side, JPEG quality 78 (`sips`) |
| `sheet-h-detail-1200dpi.jpg` | the same capture | a 600 x 600 px window at 1:1 near the sheet's centre (pixels 5224-5824 x 6716-7316, 420 px right of the centre column, which carries a faint scanner line), JPEG quality 85 |
| `sheet-j-confetti.jpg` | left: `035-sheet-j-confetti/J-copy1-confetti/captures/J-confetti-canon-2400rgb-1a.tiff.jxl` (`2e979b414ad5f531`), one platen load of sheet J's scraps at 2400 dpi RGB, unpacked and resampled to 1,000 px tall; right: `035-sheet-j-confetti/figures/J-page-pane-face1-verified-7887.png` (`8b16a0e17613c9e8`), the receiver's page pane of face 1 at VERIFIED, as published | composed side by side with PIL, labels in Helvetica, JPEG quality 88 |
| `sheet-g-payload-pane-mid-run.png` | `040-canon-iradv/figures/G-c2-cmy8-r0700-payload-pane-mid-run.png` (`118fa0113186002f`): the receiver's payload pane mid-run on experiment 039's sheet G as the Canon printed it, one capture surveyed, 1,909 certificates at the snapshot | as published |
| `bootstrap-stages.png` | the bootstrap's print set of 2026-12-03, `print-2026-12-03.pdf` (3,879,644 B, sha256 `df8757c9ff44e5ec…`, 6 pages; built by `bootstrap/rebuild_v2.py`): pages 1 (the a.py listing, sheet 1), 2 (the data sheet, sheet 2), 3 (the first R2 page) and 5 (the first archive page, its header's release id set to `<release 2 id>`), rasterized at 200 dpi with Ghostscript | four A4 pages side by side at 1,653 px each, not resampled, labels in Helvetica, composed by `bootstrap/stage1/stages_picture.py --dpi 200 --release-text '<release 2 id>'`, 31-grey PNG, 6,947 x 2,524 px, 899,199 B, sha256 `e63e197891b499f9…` |
| `four-dials.svg` | drawn for the front page from the record's format ids: the bootstrap archive `c3-k-r0547-p100` at source fraction 0.5 (`bootstrap/README.md`), sheet J `c2-cmy8-r0547@53x37` needing 4,020 of its 11,766 tile-streams (`experiments/035-sheet-j-confetti.md`), sheet H `c2-cmy8-r0850@53x37` at source fraction 0.9 (`experiments/036-sheet-h-full-readout.md`); the rung percentages are the code rates | hand-written SVG, 960 x 470, no source image |
| `qr-toy-comparison.png` | rendered by this tree: `qr-toy/compare.py --out DIR` with its default counting payload (263 bytes, sha256 `53b36d69…`) and the `qrcode` 8.2 library for the QR half (`qr-toy/requirements-illustration.txt`); the 600 dpi `comparison.png` (3,500 x 2,300 px, sha256 `cc45f6ff7ae2464f…`) | resampled to 1,400 px on the long side (`sips`) |

The panes are the receiver's own diagnostic views (`src/holo/receiver/docs/DIAG-DESIGN.md`).
