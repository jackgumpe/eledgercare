# WP-0095 / 004: Runtime recheck of the amended scheduling paper

- Report path: `docs/agent-reports/eld-owner-probe/WP-0095/004_2026-12-26_review_eld-owner-probe.md`
- Sequence reservation: [INDEX.md, WP-0095](../../../../INDEX.md)
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` per the session environment. Effort xhigh was requested and is not exposed.
- Execution environment: Claude Code CLI, session `29d4006f-7d75-469f-b911-cdc2f76067d3` as given in dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-26T16:00:09Z, read at the start
- Repository / branch: jackgumpe/eledgercare, `review/wp-0095-runtime`
- Base and inspected revision: `e82651f1f9075aff9f0fe673cfe3a9acff90ed03`
- Previous report: [WP-0095 / 001](001_2026-12-26_review_eld-owner-probe.md), on `669e05728c1870029efd3af5c961925a336a886b`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

Accepted as a research proposal. The amendment resolves my essential objection, and no release blockers remain. I supplied the counterexample but wrote none of the manuscript.

## Changed statements

- **Page 4.** Device work starts after its own issue and after all earlier-issued work finishes. One issuer with positive dispatch times gives distinct issue times, so the order is complete. The 11 ms schedule is now illegal and 14 ms is correct. Buffer lifetimes now follow task starts and finishes.
- **Page 9.** Only ordinary CPU work may fill earlier gaps. Device tasks are appended in issue order.
- **Page 6.** The half-millisecond grid admits the 4.5 ms case, where ranking loses 0.5 ms. A held-out case must separate the two methods.
- **Pages 3, 7, 10 and 12.** The two median statistics, queue estimate, 6% timing context and affinity limit are stated accurately.

## Optional corrections

1. **Page 6.** Fix the dispatch order when encoding the page 4 stream case. If a policy may issue the 3 ms task first, 11 ms becomes legal and the case no longer tests overtaking.
2. **Page 8.** The PDF sets the placement argument inside the subscript, as in $V_{t(p)}$ beside $V_{t-1}(q)$. Writing `V_(t)(p)`, and likewise for `C`, `M` and `V_K`, should fix it. I recommend this before Jack's copy is made.
3. **Footers.** Pages from 10 onward print as "010 / 18".

## Verification

| Check | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean, expected revision |
| `python3 -I -B docs/research/WP-0095/check.py` | Passed, now covering both stream results. Source digest `174426a3…`, PDF digest `9d955119…` |
| Direct reads | Reports /001 and /002, PDF pages 3–13, 16 and 17 |

The manuscript, check source and routing files were supplied in the dispatch. I ran no diff against the earlier edition because that command was not authorized. I did not rebuild the PDF, view its other pages, open external references or read live topology. No permission was denied.

## Handoff

The coordinator may proceed to /003 once /005 is recorded. No execution is released. This report is my only deliverable.