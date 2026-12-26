# WP-0094 / 003 · Independent evidence reconstruction for isolated main projections

- Report path · `docs/agent-reports/eld-math-reviewer/WP-0094/003_2026-12-26_review_eld-math-reviewer.md` ([reservation](../../../../INDEX.md#wp-0094--linux-isolated-attention-projections))
- Category and author · review, eld-math-reviewer · UTC `2026-12-26T08:34:44Z`
- Route and session · Antigravity CLI, Gemini 4 Neon `xhigh` requested, Gemini Neon selected (backend metering and actual effort unexposed), session `95fd0447-3018-4fa4-b18c-01dee1499216`
- Repo and revisions · jackgumpe/eledgercare `review/wp-0094-replay` (`/dev/shm/eld-wp0094-01a2949b/w094-gemini`), base `35ae2b0f09961778fd892df1968a32a9ac7b8deb`, inspected `58746cab2447ff0bbb9d692f547e64954b64be88`
- Related · [WP-0094 / 001](../../eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md), [WP-0094 / 002](../../eld-owner-probe/WP-0094/002_2026-12-26_review_eld-owner-probe.md) · Status · accepted · Next owner · eld-coordinator

## Disposition

**Accepted with no release blockers and no required corrections.** This independent non-author review verifies the sealed WP-0094 evidence and its local speedup verdict (`faster=True`, `recovered=True`) for isolated main Q/K/V graph replay on `w09` hidden rows.

## Supplied readings and performed checks

Dispatch supplied routing, plan, README, /001, /002, release excerpt, WP-0093 `attention.py` and WP-0094 `experiment.py`, `sweeps.py`, `page_worker.py` and `report.py`. I ran only the five authorized commands (`date -u` twice, `git status --short --branch` twice showing clean `review/wp-0094-replay`, `git rev-parse HEAD` confirming `58746cab2447ff0bbb9d692f547e64954b64be88`, `python3 -I -B docs/research/WP-0094/check.py` passing all three groups and `python3 -I -B docs/research/WP-0094/report.py --brief` confirming `2` valid requests and `32` timed sweeps). Native reads inspected `page_lease.py`, `check.py`, `release.json`, `source-review.json`, `checks.json` (`26` files), `summary.json`, raw WP-0094 receipts, WP-0086 `series.py`, WP-0087 `study.py`, WP-0091 `replay.py` and `allocator.py`, and WP-0093 `findings.md` and `trace-35.json`. I did not run `--torch-cpu` or `--render` because those flags sit outside my permitted commands. No denials, writes or external calls occurred.

## Timing reconstruction, controls and supervisor impact

Recomputing all `32` `[a, b, c]` clocks from raw `sweeps.json` in fixed order (`ABAA BAAA BAAA AAAB AAAB AABA AABA ABAA`) matches every `issue_ns`, `drain_ns` and `total_ns` entry in `summary.json` to the nanosecond.

On `total_ns`, `B` wins `8/8` pairs (`4/4` `AB`, `4/4` `BA`), saving `11.588–20.748 ms`, with medians `A=119.477 ms`, `B=107.146 ms`, `d=12.915 ms` (`10.827%`) and totals `974.255` vs `863.794 ms` (`net=110.462 ms`). Block `q` values (`12.720`, `12.581`, `12.269`, `17.661 ms`) yield balanced `m=12.651 ms`, `V=0.226 ms`, `O=0.645 ms` and `hurdle=1.290 ms`. Repeat `AA` controls split `4/8` (`m=0.223 ms`, `veto=False`) with `floor=1.305 ms` from Rounds 0–1 (`+1.426`, `-1.184 ms`). Thus `m` clears both gates by `9.7–9.8×` (`sign=1`). `issue_ns` agrees (`8/8`, median `d=12.883 ms` or `10.805%`, `m=12.622 ms`, `hurdle=1.283 ms`, `floor=1.304 ms`, `sign=1`). Drain stays tiny without reversing issue (`0.032–0.035 ms` on `B` vs `0.058–0.071 ms` on `A`). Preceding-`A` savings are positive `8/8` (`11.209–14.574 ms`, sum `101.254 ms`), and `following` splits `4/8` (median `-0.0003 ms`), showing no carryover. Acquisition (`5.977 ms` across `12` nested captures) plus disposal (`0.372 ms`) costs `C=6.349 ms`, leaving `paid=104.112 ms` and paying back `C` in one sweep.

Only two `observations.json` polls overlapped the `3.76 s` timed window (Sample 18 in `AA` Sweep 7 and Sample 19 in `AA` Sweep 24), neither causing a spike. A `372 ms` transient during Sweeps 27–29 (`A` `+9 ms`, `B` `+7 ms`) fell between Samples 19 and 20 and widened Block 3 (`q=17.661 ms`, `r=-3.087 ms`) without biasing median `m` or the `8/8` win pattern.

## Parity, counts, fairness and resource custody

Both arms share one loop, input tuple and output release in `sweeps.py`, keeping inline calls on `A`, the bound WP-0093 `project` closure on `B`, and setup and audits outside clocks. Slot 1 matches stock `output-9.json`, router digests and WP-0093 `trace-35.json` digests with invariant weights. Excluded `ABB` parity confirms `7,560` byte checks, `32,808` distinct storages, `24` boundary checks, `2,520` full `B1` rechecks and unchanged `hashes==final`. Final `counts` reach `2,100`/layer (`0` on `A`, `210` across `10` `B` sweeps excluding setup), weak references drop from `60` to `0` (`72` to `0` for router), pools `13–24` stay disjoint from router pools `1–12` on side stream `1`, and timed reservations stay flat at `7,610,564,608 B` with `0` retries. `release.json` (`source` `8b483514...`, `release_commit` `01b424a1...`), `terminal.json` (`45.7 s`, exit `0`) and `return.json` verify GPU (`7,614 MiB` peak owned), disk (`10.43 GiB` min free, `1.58 MiB` peak dir, `7,581 B` log), retirement and lock-return guards.

## Scope boundary and next direction

WP-0094 proves guarded main Q/K/V replay genuinely finishes `~12.7–12.9 ms` (`~5.0–5.1 µs`/visit) faster in isolation, disproving the claim that Python guards, copy and clones exhaust the saving. Optional limitations include absent decode consumers, one synthetic input on one GPU, idle cached pools and omitted local `--torch-cpu` and `--render` runs. Because `12.7 ms` is only `~0.14%` of a `9.2 s` WP-0093 request (`~6.3 ms` net after fresh setup) inside a `112.0 ms` repeat floor, this does not establish a full-document gain. Keep router-only replay, skip retesting these three projections alone on full documents, and run the planned multi-core CPU placement variance study next before wider capture boundaries. This inline report is my sole change, pending verbatim publication and remote receipt by `eld-coordinator`.
