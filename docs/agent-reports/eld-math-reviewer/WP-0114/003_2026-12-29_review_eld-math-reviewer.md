# WP-0114 / 003 Independent score and mathematics review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0114/003_2026-12-29_review_eld-math-reviewer.md`
- Reservation and category: `INDEX.md` WP-0114 / 003, review
- Author and route: `eld-math-reviewer`, requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI, actual model Gemini Neon, applied effort not exposed
- Session and UTC: `73edfab4-d5a4-447a-9455-5c504c533896` (chair records on return), `2026-12-29T14:27:24Z`
- Branch and base: `jackgumpe/eledgercare`, `review/wp-0114-outcomes` (`w114-gemini`), `21c88c1c76e70f28a9b0430590b75669e1b2fc81`
- Reviewed: WP-0114 / 001, WP-0114 / 002, `boundary.md`, `findings.md`, outcomes
- Status, publisher and next owner: accepted, published verbatim by `eld-coordinator` (receipt pending), next `eld-coordinator`

## Disposition

**Accepted.** The scores, masks, control, boundary proof and limits in `findings.md` and `boundary.md` hold on the archived records. No release blockers exist and no corrections are needed. This session authored none of the reviewed work.

## Reconstruction

**Masks, prefixes and ties.** `recount114.py` and `crosscheck.py` independently decode all 12 float32 vectors (129,280 finite logits each) and verify every SHA-256 digest, uint32 prefix, call count and byte-level mask diff. The repeat rule masked only the excluded ID to negative infinity and the page rule masked only EOS ID 1, matching source lines 583–625. All four outputs match all four WP-0113 passes across 11,562 IDs. Every unguarded, page-only and native maximum is unique (`ties = 1`), leaving CUDA tie-breaking unused.

**Failures and control.** Removing one candidate makes the page-only versus native rule exact. On pages 67, 124 and 184, space ID 223 led both rankings at 51.5, 49.5 and 44.25, giving gaps of +36.3125, +34.9375 and +24.875 over emitted runners-up (comma 14 at 15.1875, `poly` 59799 at 14.5625 and 19.375) and native margins of 0.8125, 0.25 and 6.375. On valid page 4, `271` (17508 at 40.0, runner-up 13587 at 39.25, margin 0.75) beat blocked `230` (11342 at 22.875) by −17.125, confirming exclusion alone need not change selection.

**Boundary and scope.** `boundary114.py` and 18,396 exhaustive cases confirm four 34-ID matches across 64 streams and 24,565 emissions. Payload length (26 IDs on page 4 versus 27 on failures) shifts header overlap from six IDs (distance 41) to five (distance 42). Length 33 contradicts archived emissions at 235, 446, 655 and 863. Length 35 has zero archived matches, yet emitting space at the failures would extend each match to 35 IDs and bar earlier coordinates 434, 638 and 842 at `j+1` within the 1,024-ID window. `findings.md` confines its proof to one-step local substitution without claiming recovery.

## Checks and readings

| Standalone command | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch`, `date -u` | Clean at `21c88c1c76e70f28a9b0430590b75669e1b2fc81` |
| `sha256sum --check --quiet` on `offline-inputs.sha256` | Exit 0, 255 inputs intact |
| `check114.py`, `boundary114_test.py` | 7/7 and 7/7 passed |
| `boundary114.py` | 64 streams, 24,565 IDs, 4 matches |
| `recount114.py`, `crosscheck.py`, `negative.py` | Matched `summary.json`, `crosscheck.txt`, `negative.txt` (29 faults rejected) |

All 10 allowed commands ran separately under `python3 -I -B` where applicable. Routing, plan, `summary.json`, `boundary.md`, `findings.md` and core scripts were supplied readings. I directly read native source lines 583–625 and 1126–1205, `boundary114_test.py`, `negative.py`, `negative.txt`, `crosscheck.txt`, `offline-inputs.sha256`, `release.json`, `source-review.json`, `worker114.py`, `cpu114.py`, `/001`, `/002`, WP-0113 `findings.md`, `mechanism.json`, `raw113.py` and evidence metadata JSONs.

## Limitations and handoff

No release blockers remain. Optional limitations disclosed in `findings.md` are single-replay Stock scope, unsaved WP-0113 logits, uninstrumented Eleven, unmeasured post-step recovery and observer synchronization ruling out timing claims. No command was denied and no writes, delegation, model, GPU or environment checks ran. Direct `cmp` on `boundary.json` and `git log` on cited intermediate SHAs were outside the allowed commands, though `crosscheck.py` checked `boundary.json` conflict fields against `mechanism.json`. This report is the sole change. `eld-coordinator` should publish it verbatim and proceed to WP-0114 / 004.
