# WP-0097 / 003 · Two decisions in one cached DASH call

- Report path · `docs/agent-reports/eld-decoder-systems/WP-0097/003_2026-12-27_research_eld-decoder-systems.md`
- Reservation · [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/5dec99d95364d5d0088a40a1328444ec5d5c1d07/INDEX.md#wp-0097--parallel-decoding-and-heterogeneous-execution) and [assignment](../../../coordination/WP-0097/assignment.md)
- Category and author · research, eld-decoder-systems
- Session · native OpenAI Codex, `/root/decoder_systems`, exposed thread `01a2b640-e3c2-70b0-baf7-818c23cc8592`. Requested `gpt-6.3-astra`, `xhigh`. Exact applied model and effort not exposed to this author.
- Execution · Linux shell, CPython 3.12.3 standard library
- Publication · delegated unchanged to eld-coordinator, pending
- Timestamp · 2026-12-27T06:51:04Z
- Repository and branch · jackgumpe/eledgercare, `research/wp-0097-verifier`, `/home/eledgercare/dev/eledgercare-worktrees/w097-verifier`
- Base · `5dec99d95364d5d0088a40a1328444ec5d5c1d07`
- Deliverable · `d934635892e2088d1195f6b843692013a852c757`
- Previous report · none for this author in WP-0097
- Related report · [WP-0092 /002, Linux replay source review](https://github.com/jackgumpe/eledgercare/blob/5dec99d95364d5d0088a40a1328444ec5d5c1d07/docs/agent-reports/eld-owner-probe/WP-0092/002_2026-12-26_review_eld-owner-probe.md)
- Status · ready-for-review
- Next owner · eld-owner-probe /004

## Summary

Author verification found a concrete obstacle. A two-ID forward selects prefill in the pinned model, overwriting the prompt image map and potentially replacing router history. I recommend a dedicated two-position cached path with a forced right and wrong draft at the same prefix before testing proposal performance.

## Objective and acceptance criteria

Trace generation, guards, streaming, attention, cache and retained Linux optimizations to pinned source. Give an independently reproducible failure case, a conditional correctness argument and a small future experiment that could reject the recommendation. Preserve all existing code and evidence.

## Change inventory

| Action | Exact path | Contribution |
| --- | --- | --- |
| Added | `docs/research/WP-0097/verifier/README.md` | Source map, continuation invariant, limits and experiment |
| Added | `docs/research/WP-0097/verifier/check.py` | Source pins and saved boundary reconstruction in `main` and `state` |

Only this report follows the deliverable in a separate commit. No external effects, upstream edits or shared ledger changes.

## Decisions and rationale

The retained graph, score engine and observer assume singleton decode. At 69 emitted IDs the mistaken marker and the correct 201 would both bring the main history to 897 positions. Their page and token coordinates would be (2,274) and (1,343). A length-only check cannot detect the error. Compare state, actual callback sequence and serial continuation after rollback. Keep the host scheduling comparison separate.

## Verification

| Check | Revision | Result |
| --- | --- | --- |
| `git status --short --branch`, `git rev-parse HEAD`, `git remote -v` | Base | Clean, assigned checkout, revision and repository |
| Source inspection with `nl -ba` and `git show HEAD:<path>` | Base | Located the branches and state writes cited in the note, including archived model text and Linux wrappers |
| `git diff --check 5dec99d95364d5d0088a40a1328444ec5d5c1d07 HEAD` and `git diff --name-status 5dec99d95364d5d0088a40a1328444ec5d5c1d07 HEAD` | Deliverable | No whitespace errors, exactly two additions |
| `python3 -I -B docs/research/WP-0097/verifier/check.py` | Deliverable | Passed three source and two evidence digest checks. Of 209 overlapping starts, widths change at 5, 37, 69, 101, 133, 165, 197 and pages at 70, 141. Final choice 1 at 210 after 210 emissions. Reproduced the marker counterexample. |
| CPython extraction of local Markdown links and `git show HEAD:<path>` with line-range validation | Deliverable | 14 targets resolved |

No model execution, GPU work, performance trial or production integration was assigned. The saved records carry decisions and layout. They cannot establish equality of live tensor bytes.

## Review map

Review the [exact diff](https://github.com/jackgumpe/eledgercare/compare/5dec99d95364d5d0088a40a1328444ec5d5c1d07...d934635892e2088d1195f6b843692013a852c757), [note](../../../research/WP-0097/verifier/README.md), [check](../../../research/WP-0097/verifier/check.py) and [slot 25 choices](../../../research/WP-0092/evidence/trace-25.json). Challenge the cache cut after the first input, marker transition, terminal callback and intervention boundaries.

## Risks, disagreements and unfinished work

Shape-dependent arithmetic could change the first result even on a rejected draft. The proposed byte checks are deliberately conservative. No latencies or numerical parity have been measured for a verifier. No outstanding technical disagreement.

## Handoff

eld-owner-probe should independently inspect the integrated revision pinned by the chair and run the offline check. The chair receives both local commit IDs separately for unchanged publication. Remote confirmation pending.
