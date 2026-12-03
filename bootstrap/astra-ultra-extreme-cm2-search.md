# Astra ultra/extreme CM2 search: findings and reproduction record

Study dates: 25–26 November 2026. This is the single-file handoff for the
counter-rule investigation, source-aware order searches, full decoder/reader
optimization, and the late stage-3 continuations. It includes the results,
reasoning, scope, failed approaches, exact starting revisions, and replay
instructions. The companion source folder contains the experiment code needed
to repeat and extend the investigation on a fresh checkout.

Since 2026-12-01 (commit 47e8b04d) the tree's decoder uses the counting rule
2497 (a weight's prior is 2, the count of the bit seen goes up by 4, the other
count is cut to the smaller of itself and a ninth of itself plus 7; until
2026-12-01 the rule 1142: prior 1, up by 1, a quarter plus 2). It landed after
1142, 5557 and 2497 went through the same stage 1-2 search with this study's
tools, which commit 37ed6645 put into the tree: 2691, 2686 and 2684 typed
characters, upper case. Under 2497 the full c.py search of 2026-12-01 gave
c.py 8a35bc6a09cf3744, 5,464 B on the bullseye pages, 211 blocks (commit
7be2248d). This record, its section 10 and the commands of the companion
README were written for main at `fa7a471c` (section 2), before the rule
changed, and are kept as they stand: on this tree neither of the companion's
patches, search-support.patch and 5557-model.patch, applies, and
`chain/run.py` refuses a tree without the 1142 template.

## 1. Result and interpretation

The selected alternative is **5557**: prior 5, observed-count increment 5,
and opposing-count update `min(n//5+7,n)`. The baseline **1142** uses prior 1,
increment 1, and `min(n//4+2,n)`. Digits denote
**(prior, increment, divisor, addend)**, not an order tuple.

After equally scoped source optimization and closure of every initial search
path, 5557 saves **five typed characters per alphabet, eight stage-3 bytes,
and two stage-4 CM2 bytes** against the optimized baseline.

| Final selected chain | Baseline 1142 | 5557 |
|---|---:|---:|
| Typed characters, upper / lower | 2691 / 2692 | **2686 / 2687** |
| Printed a.py characters, either case | 743 | 743 |
| Reader finite bits, upper / lower | 9119 / 9123 | 9093 / 9099 |
| c.py source bytes | 15249 | 15249 |
| c.py ideal bits | 43723.96597507977 | 43653.59254352614 |
| c.py finite bits | 43725 | 43657 |
| c.py compressed bytes, either case | 5466 | **5458** |
| Stage-3 R2 blocks / pages | 211 / 2 | 211 / 2 |
| Stage-4 CM2-coded d.py body | 3905 B | **3903 B** |
| Stage-4 header | 11 B | 11 B |
| Stage-4 strong2 d.ata | 197901 B | 197901 B |
| Complete stage-4 payload / pages | 201817 B / 2 | **201815 B / 2** |

“Typed characters” includes a.py, base-32 data, and line checks. The stage-3
figures are the compressed c.py body; its inherited decoder/reader prefix is
separate. The source of d.py and the strong2 bulk tail were held fixed.

All ten original stage-3 paths per model reached an unchanged complete pass.
There are eight distinct baseline terminal forms and nine 5557 forms. All
seventeen pass actual adaptive decoding and R2 gates. There is no strict
ideal-versus-finite ranking reversal. The baseline winner is uniquely smallest
in finite bits, but shares its byte minimum with two other forms; the 5557
winner is uniquely smallest in both.

The shared selected byte orders remain **(0,1,2,3,4,6)**. Their selected source
spelling is **`(*range(5),6)`**. The stage-4 order search separately retained
**(0,1,2,3,5,8,12,16)**. These are measured choices within bounded searches,
not proofs of global optimality.

The most consequential late finding was that a seed initially **74.7373 ideal
bits worse** than the provisional 5557 winner eventually won. Continuing
only the leader, or only close runners-up, would have missed the result.

## 2. How to use this handoff

The findings below describe the study run on 25–26 November 2026, starting
from main at `fa7a471c`. The numerical tables are the recorded observations;
new runs should measure their own source texts and primers.

The companion [astra-ultra-extreme-cm2](astra-ultra-extreme-cm2/README.md)
folder contains the counter sweep, actual-primer comparison, order searches,
a predictor check, and two readable patches for the experimental model and
search improvements. It uses the repository's existing builders and source
optimizers. The [README](astra-ultra-extreme-cm2/README.md) gives the commands
and explains what each experiment answers.

This is a research handoff: understand the mechanism, repeat the search
method, and investigate further. It does not depend on the retired research
branches, tags, historical logs, saved search endpoints, or exact old variable
names. Use fresh builds, keep the two model arms comparable, and report the
inputs and bounds of each new run. The exact historical byte totals are not
promised for different starting texts or toolchains.

## 3. What d() actually models

CM2 combines an adaptive bit predictor with a reversible integer entropy coder.

For the next bit, at position j within its byte, each selected byte order o
looks up:

~~~python
key = (history & ((1 << (8*o + j)) - 1), j)
pair = table.setdefault(key, [0, 0])
~~~

The context is the previous o complete bytes plus the current byte's already
known bits. Bytes are processed most-significant-bit first; after each actual
bit, `history = (history << 1) | bit`, and j cycles from 0 through 7.
Order zero still knows the current byte prefix. There are two
different retained histories:

* The history integer contains all primer and output bits, because it also
  serves as the output buffer. Predictions inspect only the masked suffix.
* The dictionary retains every context visited during this call. There is
  no eviction, periodic reset, sliding window, or decay caused by unrelated
  intervening text. Only pairs selected at the current bit are updated.

Every new decoder call starts with an empty table and trains its supplied
primer again. Primer bits update the table and history without consuming
compressed state; the primer is stripped from the returned output. There
is no implicit cross-call model state.

**Keys omit the order.** Startup, zero-filled history, and repeated orders can
alias the same pair. Such a pair contributes and is updated once for every
listed order that selects it. Removing this multiplicity “for cleanliness”
changes the model. Reference encoders and native mirrors must reproduce it.

For a general (P,I,D,A) rule, the pre-update weights are:

~~~python
mass = [
    P + sum(pair[y] << (index + (pair[1-y] == 0))
            for index, pair in enumerate(pairs))
    for y in (0, 1)
]
# Obtain actual bit x from primer or entropy decoder, THEN:
for pair in pairs:
    pair[x] += I
    pair[1-x] = min(pair[1-x]//D + A, pair[1-x])
~~~

Weights follow tuple **position**, not the numerical order. For
(0,1,2,3,4,6), the nominal multipliers are 1,2,4,8,16,32; order 6 gets 32,
not 64. Permutations reassign those weights. Inserting order 5 before order 6
also doubles order 6's nominal weight.

This is weighted count pooling, not an error-trained neural/logistic mixer.
Each nonempty pair predicts c0/(c0+c1), with influence proportional to
its positional weight times its retained score total. A pure pair doubles
its vote because its opposite count is zero. An unseen [0,0] adds nothing.
The positive prior prevents zero probability.

After observing x, the selected x-score increases and its opposite may shrink.
For baseline, repeated contrary observations turn 100 into 27,8,4,3,2.
The min prevents small scores from increasing. For 5557, repeated decay of a
large count approaches **8**, not 7; a count already at 5 can remain 5, and
zero remains zero. The addend is not a hard lower bound. For these three
counter rules, once both outcomes have appeared, neither count can return
to zero, so purity doubling never returns for that context. There is no
single time-based half-life. Some tested alternative decay rules can reach zero.

The compact syntax is easy to misread:
`count << index + condition` means `count << (index + condition)`;
`~0 == -1` and `~1 == -2` select the opposite pair entry.
The update's `x-1` also selects the opposite entry, including when x is bool.

If S=m0+m1, decoding a bit uses:

~~~python
slot = state % S
bit = int(slot >= m0)
state = (state // S) * mass[bit] + slot - m0*bit
~~~

The encoder first walks forward to collect the same pre-update probabilities,
then processes that trace backward, starting with state zero:

~~~python
state = (state // mass[bit]) * S + m0*bit + state % mass[bit]
~~~

These operations are inverse. The model table is not transmitted because
both sides rebuild it from the same primer and past bits. A well-predicted
bit at probability .9 costs approximately .152 bits; an unexpected bit at
.1 costs approximately 3.322 bits. Fractional costs accumulate in one integer,
rather than in separate fractional-bit codewords.

The zero-state terminator finishes the current byte, but does not preserve
the number of trailing zero bytes. The tested chain payloads end in newline.
Do not treat this framing convention as a general arbitrary-binary length
codec without an external length or another framing rule.

The user-proposed 2497 changes prior per observation from 1 to 2/4=.5,
despite increasing the literal prior. In observation units its opposing
decay is approximately c/9+1.75 with quarter-unit granularity. 5557 keeps
prior per observation at 1, but uses approximately c/5+1.4 with fifth-unit
granularity. These are coupled smoothing/decay changes, not invariant
rescalings of baseline.

## 4. Metrics and selection rules

Keep these objectives separate:

1. Ideal bit cost: sum of -log2(probability assigned to the actual bit).
2. Finite code: bit length of the actual encoded integer.
3. Byte container: ceil(finite bits/8).
4. Printed data: ceil(finite bits/5) base-32 glyphs, plus line checks.
5. Total manual typing: printed decoder characters plus the actual checked
   data-line layout. Decoder/reader slice lengths and line counts form a
   fixed point and must be rebuilt.
6. Stage-3 R2 gate: incorporates a 128-bit guard and 208-bit blocks.
   For these payloads the count is ceil((finite_bits+128)/208), not
   ceil(payload_bytes/26). A 210-block result needs at most 43552 finite bits.
7. Stage-4 size: CM2 d.py body plus its header and unchanged strong2 d.ata.

The reader/decoder owner key is upper-case typed total, then a.py characters;
a tie retains the incumbent/earliest selected lap, subject to the R2 gates.
Stage-3 names are optimized by full ideal bit cost, with its existing tie and
write rules. Stage-4 order search charges one header byte per order; the
remaining constant three header bytes do not affect its ranking.

A bit-only change within a printed-character bucket does not authorize
installing an equally priced owner candidate. Conversely, exact-byte ties
do not mean the ideal-bit search has reached a fixed point.

## 5. Breadth of the original counter study

The original frozen experiment held source spellings and orders fixed:
(0,1,2,3,4,6) for stages 2/3, (0,1,2,3,5,8,12,16) for stage 4.

It first isolated model prediction effects using fixed texts AND fixed
primers, then rebuilt actual self-primers for selected models. Those are
different experiments.

| Search or validation | Actual scope |
|---|---|
| Joint counter grid | 5832 = 9 priors × 9 increments × 8 divisors × 9 addends; ranges 1..9,1..9,2..9,1..9 |
| Grid fixtures | Stage-2 reader, stage-3 c.py, cold stage-4 d.py; each stage ranked separately |
| Additional structural arms | 165, including their seed models; one mechanism varied at a time around selected models |
| Mechanisms in those arms | Purity exponents 0/2; flatter/steeper positional shifts; caps 16/32/64/128/256; proportional, subtractive and add-before-divide decay |
| Own-primer typing shortlist | 31 unique candidates: stage-2 top 20 plus new local neighbors of 2497; baseline checked separately |
| Additional jointly improving candidates | Four drawn from 89 grid tuples beating baseline on all three ideal costs |
| Complete rebuilt-chain arms | 11 models × upper/lower = 22 actual typing executions |
| Sweep exact round trips | 9 finalists × 3 stages, 7 models × 2 held-out fixtures, 4 models × 20 stage-4 order finalists = 121 |
| Independent alias validation | 54 synthetic traces; 51840 bit predictions / 103680 integer masses compared |

The 165 structural arms did not beat any stage's grid-best ideal cost.
Their added decoder-source length was not priced because they already lost
that screen. This does not exhaust interactions between those mechanisms.

Frozen-source, actual-regenerated-primer results:

| Rule | Typed upper / lower | c.py bytes upper / lower | d.py CM2 bytes |
|---|---:|---:|---:|
| 1142 baseline | 2692 / 2693 | 5467 / 5466 | 3905 |
| **2497 user proposal** | **2686 / 2688** | **5473 / 5472** | **3917** |
| 1284 November alternative | 2688 / 2689 | 5474 / 5473 | 3917 |
| 2568 | 2687 / 2689 | 5474 / 5473 | 3919 |
| 3253 | 2693 / 2694 | 5461 / 5460 | 3898 |
| 3263 | 2692 / 2693 | 5461 / 5461 | 3898 |
| 4263 | 2697 / 2697 | 5462 / 5461 | 3896 |
| 5567 | 2689 / 2690 | 5466 / 5465 | 3905 |
| 6669 | 2690 / 2691 | 5464 / 5464 | 3903 |
| **5557** | **2689 / 2690** | **5465 / 5464** | **3903** |
| 3375 | 2690 / 2691 | 5465 / 5464 | 3903 |

2497 saves six upper typed characters but adds six c.py bytes and twelve
stage-4 bytes; its R2 block count rises from 211 to 212, still two pages.
The bulk strong2 stream stays unchanged. Do not confuse these regressions
with the final 5557 gains.

The fixed-primer stage-2 winner, 2568, loses to 2497 after its own actual
primer is rebuilt. A neighbor with divisor 10 saves two coded bits but no
glyph, while its extra source digit costs one typed character. A fixed-primer
entropy table alone is insufficient to choose the printed program.

The original local stage-4 retune tested 1142,2497,3263,4263: 288 visited
tuples per model, add/drop/swap over 0..38 from one recorded-tuple start,
top 20 exactly repriced. All kept the recorded tuple. This is distinct
from the later full standard 5557 stage-4 order search.

Two held-out fixtures used cold models and orders (0,1,2,3,4,6,8,12,16):

| Model | T1_8k.py | T3_32k.txt |
|---|---:|---:|
| Baseline | 2886 B | 7240 B |
| 2497 | 2909 B | 7248 B |
| 3263 | 2892 B | 7234 B |
| 4263 | 2891 B | 7230 B |

These fixtures were not used for parameter selection in this sweep; T3 had
appeared in earlier historical studies. **5557 was not included in these
held-out checks.** The final result is a bootstrap-chain result,
not evidence of universal or held-out superiority for 5557.

### Why earlier studies missed the combination

The retained October harness hard-coded an observed-count increment of one.
Its prior-only and divisor/addend experiments could not establish optimality
over coupled increments. A prior-2-only loss is not a test of 2497.

However, “increments were never tried” would also be false: the November 6
experiment tested 1284 (+2, //8+4), found a small gain, and recorded the
decision to decline it. The exact 2497 combination is absent from the
retained evidence. Some scripts advertised by older READMEs are missing;
absence claims here apply only to retained records.

The earlier records remain in the repository's compressor-exploration harness,
loader review, and November stage-1 revamp notes. The new runnable counter
screen is [sweep/sweep.py](astra-ultra-extreme-cm2/sweep/sweep.py).

## 6. Order search, source spelling, and cross-stage coupling

The original six-order tuple came from a restricted measured frontier, not
an arbitrary constant and not an exhaustive optimum. The follow-up revisited
membership, order/permutation, expression spelling, and separate stage-3
arguments under the changed counter model.

The broad order screen fixes orders 0..3 initially and enumerates all 131072
subsets of 4..20 (width 17). Higher orders use forward search. An actual-source
local add/drop/swap pass may subsequently change 0..3. Final shortlists receive
the real a.py/reader/S2/check/line fixed point and c.py encoding under their
own actual b.py primer.

Final order coverage:

| Assessment | Stage-2 tuples | Stage-3 tuples | Actual-source candidates | Exact shared / separate |
|---|---:|---:|---:|---:|
| 5557, fresh after final c.py | 131184 | 131163 | 205 | 20 / 32 |
| Baseline, byte-identical evidence reused | 131184 | 131154 | 205 | 20 / 32 |

The 32 separate arrangements are eight shortlisted numerical stage-3 tuples
at their four distinct expressions from five catalog styles. The catalog is
tuple, tuple-prefix, list, list-prefix, and range; fallback/duplicate renderings
are counted once. Prefix rendering folds the longest initial 0,1,... run and
preserves the remaining order sequence. It does not normalize unsorted or
duplicate orders, and does not substitute a one-shot iterator.

Separately, all 720 permutations of the current six-element set were screened,
with the best 20 exactly priced; 36 spelling/range candidates received exact
reader pricing. The expensive c.py gates in the latter probe ran only for
the incumbent or strict printing improvements. These are not 720 full source
optimizations or a Cartesian product of all tuples and all spellings.

Final 5557 tradeoffs, holding its final names/source fixed:

| Arrangement | Expression | Typed upper | c.py bytes | R2 blocks |
|---|---|---:|---:|---:|
| Selected shared default | `(*range(5),6)` | 2686 | 5458 | 211 |
| Shared plus 17 | `(*range(5),6,17)` | 2689 | 5455 | 211 |
| Shared byte minimum | `(*range(5),6,17,24)` | 2692 | 5454 | 211 |
| Cheapest separate c argument | `(*range(4),5,7,17)` | 2699 | 5454 | 211 |
| Separate byte minimum | `(0,1,2,3,5,7,17,24)` | 2702 | 5453 | 211 |

Separate orders are legal, but the explicit argument is part of the compressed
reader. Its typing cost and changed b.py primer must be included. For baseline,
shared +17 gives 2694 / 5463; the cheapest separate choice gives 2703 / 5462,
and its separate byte minimum gives 2706 / 5461. All retain 211 blocks.
No variant beats the selected typing-first owner key.

These separate-order figures **do not include another complete name search
for every argument tuple**. Their names are frozen at the selected result.

### Equal semantics and equal source length can still change compression

The literal `(0,1,2,3,4,6)` and `(*range(5),6)` have equal length.
They differ at nine source byte positions. In a controlled 5557 pair both
primers are 763 bytes (743 printed characters plus line breaks), both decode
the same 3145-byte reader, and every payload context key is identical.
Only stored counter values differ because the source primer trained them
differently.

The controlled pair saves 6.061152759 ideal bits, six finite bits
(9099→9093), and one base-32 glyph (2687→2686 typed total).
Baseline's controlled pair saves 5.395542626 ideal bits and five finite
bits (9125→9120), also one glyph. These controlled-pair values precede
subsequent source convergence; do not replace the final baseline's 9119
reader bits with 9120.

A concrete event: at the final bit of the first reader g in range(256),
orders 1/2/3 use previous bytes n/an/ran. The prefix primer trained each
from [0,0] to [0,5] at its own g in range(5). Their extra masses are
20+40+80. Combined weights change from [78,13] to [78,153], raising the
actual-one probability from 1/7 to 153/231 and saving 2.21299 bits there.
Other locations lose: literal numeric tuples train useful contexts too,
and range(5) can predict the last bit of range(4) incorrectly. The net
gain is a measured whole-mixture effect, not an additive causal attribution
to each order or a count of repeated words.

### Reader/decoder optimization was a real full run

The orchestrator retained normal seeds, kicks, rewrite families, swaps and
joint moves, without --fast. Spelling search defaults included four
single-move passes, up to six pair rounds with 400 newly priced pairs,
and twelve kicks of sizes 2/3/4. Reader defaults included twelve phases,
eight rename sweeps and 400 greedy rewrite steps.

The first 5557 source convergence stopped after four laps, selecting the
earliest best upper key at lap 2. Six reader rewrites saved one typed
character; a coordinated f/n transposition across decoder and reader saved
another. Independent name searches had missed that joint move.
A later equal-upper-cost lap shortened lower a.py, but the declared owner
tie rule kept the earlier lap.

The enlarged spelling-catalog run selected lap 1 and stopped unchanged at
lap 2 for 5557, and lap 3 for baseline. Both final cases use 743-character
decoders and emit identical b.py within their model. Initial frozen 5557
typing 2689/2690 became 2687/2688, then 2686/2687. Baseline became
2691/2692 from 2692/2693.

The new reader initially made inherited c.py worse: 5557 changed from
5465/5464 bytes to 5466/5466 before reoptimizing c.py. This is exactly why
upstream source and downstream model measurements must be coupled.

## 7. Full stage-3 search and the late discoveries

Each model used the same nine saved seed files. Fresh + tree + eight
non-tree saved seeds gave ten starts. The incoming c.py differed because
the preceding source optimization differed between models. A new comparison
should explicitly share its starting seed pool across the two arms; there
is no need to preserve the historical seed spellings to repeat the method.

Per batch: **12 sweeps, 3 passes, 2 independent start processes × 2 scorer
workers per start**. Both model arms ran concurrently. The host had eight
performance cores plus two efficiency cores and 64 GiB RAM. This schedule
avoided blindly spawning all starts with large native tables.

The implemented stages are:

* Validate readable-source constants and LDPC edges, then minify.
* M0 frees the inherited name d.
* M1 removes module aliases; a saved seed reconstructs its own forced inline set.
* M2 searches scope-exact local names, excluding module scope, using the
  configured scoring window (1500 bytes) and full evaluations.
* M3 searches the program's own attribute names.
* M4 searches module names with full evaluations.
* Repeat M2/M3/M4 until a full pass makes no change or the three-pass cap
  is hit. Every phase retains its semantic/rename equivalence proofs.
* Continue every capped path until an actual unchanged pass is recorded.

Initial run and continuation phases:

| Model / phase | Starts | Newly stopped | Still moving | Selected ideal bits | Selected source prefix | Phase wall seconds |
|---|---:|---:|---:|---:|---|---:|
| Baseline initial | 10 | 2 | 8 | 43723.96597507977 | 8d03da50 | 17816.1 |
| Baseline continuation 1 | 8 | 7 | 1 | 43723.96597507977 | 8d03da50 | 3738.2 |
| Baseline continuation 2 | 1 | 1 | 0 | 43723.96597507977 | 8d03da50 | 823.0 |
| 5557 initial | 10 | 2 | 8 | 43711.69038091568 | ad831f5f | 17812.1 |
| 5557 continuation 1 | 8 | 7 | 1 | 43653.59254352614 | f2b4f1e0 | 4653.1 |
| 5557 continuation 2 | 1 | 1 | 0 | 43653.59254352614 | f2b4f1e0 | 320.8 |

Totals of reported optimizer phase walls are 22377.3 seconds for baseline
and 22786.0 for 5557, excluding planner/preflight/supervisor and qualification
overhead. Each initial search took about 4h57. These are not controlled
model-speed comparisons: the native storage implementations differed and
the host was shared.

**The cap was consequential.** Initially 5557 selected 5465 bytes.
A fe019 continuation first closed at 43693.742696109344 ideal bits.
The initially much worse 2730 path then overtook it:

* Initial 2730 endpoint: 74.7373219669 ideal bits worse than the initial winner.
* Improvement along that path: 132.8351593565 ideal bits.
* Final result: 58.0978373895 ideal bits better than the initial winner,
  and seven fewer actual bytes (5465→5458).
* Seven total passes were required, including its final unchanged pass.

Baseline's longest ba24 path required eight passes, then stopped at
43724.809835501495 ideal bits, 0.8438604217 bits above its retained tree.
Do not quote the last batch's `output.bits` as the baseline result:
the write rule kept the better incumbent, identified by `c_py` and its
corresponding source/diagnostic.

### Reloading a seed was not exact checkpoint restoration

Ordinary SD.transfer maps names onto an M1 form and can reject valid
two-letter names outside its one-letter transfer pool. It is not a general
exact-resume operation.

For the 5557 6a39 endpoint, forced M1 and rename-equivalence checks passed,
but transfer changed AA back to AF. The saved state's ideal cost was
43996.84773035559; the transferred state cost 44004.74206571096. The
5557 fe019 case rejected AB and then encountered a Y collision; baseline's
fe019 case similarly rejected two-letter names and collided on Y.

The original investigation solved this with a research-only wrapper that
supplied the exact saved source and its original M1 base to the normal
optimizer, retaining its equivalence proofs and winner rules. It continued
all moving paths and retained a better closed incumbent even when that
incumbent was absent from the resumed batch.

For a fresh investigation, avoid the checkpoint-transfer issue by allowing
more passes in the original run and checking that every start ends with an
unchanged pass. The runnable instructions use a generous pass cap for that
reason. If an interrupted run must later be resumed, a seed import is a new
start unless its prepared source is proved identical to the saved state.

An earlier 5557 full run under the old literal primer was interrupted when
the spelling improvement appeared. It landed no c.py, record or seed. Its
partial forms were excluded from the matched pool and from final claims.

## 8. Implementation pitfalls and repairs

These were necessary to trust the comparison, not extra compression claims.

| Problem | Consequence and remedy |
|---|---|
| 16-bit cached counters in cm2x | +5 can overflow counts that were safe at +1. Widened base/cache/startup/scratch counters and allocation/copy sizes to 32 bits; checked Python/direct-C/separable/per-bit traces. |
| Long keys and large mixed masses | cm2h supports 64-byte keys and 128-bit masses where required. Repeated/aliased contexts can exceed a 64-bit mass; bounds and rejected cases are explicit. |
| Native handle lifecycle | Released native tables rather than leaking each scorer handle. |
| Large native tables | A validated layout keeps 16 key bytes inline and uses 48-byte tails only for long keys; six-order table storage falls from 320 to 128 MiB. |
| Replaying whole reader definitions | Repeated short letters represented different roles. Exact definition matching now transports role identities. |
| Joint landing path | It passed the parent build directory to a case-specific identity check; it now uses the actual case directory. |
| Tests assuming empty joint history | They now verify preservation of all existing scores, rounds and history before appending. |
| Primer-insensitive scorer invocation | Orders and actual fresh b.py are supplied explicitly; no hard-coded inherited tuple is silently assumed. |
| Process workers | Spawn isolates parser/name globals; explicit child settings preserve primer, orders, limits and naming pools. Original aggregation/tie rules are retained. |
| “Resume” through seed transfer | Seed import can change names. The original continuation needed an exact-state hook; a fresh run can instead allow enough passes from the outset. |
| Failure after landing | A late provenance/remember/post-check failure can occur after source landing. Receipts record phase, main_returned and observed source/record hashes; they do not promise rollback. |

The failed reader/joint final gate was retained as evidence. It restored
inputs, then a guarded gate-only retry selected the same saved winner and
ran every original gate after the test/history repairs. No failing gate
was deleted or bypassed.

Native checks include 20,000 constant bytes, aliases/zero history, repeated
and unsorted orders, long contexts, 101504 exact bit comparisons, and
checkpoint/rollback/alternate-continuation comparisons. The compact layout's
small measured timing improvement under load was incidental; its memory
reduction is the defensible result. Existing scorer input limits still apply.

The direct-resume suite validated 22 focused tests, including real tiny
serial/spawn optimizations and injected child-proof failure. The corrected
spawn fixture imports the wrapper loader only in the parent; children
exercise the actual lazy helper-import route. Tiny fixture budgets are
not the production 12-sweep/3-pass budgets.

## 9. Historical validation

Final qualification used the actual emitted decoder and the correct model's
primers and payloads:

* All 17 distinct closed c.py forms: Python-reference ideal cost, actual
  finite encoding, generated-d round trip, R2 gate, source/payload hashes.
* 13 final unit cases per model.
* Upper and lower typing e2e per model.
* Optical receiver recovered exact payload, d.py and d.ata per model.
  The first clean arch scan supplied enough symbols in each run.
* 5557 fresh final order pass: all 20 shared + 32 separate exact
  reader/c.py round trips and R2 gates passed.
* Canonical a.py/b.py/data/build and source hashes stayed fixed while
  terminal/order diagnostics held their input guards.

Optical commands used **--no-d**. They did not redo full strong2 archive
restoration; unchanged d.ata/tree hashes, stream CRC and historical
restoration evidence cover that portion. Earlier frozen counter experiments
performed codec/typing checks, not page rendering or physical scans. The
later optical fixtures were generated simulated scans, not new paper scans.

Changing CM2's counter rule requires matching re-encoded streams. The
stage-4 header has no counter-model tag. Bounded wrong-model probes confirmed
incompatibility; malformed/unmatched streams were bounded to avoid an
unlimited invalid decode. d.py and d.ata themselves remain identical.

Baseline's final c.py was byte-identical to its pre-full-search source.
Its broad-order assessment reused the earlier measurements after checking
that the source, model, primers and payload were unchanged. The final 5557
broad-order assessment was a fresh run. Both models received a fresh check
of all their distinct terminal c.py forms.

For new work, recompute measurements whenever model, source, primer, order
sequence or expression changes. A cached result is useful only when all
inputs relevant to that result are still the same.

## 10. Repeating and extending the investigation

Follow the companion [README](astra-ultra-extreme-cm2/README.md) for runnable
commands. The sequence is:

1. Create comparable baseline and 5557 experiment copies from main. Apply
   the shared search-support patch to both and the 5557 model patch to one.
   Keep the incoming readable source and saved-seed pool comparable.
2. Build fresh a.py/b.py and d.py. Run the counter grid on fixed texts and
   fixed primers to isolate prediction effects. Rank the three stages
   separately; they have different cost constraints.
3. Rebuild actual primers for promising parameter tuples. Include the
   decoder's printed length, data glyphs, line checks, c.py block costs and
   stage-4 wrapper cost. A fixed-primer winner need not remain the winner.
4. Explore shared and separate context sets, then permutations and equivalent
   order expressions. Price exact shortlisted candidates through the actual
   source/primer fixed point and decoder.
5. Run the normal reader/decoder convergence and full c.py name search.
   Allow enough complete passes for every start to stop changing. Inspect
   the per-start records; process success alone does not establish closure.
6. Rebuild and remeasure after source optimization. Revisit orders when the
   changed text or primer could alter their ranking. Preserve the declared
   typing-first versus ideal-bit objectives and their incumbent tie rules.
7. Validate with the emitted decoder and normal bootstrap gates. Use the
   repository's optical pipeline when qualifying a candidate for installation.

The original source searches used 12 sweeps per pass, two start processes
with two scorer workers each, and all normal starts and rewrite families.
The first three-pass budget was insufficient; the longest paths needed
seven and eight passes. The new instructions use a larger cap and check the
actual stopping condition rather than recreating those interrupted batches.

Python 3.15.2 free-threading, python-minifier 3.4.0 and Clang 21 were used
originally. Reproduction needs the repository's usual Python dependencies,
NumPy and a C compiler; optical qualification also needs Ghostscript.
Toolchain changes can alter minification, search paths and timing. Record
what a new run actually used.

Generate outputs under build/ or another experiment directory. Do not check
in old logs, payloads or every candidate merely to keep this handoff runnable.
The study's strong2 bulk stream was held fixed: comparing CM2's d.py wrapper
does not require re-encoding that stream. If measuring a complete stage-4
payload, build or explicitly supply its normal verified inputs and report
which parts were reused.

The compact predictor check compares the native scorer with an independent
flat-history implementation, including aliases and nonstandard order
sequences. Round trips, exact finite sizes and the real printed fixed point
remain necessary after a promising ideal-cost screen.

## 11. Limits and useful next experiments

This is a bounded alternating optimization, not a global search over all
counter rules × context tuples × expressions × source spellings.

* The 5832 counter grid did not run full source optimization for every model.
  Only baseline and 5557 received the matched full joint/source treatment.
* Fixed-primer screening can miss candidates that improve after their own
  source/primer is rebuilt. Exact shortlists reduce, but do not eliminate,
  this limitation.
* Orders above the low exhaustive region use heuristics; permutations cover
  only the current six-element set at one selected style.
* Separate-order results reprice final sources without optimizing all names
  again for each alternative.
* Full-pass closure is a local fixed point for implemented moves, not proof
  against different inline sets, simultaneous larger moves, new rewrite
  families, or different starting sources.
* d.py source/name optimization and recompression of the strong2 bulk stream
  were outside this follow-up.
* 5557 still needs broader held-out evaluation before any general compression
  claim.
* Runtime/memory changes, length framing, and bounded history with a separate
  output buffer are separate objectives from minimizing this printed chain.

Promising extensions are joint counter/order/source search for other good
grid models, sparse byte masks under the changed rules, combined mixer-weight/
decay searches, broader context/tuple spelling families, and deliberate
testing of alternate finite-bit objectives. Preserve actual primers, source
costs, exact decoding and the declared selection rule in each experiment.

The practical lesson is that “full run completed” is not synonymous with
“all paths converged,” and “reload a saved seed” is not synonymous with
“resume that state.” Here both distinctions changed the answer.
