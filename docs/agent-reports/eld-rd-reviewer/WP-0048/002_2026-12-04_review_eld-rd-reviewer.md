# WP-0048 / 002: Independent final mathematical referee review of Papers I and II

- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0048/002_2026-12-04_review_eld-rd-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0048 table, row `eld-rd-reviewer` (reservation commit `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2`)
- Category: review
- Author / agent ID: eld-rd-reviewer
- Actual model / effort: **Gemini 4 Neon (XHigh)** in local Antigravity CLI (`--model gemini-4-neon-xhigh`, `--effort xhigh` requested; observed initialization disclosed honestly without certifying unseen backend effort). Same independent non-author conversation preserved from Round 1 through Final Edition.
- Execution environment:
  - Local Windows CLI (`review/wp-0048-papers` in owned worktree `w048-referee`).
  - Base Python 3 (`python -I -S -B`, standard library only) for all finite mathematical checkers.
  - Packet-private typesetting environment (Python 3.12.10, `typst` binding `0.14.9` embedding compiler `0.14.2`, `PyMuPDF` `1.26.7`, and `pypandoc-binary` `1.17` / Pandoc `3.9`) used offline for deterministic PDF rebuilds, layout audits, and combined report typesetting.
- Published by: the reviewer (local commits only; no push per assignment).
- Timestamp: 2026-12-04T08:37:00Z
- Repository / branch: `eLedgerCare`, `review/wp-0048-papers` (worktree `w048-referee`)
- Base revision: `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2` (parent base `ab87698f28960454c15622015d300e9cb69dc135`)
- Deliverable revision: `0171dccef3ed337f3a20ee8518a026596bf47755` (final verdict, compiled `Referee-report.pdf`, standalone `Referee-report.typ`, and portable `build_referee_pdf.py`, building atop immutable Round 1 `df6c34b118414329ad9fbc25800a652d18f34979`, Round 2 `f06222f39c7605c34d3c8eab426b8e42643f9360`, and Round 3 `f83982f1203ba3b1e353dfbd2012356eda15e42a`)
- Previous report: none in this packet by this reviewer (prior rounds were committed as review artifacts under `docs/reviews/WP-0048/`).
- Related or reviewed reports:
  - Author final manuscript deliverable: `4ee42f641b2c3cfbac24f5f4128614d8384e4480`
  - Author definitive response: `493c09911cefdc77e90ccd28dc574992b39a159b`
  - Author canonical research report WP-0048 / 001: `639c602d5b1110f43d0824647a731224be287fe0` (`docs/agent-reports/eld-owner-probe/WP-0048/001_2026-12-04_research_eld-owner-probe.md`)
  - Earlier audited author/integration states: draft `4875fb3070f7fa29fd48a7356b3e2cefd4906379`, interim archive `e28142f797690318fef6368e29167254f71c9076`, proof-return archive `421e3b9316cb7865c14921aaaa599a81f09835ae`
  - Reserved successor report: WP-0048 / 003 (`eld-coordinator`)
- Status: accepted
- Next owner: `eld-coordinator`

## Summary

This is an **independent AI non-author mathematical review**, not journal peer review, academic accreditation, or human endorsement. The reviewer authored no portion of either manuscript, modified no manuscript or author checker, and executed no OCR, live neural model, GPU, training, or network operation.

After three full review rounds and final exact-edition audit of commit `639c602d5b1110f43d0824647a731224be287fe0` (manuscript deliverable `4ee42f641b2c3cfbac24f5f4128614d8384e4480`, definitive author response `493c09911cefdc77e90ccd28dc574992b39a159b`), both final manuscripts are **ACCEPTED (publication-ready)** with **zero remaining claim-changing or readability-breaking issues**:

| Manuscript | Exact Final PDF SHA-256 (`4ee42f64` / `639c602d`) | Pages / Bytes | Final Verdict | Unresolved Material Issues |
| --- | --- | ---: | --- | --- |
| **Paper I**: *Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields* | `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b` | 27 pp. / 828,670 B | **ACCEPT (Publication-ready)** | None |
| **Paper II**: *Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops* | `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556` | 20 pp. / 616,177 B | **ACCEPT (Publication-ready)** | None |

Note on byte lineage: The final PDFs are **not byte-identical** to the Round-3 accepted PDFs (`cdb94a74cad83a3187bbc60a5578bb55be7bb25d57d3a9afb4e4c3251ebb78cc` and `ab73edcc9d3b2106f2500f85319497c8b9d5e41a0435027959dfbafa7a724ff9`). Between Round 3 and the final freeze, original author Claude Opus 5.5 applied four verified local edits (`F1`–`F4`: all three non-blocking proof-return copy-edits plus the coordinator-verified Cawley–Talbot JMLR URL) without altering any theorem, proof, equation, numerical result, or finite checker. All four changes were audited directly via source diff, deterministic Typst rebuild, pixel comparison, and high-DPI page inspection.

Preserved manuscript authorship is documented distinctly: Claude Opus 5.5 (`eld-owner-probe`) wrote both original manuscripts, rewrote Paper I, expanded `finite-checks.py` to 241 assertions, made the four final local edits, and authored the definitive `author-response.md` and WP-0048 / 001; the eLedgerCare coordinator (Codex), coauthor under explicit user authorization, revised Paper II after Round 1, edited Paper I, made all seven Round-2 corrections, wrote `carry_checks.py`, `edition_checks.py`, and preserved Appendix A, and checked primary bibliography records against publisher metadata.

## Objective and acceptance criteria

Authorized scope (`docs/coordination/WP-0048/assignment.md`): offline independent non-author mathematical review of both WP-0048 manuscripts across initial submission, post-review revisions, and final exact-edition verification, with finite standard-library counterexamples/rederivations, preserved immutable prior reviews, separate per-paper verdicts bound to exact PDF SHA-256 digests, a standalone final verdict (`final-verdict.md`), a professionally typeset searchable combined `Referee-report.pdf` (with portable `.typ` source), and this canonical `/002` report.

Completion criteria, all satisfied:

- All 13 manifest files at `639c602d5b1110f43d0824647a731224be287fe0` verified byte-for-byte against Git objects.
- Every initial Round-1 item (13 major, 7 minor), every Round-2 item (7 items), and all four final local edits (`F1`–`F4`) independently audited against actual revised proofs, equations, finite checks, and rendered pages.
- Both final PDFs independently recompiled byte-identically with zero compiler warnings and zero layout/link/math defects.
- All three prior immutable review rounds (`first-review.md`, `revision-review.md`, `proof-return.md`) and their independent checkers preserved byte-identically.
- Combined `Referee-report.pdf` built, rebuilt standalone from `Referee-report.typ` byte-identically with zero warnings and embedded fonts, and visually inspected for legibility.
- Substantive review deliverables committed first (`0171dccef3ed337f3a20ee8518a026596bf47755`); this canonical report committed separately; no push executed.

## Change inventory

Full diff from base `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2` to deliverable `0171dccef3ed337f3a20ee8518a026596bf47755` (10 added review files under `docs/reviews/WP-0048/`; zero modifications to manuscripts or shared repo files):

| Action | Exact path | Commit | What changed and why | Relevant symbols / SHA-256 |
| --- | --- | --- | --- | --- |
| Added (Round 1, immutable) | `docs/reviews/WP-0048/first-review.md` | `df6c34b1` | Standalone Round-1 referee report on `4875fb30` (I: Major Revision, 6M/4m; II: Major Revision, 7M/3m). Preserved unchanged. | `3240afdcf6c44df5d439e44522c3d6fa0dc6848ea6e3facfb1c5750b6d29cb41` |
| Added (Round 1, immutable) | `docs/reviews/WP-0048/referee_checks.py` | `df6c34b1` | Independent pure-Python Round-1 verifier (11,019 assertions, 10 counterexamples/audits). Preserved unchanged. | `83071ee3168e445676c1614cd2df4e0b4b23762f93b9946193f1af017b9eab88` |
| Added (Round 2, immutable) | `docs/reviews/WP-0048/revision-review.md` | `f06222f3` | Interim revision re-examination on `e28142f7` (I: Minor Revision, `P1-R1..R3`; II: Major Revision, `P2-R1..R4`). Preserved unchanged. | `e93dd1363a2f68eb1a59adb185d6f888e93c563c87edca46eedb092807b4ff86` |
| Added (Round 2, immutable) | `docs/reviews/WP-0048/revision_checks.py` | `f06222f3` | Independent Round-2 finite checker (48 assertions). Preserved unchanged. | `8922c84d2600619dbc383037249dde5585ed4cc62e4ed7c288095b8a1839b251` |
| Added (Round 3, immutable) | `docs/reviews/WP-0048/proof-return.md` | `f83982f1` | Proof-return verification on `421e3b93` (I: Accept; II: Accept on `cdb94a74` / `ab73edcc`). Preserved unchanged. | `4a90c647029db0c6898140183a2bffbb50a5b59ea6b93e94477b711a28b73c54` |
| Added (Round 3, immutable) | `docs/reviews/WP-0048/proof_checks.py` | `f83982f1` | Independent Round-3 finite checker (3,374 assertions: byte-carry/UTF-8/rollback, sharpened $2 n_{\max}$, range-$\Lambda$, MACs, conditional vs. marginal residuals, Eq. 11 sharpness). Preserved unchanged. | `2d7e3068836fec827b0aca606c812d6c517484a33a5d3f6e86b04e9288578d20` |
| Added (Final) | `docs/reviews/WP-0048/final-verdict.md` | `0171dcce` | Final exact-edition verdict binding all four editions, tracing all 27 Round-1/Round-2 items + `F1`–`F4`, and issuing final per-paper Accept decisions. | `ed98d273c9082eb39febdb9f7f9446b881e9aa63f87bc841c66bb767d49305a1` |
| Added (Final) | `docs/reviews/WP-0048/Referee-report.pdf` | `0171dcce` | Combined searchable 28-page typeset PDF containing Final Verdict plus preserved Rounds 1–3 in full, with outline, booktabs tables, embedded fonts, and zero layout defects. | `6eb8c539dd70486d0e52d527b33081a6979e809424d3bc546572fd4a9f24cf08` |
| Added (Final) | `docs/reviews/WP-0048/Referee-report.typ` | `0171dcce` | Standalone portable Typst source for `Referee-report.pdf` (rebuilds byte-identically via Typst without Pandoc). | `7339e39ab60cf0290ae438b02a7505fce63e852fee1b10508b0c568f62a70698` |
| Added (Final) | `docs/reviews/WP-0048/build_referee_pdf.py` | `0171dcce` | Portable Pandoc + Typst formatter adapted from the coordinator's optional `make_report.py` helper (disclosed explicitly; review text remains exclusively referee-authored). | `5118d44316b9dbd364b30cefe0eaf647aee6dd0bae2031e0f645e4b8f06b3619` |

Report metadata added afterward (separate commit):

- `docs/agent-reports/eld-rd-reviewer/WP-0048/002_2026-12-04_review_eld-rd-reviewer.md` (this canonical report).

External changes: **None** (no push, no remote writes, no shared environment changes, no GPU/model/OCR/network calls).

## Decisions and rationale

- **Paper I — ACCEPT (`ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`, 27 pp.)**: All six Round-1 major defects (`P1-M1`–`P1-M6`), four Round-1 minor items (`P1-m1`–`P1-m4`), three Round-2 items (`P1-R1`–`P1-R3`), and the Round-3 proof-return copy-edits (`F1`, `F2`, plus `F4`) are resolved cleanly in the final edition. Specifically, the final edits eliminated the post-Thm. 19 rollback commentary tension with Def. 17 (`F1`), aligned `_Deployment_` (p. 18) and §10.2 (p. 20) with $\theta_S^{\mathrm{dep}}$ (`F2`), and added the Cawley–Talbot JMLR URL (`F4`), leaving pages 1–10 and 21–26 pixel-identical to Round 3 and pages 11–20 cleanly reflowed by at most two lines.
- **Paper II — ACCEPT (`52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`, 20 pp.)**: All seven Round-1 major defects (`P2-M1`–`P2-M7`), three Round-1 minor items (`P2-m1`–`P2-m3`), four Round-2 items (`P2-R1`–`P2-R4`), and the Round-3 closing-note semicolon fix (`F3`) are resolved cleanly. Pages 1–19 are pixel-identical to Round 3 (`ab73edcc...`), and page 20 cleanly displays the restored semicolon and `"manuscript assignment"`.
- **Combined PDF formatting**: Adapted the coordinator's optional mechanical formatter (`make_report.py`) into portable `build_referee_pdf.py` to render compact booktabs tables with balanced SHA-256 columns, atomic non-splitting rows, clean page breaks across all four preserved review reports, and a clickable outline, while fixing TeX `\!` kerning before `\left` and `$u = b""$` in memory only so all frozen Markdown sources remain byte-identical on disk. Disclosed explicitly in `final-verdict.md` and `build_referee_pdf.py`.
- **Scope limits preserved as non-errors**: Both papers prove mathematical properties and verify finite constructed examples only (`0` physical families, `0` qualified native captures, `0` measured empirical/hardware gains); intervals are conditional on frozen checkpoints/calibrations; multi-seed two-factor intervals (Paper I §10.3) and Paper II's checker-only same-cost numeric illustration remain transparently documented open scope items.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Byte-for-byte hash audit of all 13 `manifest.json` files vs. `git show 639c602d5b1110f43d0824647a731224be287fe0:<path>` | `python -I -S -B`; commit `639c602d` | **13/13** exact SHA-256 matches | `final-verdict.md` §3.2 |
| Full unified diff of `Paper-I.typ`, `Paper-II.typ`, `refs.bib`, `README.md`, and unchanged helper/checker files (`421e3b93` $\to$ `4ee42f64`) | `python -I -S -B`; `difflib` | Confirmed only `F1`–`F4` + `README.md` attribution changed; all checkers, `style.typ`, and `build.py` byte-identical | `final-verdict.md` §4 |
| Author checkers on final sources (`finite-checks.py`, `carry_checks.py`, `edition_checks.py`) | `python -I -S -B`; commit `4ee42f64` | Exit 0: `241/241` checks; `5` explicit + `1,248` scans; `0.13581`/`0.27162`, `0.17694194`/`0.00589105`, `2995`, `1,224` ratio tuples | `final-verdict.md` §6 |
| `build.py --check-only` + independent Typst rebuild of final `Paper-I.typ` and `Paper-II.typ` to scratch + PyMuPDF/regex audit | Python 3.12.10, `typst` 0.14.9 / 0.14.2, `PyMuPDF` 1.26.7 | Both PDFs rebuilt **byte-identically** (`ed4afb0c...`, 27 pp.; `52c91fe6...`, 20 pp.), `0` warnings, `0` overflows, `0` broken links, `0` subscript-call hits, all fonts embedded, `0` raster images | `final-verdict.md` §3.2, §6 |
| Pixel diff (`421e3b93` vs. `4ee42f64`) + high-DPI visual inspection | `PyMuPDF` 1.26.7 at 110 dpi & 165 dpi | Paper I pp. 1–10, 21–26 pixel-identical; pp. 11–20, 27 visually inspected clean. Paper II pp. 1–19 pixel-identical; p. 20 visually inspected clean. | `final-verdict.md` §4 |
| Independent referee checkers: `python -I -S -B docs/reviews/WP-0048/referee_checks.py`, `revision_checks.py`, `proof_checks.py` | Base Python 3 (`-I -S -B`, stdlib only); commits `df6c34b1`, `f06222f3`, `f83982f1` | Exit 0 on all three: **11,019/11,019**, **48/48**, and **3,374/3,374** assertions passed (**14,441** total independent assertions) | `docs/reviews/WP-0048/*_checks.py` |
| Build and audit combined `docs/reviews/WP-0048/Referee-report.pdf` (`build_referee_pdf.py`) + standalone Typst rebuild of `Referee-report.typ` + visual inspection | `pypandoc-binary` 1.17 (Pandoc 3.9), `typst` 0.14.9 / 0.14.2, `PyMuPDF` 1.26.7 | 28 pp., `1,293,125` B, SHA-256 `6eb8c539...`; standalone Typst rebuild **byte-identical**, `0` warnings, `0` overflows, `0` broken links, 9 embedded fonts, `0` raster images; 9 representative pages across cover & Parts I–IV visually verified clean | `docs/reviews/WP-0048/Referee-report.pdf` |
| Privacy/portability hygiene & immutability check on deliverable commit `0171dcce` | `python -I -S -B` | `0` forbidden local-path hits in `final-verdict.md` and `build_referee_pdf.py`; all 6 prior immutable review artifacts byte-identical | `git show --stat 0171dcce` |

**Checks not run and why:**

- Online verification of publisher DOIs / JMLR URLs: no network access permitted by offline assignment (recorded transparently as coordinator-verified in `README.md` and `author-response.md`).
- Live neural OCR, model execution, GPU qualification, training, or prospective empirical evaluation: strictly excluded from WP-0048 scope.
- Remote `git push` and remote object verification: excluded by explicit assignment instruction (`No push`).

## Review map

- **Deliverable diff**: `git diff b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2 0171dccef3ed337f3a20ee8518a026596bf47755 -- docs/reviews/WP-0048`
- **Final verdict & full 27-item traceability**: `docs/reviews/WP-0048/final-verdict.md`
- **Combined typeset PDF & standalone Typst source**: `docs/reviews/WP-0048/Referee-report.pdf`, `docs/reviews/WP-0048/Referee-report.typ`, `docs/reviews/WP-0048/build_referee_pdf.py`
- **Immutable prior rounds**: `docs/reviews/WP-0048/first-review.md` (`df6c34b1`), `revision-review.md` (`f06222f3`), `proof-return.md` (`f83982f1`), and companion pure-Python verifiers `referee_checks.py`, `revision_checks.py`, `proof_checks.py`.
- **Audited author edition**: deliverable `4ee42f641b2c3cfbac24f5f4128614d8384e4480`, response `493c09911cefdc77e90ccd28dc574992b39a159b`, author `/001` report `639c602d5b1110f43d0824647a731224be287fe0`.

## Risks, disagreements, and unfinished work

- **Substantive disagreements with authors**: None remaining. The coordinator's Round-3 qualification on conditional (width 1) vs. unconditional (width 2) learned-score residuals in Paper II §10 was independently verified and accepted.
- **Unresolved material mathematical or typesetting defects**: None in Paper I; none in Paper II.
- **Scope boundaries retained**: Neither manuscript certifies empirical accuracy, calibration stability, or hardware latency on real documents; all prospective experimental gates remain unexecuted.

## Handoff

- **Next action**: `eld-coordinator` transports the unchanged local commits on `review/wp-0048-papers` and `research/wp-0048-papers`, updates `INDEX.md` and `CURRENT.md`, and publishes reserved coordinator verification report WP-0048 / 003.
- **Next owner**: `eld-coordinator`
- **Owned branch**: `review/wp-0048-papers`
- **Deliverable SHA**: `0171dccef3ed337f3a20ee8518a026596bf47755`
- **Report path**: `docs/agent-reports/eld-rd-reviewer/WP-0048/002_2026-12-04_review_eld-rd-reviewer.md`
- **Report publication SHA**: reported in the handoff return message after committing this report separately (this file never pretends to contain its own commit SHA).
- **Publication receipt**: local commits only; no push executed per assignment; remote confirmation is pending coordinator transport.
