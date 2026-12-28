# WP-0109 / 005 · Independent mathematical and outcome review

- **Report path** `docs/agent-reports/eld-math-reviewer/WP-0109/005_2026-12-28_review_eld-math-reviewer.md`
- **Reservation** INDEX.md WP-0109 row 005
- **Category** review
- **Author** `eld-math-reviewer`
- **Route and session** Requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI. Session `0a9c0fda-603b-4d8d-842a-4b441b67ace5`, Gemini Neon (XHigh). Applied effort not exposed.
- **Published by** `eld-coordinator` verbatim, receipt pending
- **Timestamp** 2026-12-28T17:37:20Z
- **Repository and branch** `jackgumpe/eledgercare`, `review/wp-0109-outcomes`, worktree `w109-gemini`
- **Inspected revision** `419b3e2fcf5d6609bb66ad5fecd4bf99572d855d` (source `b2889c85853d48bd6b777ba37437bb34afcd16cc`, /004 `4dc21c42413c073a20b60aa6c750cf0edd06ec12`)
- **Status** accepted
- **Next owner** `eld-coordinator`

## Disposition

**Accepted. No release blockers found and no corrections required.** I wrote none of the reviewed code, data, or findings. Every numerical, speed, interaction, and memory claim in `docs/research/WP-0109/findings.md` follows from the reconstructed evidence.

## Findings

- **No gate/up overwrite.** `projections109.py` calls `gate108.gate`, allocating a fresh contiguous `[R,6,896]` tensor per call while `_metadata` rejects overlaps. In `both`, `gate` stays live while `up_value` allocates and `challenge105.Replay` retains all stages. Zero faults in 33,410 guarded launches (2,138,240 guards) and row-1 markers confirm disjoint writes.
- **Live binaries.** `protocol109.conforms` binds both grids to offline PTX and cubin digests. Readers verify identical PTX (`aecd461f...`) and cubin (`22229708...`) hashes for R=1, R=2, and `compiled.json` (0/16,128 errors). `negative.py` rejects altered cubin pairs.
- **Stage denominators.** Per-projection counts (2,070 natural rounds, 3,469 rows, 18,649,344 words, plus 16 forced, 30 rows, 161,280 words) stay separate from seven-stage totals (111,072,256 words per arm) and 1,413 split pairs (17,495 exact replays). Witnesses separate 275 coordinates (219 rounds) from 550 dependent readings, all matching native.
- **Eligibility.** Diagnostic failures drop all three custom arms, any isolation, marker, copy, recovery, witness, joint, or split fault drops its arm, and `measure()` requires all five arms. All five qualified with 30/30 invalid rejections.
- **Speed, interaction, memory.** Every reported median, ratio, range, and screen matches `recount109.py` and `crosscheck.py`. `both` beat `gate` (13.8–20.5%, paired 24.637–64.406 µs), `packed` (24.1–28.4%), `direct` (29.9–35.5%), and `up` across all changing sequences. `up` beat `packed` (11.9–13.6%), `up` versus `gate` stayed unresolved, joint beat split, and repeated-input screens match. Per-block interaction stayed all-positive only on dense pairs (5.457–10.528, median 7.976 µs) among changing populations, crossing zero elsewhere. Memory started at 6,837,998,592 bytes with zero end drift, saving 6 KiB peak allocation from `packed` (478.444 MiB) to `both` (478.438 MiB) while `direct` saved 420.000 MiB (58.444 MiB), under 7,666.0 MiB peak reservation.

## Verification and gaps

Supplied readings covered the routing docs, `assignment.md`, `plan.md`, `findings.md`, and WP-0109 scripts. Performed here were `date -u`, `git status --short --branch`, `git rev-parse HEAD`, and all four permitted Python scripts (`precheck109.py`, `recount109.py`, `negative.py`, `crosscheck.py`), all exiting zero on a clean checkout, plus direct reads of `/001`–`/004`, `gate108.py`, `emission108.py`, `experiment107.py`, `transport107.py`, `challenge105.py`, `page_lease.py`, `page_worker.py`, `release.json`, `source-review.json`, probes, and tests. No GPU, model, or unit tests ran, and raw JSONs were checked solely via readers. No command was denied.

## Uncertainty, optional limitations, and next test

The strongest uncertainty is whole-decoder generalization beyond isolated layer-1 replay on one RTX 5070 Ti and two synthetic windows with a resident 420 MiB bank (4.51 GiB across 11 layers), plus unbalanced predecessor adjacency (`both` usually next to `up`) and unattributed repeated-input `up` spread. Optional non-blocking gaps are omitted incremental peak reservation in `findings.md` (500.0 versus 80.0 MiB) and `recount109.py` printing rather than asserting zero end drift. The smallest next test adds a 32-stripe `down` projection (896 to 1,280, 28 products per lane, per-slot input) as down-only and three-projection arms against `both`, `packed`, and `direct` in one balanced seven-stage replay.
