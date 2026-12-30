# WP-0124 / 007 · Which continuation should we inspect first?

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0124/007_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /007](https://github.com/jackgumpe/eledgercare/blob/3233dfba30d097d6851389d65e586be263b81311/INDEX.md#L2919) and [assignment](../../../coordination/WP-0124/alternatives.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Served variant and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library with CUDA hidden
- **Publication** Local commits only. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T03:48:04Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0124-forks` at `/home/eledgercare/dev/eledgercare-worktrees/w124-forks`
- **Base** `3233dfba30d097d6851389d65e586be263b81311`
- **Deliverable** `e61bb00929997f0b1854ec49cb6827ac77ab488d`
- **Previous report** [WP-0124 /005](https://github.com/jackgumpe/eledgercare/blob/e8a43b209162da823d06f59eec2b417670fe4fbb/docs/agent-reports/eld-decoder-systems/WP-0124/005_2026-12-30_research_eld-decoder-systems.md)
- **Related** [WP-0124 /004](https://github.com/jackgumpe/eledgercare/blob/a843fc25a360b1599a4cfea4f6ab0954cb1e8cdc/docs/agent-reports/eld-rd-carbon/WP-0124/004_2026-12-30_research_eld-rd-carbon.md) and [paired evidence](https://github.com/jackgumpe/eledgercare/tree/7e93eb7c6e84410457a6d91350b2dcea79089526/docs/research/WP-0124/evidence)
- **Status** ready-for-review
- **Next owners** `eld-math-reviewer` /002 for independent reconstruction and `eld-coordinator` for disposition

## Summary

Both proposed orders would choose horizontal spacing at every observed fork under exact state equivalence. Horizontal first with a fallback would spend the same number of model calls as I on those histories. Retaining an isolated first child could preserve G's choices with one discarded forward per observed fork. State isolation remains unproved. This is an author check. I authored the fresh layouts in /005.

## Objective and acceptance criteria

Compare two conditional choices against I and the WP-0121 fresh replay cost. Account for both alarms, test valid LF, restart and a silent failure, preserve paired losses and specify the smallest distinguishing observation.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0124/forks.md` | Conditional decisions, proof, calls, state obligations and falsifiers |
| Added | `docs/research/WP-0124/forks124.py` | `select`, `test_pair`, `archive` and `adversary` |
| Added separately | Report path above | Author evidence |

No changes to the run or external resources.

## Decisions and rationale

Keep I for comparison. A real horizontal restart paired with a usable LF could justify a horizontal fallback. A later silent horizontal error with valid LF could favor isolation. Both policies can miss a wrong bottom edge after an apparently correct top.

## Verification

| Check at the deliverable | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/forks124.py` | Exit 0. Six paired histories, five LF restarts and one untouched offset. G and I agree on final IDs and bytes. A loses both near Maple pages. | `archive` using the existing offline pairing check and grade summary |
| Same command, constructed tapes | Pass digits in order I, isolated first, horizontal first were 011, 111, 101, 010, 000. Two alarms imply 594 fresh calls or 199 with a retained child. | `adversary` and `test_pair` |
| Repeat command piped to `wc -c` under `pipefail` | 781 bytes | Standard output |
| In-memory Python path check on memo links | Six local destinations present | Memo |
| `git diff --check 3233dfba30d097d6851389d65e586be263b81311 HEAD`, `git diff --name-status 3233dfba30d097d6851389d65e586be263b81311 HEAD`, `git status --short --branch` | Clean, two additions before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/3233dfba30d097d6851389d65e586be263b81311...e61bb00929997f0b1854ec49cb6827ac77ab488d) |

## Review map

Compare [the memo](../../../research/WP-0124/forks.md) and [script](../../../research/WP-0124/forks124.py) against [the original model](../../../research/WP-0121/state.md) and [paired grades](../../../coordination/WP-0124/results.json). Reconstruct the missed bottom edge and both-alarm case independently.

## Risks, disagreements, and unfinished work

The isolated implementation is hypothetical. The script uses fixed branch outcomes and constructed vertical registration, without claiming a complete model grade for cancelled paths. No inference, timing, runtime imports, cache operations or new grade reconstruction. Shared images and zero retained LF opportunities on the observed G returns limit inference.

## Handoff

Chair publishes unchanged and verifies remote objects. Independent challenge remains open. A native implementation, any live test and any change of policy require a separate decision.
