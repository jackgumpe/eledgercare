# WP-0095 / 001: Runtime and evidence review of the scheduling paper

- Report path: `docs/agent-reports/eld-owner-probe/WP-0095/001_2026-12-26_review_eld-owner-probe.md`
- Sequence reservation: [INDEX.md, WP-0095](../../../../INDEX.md)
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` per the session environment. Effort xhigh was requested and is not exposed.
- Execution environment: Claude Code CLI, session `afcd5a1d-ed6d-44ef-a4e5-6edd440e4720` as given in dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-26T15:50:09Z, read at the start
- Repository / branch: jackgumpe/eledgercare, `review/wp-0095-runtime`
- Base and inspected revision: `669e05728c1870029efd3af5c961925a336a886b`
- Status: changes-requested
- Next owner: eld-coordinator

## Summary

The historical claims are accurate and the proposal is clearly separated from measurement. One correction is essential. The page 4 model permits device schedules that a single CUDA stream cannot run. This role reviewed the underlying studies earlier. I wrote none of this manuscript.

## Essential correction

**Tie device order to dispatch order on pages 4 and 9.** Page 4 lets two tasks on one resource run in either order. A CUDA stream runs work in the order it was issued.

Suppose dispatch D2 must follow D1 and each takes 1 ms. D1 issues K1, a 1 ms device task that also needs a 10 ms helper result. D2 issues K2, a 3 ms device task. The printed rules let K2 run first and finish everything at 11 ms. The stream runs K1 first and finishes at 14 ms.

Page 6 requires a zero gap to an exact checker. A checker built from page 4 would fail a correct scheduler here by 3 ms.

- On page 4, require $f_u <= s_v$ whenever device task $u$ is issued before $v$ on the stream.
- On page 9, limit insertion into earlier gaps to CPU workers and append device tasks in issue order.

The page 5 results are unaffected because they contain one device task.

## Recommended, not blocking

1. **Page 6.** At whole-millisecond durations, the page 9 rank already picks an optimal first dispatch throughout the page 5 family, except at its own 5 ms tie. Passing that family would not separate joint scheduling from Design 7. Score the simpler rules on the sealed cases and include one they fail. The 4.5 ms case works in half-millisecond units.
2. **Page 12.** Affinity restricts our thread. It does not keep other work off that core. The CPU 1 arm accumulated 218.9 ms of run-queue delay. State what would enforce the reservation.
3. **Page 10.** The example saves 35%. In WP-0089 the replay medians were 9.808 s per request and 9.221 s in decode. Only about 6% lies outside decode, including prompt processing. State that scale, since page 17 makes windows the fallback.
4. **Page 7.** CUDA stream queries report ready or not ready, not depth. Say how queue depth is tracked and charge for it.

## Verification

| Check | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean, expected revision |
| `python3 -I -B docs/research/WP-0095/check.py` | Passed. Source digest `05bccc3b…`, PDF digest `8ed3521f…` |
| Findings for WP-0088, 0089, 0092, 0093 and 0094 read directly | Page 3, 12 and 15 figures agree, including the withheld and unresolved results |
| WP-0093 decision rule against page 16 | Adapted faithfully |
| WP-0088 `placement.py` against page 13 | Sibling and L3 groups agree |

The manuscript, routing files and check source were supplied in the dispatch. The offline check covers no case with two device tasks, so it cannot detect the ordering gap.

I did not inspect the PDF, open external references, read live topology or compare the evidence tree with `c96ea02a`. No permission was denied.

## Handoff

Amend pages 4 and 9, rebuild the PDF and send the changed text for a short recheck. No execution is released. This report is my only deliverable.