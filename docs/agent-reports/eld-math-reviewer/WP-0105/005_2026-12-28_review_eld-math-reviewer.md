# WP-0105 / 005 · Independent evidence and capability review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0105/005_2026-12-28_review_eld-math-reviewer.md`
- Reservation and category: INDEX.md WP-0105 / 005, review
- Author: `eld-math-reviewer`
- Route: Requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI. Runtime reported Gemini Neon with xhigh selected (effort requested only)
- Session and UTC: Chair receipt (local `bc83f94c-aae9-4cdb-b0d3-dbc746a674f2`), 2026-12-28T07:38:02Z
- Branch and base: `jackgumpe/eledgercare`, `review/wp-0105-outcomes` at `1967171486f4d82b7c8c3296b6cd5dcee1114a7c`
- Status and next owner: accepted, `eld-coordinator`

## Disposition

**ACCEPT** `docs/research/WP-0105/findings.md` with no release blockers and no corrections required. I authored none of the WP-0105 code or evidence.

## Independent reconstruction

**Exactness and failures.** Across 2,070 real rounds (3,469 rows, 246 w09 and 3,223 w02) and 16 forced cases (30 rows), seven stages hold 31,744 BF16 words per row. Live gate replays, bank oracles, and MLP boundaries matched all 2,070 rounds. Gather matched 110,119,936 real words, 952,320 forced words, and 1,413 split-pair replays. Both arms passed 16 tagged cases and rejected six invalid controls each, while paired CPU counts matched all 1,413 pairs (`counts_ok` true). Grid failed 1,951 of 2,070 real rounds (451 final outputs, 1,784 of 4,440,320 final words) and all 16 forced cases, matching `grid-split` on every pair. Its first mismatch on singleton `forced-one` at gate offset 1,863 (slot 2, index 71) changed `0xbd31` (−177/4096 = −0.043212890625) to `0xbd30` (−176/4096 = −0.04296875), proving singletons fail and disqualifying grid timing.

**Overlap and timing.** Across 15,389 layer pairs, 9,630 (62.58%) were disjoint and 9,939 of 184,668 logical expert reads (5.382%) repeated. Direct arithmetic on raw `trial-7.json` confirms the block screen. On `forced-aligned`, `gather` beat `gather-split` 8/8 with median saving 1,362,328.5 ns (85.15 µs) above the 746,706 ns (46.67 µs) range. On `w09-1`, `gather` beat `native` 8/8 with median saving 7,426,245 ns above the 843,267 ns range (2.97×). Gather beat native in all 9 cases (2.53–2.97× real), `gather-split` beat native in all 7 pairs, paired counts beat native only on `forced-share2a` (6 unresolved), and 12-slot gather beat split only on `forced-aligned` (all 4 natural pairs unresolved).

**Memory and custody.** One bank is 440,401,920 bytes (420 MiB), eleven duplicate banks add 4,620 MiB, and `trial-5` peaked at 8,038,383,616 bytes (7,666 MiB), leaving 2 MiB under 12 GiB if additive. Release `674b8f1f1b587fd39f4e78b793106db29f665cd3` binds accepted source `c9e0a9f56840d1c48da2a7089395061e192d796b` (`004` at `63d5b0faa6090f095702f7b916516270082733d5`). All eight slots completed in 484.39 s with verified retirement and lock return.

## Scope, limitations, and next step

The capability claim covers only isolated layer 1 replay on two synthetic windows with CPU graph submission and validity fencing, with no whole-window gain shown. Optional non-blocking limitations are untimed natural nonzero-overlap pairs, warmed repeated clocks bundling graph and copy effects outside surrounding layers, higher reservations in `trial-6` (8,274 MiB) and WP-0103 (9,154 MiB) if banks duplicate weights, and intermediate checks anchored to `resident.reference` rather than logged live intermediates. A reversible serial-only layer 1 test next is supported, reverting to fixed feed-forward pairing if in-context gain vanishes.

## Verification

On clean HEAD `1967171486f4d82b7c8c3296b6cd5dcee1114a7c` I ran standalone `date -u`, `git status --short --branch`, `git rev-parse HEAD`, and separately `python3 -I -B` on `docs/research/WP-0105/` scripts `check.py`, `fixtures_test.py`, `recount.py`, and `crosscheck.py`. All exited 0, 6 fixture tests passed, and both readers matched `summary.json` and `crosscheck.txt`. Beyond supplied readings, I inspected `resident.py`, `slot.py`, `check.py`, `fixtures_test.py`, `page_worker.py`, `page_lease.py`, `release.json`, `source-review.json`, `summary.json`, `crosscheck.txt`, reports `001`–`004`, and raw evidence (`trial-0`–`trial-7`, `opening`, `terminal`, `return`, `observations`). No writes, hardware runs, or denials occurred.

## Handoff

This report is my only change. `eld-coordinator` should publish it verbatim on `review/wp-0105-outcomes` (receipt pending).
