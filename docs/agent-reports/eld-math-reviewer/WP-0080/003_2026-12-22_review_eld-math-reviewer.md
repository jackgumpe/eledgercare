# WP-0080 / 003 Independent evidence reconstruction of six-ID expert dispatch

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0080/003_2026-12-22_review_eld-math-reviewer.md`
- Reservation: [INDEX.md WP-0080 row 003](../../../../INDEX.md#wp-0080--six-selected-experts-on-native-linux) · Category: review
- Author: `eld-math-reviewer` (independent outcome reviewer, prior WP-0079 advice only, no WP-0080 authoring)
- Route: Gemini 4 Neon via Antigravity CLI, xhigh requested only (runtime unexposed), session `9bd27406-226d-4ed5-a15b-958efeccb4c3` (chair records)
- Timestamp: 2026-12-22T20:39:34Z · Branch: `jackgumpe/eledgercare` · `review/wp-0080-replay` (`w080-gemini`)
- Revisions: base `5fb0bd2390f81fe938babf6725a8d6d9b8c9a016`, clean inspected `741b988c539c4441d9249275f7b1e24904ef4901`, live source `f5359e49639df3d4327c49295c61e5a3cc4d78bd`, release `71024c8eea0314179ed12273cfe6663bdb0d7e01`, offline fix `b7af6a5a0efc08a23def7ad275704c99a8521b32`
- Related: WP-0080 /001, WP-0080 /002, WP-0079 proposal and findings
- Status: accepted · Next owner: `eld-coordinator`

## Disposition

I **accept** the WP-0080 outcome on page 7 of the synthetic materials order and **accept** the offline import fix `b7af6a5a0efc08a23def7ad275704c99a8521b32` in `report.py`. There are no release blockers, no discrepancies, and no required corrections.

## Supplied readings and my own work

Supplied readings provided the routing and reporting guides, WP-0080 assignment, plan, README, `/001`, `release.json`, `series.py`, `dispatch.py`, `probe.py`, `report.py`, `page_worker.py`, the chair's pre-fix in-process summary note, and an optional descriptive sensitivity script inspected without running.

I executed only the five permitted commands. `date -u` returned `2026-12-22T20:39:34Z`, `git status --short --branch` showed a clean tree, and `git rev-parse HEAD` gave `741b988c539c4441d9249275f7b1e24904ef4901`. `python3 -I -B docs/research/WP-0080/check.py` printed `PASS`, and `python3 -I -B docs/research/WP-0080/report.py` exited zero while matching `summary.json` and all 134 files in `checks.json`. I also read `check.py`, `page_lease.py`, `/002`, `source-review.json`, `rasters.json`, `checks.json`, `summary.json`, WP-0078 `series.py`, `comparison.py`, and `isolate.py`, WP-0074 `inputs.py`, WP-0079 `proposal.md` and `findings.md`, native `hf-_sparse_base_impl.py.txt` lines 745–835, and raw evidence (`opening`, `terminal`, `return`, `observations`, `platform`, `loaded`, `verified`, `fixtures`, `cutoff`, `time-0..20`, `trace-1,2,5,6,15,16,19,20`). No denials occurred. I ran no Torch, GPU, model, writes, delegation, or historical `git show` diffs.

## Offline import fix

`WP-0074/inputs.py` prepends `WP-0074` onto `sys.path` during import. Importing `inputs` before `series` in standalone `report.py` therefore shadowed local `WP-0080/series.py`, while `check.py` avoided this by binding `WP-0080` first. Moving `from inputs import validate, expected_rgb` below `from series import (...)` loads local `series.py` first, restoring `WP-0080` to `sys.path[0]`. Neither `page_worker.py` nor `page_lease.py` imports `report.py`, leaving live source, release binding, and formulas unchanged.

## Reconstruction of timing, parity, controls, and return

Raw `time-5..20.json` and `trace` records reproduce `summary.json` and `WP-0078/series.py` `decide` to the nanosecond. Seven of eight pairs favor B, with 4/4 AB wins (`215.915`, `141.575`, `113.199`, `204.342` ms, median `172.959` ms) and 3/4 BA wins (`74.790`, `109.871`, `-22.161`, `127.222` ms, median `92.331` ms). Totals are `79,961.941` ms for A versus `78,997.188` ms for B (`+964.753` ms, `1.207%`), with pair median `+120.210` ms (`+1.204%`).

All four block means `q` are positive (`145.353`, `125.723`, `45.519`, `165.782` ms), yielding `m = 135.538` ms (`135,537,858.5` ns) and `V = 20.029` ms. Order half-differences `r` are positive in all four blocks (`70.562`, `15.852`, `67.680`, `38.560` ms), giving `O = 53.120` ms and `hurdle = 2*max(V, O) = 106.240` ms (`106,240,361.0` ns). Because `7 >= 7`, `min(4, 3) >= 3`, all `q > 0`, and `m > hurdle` by `+29.297` ms, the request screen passes (`advance = True`, `slowdown = False`).

Phase additivity holds exactly per pair and overall (`28.605 + 932.858 + 3.290 = 964.753` ms). Decode (`post_first_ns`) wins 7/8 pairs, accounts for `96.69%` of total savings, and has all four block means positive (`144.616`, `121.300`, `35.637`, `164.876` ms, block median `+132.958` ms), passing `decode_positive` and `supported`. Pre-choice (`+1.977` ms block median) and tail (`+0.484` ms) remain small.

Warm-up `W` matches WP-0067 `output-0.json`, fixtures and cutoff pass, and all 20 `order` slots match archived `WP-0074/evidence/output-3.json` byte-for-byte with `triton` prefill, ordered Entmax, WP-0071 cache reuse (8 builds, 214 hits per layer), and full restoration. Diagnostics `G` and `H` verify exact parity over 2,664 attention visits and 2,442 MoE visits (14,652 expert calls), 0 scalar reads, and logical schedule reads falling from `1,250,304` to `117,216` bytes (`512` to `48` bytes per visit). Timed slots use matched wrappers with no probes. All 21 slots completed in `237.66` s within the 3,600 s lease (`7,430` MiB peak GPU, `6.98` GiB Torch reserved, `16.87` GiB min free disk, `1.49` MiB run directory), with unchanged router weights, inactive unit, absent worker processes, zero compute jobs, and returned lock.

## Optional limitations and open questions

None of these limits block acceptance. First, `r > 0` in every block (`AB` median exceeds `BA` by `80.628` ms), and slot 15 (`B`, `10,064.83` ms) shows a transient slowdown driving the lone loss. Hand evaluation of the supplied leave-one-block-out script keeps `m > hurdle` when omitting block 1 (`125.723 > 80.118` ms), block 2 (`145.353 > 135.360` ms), or block 3 (`145.353 > 77.121` ms), whereas omitting block 4 drops `m` to `125.723` ms below `2*O = 135.360` ms. Second, the single-read guard runs only in `H`, and Python read counts cannot separate count-kernel removal, host loop work, payload size, and synchronization waits. Third, one synthetic page (`P = 279`, `N = 222`) yields no confidence bound, accuracy claim, generalization to other inputs or longer prefixes, or automatic next change.

## Handoff

No files were modified. This inline report is returned for verbatim publication by `eld-coordinator` on `review/wp-0080-replay` (remote receipt pending). No corrections are needed.
