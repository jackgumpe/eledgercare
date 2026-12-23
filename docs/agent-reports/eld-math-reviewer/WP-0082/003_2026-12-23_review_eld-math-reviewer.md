# WP-0082 / 003 Independent evidence reconstruction (reversed three-page comparison)

- Report: `docs/agent-reports/eld-math-reviewer/WP-0082/003_2026-12-23_review_eld-math-reviewer.md`, [INDEX WP-0082](../../../../INDEX.md#wp-0082--linux-reversed-order-dispatch-check), category review
- Author: `eld-math-reviewer` (independent), `2026-12-23T14:40:22Z`, requested Gemini 4 Neon at xhigh via Antigravity CLI, actual backend and effort unexposed locally, session `0221caff-f042-43c1-8061-d8604cd63f5f` (chair records CLI session)
- Revisions: `jackgumpe/eledgercare` `review/wp-0082-replay` (`w082-gemini`), base `532f1618197ce7b67f548ad1755a5527a245ee69`, inspected `c45bb13693bfddbbaf45d07b01056364bee3fdcd`, design `39a43009aeeeea24138b78814615e86b9b590c84`, source `e8ad7dcb18bb9582c6ead491dad412e4fdb6b913`, review `ae4b9a1946b45499158ed912c627e7764e43d6d6`, integrated `4d13c3723b0feabcb0130fd247040cda5e79a05c`, release `2a3d92b9d2d664861f67108c255c9f6d3f465db5`
- Reviewed: [WP-0082 / 001](../../eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md), [WP-0082 / 002](../../eld-owner-probe/WP-0082/002_2026-12-23_review_eld-owner-probe.md), status accepted, next owner `eld-coordinator`

## Disposition

I **accept** WP-0082 evidence and replay at `c45bb13693bfddbbaf45d07b01056364bee3fdcd`. Primary timing is **unresolved** (`advance`, `slowdown` and `supported` false), retaining native dispatch on three pages without promoting six-ID beyond WP-0080. Secondary recurrence is **unflagged** (`0/8` pairs). No release blockers or corrections apply.

## Supplied readings and own checks

Supplied readings covered routing guides, WP-0082 assignment, plan, README, `/001`, `release.json`, `series.py`, `report.py`, `page_worker.py` and WP-0080 `dispatch.py`/`probe.py`. I ran only the five authorized standalone commands, confirming `2026-12-23T14:40:22Z`, clean `review/wp-0082-replay` at `c45bb13693bfddbbaf45d07b01056364bee3fdcd`, `PASS` from `python3 -I -B docs/research/WP-0082/check.py` and exit 0 from `python3 -I -B docs/research/WP-0082/report.py` matching all 134 `checks.json` hashes and `summary.json`. I also read `check.py`, `page_lease.py`, `/002`, `source-review.json`, `rasters.json`, `summary.json`, `checks.json`, WP-0077 `series.py`, WP-0081 `findings.md`/`summary.json` and raw WP-0082 lifecycle, observations, platform, fixtures, cutoff, `output-1`, `raw-1`, `time-5..20`, `trace-1,2,6,11..16`. Zero denials, and no `--torch-cpu`, Torch, GPU, model, network, write or delegation work, leaving pre/post CPU parity on chair records.

## Order, timing and recurrence reconstruction

Slots 5–20 execute `BA, AB, AB, BA` twice, reversing every timed arm from WP-0081. Swapping complete pairs within each block feeds WP-0077 `decide` while keeping `A`/`B` labels, block means `q`, order contrasts `r` and chronological phases exact. Raw `time-5..20.json` and traces match `summary.json`. `B` won 7/8 pairs, 3/4 `AB` (`+530.872`, `+237.905`, `-420.503`, `+460.399`, median `+349.152` ms) and 4/4 `BA` (`+146.602`, `+497.934`, `+140.686`, `+207.222`, median `+176.912` ms). Totals are `87,747.129` (`A`) vs `85,946.011` ms (`B`), saving `+1,801.118` ms (`+2.053%`), pair median `+222.564` ms (`+2.050%`). Block means `q` (`+338.737`, `+367.920`, `-139.909`, `+333.811`) give `m` `+336.274`, `V` `17.054`, `O` `161.075` and hurdle `322.149` ms (`r` `+192.135`, `-130.014`, `-280.595`, `+126.589`). `B` cleared wins and margin (`+14.125` ms), yet missed `advance` solely on negative Block 3 from Pair 6 (`B16`, `-420.503` ms), while slowdown failed all gates. Phase savings sum exactly (`+32.614` pre-choice, `+1,764.993` decode, `+3.511` tail ms), decode block median `+324.428` ms (`decode_positive` true).

Flanks `[69,101)` and `[165,197)` match middle `[101,165)` (positions `928–991`) in count (`64`) and index sum (`8,480`), canceling linear trends, and zero pairs met the `1 s` and `16`-step cutoffs. Slots 11–14 (`B11` `10.675`, `A12` `11.173`, `B13` `10.735`, `A14` `10.876` s) showed no stall, spillover or `>60` ms steps in slots 11–13 (`B11-A12` middle `-193.943`, adjusted `-109.507` ms, `B13-A14` `-13.902`, `-43.463` ms). Pair 6 (`B16-A15`) slowed broadly across left (`+88.536`, 1 slow), middle (`+163.416`, 1 slow) and right (`+157.061` ms, 4 slow, max `74.514` ms), yielding `-82.181` ms adjusted and `+1` slow middle step during a `54` MiB free-VRAM dip.

## Parity, guards, Opus receipt and return

Warm-up `W` matched WP-0067, all 20 boundary outputs matched archived stock `WP-0074/evidence/output-5.json` (`triton`, 827 prompt, 210 tokens, `<PAGE>` `0, 71, 209`, 8 refreshes, 202 hits/layer), fixtures/cutoff passed and weights stayed unchanged. Diagnostics `G`/`H` proved parity over 2,520 attention visits (0 zero permutations), 11 prefills and 2,310 MoE schedules (13,860 routed, 2,310 shared, 0 scalar reads), cutting logical reads from `1,182,720` to `110,880` bytes with no timed probes. `source-review.json` matches `/002` (session `6b09fc2a-e74e-432c-9ff4-29954418c63a`, inspected source, publication SHA, 0 denials, clean worktree, only `claude-opus-5-6` metered, `effort_metered` false). All 21 slots ran `258.32` s (`17.90` s startup) within limits (`7,418` MiB GPU, `6.97` GiB Torch reserved, `14.94` GiB min free disk above `14` GiB floor, `1.99` MiB run dir, `21,812` B log), with inactive service, absent processes, zero compute and returned lock.

## Interpretation and optional limitations

Exact parity, valid execution and zero concentrated flags hold, yet reversed order did **not** separate competing explanations because neither a `B` middle spike nor an `A12` event appeared. `/001`'s prediction stands unfalsified, though eight calls miss an independent 1-in-8 event `34%` of the time. Both series differed by `~0.5–0.8` s in baseline speed, showed large order contrasts (`O` `161.075` ms) and lost one `AB` pair each (`B12`, `B16`), leaving host disturbance indistinguishable from sporadic `B` tail latency. Optional non-blocking limitations are that read probes run only in `G`/`H` without pricing waits, `report.py` skips offline `source-review.json` checks and the scale checkpoint stays separate.

## Handoff

No workspace files were modified. Return verbatim to `eld-coordinator` for `review/wp-0082-replay`, remote receipt pending. No corrections needed.
