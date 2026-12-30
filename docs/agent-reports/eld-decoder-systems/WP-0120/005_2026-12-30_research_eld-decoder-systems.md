# WP-0120 / 005 · Delayed restart watch

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0120/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/4bb188d0e4afaf5bc85439180776d75a3fa5325f/INDEX.md#L2858) and [assignment](../../../coordination/WP-0120/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and thread exposed. Specific backend and applied effort unavailable for independent confirmation.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden
- **Publication** Local author commits. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-30T01:06:08Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0120-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w120-layout`
- **Base** `4bb188d0e4afaf5bc85439180776d75a3fa5325f`
- **Deliverable** `da1836fe53264a87d44d8f9d2323a924bc2bb0a8`
- **Previous report** None by this author in WP-0120
- **Related** [WP-0119 /003](https://github.com/jackgumpe/eledgercare/blob/411725508bacac3a407bc06f890e4edad21159fe/docs/agent-reports/eld-coordinator/WP-0119/003_2026-12-30_verification_eld-coordinator.md) and [my WP-0119 /005](https://github.com/jackgumpe/eledgercare/blob/411725508bacac3a407bc06f890e4edad21159fe/docs/agent-reports/eld-decoder-systems/WP-0119/005_2026-12-30_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /001 and `eld-math-reviewer` /002

## Summary

A one-step watch alerts on both abandoned boxes and preserves dense 883. The chair reports a PAGE barrier on each alert. Prefer testing horizontal spacing at the original conflict while retaining A as comparator. This is author verification. My prior work includes WP-0113 occurrence scoring, WP-0115 geometry, WP-0116 spatial discussion, WP-0117 advocacy for B and both subsequent layout controls.

## Objective and acceptance criteria

Exercise one-step and bounded field tracking on archived B events and adversarial fixtures. Separate logged restarts from permitted edits, preserve independent histories, identify unskippable controls and account for stopping, storage and rollback.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0120/watch.md` | Monitor invariant, reversal, rival, costs and falsifiers |
| Added | `docs/research/WP-0120/watch120.py` | Prefix-bound observations and constructed failures |
| Added separately | Report path above | Author verification |

No external changes.

## Decisions and rationale

The strict reader cannot match the abandoned opener after a literal restart. A narrow veto of that winner would still have to stop at PAGE. The chair’s preliminary [replay](https://github.com/jackgumpe/eledgercare/blob/5fc9b445cde9f4fa02e12cf271dbdb1ef1f76d0d/docs/research/WP-0120/rank120.py) changed my preference before final freeze. My tests verify the consequence of those reported barriers on constructed data. No rank measurement or additional tokenizer use by this author.

## Verification

Commands ran at the deliverable above, with `export CUDA_VISIBLE_DEVICES=''`.

| Command | Observed result | Evidence |
| --- | --- | --- |
| `sha256sum --check --quiet --strict docs/coordination/WP-0119/offline-inputs.sha256` | Exit 0, 445 entries | Offline manifest |
| `sha256sum --check --quiet --strict docs/coordination/WP-0119/SHA256SUMS` | Exit 0, 93 entries | Packet manifest |
| `python3 -I -B docs/research/WP-0120/watch120.py` | Exit 0. Dense 864–865 keep. Both wider 196–197 alert. All constructed controls passed. | `archive` and `controls` |
| `git diff --check 4bb188d0e4afaf5bc85439180776d75a3fa5325f HEAD` and `git diff --name-status 4bb188d0e4afaf5bc85439180776d75a3fa5325f HEAD` | Clean, two additions | [Diff](https://github.com/jackgumpe/eledgercare/compare/4bb188d0e4afaf5bc85439180776d75a3fa5325f...da1836fe53264a87d44d8f9d2323a924bc2bb0a8) |
| `git status --short --branch` | Clean owned branch | Before report |

## Review map

Inspect [watch and scan](../../../research/WP-0120/watch120.py) against the [memo](../../../research/WP-0120/watch.md), original B events and strict reader linked there. The synthetic scan assumes guarded rank order and compositional fragments.

## Risks, disagreements, and unfinished work

A delayed restart after extra space defeats one step. A restart after the top comma defeats both versions. Horizontal spacing might still fail. No changed continuation, GPU, live model, timing or adoption was authorized. Neither alert earns a recovery.

## Handoff

The chair can publish unchanged, verify remote commits and bind both independent checks to the integrated candidate. Recheck rank barriers, controls and the proposed horizontal spacing certificates before disposition.
