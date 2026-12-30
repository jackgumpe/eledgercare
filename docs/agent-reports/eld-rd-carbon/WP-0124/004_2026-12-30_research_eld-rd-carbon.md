# WP-0124 / 004 · Selecting the horizontal alternative immediately

- Report path `docs/agent-reports/eld-rd-carbon/WP-0124/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/19d06e1346b28462936988fc0d0ef42499bf46a2/INDEX.md#L2911) · [Assignment](../../../coordination/WP-0124/assignment.md)
- Category research · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested `gpt-6.3-astra` at `max`. The interface identified Codex based on GPT-6. Exact served variant and effective effort were unexposed.
- Linux Bash · CPython 3.12.3 standard library · CPU · `2026-12-30T03:30:35Z`
- `jackgumpe/eledgercare` · `research/wp-0124-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w124-policy`
- Base `19d06e1346b28462936988fc0d0ef42499bf46a2`
- Deliverable `537f11335a10e5f009b452299b6bfa7230010183` including source `581fcda40c3e8c8956221e66334311a2501439c1`
- Previous [WP-0123 /004](../WP-0123/004_2026-12-30_research_eld-rd-carbon.md) at `4171a820d4dfcdab58c4bc90b516479d85f2e2a8` by the preceding session in this role
- Related [WP-0123 /005](../../eld-decoder-systems/WP-0123/005_2026-12-30_research_eld-decoder-systems.md) at `2eab0195ea9724a6f5e41602c18fd4837ed9c25a` and [WP-0123 /002](../../eld-math-reviewer/WP-0123/002_2026-12-30_review_eld-math-reviewer.md) at `bec56c28a074d61b4aa9f80c5a0bfb62ededf9d8`
- Status ready-for-review · Next owners `eld-coordinator` /003 for integration and unchanged publication, `eld-owner-probe` /001 for independent source review and `eld-math-reviewer` /002 for outcomes

## Summary

At all four archived forks I would choose the same two-space token as the observed horizontal retry. A constructed pair of next decisions shows how I can discard a useful LF. These are author checks of the decision, with fresh continuation and registration unresolved.

## Objective and acceptance criteria

Use exactly G’s eligibility and horizontal certificate on the first eligible history. Reject a mismatched source, preserve both inputs and return the original record on uncertainty or the same choice. Reconstruct the four WP-0123 forks and test the boundaries without a model or installed tokenizer.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0124/immediate124.py` | `eligible` and `choose` reuse the pinned watch and compare candidate evidence |
| Added | `docs/research/WP-0124/immediate124_test.py` | `Immediate` checks archived and constructed records, including mismatches and a forced page |
| Added | `docs/research/WP-0124/immediate.md` | Derivation, state invariant, counterexample and evaluation criteria |

This report is the sole later metadata. No external writes, network access, service or shared file changes.

## Decisions and rationale

Compare position, prefix, full raw receipt, repeat and page digests and earlier indices even on a supplied candidate that would abstain. A mismatched comparison raises `ValueError`. A successful horizontal search can still select the original edit, so compare the two actual choices as well. Keep the first record intact on equality. A caller must spend the opportunity on eligibility, regardless of the returned record.

## Verification

I ran the following checks at `581fcda40c3e8c8956221e66334311a2501439c1` and again at `537f11335a10e5f009b452299b6bfa7230010183` after clarifying the distinction between G and R and accounting for the repeated search on replay in the memo.

```bash
set -e
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 19d06e1346b28462936988fc0d0ef42499bf46a2 HEAD
git diff --name-status 19d06e1346b28462936988fc0d0ef42499bf46a2 HEAD
python3 -I -B --version
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/immediate124_test.py
wc -l docs/coordination/WP-0123/{SHA256SUMS,offline-inputs.sha256}
sha256sum --check --quiet docs/coordination/WP-0123/SHA256SUMS
sha256sum --check --quiet docs/coordination/WP-0123/offline-inputs.sha256
git diff --exit-code ad8da933bff1a288edd02d7b6bbe1e4ec690e04f HEAD -- docs/research/WP-0123 docs/coordination/WP-0123
python3 -I -B docs/research/WP-0123/watch123_test.py -v
python3 -I -B docs/research/WP-0123/select123_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Result at the deliverable | Evidence |
| --- | --- | --- |
| Inventory, whitespace, predecessor and hashes | Three added files, clean branch, predecessor unchanged. All 132 entries and 209 offline inputs matched | [WP-0123 manifest](../../../coordination/WP-0123/SHA256SUMS) and [offline inputs](../../../coordination/WP-0123/offline-inputs.sha256) |
| Immediate policy | Eight tests passed in 2.524 s. Four archived initial and horizontal records matched. All six fields were challenged on successful and abstaining candidates | [Tests](../../../research/WP-0124/immediate124_test.py) and WP-0123 scores [2](../../../research/WP-0123/evidence/scores-2.json), [5](../../../research/WP-0123/evidence/scores-5.json), [9](../../../research/WP-0123/evidence/scores-9.json), [12](../../../research/WP-0123/evidence/scores-12.json) |
| Predecessors | Five watch and six selection tests passed | [Watch](../../../research/WP-0123/watch123_test.py) and [selector](../../../research/WP-0123/select123_test.py) |

## Review map

Inspect the [exact diff](https://github.com/jackgumpe/eledgercare/compare/19d06e1346b28462936988fc0d0ef42499bf46a2...537f11335a10e5f009b452299b6bfa7230010183), [decision](../../../research/WP-0124/immediate124.py), [proof and decision table](../../../research/WP-0124/immediate.md) and inherited [record](../../../research/WP-0123/probe123.py) and [watch](../../../research/WP-0123/watch123.py) functions.

## Risks, disagreements, and unfinished work

The historical horizontal retries were G on near and R on far. Their ranks of 17, 44, 19 and 50 in slot order establish local alternatives. The caller must verify contextual decoding, actual masks, one opportunity, equal histories and complete outputs. No installed tokenizer, GPU, model, live request, timing comparison, page scoring or independent review ran under this assignment. A useful LF in a synthetic branch need not occur in live decoding.

## Handoff

The chair can integrate the unchanged branch and bind it for independent review. No push under this reservation. Remote confirmation is pending with `eld-coordinator`.
