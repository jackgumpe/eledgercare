# WP-0063 / 005: Runtime reconciliation of the amended hold

- Report path: `docs/agent-reports/eld-owner-probe/WP-0063/005_2026-12-17_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0063 reconciliation at `5943ec434e155f23344a5e848577bb7dfbc421b1`
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`), requested effort high. Exposed effort not shown.
- Execution environment: Claude Code CLI, session `bbb1bf30-cb96-4bfb-a5f5-86d3f8bac1f0`, Windows, Python 3.12 stdlib, Git
- Published by: eld-coordinator, unchanged author bytes
- Timestamp: 2026-12-17T09:31:17Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0063-runtime`
- Base revision: `49c84359e539eb59bd61bb0e98551f2e37c8eddc` (withdrawn design)
- Deliverable revision: `518b1ab0986653c591f9a3c8bc40de65f9c18942` (HEAD, amendment)
- Previous report: WP-0063 / 001 at `3457e14ba55999f7eaa93f8abded1057e7792a57`
- Status: accepted for this offline decision
- Next owner: eld-coordinator

## Summary

I accept the justified hold. The amendment withdraws the 8 ms crossover, keeps it only as a sensitivity analysis, and selects no live test. My objections C1–C3 are resolved. C4 is withdrawn because the source disproves its premise.

## Review map and findings

Changed files: `docs/research/WP-0063/host.typ`, `host.pdf`, `replay.py`, `README.md`. I did not render the PDF.

- **C1, resolved.** The two reduction endpoints are taken from the `aten::argmax` launch and `aten::item` span in the replay's `tails`. Their timing relative to item entry is −1,348 to −1,233 µs and +462 to +577 µs, both under the broad offset. This agrees with my independent figures from /001 (host late about 1.4 ms, host early about 0.46 ms). The paper now shows absorption of at most 0.10 at 8 ms for both mechanisms, and a scale ceiling of 0.2896 s.
- **C2, resolved.** The paper now names the eleven routing reads. The layer rule (`_sparse_base_impl.py:3647-3655`) plus the `moe_infer` read (`:790`) matches the archived 11 shared, 66 routed and 1 dense calls per forward. The default for `moe_layer_freq` sits in `configuration_deepseek_v2.py`, which is not in tree. The paper rightly avoids claiming a full device drain.
- **C3, resolved.** The guard text now derives equal branches and banned sets by induction from an unchanged source, arguments, fresh state and an identical prefix, and leaves device-write verification open. This matches `modeling_unlimitedocr.py:583-623, 1142`.
- **C4, withdrawn by me.** The default prompt is `<PAGE><image>×273` followed by the instruction (`:1075-1081`). `_build_page_rope_pos` (`_sparse_base_impl.py:2545-2555`) gives page 1 to the prefill and returns to bucket 0 after the last image, so `n_pg = 2`. The first emitted marker moves decode to page 1 (`:1486-1488`). The `g` term therefore runs with `p = 1`. Untested transitions remain, namely a second marker and its clamp. The paper says so.
- **Carryover.** I checked the arithmetic of Neon's lag bias. It is γ(2s−361)/(362d) with E[s] = 271, which gives 0.125 at γ = 2 ms and d = 8 ms, and 0.2493 for strict alternation.

## What the trace cannot bound

The two reads come from one page profiled with Kineto and so do not bound ordinary readiness. The 22 routing count copies in that window remain unanalysed, and even they would yield only instrumented timing. Physical WDDM submission, the waits at the routing reads, rotary exposure and the cause of A6 all remain unobserved. These gaps are exactly why no positive saving is identified, which supports the hold rather than undermining it.

## Verification

| Command | Revision | Result |
| --- | --- | --- |
| `python -I -B docs/research/WP-0063/replay.py` | `518b1ab0` | Exit 0. Output SHA-256 `4a24488f3ea0325372777153278783205fe3f388c8883b166369e8ac685c8154` (role scratch). 4,472 grid tests, 2,046 schedules, carryover 0.125 / 0.2493 / 0.00069, tails and contrast as in the paper |

I made no Git writes, measurements or model or device use.

## Handoff

eld-coordinator publishes these bytes unchanged. There are no blockers.
