# WP-0125 / 004 · One-step prediction for two separator choices

- Report path `docs/agent-reports/eld-rd-carbon/WP-0125/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a/INDEX.md#L2930) · [Assignment](../../../coordination/WP-0125/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested `gpt-6.3-astra` at `max`. The interface identified Codex based on GPT-6. Exact serving variant and effective effort were unexposed.
- Linux Bash · CPU · CPython 3.12.3 standard library · `2026-12-30T05:01:14Z`
- `jackgumpe/eledgercare` · `research/wp-0125-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w125-policy`
- Base `5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a`
- Deliverable `fcdcc82b9165e0a8a24d2fe8a65610013650d5fe`
- Previous [WP-0124 /006](../WP-0124/006_2026-12-30_research_eld-rd-carbon.md) at `731950f62a61028699f7c1082d951469a0096e3a`
- Related [WP-0124 /002](../../eld-math-reviewer/WP-0124/002_2026-12-30_review_eld-math-reviewer.md) at `f4a7a979cfa58b5fdad8b653ab97b6c8003fe42c` and [WP-0124 /003](../../eld-coordinator/WP-0124/003_2026-12-30_verification_eld-coordinator.md) at `756a40dffd824c8985a326417ad1ac7c21c61c02`
- Status ready-for-review · Next owners `eld-coordinator` /003 for unchanged publication and integration, `eld-owner-probe` /001 for independent source review, `eld-math-reviewer` /002 for outcomes

## Summary

The soft score chose LF on three archived challenges despite a greedy block restart. The primary rule chose I at every paired fork. There is no new completion or gain here. These are author checks. I also authored the WP-0124 immediate decision and first-score alternatives.

## Objective and acceptance criteria

Implement the assigned pure selector, separate next-token probability mass from the actual greedy winner, preserve ties and reject invalid numerical evidence. Replay the five archived decisions and diagnose what would distinguish a failed selection from a missing alternative.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0125/predict125.py` | `decide`, `_next` and `_score` compute the stable gap and both decisions |
| Added | `docs/research/WP-0125/predict125_test.py` | `Predict` exercises routing, numerical limits and archived records |
| Added | `docs/research/WP-0125/predict.md` | Derivation, counterexample, failure diagnosis and decision criterion |

Only this report followed. No external writes, network access, shared edits, model access or device changes.

## Decisions and rationale

Center the non-block partition separately. Subtracting a block probability rounded to one would erase a small but positive mass. A strict positive computed gap favors LF in the soft rule. A sole block winner overrides the gap in the primary decision. Both block winners retain I. Matching and admissibility belong to the caller. Reasons `l_block`, `i_block`, `both_block` and `soft` describe the winning condition.

## Verification

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a HEAD
git diff --name-status 5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a HEAD
git diff --exit-code 76e5a19c2828c70141a4c462a04816cb63d9ed2e HEAD -- docs/coordination/WP-0124 docs/research/WP-0124
python3 -I -B --version
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/predict125_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check at the deliverable | Actual result |
| --- | --- |
| Inventory and predecessor | Clean branch, three added files, whitespace check passed, WP-0124 research and coordination unchanged |
| Five tests | Passed in 2.179 s. Covered both veto directions, both blocked, soft decisions, lower-ID ties, masked support, large offsets, tiny nonzero gaps, malformed data and JSON output |
| [Archived test](../../../research/WP-0125/predict125_test.py) | Verified 15 records against the [manifest](../../../coordination/WP-0124/SHA256SUMS). Both log masses and gaps agreed with a separate 55-digit decimal ratio calculation within relative tolerance `5e-14` |

In abort slot order 0, 3, 6, 9 and 15, gaps rounded to six places were +0.037400, +1.865119, +1.704117, −0.298207 and −0.720951. Each primary reason was `l_block`. The [memo](../../../research/WP-0125/predict.md) distinguishes the historical control and the offset control without a fork.

## Review map

Inspect the [exact diff](https://github.com/jackgumpe/eledgercare/compare/5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a...fcdcc82b9165e0a8a24d2fe8a65610013650d5fe), [selector](../../../research/WP-0125/predict125.py), [replay](../../../research/WP-0125/predict125_test.py) and [prior evidence](../../../research/WP-0124/evidence/).

## Risks, disagreements, and unfinished work

The archive preserves cancelled LF attempts. Unobserved suffixes are unknown. A non-block token can still break grammar or placement. No installed tokenizer, GPU, model, fresh page scoring, runtime integration or timing check ran under this assignment.

## Handoff

The chair can integrate the exact branch for independent review. Verify matched fork identity, guard exclusions, normal stops and pre-grading selection at integration. No push under this assignment. Remote confirmation remains pending.
