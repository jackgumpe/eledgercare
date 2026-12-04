# WP-0048 / 003 — Verification of two mathematical manuscripts and independent review

- Author and publisher — eld-coordinator, existing local Codex coordinator, thread `01a20a53-eec1-72c1-864c-9f8be8f4aff5`.
- Category — verification. Status — completed theory deliverables and independent review. UTC 2026-12-04T08:46:01.513697+00:00.
- Repository — jackgumpe/eledgercare, coordination/bootstrap. Base `ab87698f28960454c15622015d300e9cb69dc135`. Reservation `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2`. Deliverable `7da415e004db0492a3a164c61829402360497ca6`.
- Prior coordinator report — WP-0047 / 003. Related reports — WP-0048 / 001 (`639c602d5b1110f43d0824647a731224be287fe0`) and / 002 (`7c137d53bed195a93c92b14cb07fd6a6e8992c82`).
- Next owner — Jack for discussion. No empirical release accompanies these manuscripts.

## Delivered work

Paper I treats the effects of supervised tuning and of extra decoder computation. Paper II separates paid acquisition from computation on already acquired crop pixels. The final paper pair, mathematical sources, exact finite checks, initial referee report, author response and final verdict are identified in the [disposition](https://github.com/jackgumpe/eledgercare/blob/7da415e004db0492a3a164c61829402360497ca6/docs/coordination/WP-0048/disposition.json).

Gemini accepted each exact final PDF after checking the four final editorial changes and the responses to the 20 initial and seven second-round issues. Paper I follows each branch through its own state and the first closing field delimiter. Paper II distinguishes the risk of a terminal decision under one observation policy from the cost of choosing a different policy, and uses the full range of each paired contrast in its family-level intervals. The referee ran its three independent suites with 11,019, 48 and 3,374 assertions respectively, all passing.

| Paper | First PDF SHA-256 | Final PDF SHA-256 | Final pages | Referee decision |
| --- | --- | --- | ---: | --- |
| I | fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478 | ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b | 27 | Accept (publication-ready) |
| II | dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a | 52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556 | 20 | Accept (publication-ready) |

## Evidence and provenance

- Claude wrote the two original submissions and revised Paper I. The existing coordinator contributed the Paper II revision and limited Paper I editorial corrections during a recorded quota interruption. The manuscript authors responded to the independent reviews. The fresh Gemini reviewer first received complete PDFs, human-readable equation sources and all finite checks at `4875fb3070f7fa29fd48a7356b3e2cefd4906379`. Its original written assessment is preserved at `df6c34b118414329ad9fbc25800a652d18f34979`. The final submission at `639c602d5b1110f43d0824647a731224be287fe0` was returned to the same Gemini session. Model initializations, requested effort, timestamps and stream commitments are recorded in provider-receipts.json.
- The [author response](https://github.com/jackgumpe/eledgercare/blob/639c602d5b1110f43d0824647a731224be287fe0/docs/research/WP-0048/author-response.md) and [final referee decision](https://github.com/jackgumpe/eledgercare/blob/7c137d53bed195a93c92b14cb07fd6a6e8992c82/docs/reviews/WP-0048/final-verdict.md) retain issue-level dispositions and remaining qualifications.
- Finite numerical checks and renderer/visual inspection outcomes are detailed in [verification evidence](https://github.com/jackgumpe/eledgercare/blob/7da415e004db0492a3a164c61829402360497ca6/docs/coordination/WP-0048/document-checks.json). This packet did no training, OCR, native rehearsal, GPU or production work.
- The 134 pre-existing worktrees, 73 working-file identities, package digest and stash are accounted for in preservation.json. Each role branch was pushed normally and integrated with its original Git blobs. The file inventory at this deliverable follows from `git diff --name-status ab87698f28960454c15622015d300e9cb69dc135 7da415e004db0492a3a164c61829402360497ca6`. Updated report metadata, INDEX publication links and the byte receipt follow this revision.
- Public receipt verification downloads every changed object from its immutable raw URL and rechecks all three live refs. The download folder contains direct copies of the verified final PDFs, the response and the source/review record.

The conclusions are conditional on the respective information, compute, decoder-state and population assumptions. No effect size from an OCR deployment or fresh document family is available here.
