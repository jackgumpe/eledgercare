# WP-0125 / 007 · When P can stop one continuation early

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0125/007_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /007](https://github.com/jackgumpe/eledgercare/blob/0a40089428f9bef3ce403f3cc562d334b8807bae/INDEX.md#L2938) and [assignment](../../../coordination/WP-0125/alternatives.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Served variant and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden for Python checks
- **Publication** Local commits. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T05:19:46Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0125-shortcut` at `/home/eledgercare/dev/eledgercare-worktrees/w125-shortcut`
- **Base** `0a40089428f9bef3ce403f3cc562d334b8807bae`
- **Deliverable** `8744928fa9f23945e77173ebc95f219243c256bf`
- **Previous report** [WP-0125 /005](https://github.com/jackgumpe/eledgercare/blob/db2b32ba6b793fd004a128f2c67adaf1f8b2cb47/docs/agent-reports/eld-decoder-systems/WP-0125/005_2026-12-30_research_eld-decoder-systems.md)
- **Related** [WP-0125 /004](https://github.com/jackgumpe/eledgercare/blob/f8b8ba3162646fd81828e84a11ca2ccdd1bc0ace/docs/agent-reports/eld-rd-carbon/WP-0125/004_2026-12-30_research_eld-rd-carbon.md) and [frozen evidence](https://github.com/jackgumpe/eledgercare/tree/65494a6206c26db90e62c87de17acdd73d8b77a1/docs/research/WP-0125/evidence)
- **Status** ready-for-review
- **Next owners** `eld-math-reviewer` /002 for independent reconstruction and `eld-coordinator` for disposition

## Summary

Under exact replay a serial P can reproduce the selected IDs and text with five prompt passes and 1,710 token forwards on the challenges. Observed buffered P spent eight and 3,032. I needed four and 1,513 for the same pages. Keep I. This is author verification. I also authored the WP-0125 layout controls and WP-0124 continuation study.

## Objective and acceptance criteria

Trace opportunity and guard differences on all six windows. Bound when a branch can safely stop, count replay, test protections and give a case requiring both next decisions. Keep the fixed evidence unchanged.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0125/shortcut.md` | State assumptions, conditional proof, costs and counterexample |
| Added | `docs/research/WP-0125/shortcut125.py` | `protected`, `schedule`, `cost`, `replay` and `controls` |
| Added separately | Report path above | Author verification |

No external changes or runtime edits.

## Decisions and rationale

Share the prefix through the first eligible action. For different supported actions stop L at its own next score on a protection or restart. Otherwise keep a completed private L while checking I. An apparently viable L can lose to a quiet I or win against a restarting I at fixed L scores. A discarded viable L could require a third prompt.

## Verification

| Check at the deliverable | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/shortcut125.py` | Exit 0. Three absent repeats, one equal choice, two LF restarts. All six selected I hashes matched. Conditional serial costs on offset and prior were 1 / 378 and 2 / 575 in prompts / forwards. | `replay` reuses the chair's `claims125.audit` and archived grades |
| Same script, constructed checks | Protected branches deferred to I. Holding L fixed and changing only I's block logit reversed the choice. | `controls` uses the policy author's `predict125.decide` |
| In-memory Python link check | All eight memo destinations present | Memo |
| `git diff --check 0a40089428f9bef3ce403f3cc562d334b8807bae HEAD`, `git diff --name-status 0a40089428f9bef3ce403f3cc562d334b8807bae HEAD`, `git status --short --branch` | Clean, two additions before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/0a40089428f9bef3ce403f3cc562d334b8807bae...8744928fa9f23945e77173ebc95f219243c256bf) |

## Review map

Inspect the [schedule](../../../research/WP-0125/shortcut125.py), [derivation](../../../research/WP-0125/shortcut.md), [routing logic](../../../research/WP-0125/probe125.py) and [archived results](../../../coordination/WP-0125/results.json). Check the 34-ID matches and lone differing predecessor token at positions 68 and 194.

## Risks, disagreements, and unfinished work

The serial counts are hypothetical. Abbreviation loses the unused suffix and its diagnostics. Live cancellation safety and deterministic replay remain untested. No model, device, tokenizer or timing work.

## Handoff

Chair publishes unchanged and verifies remote objects. Independent reconstruction remains pending. No runtime change or new inference released.
