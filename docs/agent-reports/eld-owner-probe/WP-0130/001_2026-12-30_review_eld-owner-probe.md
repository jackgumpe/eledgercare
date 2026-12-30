# WP-0130 / 001 · Source, separation and replay review of the line reader prototype

- Report path `docs/agent-reports/eld-owner-probe/WP-0130/001_2026-12-30_review_eld-owner-probe.md`
- Reservation [INDEX.md](../../../../INDEX.md#wp-0130--first-line-reader-prototype) · [Assignment](../../../coordination/WP-0130/assignment.md)
- Category review · Author `eld-owner-probe` · Publisher `eld-coordinator`, receipt pending
- Claude Code CLI · session `6c237048-2c48-4d5d-aaf2-2a97fab7aa59` · requested and runtime-stated model `claude-opus-5-6` · xhigh requested, effective effort not exposed
- Timestamp 2026-12-30T20:38:21Z
- `jackgumpe/eledgercare` · `review/wp-0130-systems` · `w130-claude`
- Base and inspected revision `a9f31bbc2ac34fd7adb4ab804f79a9663a22f055`
- Reviewed reports WP-0130 /004 and /005
- Status accepted, with one wording correction before closure
- Next owner `eld-coordinator`

## Result

The measurements reproduce and the source separation holds. I wrote none of the reviewed code. One provenance label is wrong but changes no number.

## Checks I ran

| Check | Result |
| --- | --- |
| `git status`, `git rev-parse HEAD` | Clean before and after, exact pin |
| `reader130_test.py` | 8 passed |
| `lines130_test.py` | 8 passed |
| `score130.py` | Totals match the findings |
| `verify130.py` | 192 pages replayed, evidence byte-identical |

The dispatch supplied the WP-0130 sources, plan and findings. I also opened the fixture, archive parser, grader, WP-0127 pass code and both author reports.

## Findings

**Separation holds.** `measure` calls the detector with only the gray page and optional rectangles. Truth enters later, for isolated references and CTC minimums. The archive parser takes geometry from saved model output and page size.

**Mask provenance holds.** Each page must match its pinned RGB hash. Lines rendered alone must occupy ordered bands and reproduce the page mask exactly. Both sides share PDFium and the 128 threshold, so this does not test another renderer or fainter print.

**Repeats are counted correctly.** Matching uses source line indices, never text. Duplicate or reordered proposals cannot earn extra credit.

**Correction required.** The plan calls the box source "Eleven document 0" and the findings say "archived Eleven boxes". `protocol127.py:10` orders the passes Stock, Eleven, Eleven, Stock, so document 0 is the first Stock pass. WP-0127 /003 reports byte-identical outputs, and `document127.py:157` enforces that for later passes. The boxes therefore stand for Eleven too. Name document 0 as Stock with I and cite that identity in both files. No rerun is needed.

## Is a bounded comparison well grounded?

Yes, for full-page projection on this register. All 1,116 crops equal their references and none lacks CTC frames. Three limits should shape the next assignment.

- Page and reference crops are identical, so comparing them cannot show a detector effect. Only six saved-box lines and two padded lines differ.
- The perfect page score follows from the row rule once printed lines are separated by blank rows. It confirms a property of this fixture, not robustness.
- The register has 429 distinct orders built from shared templates and word lists. Any fit must keep repeated orders in one split and must not present held-out register pages as new-layout evidence.

These are limitations, not release blockers. No training is needed to accept this packet.

## Gaps

- No command was denied.
- I did not separately extract the per-line pixel losses quoted in the findings. The replay confirms the evidence file and the scorer confirms the totals.
- I did not rerun the WP-0127 byte comparison.
- The exact commands carried no environment exports, and I did not check inherited settings. The replay's assertion that CUDA stayed uninitialized passed.
- The register run uses `prepare` only. The untrained network ran on synthetic tensors, so recognition, speed and memory remain unmeasured.

## Handoff

`eld-coordinator` corrects the two labels, records /002 and decides disposition in /003. This review releases no fitting, GPU or production work.