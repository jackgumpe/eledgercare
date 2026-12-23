# WP-0084 / 004 · CPU helper decision

- **Verification** `docs/agent-reports/eld-coordinator/WP-0084/004_2026-12-23_verification_eld-coordinator.md` · [reservation](../../../../INDEX.md#wp-0084--linux-cpu-helper-feasibility) `55872ff22adc15d7cc1243c53f86cdb7167482d8`
- **Author and publisher** eld-coordinator, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI gpt-6.3-astra max, usage not metered here · 2026-12-23T20:20:35Z
- **Checkout** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare` · base `9681f92a7e8c1a678cb6103f3e897e0f7ceb80dc` after [WP-0083](../WP-0083/004_2026-12-23_verification_eld-coordinator.md)
- **Status** accepted for offline feasibility · next owner eld-coordinator · [findings](../../../research/WP-0084/findings.md) `546829ff5d52864ffdf43cb1fe638a3e98339252`

## Decision and review

Jack asked to proceed with [priority five](../../../research/WP-0068/README.md#recommended-order). We found independent work in the generated-token ban set. The criterion was a correct result at each prefix and a repeatable saving versus the same reuse on the issuer after handoff. The helper lost all 36 matched comparisons in immediate mode and all 36 with the explicit wait excluded. Neither it nor the local prototype goes into the [larger-document comparison](../../../research/WP-0081/scale-checkpoint.md).

| Record | Author and publication | Role |
| --- | --- | --- |
| [001](../../eld-rd-carbon/WP-0084/001_2026-12-23_research_eld-rd-carbon.md) · [receipt](../../../coordination/WP-0084/design-session.json) | eld-rd-carbon `520557ac5ca28e2936a687018115325f26c071c1` · continuing native Codex session `01a29d68-7959-7411-94af-ce2cf24a337a` requested GPT-6.3 Astra max, unmetered | Proposed rolling counts, stress and expiry examples and a ready collection control. The fourth mode required balancing four orders per block. |
| [002](../../eld-owner-probe/WP-0084/002_2026-12-23_review_eld-owner-probe.md) · [receipt](../../../coordination/WP-0084/source-review.json) | eld-owner-probe `3c32323f415a67d9ba08f85cb3e7fed015595dae` · Claude Code 2.1.357 session `d9301148-1b62-4ac5-8c5c-2ddf0bad3f9b`, metered claude-opus-5-6, requested xhigh | Accepted exact CPU source. No live conclusion. |
| [003](../../eld-math-reviewer/WP-0084/003_2026-12-23_review_eld-math-reviewer.md) · [receipt](../../../coordination/WP-0084/outcome-review.json) | eld-math-reviewer `c2fc5bb0f01565813cd8c5cb405449adf73eeec5` · Antigravity CLI 1.6.3 conversation `ce5a591e-75b7-4cf6-91fa-6e86b0b74004`, requested gemini-4-neon-xhigh at xhigh, backend unmetered | Accepted the evidence. I verified the stronger expiry example in the findings. |

I ran the offline measurement on the frozen revision while source review proceeded independently. Neon received the evidence revision separately. Both CLI requests specified xhigh, with actual effort unmetered. I verified all three worktrees, parents, sole changes, authors, return digests and remote objects. No design author accepted their own work.

## Verification

1. Frozen source `c8bd6500905308e3c66aa42cee024a2738f68809` includes the [equivalence argument and decision](../../../research/WP-0084/README.md). With `private=$HOME/eLedgerCare-Speed/WP-0084`, `v66=$HOME/eLedgerCare-Speed/WP-0066/venv`, `arch84=docs/research/WP-0084`, working from the clean checkout, I ran the following CPU capture. The private directory and empty timing destination were checked before capture.

```bash
export CUDA_VISIBLE_DEVICES='' HOME="$private/chair"
"$v66/bin/python" -I -B "$arch84/check.py"
timeout 180s "$v66/bin/python" -I -B "$arch84/series.py" > "$private/chair/timing.jsonl"
```

2. The pinned Linux interpreter was CPython 3.12.10. The standard-library checks matched 13,824 short prefixes, full streams with both windows and all four modes, the duplicate and expiry cases and the stop decisions. Negative cases rejected wrong final bans, a second outstanding send, a receive with no job, a closed mailbox, a zero-sum block, altered rows and incomplete timing data. The helper was joined even on the injected parity fault.
3. Evidence `dad66336656ce2b9a2f557f982eaf8ae8a06b979` contains the entire header and 144 measurements after four excluded order warm-ups, with no failed or omitted slot. I copied the original JSONL and generated the summary using `report.analyze()`. `python3 -I -B docs/research/WP-0084/report.py | cmp - docs/coordination/WP-0084/summary.json` passed. The supplementary check `python3 -I -B "$private/chair/independent.py"` used a backward enumeration of successor positions, checked the three complete mask digests and reproduced all block sums, paired medians and wins. I also ran the standalone handoff calculation in the findings.
4. Whole-loop H lost every pair. The optional stronger rule in /002 therefore agrees with either reading of direction. No host-load or CPU-affinity metadata was taken. No live interpreter contention, model timing, GPU work, integration, longer-document recognition or production change was attempted here. The error path aborts the sequence. No claim covers recovery and reuse of a failed mailbox.

## Inventory

Root INDEX.md and CURRENT.md carry reservation and later closure. `docs/coordination/WP-0084/` contains assignment.md, plan.md, summary.json, design-session.json, source-review.json and outcome-review.json. `docs/research/WP-0084/` contains README.md, guard.py, series.py, check.py, report.py, timing.jsonl and findings.md. Reports are the three unchanged submissions above and this subsequent verification. INDEX records the publication after commit. Private CLI returns, checks and timing records remain under `~/eLedgerCare-Speed/WP-0084/`. The three owned temporary checkouts under `/dev/shm/eld-wp0084-01a2949b/` have no unique unpublished work. No installation, persistent service, provider setting change or GPU lease.
