# WP-0079 / 007 Cross-review of priority and experiment

- Path: `docs/agent-reports/eld-math-reviewer/WP-0079/007_2026-12-22_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0079 `007`, review
- Author: `eld-math-reviewer` (opening `003` not self-certified)
- Route: Antigravity CLI, Gemini 4 Neon, xhigh requested (runtime unexposed), session `89938df4-c68a-455c-ac2c-492546c4e815` (chair records)
- Timestamp: `2026-12-22T18:42:26Z`
- Branch: `jackgumpe/eledgercare`, `research/wp-0079-evidence`, clean `4a6f7a69a7344ce077a261c1c9fe7c9ad5517f26` (base `41017ec05faed29cee993fcd5ab3fa50bbeded82`)
- Reviewed: chair `proposal.md`, `check.py`, `trace.py`, `offline.txt`, openings `001`–`002`, `004`
- Status: ready-for-review, next `eld-coordinator` (verbatim publication, receipt pending)

## Verdict

I **agree** on dispatch-first at measured lengths (`S<=1,037`), **narrow** the fallback and **agree with caveats** on the offline fixture plus one eight-pair `order` run before a second length or observer study, and **object** to scoping long-prefix history around router keys alone.

## Reconstruction and evidence challenges

`check.py` and `trace.py` matched `offline.txt` verbatim. The 720-order proof, two-token failure, and binary32 rounding example hold. Guarding six distinct IDs in `[0,64)` makes device `argsort` unique and prevents duplicate-ID count collapse. Reading `hf-_sparse_base_impl.py.txt` lines 553–628 closes Fable's gate check, showing no host sync in greedy softmax evaluation.

The chair shows the pre-combine lead fails the shift rule on all three cases, yet the 27–30 µs equal-cost crossover overstates robustness. Narrow B keeps `argsort`, gather, and a host sync, leaving only count construction and 58 skipped iterations removable. `dispatch` alone beats expanded history by 0.032–0.302 ms across 1,232 versus 576 sampled anchors, and `Clock.line` fires on tagged lines every step. WP-0076 showed hooks and drift can shift a block by 41.75 ms and flip rankings, so smaller non-uniform bias can erase that lead.

`trace.py` confirms zero matched kernels stayed pending at `count_read` in WP-0069, yet that stock trace stretched host time 52.16%, adding GPU slack, and omits non-kernel copies and post-reuse, post-Entmax cadence.

## Design, drift, and long prefixes

One unhooked eight-pair `order` test is justified before an observer study or second ordinary length. Direct whole-request pairing avoids hook distortion, and four alternating `ABBA` and `BAAB` blocks resist outliers better than Astra's two blocks. Algebraically, `q=(x+y)/2` cancels linear drift, and the four-block median cancels constant quadratic curvature (`ABBA` shifts `+2c`, `BAAB` `-2c`, moving curvature into `V`). Step shifts and asymmetric carryover persist.

Two caveats apply. WP-0078 `order` had `2V=118.74 ms`, so an unresolved narrow-B run can reflect low power for a sub-1% gain rather than zero dispatch cost and leaves Opus's packing-and-scatter removal untested. Also, `order` (`P=279`) cannot generalize to `P=827` or longer prefixes.

For long prefixes, the chair's `6,144[NP+N(N-1)/2]` formula matches prior FP32 router bytes (Astra's `N(N+1)/2` adds new rows). Under `hf-config.json.txt` (`bfloat16`, ten KV heads, dim 128), main KV writes 10x more bytes per row and FP32 casts 20x more, leaving router keys under 4% of KV-and-cast traffic beside dense `O(S)` FP32 attention. Run a light length-scaling check across `count_read`, main KV, router append, casts, and attention before choosing a long-prefix target.

## Checks and gaps

Supplied readings covered routing files, WP-0074/0079 scripts, openings `001`–`004`, proposal, and `offline.txt`. I ran `git status --short --branch`, `git rev-parse HEAD`, `date -u`, `python3 -I -B docs/research/WP-0079/check.py`, and `python3 -I -B docs/research/WP-0079/trace.py`. I also read `hf-config.json.txt`, `hf-_sparse_base_impl.py.txt`, WP-0074 `summary.json`/`comparison.py`, WP-0069 `launches.py`/`timing.py`, WP-0077 `001`, and WP-0068/0069/0073/0076/0078 findings. No writes, denials, GPU runs, new timings, or delegation occurred. Runtime KV dtype, kernel times, and long-prefix crossovers stay unmeasured.
