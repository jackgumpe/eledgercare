# WP-0135 / 005 · An early stopping rule for spatial feedback research

- Report path `docs/agent-reports/eld-decoder-systems/WP-0135/005_2026-12-31_research_eld-decoder-systems.md`
- [Reservation 005](https://github.com/jackgumpe/eledgercare/blob/688de58acb7cae0d64beef7779f0ad097ad7eb6e/INDEX.md#L3069) · [council assignment](https://github.com/jackgumpe/eledgercare/blob/688de58acb7cae0d64beef7779f0ad097ad7eb6e/docs/coordination/WP-0135/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, actual variant and effort unexposed
- Ubuntu CLI · public primary paper reading via read-only web tools
- Designated publisher `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-31T05:53:23Z
- Repository `jackgumpe/eledgercare` · `research/wp-0135-controls` · `/home/eledgercare/dev/eledgercare-worktrees/w135-controls`
- Base revision `688de58acb7cae0d64beef7779f0ad097ad7eb6e`
- Deliverable revision `ef81e5797d790659d53e24042465078ba34b315a`
- Previous [WP-0133 /005](https://github.com/jackgumpe/eledgercare/blob/986413229a05ff1dd07d478f1a74671fa85c4881/docs/agent-reports/eld-decoder-systems/WP-0133/005_2026-12-31_research_eld-decoder-systems.md) · related [WP-0134 /003](https://github.com/jackgumpe/eledgercare/blob/db2f741c6c03b737fdd49d5564578e67ba42be9d/docs/agent-reports/eld-coordinator/WP-0134/003_2026-12-31_verification_eld-coordinator.md)
- Status ready-for-review · next owner `eld-coordinator` for synthesis and /001 and /002 dispatch

## Summary

The discussion changed my recommendation from nine initial fits to a proposed maximum of four. First require meaningful uneven ink-bearing support. Stop after a single visual qualification fit if the reader cannot see the task or has insufficient error to improve. Only after both gates would I propose one matched block of three fits. Stop after that block on any outcome. This is an author position. No permission to execute follows.

## Objective and acceptance criteria

Separate a spatial feedback hypothesis from numerical error, repeated computation, passive decay and a weak visual representation. State what a valid loss, an uninformative comparison and a promising result would each justify. Keep the retired reader closed.

## Change inventory

Added `docs/research/WP-0135/controls.md` for the controls, budget, endpoint arithmetic, failures and archive policy. The initial memo at `99353bed836a2461c2a73293c23b3df5834b5712` and its correction at the deliverable touch only that file. This reserved report follows separately. No external writes.

## Decisions and rationale

- /004 eld-rd-carbon persuaded me to use an exponential held-coefficient baseline and an irregular-versus-uniform character error contrast. A fused discretization changes the outcome even under pure leak. Retain a tied discrete gate with equal update depth and a replay holding the refreshed arm's weights fixed.
- /006 eld-field-geometry separated physical word distance from sampling density. Cross them on matched source pages, share blank decay and include invalid labels and digit lengths.
- The chair challenged early spending and inference across seeds. Require separate confirmation families for any later replication. A common gain cannot identify an irregular-sampling benefit.
- I found a weakness during memo inspection. If all controls fail to recover any IDs, a relative field safeguard alone allows silence. I added a proposed absolute 80% correct ID floor in every assessment family and sampling view. I also corrected the description of matched depth because elapsed costs are unknown.

## Verification and review map

I verified the dispatch with `pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin` and `printenv CODEX_THREAD_ID`. I read the WP-0128 state and spatial memos and the WP-0134 findings and verification at the assigned research parent. I reviewed [LTC v4, Algorithm 1 and Table 3](https://arxiv.org/pdf/2006.04439v4#page=2) and [CfC, 2022, equation 4 and Table 4](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf#page=4). Their sequence comparisons leave OCR transfer open.

I read the initial memo at the exact pin and inspected the correction and revised sections. The [final diff](https://github.com/jackgumpe/eledgercare/compare/688de58acb7cae0d64beef7779f0ad097ad7eb6e...ef81e5797d790659d53e24042465078ba34b315a) had no whitespace errors and contained only the [signed memo](https://github.com/jackgumpe/eledgercare/blob/ef81e5797d790659d53e24042465078ba34b315a/docs/research/WP-0135/controls.md).

```sh
git show 99353bed836a2461c2a73293c23b3df5834b5712:docs/research/WP-0135/controls.md
git diff -- docs/research/WP-0135/controls.md
git show ef81e5797d790659d53e24042465078ba34b315a:docs/research/WP-0135/controls.md | sed -n '1,12p;92,108p;139,205p'
git diff --check 688de58acb7cae0d64beef7779f0ad097ad7eb6e ef81e5797d790659d53e24042465078ba34b315a
git diff --name-status 688de58acb7cae0d64beef7779f0ad097ad7eb6e ef81e5797d790659d53e24042465078ba34b315a
```

## Risks, disagreements, and unfinished work

The thresholds and ceilings are proposed, with no empirical calibration. A suitable sampler, visual competence, compute feasibility, memory fit and transfer are unknown. A neutral result with valid controls would end this configuration's early budget. Invalid controls leave the mechanism unresolved. No software, numerical experiments, fitting, model calls, data acquisition or device work were part of this assignment.

## Handoff

Chair to publish unchanged, reconcile thresholds and freeze a discussion package for independent systems and mathematics review. No author push. Publication, both reviews and any later execution decision remain pending.
