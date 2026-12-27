# WP-0099 / 003 · LLA ownership and delayed returns

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0099/003_2026-12-27_research_eld-decoder-systems.md`
- **Sequence** [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/1b0b9a8ec4b6bd464e0fab89e709b15983b621ac/INDEX.md#L2567) under the [assignment](../../../coordination/WP-0099/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d` (`/root/lla_boundaries`)
- **Model and effort** The chair reported dispatch with `gpt-6.3-astra` at `xhigh`. The runtime exposed Codex and the session ID to me. I have no separate provider confirmation of the exact backend or applied effort.
- **Environment** Linux shell, Git 2.43.0, Python 3.12.3
- **Publisher** Local commits by the author. Unchanged publication by `eld-coordinator` pending.
- **Timestamp** 2026-12-27T16:33:42Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0099-boundaries` in `/home/eledgercare/dev/eledgercare-worktrees/w099-systems`
- **Base** `1b0b9a8ec4b6bd464e0fab89e709b15983b621ac`
- **Deliverable** `20d42d6d9b0f3fd42b9065157e198107dbdee2c1`
- **Previous report** None for this assignment
- **Related evidence** WP-0098 [return](../../../research/WP-0098/evidence/return.json) and WP-0097 [amendment](../../../research/WP-0097/amendment.md). No peer proposal reviewed.
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` through the chair

## Summary

Delegate counterexample selection and early stops within one offline allowance. Keep one local chair responsible for exclusive resources across modules. Author checks on a constructed sequence caught a delayed close that a module name alone would admit.

## Objective and acceptance criteria

Define adjacent workload boundaries, delegation and escalation, preserve evidence attribution, and offer a reproducible failure plus a useful control. Limit the work to a memo and this report.

## Change inventory

| Action | Exact path | Contents |
| --- | --- | --- |
| Added | `docs/research/WP-0099/boundaries.md` | Proposal and embedded Python checks for `step` and `eligible` |
| Added afterward | `docs/agent-reports/eld-decoder-systems/WP-0099/003_2026-12-27_research_eld-decoder-systems.md` | Author evidence and handoff |

Only the local branch and owned worktree changed. No external effects or push.

## Decisions and rationale

A second LLA assignment can receive the first one's delayed reply even if the first process really stopped. Record an increasing generation and check the entire current ticket on closure. Keep worker evidence separate from chair observations. The historical Linux record motivates the checks. It records no such late return.

## Verification

At the clean deliverable above, `HEAD^` was the assigned base. All commands below used the owned worktree.

| Command or inspection | Result |
| --- | --- |
| `git diff --check HEAD^ HEAD`, `git diff --name-status HEAD^ HEAD`, `git status --short --branch` | Clean. Only the memo added. |
| `git diff --exit-code 2a1999dc9954452e1510a42f2aba66484b7498e5 HEAD -- docs/research/WP-0098/evidence/return.json` | Unchanged. Inspected invocation, process lists, lock and job checks. |
| `git diff --exit-code de79308a2e694e0f898e8bf307422ec8794f589c HEAD -- docs/research/WP-0097/amendment.md` | Unchanged. Inspected the repeated control and wrong marker at 895. |

I ran these pipelines with Bash `pipefail`. The second changes only the stream sent to Python.

~~~sh
sed -n '/^```python$/,/^```$/p' docs/research/WP-0099/boundaries.md | grep -v '^```' | python3 -I -B -
sed -n '/^```python$/,/^```$/p' docs/research/WP-0099/boundaries.md | grep -v '^```' | sed 's/ticket != owner/ticket[1] != owner[1]/' | python3 -I -B -
~~~

The first exited 0 with all 13 assertions passing. The second exited 1 as intended with `AssertionError` at input line 35, `assert step(new, "close", a, True) == new`. The weaker check let the first LLA return close the later LLA ticket.

## Review map

Inspect [the exact change](https://github.com/jackgumpe/eledgercare/commit/20d42d6d9b0f3fd42b9065157e198107dbdee2c1) and [memo](../../../research/WP-0099/boundaries.md). Lines 15–25 state the assumptions. Lines 35–84 contain the constructed examples. Challenge both the ownership transition and the trusted origin of an evidence submission.

## Risks, disagreements and unfinished work

The example assumes trusted dispatch, chair observations and serialized state. It does not implement durable storage, isolation, admission or process monitoring. No model work, device operations, live crash tests, host changes or independent checks ran in this assignment. I make no performance claim.

## Handoff

The chair can publish both commits unchanged and bind the integrated candidate for independent review by `eld-owner-probe`. Remote confirmation and disposition are pending.
