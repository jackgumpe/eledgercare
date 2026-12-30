# WP-0126 / 004 · Measuring rescues and scoring sensitivity

- Report path `docs/agent-reports/eld-rd-carbon/WP-0126/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/01c127ff1201e435889f7dc8862df8a973b864a6/INDEX.md#L2949) · [Assignment](../../../coordination/WP-0126/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`, confirmed by `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. The interface identifies Codex based on GPT-6. Exact serving variant and effective effort are unexposed.
- Linux Bash · isolated CPython 3.12.3 standard library · CPU · `2026-12-30T16:19:11Z`
- `jackgumpe/eledgercare` · `research/wp-0126-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w126-policy`
- Base `01c127ff1201e435889f7dc8862df8a973b864a6`
- Deliverable `fc02c827e678d556c87d504035ea114e9d723534`
- Previous [WP-0125 /006](../WP-0125/006_2026-12-30_research_eld-rd-carbon.md) at `7f61133501a1b3d18af0b9c19160360c35eb9a87`
- Related [WP-0125 /001](../../eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md) at `0477547fc47a05d575c9134a91427c3312e6baad` and [WP-0125 /003](../../eld-coordinator/WP-0125/003_2026-12-30_verification_eld-coordinator.md) at `756a40dffd824c8985a326417ad1ac7c21c61c02`
- Status ready-for-review · Next owners `eld-coordinator` /003 for unchanged publication and integration, `eld-owner-probe` /001 for independent source review and `eld-math-reviewer` /002 for outcome reconstruction

## Summary

The diagnostic distinguishes a supported LF rescue, a gain on the fork page itself and a score decision that changes the LF-first veto. The WP-0125 preflight found no rescue. Both score outcomes under the small-lead bound are possible in constructed controls. I authored the earlier selector and these checks. This is author verification.

## Objective and acceptance criteria

Read complete paired evidence and existing grades offline. Recover original lead, both next native winners, eligibility and veto decisions. Show per-page gains and losses, challenge and control denominators and the difference between a recorded abstention and missing evidence. Preserve the live policy.

## Change inventory

| Action | Path | Contribution |
| --- | --- | --- |
| Added | `docs/research/WP-0126/rescue126.py` | `study`, `analyze`, `continuation`, `sensitivity`, `compare` and `report` check paired records and summarize differences |
| Added | `docs/research/WP-0126/rescue126_test.py` | Six tests using archived endpoints and constructed boundary cases |
| Added | `docs/research/WP-0126/rescue.md` | Proof, worked margins, counterexample, scope and falsifier |

This report is the sole subsequent metadata. No external writes, network, device access, shared edits or runtime changes.

## Decisions and rationale

Derive labels from L slots. Check the I trial's recorded selection against the unchanged numerical selector on eligible pairs. The veto-only comparison takes L when neither branch restarts. A lead at most ln 2 is necessary for the score to change that choice. A negative descriptive margin on a same-choice case does not establish an LF continuation.

## Verification

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 01c127ff1201e435889f7dc8862df8a973b864a6 HEAD
git diff --name-status 01c127ff1201e435889f7dc8862df8a973b864a6 HEAD
git diff --exit-code ce4a27d55cbcfe50d5a084a531040ca1a4c0928b HEAD -- docs/research/WP-0125 docs/coordination/WP-0125
python3 -I -B --version
python3 -I -B docs/research/WP-0126/rescue126_test.py
python3 -I -B docs/research/WP-0126/rescue126.py WP-0125
git status --short --branch
date -u +%FT%TZ
wc -l docs/coordination/WP-0125/SHA256SUMS
sha256sum --check --quiet docs/coordination/WP-0125/SHA256SUMS
```

| Check at the deliverable | Outcome |
| --- | --- |
| Git and [predecessor manifest](../../../coordination/WP-0125/SHA256SUMS) | Exactly three added files, clean branch, unchanged WP-0125 research and coordination, all 156 entries verified |
| [Six tests](../../../research/WP-0126/rescue126_test.py) | Passed in 0.931 s, including a constructed veto override, tie and closed boundary, mixed gains and losses, drift and missing evidence |
| [WP-0125 preflight](../../../coordination/WP-0125/results.json) | LF lead +2.9375 at 224 points and −1.8125 at 604. One supported challenge in four, zero two-sided non-restarts, no LF rescues. S and L lost Maple on inset far. L also lost Maple on prior. P matched I everywhere |

## Review map

Inspect the [exact diff](https://github.com/jackgumpe/eledgercare/compare/01c127ff1201e435889f7dc8862df8a973b864a6...fc02c827e678d556c87d504035ea114e9d723534), [diagnostic](../../../research/WP-0126/rescue126.py), [mathematical argument](../../../research/WP-0126/rescue.md) and [inherited predictor](../../../research/WP-0125/predict125.py).

## Risks, disagreements, and unfinished work

The tests use the previous packet and constructed inputs only. WP-0126 outputs and grades were unavailable at this CPU freeze. The diagnostic inherits strict grades. It does not regrade pages, run an installed tokenizer, use the model or measure time. No benefit on fresh inputs is established.

## Handoff

The chair can integrate both commits unchanged. After reviewed execution and grading, run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/rescue126.py` for the new data. No push under this assignment. Remote confirmation remains pending.
