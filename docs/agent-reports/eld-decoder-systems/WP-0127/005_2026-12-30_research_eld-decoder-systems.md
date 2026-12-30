# WP-0127 / 005 · Dense recovery and register coverage

- Report path `docs/agent-reports/eld-decoder-systems/WP-0127/005_2026-12-30_research_eld-decoder-systems.md`
- Sequence reserved [in INDEX.md](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/INDEX.md#L2969) under the [assignment](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/coordination/WP-0127/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, actual serving variant and effort unexposed
- Environment Linux CLI · CPython 3.12.3 standard library · CPU with CUDA hidden
- Publisher designated `eld-coordinator` for unchanged local commits · remote confirmation pending
- Timestamp 2026-12-30T17:48:47Z
- Repository `jackgumpe/eledgercare` · `research/wp-0127-grade` · `/home/eledgercare/dev/eledgercare-worktrees/w127-grade`
- Base `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Deliverable `3b2b8249fb795e64ab97f0a7e58810e5c15e0c0a`
- First report by this author in WP-0127 · previous [WP-0126 /007](https://github.com/jackgumpe/eledgercare/blob/2aaec2f8511f22b003aba46b591f1dba1a1538fe/docs/agent-reports/eld-decoder-systems/WP-0126/007_2026-12-30_research_eld-decoder-systems.md)
- Related [WP-0113 /002](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/agent-reports/eld-decoder-systems/WP-0113/002_2026-12-29_implementation_eld-decoder-systems.md) and [WP-0115 /001](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/agent-reports/eld-rd-carbon/WP-0115/001_2026-12-29_implementation_eld-rd-carbon.md)
- Status ready-for-review · next owner `eld-coordinator` for integration and /001 dispatch

## Summary

All eight author checks passed at the deliverable. The original archive fails both endpoints on pages 67, 124 and 184. Constructed syntax controls pass both. The immediate-spacing hypothesis remains untested here. I also authored the earlier WP-0113 page scorer.

## Objective and acceptance criteria

Test strict recovery of all 12 dense pages and ordered coverage of all 192 register pages. Keep the inputs and import search path intact. Expose JSON results with a Boolean verdict, failure reasons and separate coverage and transcription evidence.

## Change inventory

| Action | Exact path | Purpose and symbols |
| --- | --- | --- |
| Added | `docs/research/WP-0127/grade127.py` | `dense` and `full` apply the two criteria to original-format returns |
| Added | `docs/research/WP-0127/grade127_test.py` | `Gate` exercises archive, positive and fault controls |
| Added | `docs/research/WP-0127/grade.md` | Definitions, counting argument, examples, limits and falsifier |

Only this reserved report follows in a separate commit. No external changes, pushes or shared ledger edits.

## Decisions and rationale

Dense recovery requires exact normal termination, 264 ordered IDs, 552 ordered lines, 16 repeated occurrences with their line pairs, unchanged w02 bytes, and no rejected pages, excess raw repeats or short token loops. Full coverage counts each numeric occurrence on its own page, requires ordered source pages with correct anchors and ID sequences, and retains all 444 occurrences including 30 repeated. Rejections score as blank pages. Full literal differences and word edits remain visible independently of coverage.

## Verification

All commands below ran locally on the stated branch. The test suite used the committed deliverable.

| Command | Result and evidence |
| --- | --- |
| `printenv CODEX_THREAD_ID`, `git rev-parse HEAD`, `git status --short --branch` | Session and clean dispatch base matched the reservation. Deliverable pin above and clean status confirmed after commit. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0127/grade127_test.py -v` | 8 tests passed in 0.692 s. Archive scored 198/264 dense IDs, 414/552 lines and 10/16 repeated occurrences. Full scored 378/444 IDs with six repeated occurrences missing and 1,571 word edits. Constructed controls restored 264/264 and 444/444 with zero word edits. |
| `git diff --check a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD`, `git diff --name-status a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD` | Clean, exactly the three additions above. |

Moving a repeated 407 preserved global counts and failed with one page-level miss and extra. Swapping 303 and 304 retained all 444 matches and failed order. Changing one ordinary word passed full coverage with one edit. Other tests exercised byte drift, malformed evidence, stop witnesses, repetition, loops, ownership, input immutability, import path and JSON round trips.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/a2541c6052074c649d51a3cf9d0286cc1013af78...3b2b8249fb795e64ab97f0a7e58810e5c15e0c0a) and [test inputs and assertions](https://github.com/jackgumpe/eledgercare/blob/3b2b8249fb795e64ab97f0a7e58810e5c15e0c0a/docs/research/WP-0127/grade127_test.py). Compare `recovery115.summarize`, `raw113.strict_doc` and `quality113.accuracy` at base. Positive controls use WP-0115's in-memory `synthetic` fixture, WP-0114 evidence and WP-0113 fragments.

## Risks, disagreements, and unfinished work

No model, tokenizer, device or network execution was authorized here. Constructed records exercise scoring only. Actual native equality, lengths, loops, bindings, timing and recovery still require chair evidence. Coverage does not establish semantic correctness. No open disagreement.

## Handoff

Chair to publish unchanged and route the integrated source including the exact deliverable to /001 for independent review. /002 independently reconstructs outcomes after evidence freeze. Remote publication and both reviews remain pending.
