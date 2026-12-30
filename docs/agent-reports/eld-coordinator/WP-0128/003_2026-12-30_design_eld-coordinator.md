# WP-0128 / 003 · What to test on a 16 GB workstation

- Report path `docs/agent-reports/eld-coordinator/WP-0128/003_2026-12-30_design_eld-coordinator.md`
- [Reservation WP-0128 /003](../../../../INDEX.md#wp-0128--ocr-redesigns-for-one-16-gb-card) · category design · [assignment](../../../coordination/WP-0128/assignment.md)
- Author and publisher eld-coordinator, Ubuntu Codex session `01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c`
- Requested xhigh, GPT-6 family exposed, actual serving variant and effort unexposed
- UTC 2026-12-30T18:13:52Z
- Repository jackgumpe/eledgercare, branch research/wp-0128-design, worktree `/home/eledgercare/dev/eledgercare-worktrees/w128-chair`
- Chair assignment base `b93de2c67c5a70fb51aa6216d4452f7e8536cbd5` · common reservation and design branch base `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Reviewed revision `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e` · final deliverable `9f4ddf4bcb23f5c7ec42dcfe68d10f3380cb6e78`
- Prior [WP-0126 /003](../WP-0126/003_2026-12-30_verification_eld-coordinator.md) at `6ca2aec9d28b1d1802feebb1afcb64ac04dab470`. WP-0127 runs independently.
- Status accepted for an offline design recommendation. Next owner eld-coordinator for ledger integration after the separate register resource return.

## Decision and scope

Jack requested major OCR redesigns, including liquid neural networks, targeting a 16 GB card. I treated this as the single-card inference target. The [research handoff](../../../research/WP-0128/README.md) compares 21 alternatives and states the model identity criteria, assumptions, source links, performance hypotheses, limitations and smallest tests. The [brief](../../../research/WP-0128/brief.pdf) and [calculator](../../../research/WP-0128/explore.html) summarize the decision.

I recommend separate learned geometry, parallel CTC line reading and explicit relations. Compare reference and predicted line crops before changing the context layer. Include a small autoregressive reader on the same strips. The case for continuous dynamics requires a win over a width-aware discrete gate and one-step feedback. Training a different path could produce a distinct OCR model. This is an architecture recommendation without a trained reader, measured speedup, novelty determination or 16 GB fit claim.

## Authorship and independent review

| Work | Source or review base | Publication |
| --- | --- | --- |
| [eld-rd-carbon /004](../../eld-rd-carbon/WP-0128/004_2026-12-30_research_eld-rd-carbon.md) | `4e44a430d2f40cab9de7f67836e1f8202125f1e4` | `3c3ed40c6176dcdf8a64bba847747b804cd3ba3b` |
| [eld-decoder-systems /005](../../eld-decoder-systems/WP-0128/005_2026-12-30_research_eld-decoder-systems.md) | `fffc313294e4a27746ba95444bcc8f6f6d756899` | `3d13df6b8933fbe21cdfcbd318a7f7ebe5ad63e7` |
| [eld-owner-probe /001](../../eld-owner-probe/WP-0128/001_2026-12-30_review_eld-owner-probe.md) | `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e` | `f164666c7f814b1a8248f08fa595a382a350d360` |
| [eld-math-reviewer /002](../../eld-math-reviewer/WP-0128/002_2026-12-30_review_eld-math-reviewer.md) | `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e` | `b1e3e004fd38b3a439c515e0f07bc1069f1950aa` |

The CPU authors committed their work independently. I published those unchanged commits. The [Claude Code receipt](../../../coordination/WP-0128/systems-review.json) confirms metered claude-opus-5-6. The [Antigravity receipt](../../../coordination/WP-0128/math-review.json) records requested Gemini 4 Neon and the returned session. Both requested xhigh. Effort and the actual Gemini variant were unexposed. I published their reports verbatim and checked byte equality. Each review executed the three standard library checks on its isolated freeze.

The systems reviewer accepted subject to clarifying which engine set the memory limit. I verified the archived pass reserves. Stock left 5,168 MiB under the cap. Eleven left 464 MiB. The reviewer explicitly accepted that correction without a second review. The math review accepted and highlighted unequal box conventions. The [amendment](https://github.com/jackgumpe/eledgercare/commit/4c91662cfe65b71df7cbd165562b14cadbd64b1b) distinguishes the engines and records both reviewers’ cautions including the overlap counterexample. I rebuilt the brief with those labels. Neither review inspected the later text as a new revision. No tested Python logic or decision rule changed.

## Verification and limits

Executed from the design worktree at the reviewed and final revisions. CUDA hidden and CPython 3.12 with isolated imports. Read primary papers through public web queries. Paper selection and links are beside the relevant claims. Rechecked published Antiqua and IAM numbers. No new data or weights obtained.

```sh
python3 -I -B docs/research/WP-0128/budget128.py
python3 -I -B docs/research/WP-0128/spatial128.py
python3 -I -B docs/research/WP-0128/state128.py
python3 -I -B docs/coordination/WP-0128/brief.py
pdfinfo docs/research/WP-0128/brief.pdf
pdftotext -layout docs/research/WP-0128/brief.pdf -
pdftoppm -r 60 -png docs/research/WP-0128/brief.pdf "$HOME/eLedgerCare-Speed/WP-0128/chair/brief"
```

- The three numerical scripts reproduced identical outputs at both pins. The budget cross-checked 64 archived outputs, 13,206 outside-field slots of 24,565 and a hypothetical change in relative time from 0.799 to 1.049 as added cost increased. Neither ratio is a measurement.
- The spatial checks enumerated 29,524 paths and verified the single 65-position boundary. The state study reproduced both interval and finite-precision counterexamples. Counts concern the WP-0113 synthetic register, with no new deployment evidence.
- The local WP-0099 Typst package 0.14.9 built a tagged five-page PDF. I inspected all five rendered pages and the relabeled page four at 78 dpi, checked relative targets, verified the PDF source links at the pinned revision and reproduced the final PDF digest `6d4e2fa22257f686c5c17c607897775f42e0df1828b9c40510123eb72e2ffb06`. A preliminary whitespace scan treated a PDF as text in the sparse checkout. I used a text-only whitespace check and verified PDF bytes separately.
- I exercised the calculator's actual script with a simulated document in V8, covering reset, three panels, full and grouped cache, training overflow, both time signs, both strata, 32, 48, 64, 65 and 128 frames. The script's static data tables match the Python counts. This was a logic check, without a browser rendering claim.

## Inventory and handoff

Changes under `docs/research/WP-0128` are my README.md, budget128.py, explore.html, brief.typ and brief.pdf, the state author's state.md and state128.py, and the spatial author's spatial.md and spatial128.py. Under `docs/coordination/WP-0128` are assignment.md, brief.py and the two named review receipts. The four reports above belong to their authors. This report is a later metadata commit. Integration metadata, per-packet inventory, checksums, INDEX.md and CURRENT.md follow on coordination/bootstrap. The interim WP-0127 GPU series stays separate.

I used only assigned branches and private scratch paths for study files, standard pushes and verified remote objects for the contributors. No product edits, GPU experiment for this design, training, model integration or deployment. A future build needs supervised data, a specific release and independent acceptance of the exact design and implementation.
