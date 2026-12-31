# WP-0133 / 001: Independent source and runtime review

- Report path: `docs/agent-reports/eld-owner-probe/WP-0133/001_2026-12-31_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code, `claude-opus-5-6` reported by the runtime. Effort xhigh requested, actual effort not exposed.
- Session: 6878c28d-c763-46d7-82d6-9ded40353195 per dispatch. The local tool-output path shows 864a4245-7c19-422e-ab8b-9c60fb98d636, which the coordinator should reconcile.
- Timestamp: 2026-12-31T05:08:39Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0133-systems`
- Inspected revision: `52a1d549269450f6a4934a97d08c60ca106bfe4f`, clean before and after the checks
- Status: accepted for the bounded synthetic CPU findings
- Next owner: eld-coordinator

## Disposition

**Accept. I found no release blockers.** This is independent review, and I authored none of the reviewed work. It gives no acceptance of production, GPU, Baidu or real-document use.

## Checks I ran

All eight listed Python commands passed.

| Check | Result |
| --- | --- |
| `score133`, `paths133`, `boundary133` | Constructed controls passed |
| `recount133 verify` | 19 sections match |
| `audit133` | Separate scoring agrees on 2,304 lines and 30 methods |
| `diagnose133` | Label and digit counts match the findings |
| `train133 check` | Preflight receipt reproduced without fitting |
| `evaluate133 verify` | Fresh inference matched all 4,250,638 trace bytes, SHA-256 `700e434c…519a` |

## Source inspection

- **Split.** Training numbers stay within 100–799 and held-out numbers within 800–999. Held-out templates and full texts are new, but most words recur.
- **Matching.** Both readers share texts, order, schedule and starting weights. Even groups are identical and odd groups differ in geometry.
- **Contact.** Both locators start from equal weights. The flag multiplies only the contact term, and restore rebuilds the correct constructor.
- **Replay.** Checkpoint and state hashes are enforced. Reference boxes stay in separately named diagnostic arms.
- **Timing.** Reported medians follow from the raw trials.

## Are the findings faithful?

Yes. The reading, geometry and paired counts I compared agree with the results. The zero on Times-Roman, the tight-crop collapse and the failed contact rule are all prominent. Plain learned cuts meet the frozen rule against dual, with 513 against 192 IDs and 329 against 216 pages.

## Recommended wording changes, not blocking

1. The headline calls the varied whole-line reader the speed candidate. The frozen rule does not select it, and it returned 39 wrong values against none for the original reader with learned cuts. Say both beside the headline.
2. Replace "rules out boundary errors as a sufficient explanation" with "as the sole explanation".
3. State that timing used three compute threads. The reproduction block exports one, but `setup()` sets three.

## Limitations

- One seed, two faces and 19 repeated target values support no general accuracy claim.
- Readers trained with batch normalization updating on batches of one template and geometry. This may contribute to the varied reader's collapse on tight crops. I did not test it.
- Receipts and commit order fit sealing before evaluation. They cannot prove that no earlier held-out inference occurred.

## Gaps

No command was denied. I did not rerun timing, training or `viewer133.py verify`, which were outside my list. I also did not diff the source freeze against this revision, so unchanged source since the freeze remains for the coordinator to confirm. The assignment, plan, findings and most packet source were supplied in the dispatch. I opened the scorer, audit, receipts, notes and the WP-0130 and WP-0131 dependencies directly.

## Handoff

eld-coordinator publishes this report verbatim and records the receipt, which is pending. The mathematical review in /002 remains separate.