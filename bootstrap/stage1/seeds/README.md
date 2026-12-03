# stage1/seeds

Past (edits, letters) maps of a.py, kept as starting points for search.py
(since 2026-11-07). search.py starts its names stage from the frozen
spelling of record, from the other case's frozen letters on those edits,
and from every file here in name order, each priced as a start: its edits
that no longer apply to the template dropped in order, its letters made
legal role by role on what remains. A seed of either case is a start for
both: the roles are the same. A file here is named
<case>-<the first 16 hex digits of the sha256 of the map>.json and holds
the case, the edits, the letters, its source and the record of its time.
search.py adds each run's winner here (not with --dry), with a line below.
Nothing here is printed. What reads this folder (checked 2026-11-09):
search.py's starts (load_seeds, `--seeds DIR`); stage1/converge.py, which
passes the lap's copy to search.py and copies new seeds back at its gate;
and stage1/test_search.py's test_seed_starts. chain_v2.py's build does not
read it. stage3/lab/test_seeds.py pins c.py to a seed of stage3/seeds/, a
different folder.

## The six maps of the round of 2026-11-06

The frozen_<case>.json of the round's three searches. The exact totals are
the searches' own, priced then with the reader's S2 token unbaked and a
loop bound of 48 lines (the build's were 2,742 / 2,736 / 2,736 upper).

- upper-7e3a2ccd623e3fe7.json: commit a670ea6c, round 1, exact 2,741;
  its edit line-inc-last has left the candidates (dropped as a start).
- lower-c1522803be0481d7.json: commit a670ea6c, round 1, exact 2,743;
  line-inc-last as above.
- upper-a266eebbea820de6.json: commit a8b412f5, round 2, exact 2,736.
- lower-170370c98ab60c9c.json: commit a8b412f5, round 2, exact 2,737.
- upper-1ed3ad6543920856.json: commit d4848ba0, round 3, exact 2,735 (the
  tree's frozen_upper.json until the run of 2026-11-08).
- lower-2c31c9821e89a586.json: commit d4848ba0, round 3, exact 2,738 (the
  tree's frozen_lower.json until the run of 2026-11-08).

## Written by search.py

The exact totals are each search's own. Those of 2026-12-01 are priced
under the counting rule 2497 (a weight's prior is 2, the count of the bit
seen goes up by 4, the other count is cut to the smaller of itself and a
ninth of itself plus 7; until 2026-12-01 the rule 1142: prior 1, up by 1,
a quarter plus 2); those of 2026-11-08, like those of the six maps above,
under 1142. A total of one rule does not compare with one of the other.

- upper-19960b15cf57ef23.json: search.py, 2026-11-08 00:54, upper, exact 2,705, 11 edits.
- lower-19960b15cf57ef23.json: search.py, 2026-11-08 00:56, lower, exact 2,705, 11 edits.
- lower-8d9dce7740b38287.json: search.py, 2026-11-08 01:16, lower, exact 2,697, 12 edits.
- upper-8d2c66a80fd20151.json: search.py, 2026-11-08 01:42, upper, exact 2,695, 10 edits.
- lower-cd58ead4b61f94f1.json: search.py, 2026-11-08 01:48, lower, exact 2,696, 11 edits.
- upper-a15f58053791341a.json: search.py, 2026-11-08 02:05, upper, exact 2,692, 10 edits
  (the edits and letters of the tree's frozen_upper.json until 2026-12-01).
- lower-ee75b663893b6940.json: search.py, 2026-11-08 02:12, lower, exact 2,693, 11 edits
  (the edits and letters of the tree's frozen_lower.json until 2026-12-01).
- upper-97a110c39da83a05.json: search.py, 2026-12-01 00:09, upper, exact 2,684, 11 edits
  (the edits and letters of the tree's frozen_upper.json since 2026-12-01:
  the letters of upper-a15f58053791341a.json, orders-prefix added).
- lower-97a110c39da83a05.json: search.py, 2026-12-01 00:12, lower, exact 2,686, 11 edits
  (the edits and letters of the tree's frozen_lower.json since 2026-12-01:
  the letters of lower-ee75b663893b6940.json, yc-tuple dropped and
  orders-prefix added).
