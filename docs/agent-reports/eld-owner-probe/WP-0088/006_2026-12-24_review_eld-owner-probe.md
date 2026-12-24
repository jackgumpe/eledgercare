# WP-0088 / 006: Review of the page-count-aware offline replay

- Report path: `docs/agent-reports/eld-owner-probe/WP-0088/006_2026-12-24_review_eld-owner-probe.md`
- Category and author: review · eld-owner-probe
- Route: Claude Code, `claude-opus-5-6`, session `22288ebe-918f-486c-82fe-c29107a33605`. Effort xhigh was requested and is not observable here.
- Timestamp: 2026-12-24T20:58:04Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0088-runtime, clean at start
- Exact revision inspected: `de0ac65f9daa8ea4c0f12fc921c6cfc47ec342e2`
- Amendment base: `b12d1fac29095bafff46ccd4a1b776743b4c50aa`
- Status: accepted for qualified retrospective discussion only
- Next owner: eld-coordinator

## Disposition

**The supplement is sound within its stated scope. The primary result stays withheld.** I found no blocker to discussing it as retrospective evidence. It authorizes no live run, speed claim or policy.

My role's earlier review, /002, accepted the fixed 24-upload constant and missed that it depends on content. The marker positions 0, 70 and 141 were already in the offline check.

## Why the correction holds

- **Source.** The [pinned guard](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt) writes the stop logit when fewer than three markers have been accepted. Logits are converted to 32-bit floats, which fits a 4-byte upload. The next token and position are separate one-element integer tensors, which fits two 8-byte uploads.
- **Indexing.** Interval j uses j+1 accepted tokens. The replay evaluates prefix lengths 195 to 202, which matches intervals 194 to 201.
- **Prediction.** The expected count comes from output tokens, not from the observed copy total. Every step must then match in size, direction and order. The old trace gives 24 uploads and the new one 16.
- **Containment.** The three copied functions differ from the checked-out originals only by the upload count. The old trace gives identical results through both readers.

**Sealed data offer further support.** In all four query calls (slots 71, 72, 74 and 77), the choice probe reports ready for steps 0 to 140 and pending for steps 141 to 209. That switch falls exactly where the third marker ends the guard write. It is consistent with the guard upload waiting for earlier work. It tests readiness, not transfer identity, and I found it after the fact.

## What the replay shows

| Measure in the traced window | Result |
| --- | ---: |
| Kernels launched before the previous one ended | 298 of 24,547 (1.21%) |
| Count-read time spent on backlog | 0 of 3.412 ms |
| Kernel time | 45.539 of 553.591 ms (8.2%) |
| Gap time before the next launch call | 326.173 ms (58.9%) |
| Added window time against slot 78 | 184.036 ms (49.8%) |

All topology contrasts are unresolved on all three endpoints, with no repeat veto. The upload count does not enter those calculations.

## Limits on inference

1. **Choice readiness is confounded.** The 141 ready probes follow a guard upload that probably drained the stream. Every probe without that write was pending. Do not cite 141 of 210 as evidence that the GPU usually finishes early.
2. **The backlog finding covers count reads only.** The 2.074 ms first component of the choice reads includes argmax work launched inside the bracket.
3. **Tracing favors late submission.** One traced window cannot set the untraced share or show removable time.
4. **Clock-probe cost is unknown.** The two flanking comparisons differ by 1,604 ms and 14 ms. Slot 3 took 17.2 s against about 10.6 s for slots 68 and 69.
5. **Unresolved does not mean equivalent.** The elapsed repeat floor is 290.8 ms.

## Minimal corrections before closeout

- **Confirm the frozen source.** The replay checks the frozen revision as recorded text and compares functions with the current checkout. It does not hash the original files. The chair should show an empty Git diff from `5809cf08735555e3cb48a1280c45c840c155e790` for the original WP-0088 Python files.
- **Pin the output.** `supplement.json` does not exist yet, so its comparison was skipped silently. Save it and rerun.
- **Carry limits 1 and 2 into the findings.**

Two optional improvements remain. The step check ignores device-to-device copies, so replay.md should say "host transfer" where it says "copy". The negative controls also lack a transfer that crosses a choice boundary.

## Verification

| Operation I performed | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the stated revision |
| `python3 -I -B docs/research/WP-0088/check.py` | Passed |
| `python3 -I -B docs/research/WP-0088/recount.py --brief` | Reproduced the copy census failure, verified 489 seals and completed the supplement |
| Native reads and searches | Guard and decode loop, `check.py`, part of the release, return record, selected timings, query order, /002 |

The return record shows 80 valid calls, an inactive service, no compute jobs and the lock returned. The replay, analysis sources, plan, /001 and /005 were supplied in the dispatch.

**Not verified.** I could not run a Git diff under the permitted commands. I did not decode the activity archive separately or check the GPU's present state. No tool call was denied. I made no writes, device calls or external requests.

## Handoff

eld-coordinator completes the corrections and reconciles this with /003. This report is my only change, and its publication receipt is pending.