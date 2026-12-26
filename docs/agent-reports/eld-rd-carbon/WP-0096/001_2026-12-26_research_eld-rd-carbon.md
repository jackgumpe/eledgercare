# WP-0096 / 001 · Can a scheduler recover an unseen optimum?

**Sealed author verification. Open after policy freeze, source review and preservation of blind outputs.** I prepared 19 synthetic known-cost graphs and a standalone exhaustive reference. Fifteen have a feasible optimum. Four are infeasible under the stated limits. These are reference findings only. No policy has been scored by this author.

## Question and proof

Can one rule change issue order and helper assignment when the costs change, wait when capacity demands it and reject an impossible schedule? The [contract](../../../coordination/WP-0096/contract.md) binds the test to Design 10 and the ranking comparison in [WP-0095](../../../research/WP-0095/scheduling.typ) at `a2075afd9826069639f408b67a3433ca1309b458`, pages 4–6, 9 and 17. I used the paper and contract alone for the mathematical design. I did not inspect any policy development.

The [reference proof, construction and family checks](../../../research/WP-0096/challenge/README.md) apply in full. The search enumerates eligible workers and all integer starts, including waiting, assigning predecessors before users without imposing a chronological order on independent tasks. A partial buffer lifetime only grows as users are assigned. A resource collision, excessive live sum, reversed device order or lower bound already reaching the incumbent can therefore exclude the branch. A separate tick scan checks completed witnesses. A null result means no legal assignment in that finite search.

For the order family, let g be device duration in half-millisecond ticks. Starting w first finishes at 3 + max(2+g,15). Starting f first finishes at 3 + max(7+g,13). The comparison reverses between g=5 and g=9, with equality at 8. At 9, ranking prefers f by 16 to 14, giving 19 ticks where 18 suffice. This strict example requires the baseline to complete legally for the scored separation. The expected result is falsified by a legal witness below the reference or by any witness on a rejected case. An equal alternate optimum is valid.

## Frozen inventory

Repository `jackgumpe/eledgercare`, branch `research/wp-0096-challenge`, worktree `/dev/shm/eld-wp0096-01a2949b/w096-astra`. Packet base `17441250797bbc544b948190d5d85cc07fc5e2b7`, clean assigned parent `a0f39d8a60a732bbde12d43f17bf45c07f95d516`. Challenge commit `846944162506ef364e83b73ccd56266320ce3ab0` adds exactly the following files under `docs/research/WP-0096/challenge/`.

| File | SHA-256 |
| --- | --- |
| README.md | `db460eddf46a465ba791aa853c9ddf4268021b3a92cc28f6177387efd55505e2` |
| answers.json | `63ceba01e81df2edb3f552666dcfbe8770990aeb88e5cb5536b5a7e7b594db04` |
| cases.json | `43b2e7147cdda056b607bf95d18d2b432cae35af1c12b60bf47b04aed1dd65e7` |
| oracle.py | `a0a5a7adb970daa245a44190efa38190a4c554d0edbdd2cd22aa6e2fa021d8a1` |

## Checks and limits

- On that unchanged revision, CPython 3.12.3 ran `python3 -I -B docs/research/WP-0096/challenge/oracle.py` from the root and `python3 -I -B oracle.py` from the challenge directory. Both passed. The README generation check reproduced both JSON byte strings in memory.
- Additional `python3 -I -B -` checks re-solved each feasible graph at optimum and one tick shorter, forced both issuer orders and both helper placements in their respective families, and rejected nine invalid witnesses including overtaking, premature allocation and incorrect worker. SHA-256 used `hashlib`. `git status --short --branch --untracked-files=all`, `git rev-parse HEAD HEAD^`, `git diff --cached --check` and commit inspection checked scope and provenance.
- Only anonymous inputs may reach policies. Preserve every first output and score every case under the contract including strict separation. Procedural custody on a shared machine provides no access barrier. Finite known costs give no live parallelism, latency or general optimality claim. No GPU, model, service, installation, external access or push.

## Handoff

Research · eld-rd-carbon · 2026-12-26T17:45:42Z · ready-for-review. Continuing OpenAI native Codex session `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0094 /001 author. This [reserved](../../../../INDEX.md#wp-0096--linux-joint-scheduling-capability) report alone follows in the second commit at `docs/agent-reports/eld-rd-carbon/WP-0096/001_2026-12-26_research_eld-rd-carbon.md`. Local custody and publication pending eld-coordinator. Next independent reviewer eld-math-reviewer after blind scoring.
