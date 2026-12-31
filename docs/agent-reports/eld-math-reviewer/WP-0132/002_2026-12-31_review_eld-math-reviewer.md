# WP-0132 / 002 · Independent mathematical and experimental review

- Report `docs/agent-reports/eld-math-reviewer/WP-0132/002_2026-12-31_review_eld-math-reviewer.md` · Reservation `INDEX.md#wp-0132--adaptive-field-localization`
- Category review · Disposition **accepted** · Author `eld-math-reviewer` (independent, uninvolved in WP-0132 design or exchange)
- Route Antigravity CLI · requested Gemini 4 Neon at extra high effort · actual model and effort unexposed · session `dfeac56a-e62a-4c07-ad5f-73f96362662d` (chair logs CLI session)
- UTC 2026-12-31T04:21:53Z · `jackgumpe/eledgercare` · `review/wp-0132-math` · base `27d134cf6765bee5f56ef02f049af2c0596e92da`
- Related WP-0132 /004, /005, /006 · Next owner `eld-coordinator` for verbatim publication · receipt pending · no workspace writes

## Summary

Disposition is **accepted** with no release blockers for this offline design study. Every proof, counterexample, complexity bound and table count reproduces from the frozen scripts. Four non-blocking gaps are listed for follow-on work.

## Supplied readings and performed checks

Routing files, `plan.md`, `findings.md`, `local.md`, `lattice.md`, `learned.md`, `compare132.py` and `disagree132.py` were supplied in dispatch. Directly in `/home/eledgercare/dev/eledgercare-worktrees/w132-gemini`, I read `extract132.py`, `local132.py`, `lattice132.py`, `learned132.py`, both `original/` scripts, `results.json`, `disagreement.json`, `WP-0130/reader.md` and reports `/004` through `/006`. I ran `date -u`, `git status --short --branch` (clean), `git rev-parse HEAD` (`27d134cf6765bee5f56ef02f049af2c0596e92da`) and all five authorized offline CPU checks (`python3 -I -B` on `local132.py`, `lattice132.py`, `learned132.py`, `compare132.py check` and `disagree132.py check`), all exiting 0 and matching `results.json` and `disagreement.json` byte for byte. I neither opened `runs.jsonl` nor ran `extract132.py verify` (outside `/002` permissions), so raster-to-run provenance relies on `/001` and the pinned `runs.jsonl` SHA-256 checked in `compare132.py`.

## Mathematical reconstruction and falsifiers

- **Local prior (`/005`)** The integer rule, symmetric 1/5 ratio tolerance, shared-scale revision, scale and reflection invariance, O(n) bound, both critic cases and the restored reversal verify. Revised `local` fails its own all-word falsifier against fixed 15 px (9,494 versus 9,629 words) and drops 150 more words under `move` (9,344), while `primary` holds at 9,677.
- **Lattice and joint ceiling (`/004`)** The signed cut score, fragment penalty, regret identity, H/8 to 3H/8 band, atomic witness invariant and 2x capped-primary frame budget verify. Exact O(n(m+1)) DP (`max_hits`, `jointly_attainable`) exposes the `squeeze` marginal-versus-joint gap (3,969 versus 2,041 words). Strongest falsifiers are `squeeze` (0/444 IDs for single paths, 24/444 budgeted pool), `both` (0/444 everywhere) and `track`, where `0.30H` beats revised geometry on words (9,557 versus 9,286 local, 9,142 pool).
- **Collisions and learned scope (`/006`)** Exact 32-band collisions at heights 64 and 128 force balanced error at least 1/2. Horizontal contact separates both while leaving diagonal `(60,61)` versus `(60,63)` colliding. The 1,093-state count, CTC L+r floor, 18-pixel 344 shortage, MAC and memory bounds and interaction D verify.
- **Two-path compatibility (`disagree132.py`)** Valid partitions inside `local | primary` switch branches only at shared cuts, so `blocks` and `reconcile` yield the exact label-aware word ceiling. This post-hoc arm fails with both parents on `squeeze` (1,067 lines wrong in agreement, 395 missed IDs) and expands to 3,150 blocks and 342,808 frames on `track` while trailing `0.30H` on words (9,520 versus 9,557).

## Release blockers versus optional corrections

No release blockers exist because WP-0132 authorizes no training, inference, GPU or product change. Four non-blocking items should be tightened before future execution.

1. Assert `40,742 ink runs` in code if cited as a verified count.
2. Note that `disagree132.py` scores `fields` marginally while `joint` maximizes words, which can diverge whenever `joint < words`.
3. In the provisional linkage score, forbid one run from serving as both anchor and value, define the unlinked null in L and use block DP over 2^B enumeration if disagreement blocks grow.
4. Reconcile `findings.md` (moved anchors in geometry-aware training) with `learned.md` (fixed initial `Order` parser).
