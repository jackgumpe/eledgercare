# WP-0087 / 003 · Independent reconstruction of Linux observer timings

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0087/003_2026-12-24_review_eld-math-reviewer.md`
- Reservation / category / author: [INDEX WP-0087](../../../../INDEX.md#wp-0087--linux-decode-timing-and-observer-cost), review, `eld-math-reviewer`
- Route / session: Requested Gemini 4 Neon at extra-high effort via Antigravity CLI, session `3fc94708-58c4-417e-bf7d-173f17f70843` (chair records on return). Backend model and effort are not independently verified.
- UTC / branch / revisions: 2026-12-24T16:00:28Z, `jackgumpe/eledgercare` `review/wp-0087-replay`, base `0214798c3fb50ead10b78a53bf38b1759d75c768`, inspected `5ce45d6445e99b609cb13931f2a41f3c36ddb1a7` (clean)
- Related pins: [001](../../eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md), [002](../../eld-owner-probe/WP-0087/002_2026-12-24_review_eld-owner-probe.md) (`90ff033819b29173506793a825681992f2ae8512`, source `6b809c83f58bbc13267c8c4bfbb30e53dd646f99`), release `acdbc8cd1a1b53edba8d809b77af733b000af7e8`
- Status / next owner: accepted (unresolved empirical study, no blockers), `eld-coordinator`

## Disposition

**Accept the WP-0087 evidence and reconstruction as a valid unresolved study.** I found no release blockers, arithmetic errors, parity defects, or return failures, with no source change required. All 69 slots finished in `786.5 s` within limits with exact stock outputs (or the six-field `L` projection), 422 intact evidence hashes, and verified lock and GPU return. Under the pre-registered rules, none of `N`, `L`, or `D` clears `U`, and no host region clears the leader margin.

## Reconstructed arithmetic

Hand-checking all 24 prior WP-0086 `B` documents reproduced `/001` medians (`A`, `R`, `E`) at `312.437`, `299.310`, `289.283 s` whole-document, `49.311`, `47.140`, `45.493 ms/ID` decode, `49.344`, `47.261`, `45.414 ms/ID` on `w09`, and `558.779 ms` between documents 9 and 10.

In WP-0087, `F/F` had no placebo pass (4/8 positive, 2 per order, decode `m = -41.728` vs `203.774 ms` hurdle). Its repeat floor `U` hit `347.530 ms` elapsed and `358.847 ms` decode from block 4, where identical adjacent slots 53 and 54 differed by `566.412 ms` (`570.311 ms` decode) versus `76.210` to `182.603 ms` in blocks 1 to 3. Table values are in ms (`d = F - X`).

| Arm | End | Med d | F>X (AB/BA) | AB / BA | m | Hurdle | Result |
| --- | --- | ---: | --- | --- | ---: | ---: | --- |
| F | Elap | -56.509 | 4/8 (2/2) | -66.1 / -12.7 | -39.410 | 220.328 | Open, U=347.530 |
| N | Elap | +11.831 | 5/8 (3/2) | +46.6 / -1.0 | +28.093 | 224.336 | Unresolved (open) |
| L | Elap | +215.121 | 8/8 (4/4) | +180.1 / +241.3 | +212.023 | 187.273 | Unresolved (<=U) |
| D | Elap | -315.715 | 0/8 (0/0) | -327.8 / -315.7 | -317.954 | 152.878 | Unresolved (<=U) |
| L | Dec | +210.040 | 8/8 (4/4) | +176.2 / +234.9 | +207.191 | 173.554 | Unresolved (<=U) |
| D | Dec | -307.738 | 0/8 (0/0) | -327.4 / -304.9 | -312.749 | 152.367 | Unresolved (<=U) |

Both `L` (faster) and `D` (slower) cleared the balanced screen in all eight pairs and both orders, failing solely on `|m| <= U`. Only `6.3` to `8.5 ms` of `L`'s saving lay in the tail. The 25 `D` region totals summed exactly to `86,202,373,805 ns`. `attention_input` led `expert` in every call (median `1,379.286` vs `1,226.763 ms`), yet its smallest gap (`126.949 ms`) missed the `719.767 ms` threshold (round 8 `|D-F| = 719.767 ms`, decode `U = 358.847 ms`), leaving the ranking open.

## Interpretation, limits, and next experiment

Narrowly, adjacent identical-call jumps up to `570 ms` inside decode swamp both the ~`2%` `L` layer-hook signal and ~`3%` `D` probe cost, despite steady GPU clocks (`2,947` to `2,962 MHz`), cooler late temperatures (`47` to `48 C`), and `99.5%` to `99.8%` thread CPU occupancy. Observer hooks cannot explain the ~`49.8 ms/ID` decode cost or WP-0086's drift.

Optional limitations (not blockers) remain. `measure.py` omits `/001`'s callback-count sensitivity (`2,520` marks/call for `attention_input` versus `13,860` for `expert` and `16,170` for `dispatch`, averaging ~`3.7 us/mark`). Minimal optional correction is noting those mark counts beside the open ranking in chair findings. `U` bounds no future noise, `D` host spans mix CPU work with async CUDA waits, unresolved `N` does not prove zero cost, and `BA` carryover is partly unbalanced (`12` to `22 ms` order gap on `D`).

Next, isolate the `350` to `570 ms` decode jumps before any model or observer edit. Run a short paired `F/F` `w09` control comparing default scheduling to single-core CPU pinning with read-only context-switch and GC counters plus one start-to-stop CUDA event pair (no interior barriers), testing whether host scheduling pushes `U` above `200 ms`.

## Verification and independence

Supplied readings covered routing, plan, assignment, README, `/001`, release excerpt, and six WP-0087 scripts. I ran `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0087/check.py` (passed, decorator stand-in), and `python3 -I -B docs/research/WP-0087/report.py --brief` (passed 422-file seal and summary replay), plus native reads of `/002`, `check.py`, `series.py`, `chronology.py`, `paired_observer.py`, pinned model lines, `source-review.json`, `release.json`, `checks.json`, `summary.json`, `output-12.json`, `trace-{5,8,12}.json`, 14 `time-*.json` files, and the eight lifecycle receipts (`opening` to `return`). Not run were `--render`, `--torch-cpu`, live GPU/model calls, or extra shell scripts. No tool call was denied. I authored no WP-0087 design, code, release, or data, though I ran chair scripts after inspecting their logic and recomputing decisions by hand. Remote receipt is pending `eld-coordinator`.
