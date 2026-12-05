# WP-0051 | Where to invest after the saved stock-output audit

**Disposition: accept the nine verified field joins. Give saved-output field matching first priority.** Start with the continuation-table header in the F07 maintenance invoice if a repair is separately authorized. Original Baidu at ordinary depth remains the reference. Extra passes and daughter-model experiments are parked.

| Field and location | Printed | Saved ordinary-stock OCR in that field | Final extraction |
| --- | --- | --- | --- |
| F07 p2, refrigerator motor, L09 SKU | `WO-004724` | `WO-004724` | No mapped row |
| F07 p2, appliance labor, L10 net charge | `$100.00` | `$100.00` | No mapped row |
| F01 p1, capacitor, first stock-parts row | `CAP-45-5MFD-440V` | `CAP-45-SMFD-440V` | `CAP-45-SMFD-440V` |
| Cooling note p1, ticket span | `Ticket CL-I0O7` | `Ticket CL-1007` | `Ticket CL-1007` |
| Workshop order p1, high-pressure seal, stock ID | `10-7O1` | `I0-701` | `I0-701` |

The [full nine-row audit](../../../coordination/WP-0051/field-audit.md) includes the literal raw markup, printed page links and four exact controls. On F07 p2 the final header reads `Net Liner` in raw OCR where the source prints `Net Line`. The frozen mapper requires every header cell to match and its saved output omits the continuation rows. Returning a correctly located part or amount from these existing bytes is the cheapest discriminating test. The wrong seal ID equals the preceding row's ID already in the raw generation. Its cause within generation remains open.

The capacitor and cooling ticket provide concrete targets for a possible future full-page versus same-field crop comparison with matched correct readings, including the adjacent correctly read contactor SKU. There are no paired crop results here. Five printed pages in four purposefully selected, exposed synthetic development documents supply the nine joins. The three wrong raw target values and two downstream omissions are diagnostic counts. They do not estimate how often either occurs in maintenance work.

## Verification and limits

I pinned the [candidate and executable replay](https://github.com/jackgumpe/eledgercare/tree/9ea5e15f3d7d590967f2501475ccc642340f79d1/docs/coordination/WP-0051) before decisive review. `python -I -B -S docs/coordination/WP-0051/replay.py` reproduced the joins on the saved bytes. I separately inspected the printed pages, matched five full 300-dpi RGB digests, verified the literal excerpts, checked the historical native loader and call dispatch, and compared all 18 manifest entries including both weight shards across the archived records. The WP-0015 source PDFs have three distinct historical stock launches apiece with identical raw text and token sequences. The F01 and F07 triads use one measured generation per document. The archive evidence is specific to the two research extractors. [Source and public-byte receipts](../../../coordination/WP-0051/verification.json)

Claude Code Opus 5.5 independently accepted all nine joins, with an independent initial source check before exposure to the candidate. Its actual session and both return times are in the receipt. Claude also tried a one-header change in memory; I excluded that altered-input result from the disposition. The two missing values are visible in the unmodified historical outputs, and the whole-header condition is explicit in the frozen mapper. The reviewer's independent checks did not include rederiving the AB/BA identity or the five raster hashes. No new model calls, GPU work or repairs were needed. [Independent review](../../../agent-reports/eld-rd-reviewer/WP-0051/001_2026-12-05_review_eld-rd-reviewer.md)

## Time and publication

Assigned clock start 04:09:46 UTC on 2026-12-05. Archive search ended by the candidate freeze at 04:17:34. The final independent return arrived at 04:19:39, 9 minutes 53 seconds after the start. The coordinator made the disposition at 04:21:48 UTC. The release cutoff was 04:54:46 UTC.

Author and publisher: eld-coordinator, bound local session `01a20a53-eec1-72c1-864c-9f8be8f4aff5`, recorded Astra/xhigh launch, `coordination/bootstrap`, primary eledgercare worktree. Base `5c37a791b6d0f28a6e63ba1bc18e89e0b1322a5b`; reservation `f3442beb6c9a452e7e5233942c4c514cdfab559a`; candidate `9ea5e15f3d7d590967f2501475ccc642340f79d1`; verification receipt `6af21ded7b2971a8bb2f30e43cb9225eaaab4270`. Independent author eld-rd-reviewer, session `b6abc1d8-b3b7-4f1b-820d-e8727970ea8f`, CLI reported `claude-opus-5-5`, high requested. Its first check `df893b50f6482232adbdf818c8baa7f316f84927` and canonical review `217948348a683fb2231386577022f21efcb62724` were published unchanged on its reserved branch by the coordinator.

The packet adds the audit, text replay, verification receipt, independent working return and the two canonical reports. INDEX.md and CURRENT.md record the reservation and closeout. The coordinator retains the evidence. Any repair, crop comparison or training study needs a separate decision.
