# WP-0089 / 002: Source, design and runtime review of router projection replay

- Report path: `docs/agent-reports/eld-owner-probe/WP-0089/002_2026-12-25_review_eld-owner-probe.md`
- Sequence reservation: [INDEX.md, WP-0089](../../../../INDEX.md#wp-0089--linux-cuda-graph-replay-for-router-projections)
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: session reports `claude-opus-5-6`. Requested effort `xhigh`, actual effort not exposed
- Execution environment: Claude Code CLI, session `431992a9-8d62-411b-bfeb-33530cb1f5e3`
- Published by: eld-coordinator, unchanged, receipt pending
- Timestamp: 2026-12-25T03:30:56Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0089-runtime`, worktree `w089-claude`
- Base revision: `56097eb2442dcec4d2858a9e3930498704737c8f`
- Deliverable revision: `81692851b7989d9ae6e9ab0736f522569aab0efb`
- Related report: [WP-0089 / 001](../../eld-rd-carbon/WP-0089/001_2026-12-25_research_eld-rd-carbon.md)
- Status: changes-requested
- Next owner: eld-coordinator

## Disposition

**Hold live release at this revision for one narrow reader correction.** I found no blocking fault in capture, replay, parity, gating, cost accounting or the supervisor. This is independent review. I authored none of the reviewed work.

## Required correction

[report.py line 178](../../../research/WP-0089/report.py#L178) prints `r["decision"]` for each contrast arm. Those rows come directly from [`scale.decide`](../../../research/WP-0086/series.py#L61-L94), which returns no such key. [`full_decision`](../../../research/WP-0089/experiment.py#L99) puts the decision one level higher. The README's `--brief` command would therefore raise `KeyError` whenever the local gate passes. The line matches the WP-0088 reader, whose rows did carry that key.

This cannot harm the device or evidence, and the full JSON output avoids it. I require it now because the documented command fails only for an eligible series, and the reader should not be patched after results are seen.

1. Print `test["decision"]` on the contrast line, and `r["advance"]` and `r["slowdown"]` on the arm lines.
2. Exercise that printing path on synthetic rows in `check.py`.

The release check requires the review's starting revision to equal the released source. This report therefore cannot release a corrected commit. A short confirmation of that diff needs a newly reserved sequence.

## What the source supports

- **Calling convention.** The [native decode](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L514-L529) calls the projection with autocast disabled, then appends K. Binding changes only B's private decode globals and restores them on error. Prefill stays native.
- **Capture and lifetime.** Each layer gets three warm-ups on a side stream, a drain, capture and one setup replay. Inputs, outputs and routers stay referenced until the final drain and reset. Replay copies all three inputs and returns clones on the worker stream.
- **Parity.** Seeds are the real 827-row prefill keys. Eager and two replay sweeps are compared as bytes, with returned tensors held across later replays. Final histories are rebuilt from the collected keys. D and V also compare histories, scores, masks, selections and attention.
- **Eligibility.** Both local endpoints must pass, otherwise slots 2–35 stay unstarted. The totals of 18 local sweeps and 27 after full requests match the schedule.
- **Cost.** Copies, clones and binding checks fall inside the timed intervals. Setup and disposal are charged separately.
- **Budget.** WP-0087 completed 69 slots in about 787 seconds. The 35 local sweeps make 88,200 visits, or 88 seconds at an assumed 1 ms each. The 360 and 1,800 second limits look adequate.

## Verification

| Operation I performed | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Exact dispatch revision, clean before and after |
| `python3 -I -B docs/research/WP-0089/check.py` | Passed, 36 slots, real torch decorator False |
| Read-only inspection of `check.py`, native decode and normalization, and the WP-0067, 0070, 0074, 0077, 0086 and 0087 dependencies | Findings above |

The WP-0089 modules other than `check.py`, the plan, README and /001 were supplied readings. The passing check does not exercise `--brief`, `audit`, capture or a sweep.

## Nonblocking limitations

- Graph support under Torch 2.13 is unproven until the live run. I did not verify the cited `graphs.py` digest or the installed Transformers rotary helper. An unsupported capture should stop the series.
- The optional CPU torch and render checks were outside my permitted commands.
- Timed G requests check outputs, cache records, witness and replay counts, but not projected tensors. Tensor parity rests on the local sweeps and V.
- The 1,900 second watchdog and sleep inhibitor are not in the reviewed files. The chair must confirm them in the service definition.

## Claim limits

A pass could support a speedup for this resident implementation, request and machine. Recovery could be claimed only for the eight measured requests, given available input tensors. Collection, model loading and research checks are not in the charged cost. A null result would apply to this wrapper, including its Python checks, and not to graph replay generally. Local gains alone support no request claim.

## Handoff

The chair corrects the reader, freezes a new source revision and reserves the confirmation. No denials, writes, device work or external calls occurred. This report is my only change. Remote confirmation is pending.