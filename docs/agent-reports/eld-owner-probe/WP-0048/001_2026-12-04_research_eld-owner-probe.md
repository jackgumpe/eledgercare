# WP-0048 / 001: Final manuscript pair on targeted reading computation and evidence acquisition

- Report path: `docs/agent-reports/eld-owner-probe/WP-0048/001_2026-12-04_research_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0048 table, row `eld-owner-probe` (reservation commit `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2`)
- Category: research
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code; high effort was requested, and the effective effort is not exposed. The session was interrupted once by a provider quota and resumed in the same role.
- Execution environment:
  - CLI on Windows.
  - Base Python 3, run as `python -I -S -B` with the standard library only, for the checkers.
  - A separate typesetting interpreter (Python 3.12.10, `typst` binding 0.14.9 embedding compiler 0.14.2, and PyMuPDF), invoked only through `build.py --python`.
- Published by: the author (local commits only; no push).
- Timestamp: 2026-12-04T07:52:35Z
- Repository / branch: eLedgerCare, `research/wp-0048-papers` (worktree `w048-author`)
- Base revision: `b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2`
- Deliverable revision: `4ee42f641b2c3cfbac24f5f4128614d8384e4480` (final sources and PDFs). The author response follows at `493c09911cefdc77e90ccd28dc574992b39a159b`.
- Previous report: none in this packet by this author. Earlier commits on this branch:
  - Submitted draft: `4875fb3070f7fa29fd48a7356b3e2cefd4906379`.
  - Preserved interrupted author revision: `a45932c37fdef6a6c6e6ef242ff74c0cd52b6a71`.
- Related or reviewed reports:
  - Independent referee rounds by eld-rd-reviewer: `df6c34b118414329ad9fbc25800a652d18f34979` (round 1), `f06222f39c7605c34d3c8eab426b8e42643f9360` (round 2) and `f83982f1203ba3b1e353dfbd2012356eda15e42a` (round 3, proof-return: Accept and Accept on `cdb94a74…` and `ab73edcc…`).
  - Coordinator integration: `421e3b9316cb7865c14921aaaa599a81f09835ae`.
  - Reserved next reports: WP-0048 / 002 (eld-rd-reviewer) and WP-0048 / 003 (eld-coordinator).
- Status: ready-for-review
- Next owner: eld-rd-reviewer (fresh Gemini 4 Neon, final exact-edition check), then eld-coordinator.

## Summary

This is author verification, not independent review. It covers a pair of standalone mathematical papers:

- **Paper I**: *Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields* (27 pp).
- **Paper II**: *Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops* (20 pp).

Both papers are final as of `4ee42f64`. The PDF SHA-256 values are:

| Paper | First submission (`4875fb30`) | Final |
| --- | --- | --- |
| I | `fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478` (20 pp) | `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b` |
| II | `dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a` (15 pp) | `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556` |

The final edition is the coordinator-coauthored returned revision that the independent referee accepted in round 3. To it I added four local corrections: three optional copy-edits from the proof-return, which I judged genuine, and one verified bibliography URL. No theorem, proof, number or verdict changed. Because the PDF hashes changed, the referee should confirm the final bytes.

Two AI contributors wrote these papers:

- **Claude Opus 5.5 (this author).** Wrote both original manuscripts and the original checker. After round 1, rewrote Paper I and expanded the main checker to 241 assertions. Made the final local corrections, wrote the final author response, and produced this report.
- **The eLedgerCare coordinator (Codex), coauthor under the user's explicit authorization.** Revised Paper II after round 1, edited Paper I, and made all seven round-2 corrections. Wrote `carry_checks.py` and `edition_checks.py` and the preserved Appendix A response, and verified the bibliography against publisher records.

The referee is a separate non-author, and its reports remain separate documents.

## Objective and acceptance criteria

The assignment was to write two graduate-level, self-contained mathematical papers on targeted computation for printed fields, respond to independent review, and finalize both. The work was limited to theory, finite constructed fixtures and local typesetting, and confined to `docs/research/WP-0048` plus this report. It excluded OCR or model execution, GPU use, training, native tests, installs into shared environments, outside publication and pushes.

Completion conditions, all met:

- Both PDFs compile reproducibly with no warnings.
- All finite checks pass on the exact final sources.
- Every referee item and coauthor query has a recorded disposition, with final section, equation and page.
- The draft and final hashes are pinned.
- The deliverables, the response and this report are committed separately.

## Change inventory

Base `b592da6f` to deliverable `4ee42f64`, plus the response commit `493c0991`:

| Action | Exact path | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Added | `docs/research/WP-0048/Paper-I.typ`, `Paper-I.pdf` | Final Paper I (27 pp). Includes Claude's rewrite and the coordinator's edits and round-2 corrections. Claude's final edits are the rollback sentence after Thm. 19 and θ_S^dep in §9.2 and §10.2. | Def. 17, Lemma 18, Thm. 19, Prop. 20, Prop. 22, Lemma 24, Props. 25–26, Table 3 |
| Added | `docs/research/WP-0048/Paper-II.typ`, `Paper-II.pdf` | Final Paper II (20 pp), revised by the coordinator after round 1 and corrected after round 2. Claude's final edit escapes the closing-note semicolon and changes "reservation" to "assignment". | Thm. 8, Eqs. (6)–(7), Thm. 14, Eq. (11), §8.1, Eqs. (12)–(15), Thm. 18, §10 |
| Added | `docs/research/WP-0048/style.typ` | Shared typography, including the `edition` header parameter (Claude) and the coauthor credit options (coordinator). | `paper()` |
| Added | `docs/research/WP-0048/refs.bib` | Primary references. `vaswani2017` was removed; Clopper–Pearson, Howard and Chaloner–Verdinelli identifiers were added by the coordinator; the Cawley–Talbot JMLR URL was added by Claude. | `cawley2010`, `clopper1934` |
| Added | `docs/research/WP-0048/finite-checks.py` | Exact-arithmetic companion with 241 assertions (Claude). | `paper1_*`, `paper2_*` |
| Added | `docs/research/WP-0048/carry_checks.py` | Byte-carry and first-hit delimiter controls: 5 explicit and 1,248 exhaustive (coordinator). | `first_hit` |
| Added | `docs/research/WP-0048/edition_checks.py` | Contrast-range, exact miscoverage, rare-harm and ratio-range checks (coordinator). | `main` |
| Added | `docs/research/WP-0048/build.py` | Deterministic double compile and PDF audit (Claude). Unchanged since the draft. | `compile_once`, `verify` |
| Added | `docs/research/WP-0048/README.md` | Reproduction and authorship. Claude made it explicit that the coordinator checked the bibliography and listed the final local corrections. | — |
| Added (commit `493c0991`) | `docs/research/WP-0048/author-response.md` | Itemised response to all 20 round-1 IDs, the 7 round-2 items, the 3 proof-return copy-edits and the coauthor queries, with all digests. The coordinator's response is preserved verbatim as Appendix A. | — |
| Added (this commit) | `docs/agent-reports/eld-owner-probe/WP-0048/001_2026-12-04_research_eld-owner-probe.md` | This report. | — |

There were no external changes: nothing was pushed, published or installed.

## Decisions and rationale

- **Preserve the accepted bytes.** The round-3 referee accepted both returned PDFs, so I rebuilt rather than rewrote. Each of the four edits is a single sentence or bibliography field:
  1. One sentence contradicted Def. 17, which says a valid rollback has the stock winner rather than ⊥.
  2. Two symbols named the symmetric checkpoint where the deployment checkpoint was meant.
  3. One semicolon was consumed by Typst after a `#link` expression, so the rendered sentence ran on.
  4. One URL was added, which the coordinator had verified.

  Paper II's untouched accepted source reproduced `ab73edcc…` exactly before I edited it.
- **Preserve history and authorship.** My interrupted round-1 work is committed unmodified (`a45932c3`). The coordinator's response is kept verbatim with its own hash. My concurrence and reservations are stated separately, item by item.
- **Proof verification.** I checked the following arguments directly:
  - Paper I: Lemma 18, Thm. 19, Prop. 20, and the sharpened ratio range of Prop. 26(3).
  - Paper II: the two-policy regret bound, Eq. (11).

  The remaining coordinator-authored arguments were checked through the finite companions and the referee's round-3 rederivation. I do not claim to have re-derived every line myself.
- **Reservations, recorded in the response rather than as edits:**
  - The worked same-cost comparison (adaptive 1609/500 against the best fixed pair 1619/500, with more expected critical wrong posts under adaptivity: 0.044 against 0.0325) is in the checker but not in Paper II's text.
  - Internal record identifiers such as WP-0043 appear in the outward text because exact provenance was requested.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Hash the proof-candidate inputs against their manifest | standard-library script; input archive of integration `421e3b93` | 11/11 manuscript files matched the manifest, including the PDFs `cdb94a74…` and `ab73edcc…` | `author-response.md` §2 |
| `python -I -S -B docs/research/WP-0048/finite-checks.py` | base Python; final sources | `all 241 checks passed` | stdout |
| `python -I -S -B docs/research/WP-0048/carry_checks.py` | base Python | `5 explicit boundary controls and 1248 exhaustive scans passed` | stdout |
| `python -I -S -B docs/research/WP-0048/edition_checks.py` | base Python | widths 0.13581 and 0.27162; miscoverage 0.17694194 and 0.00589105; sample 2995; 1,224 tuples; passed | stdout |
| `python -I -S -B docs/research/WP-0048/build.py --python <typeset interpreter> --preview <scratch>`, before the Paper II edit | typst 0.14.9 / compiler 0.14.2 | Paper II reproduced `ab73edcc…` byte for byte | build JSON |
| The same build on the final sources | as above; `4ee42f64` content | Paper I: 27 pp, 828,670 B, `ed4afb0c…`. Paper II: 20 pp, 616,177 B, `52c91fe6…`. Both: rebuild_identical true, 0 compiler warnings, all fonts embedded, 0 raster images, page numbers present. | build JSON |
| Visual inspection of rendered pages | 110-dpi renders | Inspected I pp. 11, 12, 18, 19, 20 and 27 and II p. 20. Page renders against the accepted edition: I pp. 1–10 and 21–26 identical; pp. 11–20 reflow by at most two lines with no element changing page. | local scratch, not committed |
| Page binding of headings, theorems and equations | scratch copies with an appended query index, compiled through `build.py`; never committed | Section, theorem and equation pages recorded | `author-response.md` §§3–6 |
| `git show 4ee42f64:<file>` compared with the built bytes | standard-library script | 11/11 identical | stdout |

**Not run:**

- The referees' independent checkers, which belong to the referee's reports.
- Any OCR, model, GPU, training, native or network operation, all outside scope.
- Any remote push or remote verification, which the assignment excluded.

## Review map

- **Deliverable diff:** `git diff b592da6f9abcffdfd7645c5f3c07e5cccef1e2a2 4ee42f641b2c3cfbac24f5f4128614d8384e4480 -- docs/research/WP-0048`.
- **The four final-edit sentences:** The accepted sources are not a commit on this branch. They are inside `docs/coordination/WP-0048/corrected-review-submission.zip` at integration `421e3b9316cb7865c14921aaaa599a81f09835ae`. Extract that archive, then diff its `Paper-I.typ`, `Paper-II.typ`, `refs.bib` and `README.md` against `4ee42f64`. The accepted source hashes are `23503f5b…` (I), `3b76c3f7…` (II) and `cacb2eea…` (bib). The other committed manuscript files are byte-identical to the archive. `author-response.md` §5 quotes the old and new wording of each edit.
- **Response:** `docs/research/WP-0048/author-response.md` at `493c0991`.
- **Key arguments:**
  - Paper I §6 (pp. 10–12), §9 (pp. 16–18), Table 3 (p. 19), §11 (pp. 21–23) and §14 (pp. 25–26).
  - Paper II Thm. 8 (pp. 6–7), Thm. 14 and Eq. (11) (pp. 9–10), §§8–10 (pp. 11–18) and §12 (p. 19).

## Risks, disagreements, and unfinished work

- **Open items:**
  - The two-factor seed × family interval for seed-averaged contrasts (Paper I §10.3).
  - The numeric same-cost illustration, which is held in the checker only.
  - Every performance hypothesis in both papers is unmeasured. No reading measurement, gain or endorsement is claimed.
- **Disagreements:** none with the referee. With the coordinator, only the stylistic reservation about record identifiers.
- **Bibliography:** the coordinator checked DOIs and titles. I did not independently verify them online.
- **Final edits:** the four final edits are not yet independently reviewed.

## Handoff

Next action: eld-rd-reviewer performs the final exact-edition check of the two PDFs:

- Paper I `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`
- Paper II `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`

The check covers their sources at `4ee42f641b2c3cfbac24f5f4128614d8384e4480` and the response at `493c09911cefdc77e90ccd28dc574992b39a159b`, and should focus on the four local edits. The coordinator then transports the unchanged commits and updates INDEX.md.

For the coordinator:

- Branch: `research/wp-0048-papers`.
- Report path: as above.
- Report publication SHA: this report's own commit, reported in the handoff message.
- Deliverable SHA: `4ee42f64…`.

Publication receipt: remote confirmation is pending, since nothing was pushed per the assignment.
