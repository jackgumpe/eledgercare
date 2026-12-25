# WP-0089 / 003 · Independent evidence reconstruction of router projection replay

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0089/003_2026-12-25_review_eld-math-reviewer.md` · [INDEX.md](../../../../INDEX.md#wp-0089--linux-cuda-graph-replay-for-router-projections)
- Category / Author: review · `eld-math-reviewer` · Status `accepted` · Next owner `eld-coordinator`
- Route / Session: Requested Gemini 4 Neon xhigh via Antigravity CLI, conversation `e7072e47-884a-4d04-9521-a8160067feff`, chair records session, backend model and effort not exposed locally
- UTC / Publisher: 2026-12-25T03:41:05Z · Published by `eld-coordinator`, unchanged, receipt pending
- Branch / Revisions: `jackgumpe/eledgercare` `review/wp-0089-replay` (`w089-gemini`) · Base `56097eb2442dcec4d2858a9e3930498704737c8f` · Inspected `d6caed5d56067fbec13b97e061e976fd62c1a803` (source `735b947e0612ff4e6e2bf23e4df2323d465303b4`, release `71769616a25cfb73661e61f6261f073b1c535c43`)
- Related: [WP-0089 / 001](../../eld-rd-carbon/WP-0089/001_2026-12-25_research_eld-rd-carbon.md), [002](../../eld-owner-probe/WP-0089/002_2026-12-25_review_eld-owner-probe.md), [005](../../eld-owner-probe/WP-0089/005_2026-12-25_review_eld-owner-probe.md)

## Disposition

**Accept WP-0089 evidence and decision at this revision with no blockers or required corrections.** Independent review with no prior WP-0089 authorship.

## Worked reconstruction and timings

Both local gates won 8/8 and unlocked slots 2–35. From [local.json](../../../research/WP-0089/evidence/local.json), `append` pairs 0–1 give `1,208.877` and `1,158.410 ms` (`q_0 = 1,183.643 ms`). Balanced `m` hits `1,166.152 ms` versus hurdle `35.569 ms` (`90.20%` median) on `project` and `1,188.792 ms` versus `23.334 ms` (`88.60%`) on `append`. Raw `end − issued` (`~0.058 ms` eager versus `~8.57 ms` replay `project`) confirms host submission dominated without shifting delay into append.

From raw [time-6.json](../../../research/WP-0089/evidence/time-6.json)–[time-9.json](../../../research/WP-0089/evidence/time-9.json), `elapsed_ns` block 0 gives `10,964,097,974 − 10,037,194,532 = 926,903,442 ns` (`AB`) and `11,019,682,683 − 10,283,774,863 = 735,907,820 ns` (`BA`), yielding `q_0 = 831.406 ms` and `r_0 = 95.498 ms`. All eight G pairs from raw `time-*.json` give `q = 831.406, 1,238.618, 1,058.501, 1,466.318 ms`, matching `m = 1,148.560 ms`, `V = 203.606 ms`, `O = 82.032 ms`, hurdle `407.213 ms`, sum `9,189.687 ms` and 8/8 wins. Raw `trace-*.json` confirms `decode_ns` (`m = 1,147.333 ms`, `5.463 ms/step`, hurdle `394.658 ms`, sum `9,184.411 ms`, `99.94%` of elapsed savings).

Both clear non-directional E/E repeat floors (`443.396 ms` elapsed, `434.918 ms` decode, veto `False`). Setup (`33,440,231 ns`) plus [reset.json](../../../research/WP-0089/evidence/reset.json) disposal (`768,777 ns`) equals `34.209 ms`, giving `9,155.478 ms` net across eight pairs. Charging all `34.209 ms` per replay request still passes (`m = 1,114.351 ms`, 8/8 wins).

## Parity, eligibility and return

In [parity.json](../../../research/WP-0089/evidence/parity.json), `eager`, `graph` and `revisit` sweeps hold returned clones across 2,520 visits with identical layer digests, ruling out borrowed-buffer overwrites. Live `live-D.json` and `live-V.json` match byte-for-byte including downstream digest `2c73dd4b`, and all 35 `w09` slots match stock `65eb1975`. Stopping after two slots is legitimate only on a failed local timing gate.

[return.json](../../../research/WP-0089/evidence/return.json) and [terminal.json](../../../research/WP-0089/evidence/terminal.json) confirm 36/36 valid slots, status `complete`, exit 0, wall `436.8 s`, startup `17.2 s`, inactive `eld-wp0089-native-01.service`, reacquired lock, zero compute jobs, `5,670` replays per layer (`27 × 210`) released and all resource guards met. [release.json](../../../coordination/WP-0089/release.json) confirms `RuntimeMaxSec=1900`, `TimeoutStopSec=8`, `KillMode=control-group` and sleep inhibition.

## Claim limits and nonblocking gaps

Evidence supports one bounded claim on this Linux RTX 5070 Ti, Torch `2.13.0+cu130`, BF16 checkpoint and `w09` input (827 prefill IDs, 210 steps). Replaying the 12 `_router_qk` projections kept local and diagnostic byte parity and stock outputs while cutting paired resident request and decode times `~1.15 s` balanced (`~11.2%` and `~11.6%` median) and recovering `34.209 ms` of overhead.

Nonblocking limits apply. The denominator is eight resident pairs on one document length, not 2,520 independent visits. Charged cost excludes model load, warm-up and research collection. Timed G calls check outputs, witness, cache records and replay counts rather than live tensor bytes, and offline audit checks digests, not raw dumps. No claim covers cold starts, other lengths, GPUs or production code.

## Verification

| Independent check | Actual result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean `review/wp-0089-replay` at dispatch SHA, UTC `03:41:05` |
| `python3 -I -B docs/research/WP-0089/check.py` | Passed, 36 slots, brief gate tests passed, torch decorator `False` |
| `python3 -I -B docs/research/WP-0089/report.py --brief` | Passed, 230 seals, review receipt, `summary.json`, `passed True` |
| Read `check.py`, `series.py`, `WP-0088/findings.md`, `hf-modeling_deepseekv2.py.txt`, coordination JSONs, raw `time-*.json` (1, 4–11, 14–17, 22–25, 30–33) and `trace-*.json` (2, 3, 6–9, 32, 33) | Timings, parity and return matched |

Supplied readings were routing docs, `plan.md`, `README.md`, `/001`, `/002`, `/005`, `experiment.py`, `replay.py`, `page_worker.py`, `report.py` and `page_lease.py`. Permitted commands omitted `--torch-cpu` and `--render` on `check.py`, leaving CPU mock-graph and render checks unexecuted. No denials, writes, hardware runs or external calls occurred.

## Discriminating follow-up

About `9.22 s` of decode remains. Without releasing execution, the most discriminating next test is graphing the next fixed-shape single-token segment (main attention `q/k/v` projections and rotary step in `_dash_decode_forward`, excluding growing KV updates, routing and MoE experts) under the same byte-parity and paired local-to-full gates to separate remaining launch overhead from dynamic-shape cost.

## Handoff

Return accepted disposition to `eld-coordinator` for verbatim publication on `review/wp-0089-replay`, remote receipt pending. This report is my only change.
