# WP-0078 / 003 · Independent evidence reconstruction

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0078/003_2026-12-22_review_eld-math-reviewer.md` · category review · INDEX WP-0078 / 003
- **Author** eld-math-reviewer · requested `gemini-4-neon-xhigh` effort `xhigh` via Antigravity CLI (exposed Gemini Neon, session `8a59353a-e3d2-430f-95eb-0b49b2fcaf3a`, chair records session on return, effort requested only)
- **UTC** 2026-12-22T17:10:43Z · jackgumpe/eledgercare · `review/wp-0078-replay` · w078-gemini
- **Revisions** base `6e6642525e895e5ef75e91a1790673895896dc00` · inspected `7df5bdcc2e63f254c7c2c716434529666ccae785` · source `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4` · release `0dbfb31c081e84633a5eb941875dd41a7e61c6d0`
- **Reviewed** WP-0078 / 001, WP-0078 / 002 · **status** accepted · **next owner** eld-coordinator

## Summary

Independent review with no prior design, coding, or execution role. **Disposition is accepted with zero release blockers and no corrections needed.** Both pages pass isolated replay. Complete requests are **unresolved** on `short` and **pass (faster)** on `order`, judged separately without pooling. Results warrant carrying this ordered no-sort path forward as a bounded Linux research candidate, not production code.

## Supplied versus performed

Dispatch embedded routing files, plan, assignment, README, report 001, `release.json`, and core scripts. At clean `7df5bdcc2e63f254c7c2c716434529666ccae785`, without writes, GPU runs, or `--torch-cpu`, I executed `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0078/check.py` (exit 0), and `python3 -I -B docs/research/WP-0078/report.py` (exit 0, verified 338 `checks.json` hashes and `summary.json`). I inspected WP-0078 scripts, HF sources, report 002, coordination JSON, and raw evidence (`opening`, `terminal`, `return`, `loaded`, `verified`, `platform`, `fixtures`, `cutoff`, `observations`, `valid-0,1,19`, `trace-1..3,19..21`, both `replay.json`, `sequence-0..5`, `time-3..6,21..24`).

## Verification and arithmetic

**Widths, parity, capture, and exclusions.** With 279 prompt tokens, `short` (100 IDs, 1,200 rows) matches widths 9–12 (108, 384, 384, 324 rows, 12,924 FP32 values, 4 builds, 96 hits per layer) and `order` (222 IDs, 2,664 rows) matches widths 9–16 (108, six 384s, 252 rows, 33,804 values, 8 builds, 214 hits), keeping row 107 to 108. Fixtures passed 200 routes, 15 rows, and 15 cutoffs (`zero_sort_changes` 1 of 2, matching outputs). Diagnostics G and H matched bytewise over five stages and 12 layers (`zero_permutations` 0, 0), linking capture hashes (`df5cd1e7...`, `da92fab4...` and `116602f3...`, `a0e60854...`) to `replay.json` and all 26 sequences. Outputs matched WP-0074 slot 1 (`31238a3c...`, 18 `short`), slot 3 (`210d7efa...`, 18 `order`), and WP-0067 warm slot 0 (`75044bef...`). Warm-up, G, H, and replay 0–1 stayed excluded, timed slots kept `gate` null, and flattening stayed untimed.

| Phase | Wins (AB, BA) | Median pair saving / % | Median block `m` | `V` / `O` / hurdle | Decision |
| --- | --- | --- | --- | --- | --- |
| `short` local | 12/12 (6, 6) | 52.548 ms / 13.970% | 53.699 ms | 4.503 / 5.398 / 10.796 ms | Pass (faster) |
| `short` request | 6/8 (2, 4) | 56.431 ms / 1.177% | 55.134 ms | 37.031 / 30.309 / 74.062 ms | Unresolved |
| `order` local | 12/12 (6, 6) | 113.144 ms / 13.550% | 114.844 ms | 8.862 / 10.887 / 21.774 ms | Pass (faster) |
| `order` request | 8/8 (4, 4) | 126.896 ms / 1.257% | 141.033 ms | 59.367 / 23.267 / 118.735 ms | Pass (faster) |

Every block mean is positive (min `q` 47.815, 8.654, 98.138, 64.172 ms). Median paired percentage uses individual pair ratios `100(A-B)/A` rather than `m` divided by median A (14.287% and 13.606% locally, ~44.7 and ~43.1 µs per row, 1.153% on `short` and 1.387% on `order` requests).

- **Raw Block 1 checks.** On `short` (`time-3..6`), `4,815,754,830-4,705,553,847=110,200,983` ns (AB) and `4,783,597,776-4,728,367,828=55,229,948` ns (BA) yield `q1` 82,715,465.5 and `r1` 27,485,517.5 ns (local `sequence-2..5` gives `q1` 47,815,050.0, `r1` 4,145,660.0 ns). On `order` (`time-21..24`), `10,200,159,003-10,008,182,115=191,976,888` ns (AB) and `10,141,962,947-9,968,126,410=173,836,537` ns (BA) yield `q1` 182,906,712.5 and `r1` 9,070,175.5 ns (local `sequence-2..5` gives `q1` 120,805,950.5, `r1` -11,554,249.5 ns).
- **Missed screen, stopping, and return.** `short` requests fail win-count (6/8, two AB losses) and margin (55.134 vs 74.062 ms) while slowdown fails, defeating the `short` full-request saving claim without showing slowdown or equivalence since the ~54 ms local gain sits below request jitter. Local passes opened all 37 slots, `check.py` verified all four hold schedules offline, and across 334.29 s (16.54 s load, 164 samples) caps held (7,428 MiB VRAM, 6.98 GiB reserved, 17.23 GiB free disk, 1.72 MiB run dir, 29,814-byte log, unchanged weights and platform) with clean service, worker, GPU, and lock return in `return.json`.

## Optional limitations (not blockers)

- Fixed `short`-then-`order` sequence and differing lengths confound width and length.
- `order` request margin is modest (1.19x) amid a ~250 ms dip in slots 31–34, though omitting Block 4 still clears its hurdle (99.160 vs 69.976 ms).
- Single RTX 5070 Ti CUDA 13.0 host with WP-0071 reuse, no confidence bounds, unexercised live holding. Chair `systemd`, `cmp`, and `--torch-cpu` checks were not re-run.
- An unordered caller, floating-point drift on new builds, or a verified slowdown elsewhere would alter retention.

## Handoff

This report is the only change, with no corrections needed. Next owner eld-coordinator for verbatim publication on `review/wp-0078-replay`, remote receipt check, and disposition to Jack. Publication receipt is pending.
