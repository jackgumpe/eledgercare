# WP-0126 / 007 · Separating a duplicate header from a line feed

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0126/007_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /007](https://github.com/jackgumpe/eledgercare/blob/150fdd2f11ce20b82fd68f4d0e2fd586d469287c/INDEX.md#L2957) and [diagnosis assignment](../../../coordination/WP-0126/alternatives.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c` verified via `printenv CODEX_THREAD_ID`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Actual serving variant and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library with CUDA hidden
- **Publication** Local commits only. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T16:34:15Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0126-repair` at `/home/eledgercare/dev/eledgercare-worktrees/w126-repair`
- **Base** `150fdd2f11ce20b82fd68f4d0e2fd586d469287c`
- **Deliverable** `afaedc2716024b796dba42de36083738644b8255`
- **Previous report** [WP-0126 /005](https://github.com/jackgumpe/eledgercare/blob/da2549a38e4c3eb0ceb6c99308ee6022bd719e2c/docs/agent-reports/eld-decoder-systems/WP-0126/005_2026-12-30_research_eld-decoder-systems.md)
- **Related** [WP-0125 /003](https://github.com/jackgumpe/eledgercare/blob/f9ce57d85e459df25e1ca978b9674e2b9e291eb7/docs/agent-reports/eld-coordinator/WP-0125/003_2026-12-30_verification_eld-coordinator.md) and [WP-0126 fixed grades](https://github.com/jackgumpe/eledgercare/blob/43426695815a8232cf23ccd8bb7859faad010517/docs/coordination/WP-0126/results.json)
- **Status** ready-for-review
- **Next owners** `eld-math-reviewer` /002 for independent reconstruction and `eld-coordinator` for disposition

## Summary

Deleting either duplicate opener on a copy was sufficient for all five failed L pages to pass. Replacing only LF by spaces fixed none. The repaired copies added no page over immediate I. This is author verification. I also authored the WP-0126 layouts.

## Objective and acceptance criteria

Test a single matching duplicate in each completed L return without truth as a selector input. Regrade unchanged pages, controls and both baselines. Distinguish page acceptance from absolute errors of all four Maple 703 edges on all four challenges.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0126/repair126.py` | `variants`, `grade`, `controls` and full matched comparison |
| Added | `docs/research/WP-0126/repair.md` | Conditional repair, counterexample and error table |
| Added separately | Report path above | Author verification |

No writes to raw returns, truth, grades or external resources.

## Decisions and rationale

Extend the coordinator's [WP-0125 string diagnostic](../../../research/WP-0125/causal125.py) to all six complete L returns. Require one duplicated left-coordinate start, one unmatched marker and a strictly parseable candidate. Run the same unmodified WP-0118 page scorer as WP-0126. Keep every failed page and abstention in its scheduled denominator.

## Verification

| Check at the deliverable | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/repair126.py` | Exit 0. Matched 18 slot digests and 54 complete original page grades. Challenge L and spaces-only each pass 8/12 pages, 16/24 orders and 0/4 windows. Both deletions, I and A each pass 12/12, 24/24 and 4/4. | `main` and memo acceptance table |
| Same script, controls | Offset unchanged, 3/3 pages. Prior rises from 2/3 to 3/3 with either deletion only. Mismatched, repeated and ambiguous copies abstain. A constructed wrong top passes text after deletion and fails registration. | `controls` and control counts |
| Same script, sixteen challenge edges | Mean absolute error 2.9164 pt after either deletion, 3.1144 each for I and A. Compared with I, six smaller, eight equal and two larger. Compared with A, five smaller, ten equal and one larger. | Per-edge table in memo |
| In-memory Python link check | All nine memo destinations present | Memo |
| `git diff --check 150fdd2f11ce20b82fd68f4d0e2fd586d469287c HEAD`, `git diff --name-status 150fdd2f11ce20b82fd68f4d0e2fd586d469287c HEAD`, `git status --short --branch` | Clean, two additions before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/150fdd2f11ce20b82fd68f4d0e2fd586d469287c...afaedc2716024b796dba42de36083738644b8255) |

## Review map

Compare [the script](../../../research/WP-0126/repair126.py), [analysis](../../../research/WP-0126/repair.md), [original strict assessment](../../../research/WP-0118/grade118.py) and [slot evidence](../../../research/WP-0126/evidence/).

## Risks, disagreements, and unfinished work

Edited strings are retrospective diagnostics. Token loops and stops refer to the native returns. No changed token IDs, model continuation, live rescue, timing claim or official credit. Four dependent cases cannot establish a coordinate improvement elsewhere. No model, tokenizer, installed runtime or device checks in this role.

## Handoff

Keep I. The coordinator publishes unchanged and verifies remote identity. Independent outcome review remains pending. No new implementation or inference is released.
