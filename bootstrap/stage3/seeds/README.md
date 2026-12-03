# stage3/seeds

Past c.py texts, kept as starting points for make_c.py (since 2026-11-06).
make_c.py's pipeline used to restart from the minifier's letters on every
run; it now also starts from the tree's c.py and from every file here, each
one's letters carried onto the current M1 form by lab/seeds.py's transfer
(proved by rename_equivalent), and keeps the start of the smallest coded
size under the chain's primer. A file here is named by the first 16 hex
digits of its sha256. make_c.py adds every c.py it writes to the tree here,
with a line below. Nothing here is read by the chain or printed.

## The five seeds of 2026-11-06

The R2 payload is cm2(c.py, b.py) under the chain's b.py of the time, as
recorded then.

- 7173700249b61b66.py: commit 9747a156, 2026-11-06 13:50, 15,262 B; make_c
  under the stage-2 revamp's b.py 4f4bfe59, source c_readable b17c7f1a; R2
  payload then 5,587 B.
- fe019f32f7951661.py: commit 1eff1768, 2026-11-06 00:31, 15,253 B; R2
  payload then 5,583 B.
- 2730f9824cc45aef.py: commit 4de633e1, 2026-11-05 16:30, 15,147 B; R2
  payload then 5,548 B under R2-FORMAT v1.
- ba2410628294b73c.py: commit 3d632706, 2026-11-05 13:10, 15,462 B; R2
  payload then 5,685 B.
- 6a3920200066bc1b.py: commit 7ff6b74d, 2026-11-06 19:52, 14,930 B; R2
  payload 5,656 B under the stage-1 round's b.py bc349316.

## Written by make_c.py

Each line's R2 payload is cm2(c.py, b.py) under the primer that line
names, as make_c priced it that day (noted 2026-12-01): the line of
2026-12-01 under the counting rule 2497 (a weight's prior is 2, the count
of the bit seen goes up by 4, the other count is cut to the smaller of
itself and a ninth of itself plus 7; until 2026-12-01 the rule 1142:
prior 1, up by 1, a quarter plus 2), the lines before it under 1142.
Under the primer of 2026-12-01 the c.py of 2026-11-10 needs 5,474 B,
212 blocks (build/stage3/make_c.json, the tree's r2_payload_bytes; commit
7be2248d).

- 3a89c7115d438440.py: 2026-11-07 05:53, 15,279 B, sha256 3a89c7115d4384406673119e5f86e2a365149258f810b75840d0dd678581c9cf; make_c under the primer sha256 bc34931676c1d099be2a96a367e428b1e1c6fb405a67536b67a357180699e62f: 43751.5 ideal bits, R2 payload 5,470 B.
- 721b184e2a8ec223.py: 2026-11-08 10:48, 15,257 B, sha256 721b184e2a8ec223eef811ecd2f189f65369fa1a0cc6a2a3e59a0a8b4b1d7e6f; make_c under the primer sha256 351d686f134efe23d105fad06665f8b40842746ac9f05524e397d058cc996277: 43732.1 ideal bits, R2 payload 5,467 B.
- d0a6f4af83a28762.py: 2026-11-10 00:48, 15,249 B, sha256 d0a6f4af83a28762174409010663c30ef2ca52e136cec1b8fc6ff97154482cb3; make_c under the primer sha256 351d686f134efe23d105fad06665f8b40842746ac9f05524e397d058cc996277: 43728.9 ideal bits, R2 payload 5,467 B.
- 8a35bc6a09cf3744.py: 2026-12-01 06:16, 15,262 B, sha256 8a35bc6a09cf3744a61ca7fe40fd103c9435841d6d0406c3db78e34aa4674b7a; make_c under the primer sha256 950eaf9998243517de452b5862fe3f57f05f5203c39e0acaf8eac27277b03a31: 43703.6 ideal bits, R2 payload 5,464 B.
