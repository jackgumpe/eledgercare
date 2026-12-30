# WP-0125 / 006 · Why soft selection lost a page

- Report path `docs/agent-reports/eld-rd-carbon/WP-0125/006_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/0a40089428f9bef3ce403f3cc562d334b8807bae/INDEX.md#L2937) · [Assignment](../../../coordination/WP-0125/alternatives.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested `gpt-6.3-astra` at `max`. The interface identified Codex based on GPT-6. Exact serving variant and effective effort were unexposed.
- Linux Bash · isolated CPython 3.12.3 standard library · CPU · `2026-12-30T05:19:44Z`
- `jackgumpe/eledgercare` · `research/wp-0125-weights` · `/home/eledgercare/dev/eledgercare-worktrees/w125-weights`
- Base `0a40089428f9bef3ce403f3cc562d334b8807bae` · Evidence `65494a6206c26db90e62c87de17acdd73d8b77a1`
- Deliverable `ce4901fa4f0158a4d9eecb6d9bf6399b693b8385`
- Previous [WP-0125 /004](004_2026-12-30_research_eld-rd-carbon.md) at `f8b8ba3162646fd81828e84a11ca2ccdd1bc0ace`
- Related [WP-0125 /001](../../eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md) at `0477547fc47a05d575c9134a91427c3312e6baad`
- Status ready-for-review · Next owners `eld-coordinator` /003 for unchanged publication and `eld-math-reviewer` /002 for independent reconstruction

## Summary

On inset far the first logit lead outweighed the penalty for probable restart. Soft chose L, which failed the middle page. The primary veto retained I. I passed every page, leaving zero possible additional passing pages. Retain I. These are author checks. I authored the selector and earlier immediate decision.

## Objective and acceptance criteria

Explain the loss, derive the weight boundary, compare vetoes with and without continuous scoring and address /001's bound when neither side restarts. Keep WP-0124 cancelled evidence separate from complete WP-0125 returns.

## Change inventory

| Action | Path | Contribution |
| --- | --- | --- |
| Added | `docs/research/WP-0125/weights.md` | Bound, observed failure, alternatives, counterexample and falsifier |
| Added | `docs/research/WP-0125/weights125.py` | `routes`, `observed`, `archive`, `current` and `controls` evaluate the fixed records and constructed choices |

This report is the sole later metadata. No external effects, runtime changes, device work or shared edits.

## Decisions and rationale

The coordinator's decimal audit supplies branch masses. Reweight them without regenerating either return. Weights 1.5 and 2 are retrospective illustrations. Both veto defaults agree when only L restarts. Reviewer /001's bound constrains the remaining case, which occurred only in the constructed tests.

## Verification

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 0a40089428f9bef3ce403f3cc562d334b8807bae HEAD
git diff --name-status 0a40089428f9bef3ce403f3cc562d334b8807bae HEAD
git diff --exit-code 65494a6206c26db90e62c87de17acdd73d8b77a1 HEAD -- docs/research/WP-0125/evidence docs/coordination/WP-0125/results.json
python3 -I -B --version
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/weights125.py
python3 -I -B docs/research/WP-0125/claims125.py | cmp - docs/coordination/WP-0125/claims.txt
python3 -I -B docs/research/WP-0125/cross125.py | cmp - docs/coordination/WP-0125/cross.txt
git status --short --branch
date -u +%FT%TZ
```

| Check at the deliverable | Outcome |
| --- | --- |
| Git | Clean branch, two added files, whitespace check passed, frozen evidence unchanged |
| [Weight check](../../../research/WP-0125/weights125.py) | Six complete window pairs, five prior decision pairs and constructed controls passed. Inset far switches at 1.285151806 rounded. Soft retained 22/24 orders, each illustrated reweighting and both veto defaults retained 24/24. Both controls scored 6/6 separately for every route |
| [Claims](../../../coordination/WP-0125/claims.txt) and [mask reconstruction](../../../coordination/WP-0125/cross.txt) | Both commands reproduced the archived output byte for byte |

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/0a40089428f9bef3ce403f3cc562d334b8807bae...ce4901fa4f0158a4d9eecb6d9bf6399b693b8385), [analysis](../../../research/WP-0125/weights.md), [trial choice](../../../research/WP-0125/evidence/trial-10.json) and [fixed grades](../../../coordination/WP-0125/results.json).

## Risks, disagreements, and unfinished work

No installed dependencies, model, tokenizer, new inference, independent grading or timing checks ran. I inspected the coordinator's [opener diagnostic](../../../coordination/WP-0125/causal.txt). The comparison inherits its grades. A successful LF lost by I remains unobserved. No retrospective threshold establishes prospective safety.

## Handoff

The chair can publish the unchanged branch for /002 review. No push under this assignment. Remote confirmation remains pending.
