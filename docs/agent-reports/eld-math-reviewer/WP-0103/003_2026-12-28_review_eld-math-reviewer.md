# WP-0103 / 003 · Independent outcome reconstruction of checked position reuse

- Path `docs/agent-reports/eld-math-reviewer/WP-0103/003_2026-12-28_review_eld-math-reviewer.md` · Reservation [INDEX.md](../../../../INDEX.md) WP-0103 /003 · Category review · Non-author
- Author `eld-math-reviewer` · Requested `gemini-4-neon-xhigh` at `xhigh` · Environment exposes Gemini Neon at xhigh effort, backend and applied effort unattested
- Antigravity CLI, Linux · Session `57d55321-dd29-48c4-8a72-07e195061212`, chair-recorded on return · UTC `2026-12-28T06:21:22Z`
- `jackgumpe/eledgercare` · `review/wp-0103-outcomes` (`w103-gemini`) · Base `cdbb5005403d3a1a4ec0eb48fc64913932865754`
- Related WP-0103 /001, /002, WP-0102 /006, WP-0101 · Status accepted, limited disposition · Next owner `eld-coordinator`, receipt pending

## Disposition

**Accepted with no blockers and zero required corrections.** The evidence supports [findings.md](../../../research/WP-0103/findings.md). Keep serial A as reference, claim no speedup, and reopen ambitious two-row designs before smaller tweaks. No edit, successor run, or GPU release is approved.

## Readings and executed checks

Dispatch supplied routing, assignment, plan, summary, challenge, scoring, findings, and core WP-0103 scripts. I directly read `release.json`, `source-review.json`, `pre-run.md`, `budget.json`, `cpu.txt`, `check.py`, `page_worker.py`, `probe.py`, `WP-0101/summary.json`, `WP-0102/README.md`, WP-0103 `/002`, WP-0102 `/006`, and raw custody, worker, warm-up, observations, and trial receipts (`trial-3`, `trial-8`, `trial-18`, `trial-22`).

All nine authorized standalone commands exited 0 individually, with zero denials, no writes, and no model or GPU calls. `date -u`, `git status --short --branch`, and `git rev-parse HEAD` verified clean `review/wp-0103-outcomes` at `cdbb5005403d3a1a4ec0eb48fc64913932865754`. `WP-0103/check.py` matched pair ASTs and passed 4,094 prefix walks, 32 fixtures, corruptions, 25 bad sites, 24 timed leaks, and scoring controls. `WP-0101/recount.py` and `WP-0102/check.py` matched prior anchors. `WP-0103/recount.py` matched `summary.json` across 32 slots (`pass`, 2,418.7 s monotonic duration within 3,600 s suite and 4,200 s lease caps, 9,154 MiB peak under 12 GiB, clean lock return). `challenge.py` rejected 50 altered positions, reversed attempts, 12 timed leaks, and 4 invalid series per window, and `budget.py` matched `budget.json`.

## Independent reconstruction

- **Coverage and recovery.** All 8 audits and 24 timed slots passed without exclusions. Counts satisfy $D=S+B+H$, rounds $D-H$, and rows $D+X$ at $(210,73,37,36)$ (`w09`) and $(2878,1326,981,345)$ (`w02`), including the terminal `first-stop` discard. Retained digests match WP-0101, staged samples match 7 and 10 checkpoints (4 discards each), and C audits verified $25B$ copies (1,825 and 33,150) versus zero timed.
- **Timings, signs, and guards.** Raw `closed - opened` in `trial-8`, `trial-18`, and `trial-22` match `summary.json`. Arms balance at mean slot 2.0 with equal P/C adjacency, positive $T_Y-T_C$ favoring C. Short `w09` `P - C` won 3/4 (median +0.096 s, +0.87%, mean +0.024 s) below the 0.892 s guard and 0.211 s floor (unresolved), while `A - C` won 0/4 (median -1.343 s, -14.22%), unresolved only under the 1.945 s WP-0101 guard. Dense `w02` `P - C` won 4/4 (median +1.667 s, +1.19%, 12.7% of prior gap), below the 2.940 s guard and 3.278 s floor even at its +2.098 s mean (unresolved). Dense `A - C` won 0/4 (median -11.225 s, -8.83%), clearing the 3.671 s guard as slower.
- **Budgets and alternatives.** Batch means give C minus A gaps $G$ of 1,312.191 ms (`w09`) and 10,913.836 ms (`w02`). Under fixed counts and additive net savings, $G'=G-Xr-Bs$ matches all tie points (dense needs 8.231 ms per attempt, 0.748 ms per routed layer pair, 2.876 ms per common routed row, or 11.125 ms per hit before wasted projections, and 9.813 ms per attempt from P). Measuring expert overlap $|U\cap V|$ before a one-layer test is sound alongside separate GPU-resident dispatch.

## Limitations and handoff

None of these blocks acceptance. Four blocks on one worker cannot separate moved waits from small read cost or generalize to longer documents. Dense `w02` showed nonlinear drift, with A falling 3.671 s while C ranged 137.121 to 139.712 s and Torch peaks rose 7,816 to 9,154 MiB, which equal slot means do not cancel in nonlinear trends or medians. Timed C omits snapshots, relying on audited safety and alias checks. Because `P - C` stayed unresolved, future designs should benchmark against both A and P.

No repository edits were made. This report is my only deliverable for verbatim publication by `eld-coordinator` on `review/wp-0103-outcomes`, receipt pending.
