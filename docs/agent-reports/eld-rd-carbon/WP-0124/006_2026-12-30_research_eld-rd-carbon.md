# WP-0124 / 006 · Can first-decision evidence protect a newline?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0124/006_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/3233dfba30d097d6851389d65e586be263b81311/INDEX.md#L2918) · [Conditional assignment](../../../coordination/WP-0124/alternatives.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested `gpt-6.3-astra` at `max`. The interface identified Codex based on GPT-6. Exact serving variant and effective effort were unexposed.
- Linux Bash · isolated CPython 3.12.3 standard library · CPU · `2026-12-30T03:48:46Z`
- `jackgumpe/eledgercare` · `research/wp-0124-gates` · `/home/eledgercare/dev/eledgercare-worktrees/w124-gates`
- Base `3233dfba30d097d6851389d65e586be263b81311` · Paired evidence `7e93eb7c6e84410457a6d91350b2dcea79089526`
- Deliverable `15e130ea81d77c37e950fc879f4597efb5532a34`
- Previous [WP-0124 /004](004_2026-12-30_research_eld-rd-carbon.md) at `a843fc25a360b1599a4cfea4f6ab0954cb1e8cdc` by this author · Related [WP-0124 /001](../../eld-owner-probe/WP-0124/001_2026-12-30_review_eld-owner-probe.md) at `03f9c75503145e5aa2ca86aaf31bd456dc3c4ff2`
- Status ready-for-review · Next owners `eld-coordinator` /003 for unchanged publication and `eld-math-reviewer` /002 for independent reconstruction

## Summary

Keeping native LF would repeat two near failures under deterministic continuation. Keeping LF above a hundredfold score ratio retains the far restart despite a lead of 5.6875 logits. No complete far LF suffix was returned. Retain I as comparator. I authored I’s decision and these retrospective alternatives. This is author verification.

## Objective and acceptance criteria

Compare two decisions without additional model passes. Verify which histories are paired, count actual work and losses separately on challenges and controls, and show why one fork alone cannot guarantee correct continuation.

## Change inventory

| Action | Path | Contribution |
| --- | --- | --- |
| Added | `docs/research/WP-0124/gates.md` | Decisions, proof, bounds, counterexample and next observation |
| Added | `docs/research/WP-0124/gates124.py` | `arm`, `inspect` and `main` check pairing, rank gaps, action changes and adversarial next decisions |

Only this report was added afterward. No changes to frozen inputs, evidence, shared files or external resources.

## Decisions and rationale

N distinguishes native and edited choices. M uses the difference between two available logits. The check enumerates every distinct nonnegative threshold behavior, with a strict comparison at equality. The illustrative threshold is retrospective. No claim of fitted or prospective accuracy follows. A cancelled next winner establishes a conditional header failure if emitted, while the remaining page history stays unknown.

## Verification

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 3233dfba30d097d6851389d65e586be263b81311 HEAD
git diff --name-status 3233dfba30d097d6851389d65e586be263b81311 HEAD
git diff --exit-code 7e93eb7c6e84410457a6d91350b2dcea79089526 HEAD -- docs/research/WP-0124/evidence docs/coordination/WP-0124/{results,parts}.json
python3 -I -B --version
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/gates124.py
python3 -I -B docs/research/WP-0124/gates124.py | wc -c
python3 -I -B docs/research/WP-0124/claims124.py | cmp - docs/coordination/WP-0124/claims.txt
python3 -I -B docs/research/WP-0124/cross124.py | cmp - docs/coordination/WP-0124/cross.txt
git status --short --branch
date -u +%FT%TZ
```

| Check at the deliverable | Observed result |
| --- | --- |
| Git | Exactly two added files, clean branch and unchanged evidence. Whitespace check passed |
| `gates124.py` | Exit zero, 1,145 output bytes. All 18 slots checked, five paired forks, one untouched control, six threshold patterns, two constructed continuations |
| [Claims](../../../coordination/WP-0124/claims.txt) and [cross-check](../../../coordination/WP-0124/cross.txt) | Both comparisons matched byte for byte, covering the six pairs and all 40 archived decisions |

## Review map

Inspect the [exact diff](https://github.com/jackgumpe/eledgercare/compare/3233dfba30d097d6851389d65e586be263b81311...15e130ea81d77c37e950fc879f4597efb5532a34), [memo](../../../research/WP-0124/gates.md), [check](../../../research/WP-0124/gates124.py), [archived attempts](../../../research/WP-0124/evidence/) and [grades](../../../coordination/WP-0124/results.json).

## Risks, disagreements, and unfinished work

Neither proposal ran on a model. Grades are inherited. No runtime imports, tokenizer, devices, inference, page regrading or timing tests were used. The proposed outcomes assume deterministic continuation and identical guards. A valid LF in the constructed control does not establish one in the live evidence.

## Handoff

The coordinator owns unchanged integration and publication. The reviewer should challenge the two near history matches and the conditional far bound before disposition. No push under this assignment. Remote confirmation remains pending.
