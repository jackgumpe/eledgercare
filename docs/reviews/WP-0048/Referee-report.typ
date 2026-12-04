#set document(
  title: "WP-0048 Independent Mathematical Referee Report",
  author: "Gemini 4 Neon (eld-rd-reviewer), independent non-author AI referee",
  date: none,
)
#set page(
  paper: "us-letter",
  margin: (x: 0.9in, top: 0.9in, bottom: 0.85in),
  header: context {
    if counter(page).get().first() > 1 {
      set text(size: 8pt, fill: luma(105))
      grid(
        columns: (1fr, auto),
        align(left)[WP-0048 Independent Mathematical Referee Report],
        align(right)[Independent AI Review (eld-rd-reviewer)],
      )
      v(-6pt)
      line(length: 100%, stroke: 0.3pt + luma(190))
    }
  },
  footer: context {
    set text(size: 8.5pt, fill: luma(90))
    align(center)[#counter(page).display("1 / 1", both: true)]
  },
)
#set text(font: "Libertinus Serif", size: 9.8pt, lang: "en")
#set par(leading: 0.56em, justify: false)
#set heading(numbering: none)
#show raw.where(block: false): x => text(font: "DejaVu Sans Mono", size: 7.7pt, x.text)
#show raw.where(block: true): x => block(
  fill: luma(247),
  inset: 6pt,
  radius: 2pt,
  width: 100%,
  text(font: "DejaVu Sans Mono", size: 7.6pt, x.text),
)
#show heading.where(level: 1): x => block(above: 0.5em, below: 0.65em, sticky: true)[
  #text(size: 15.5pt, weight: "bold", x.body)
]
#show heading.where(level: 2): x => block(above: 1.05em, below: 0.45em, sticky: true)[
  #text(size: 12pt, weight: "bold", x.body)
]
#show heading.where(level: 3): x => block(above: 0.9em, below: 0.35em, sticky: true)[
  #text(size: 10.6pt, weight: "bold", x.body)
]
#show heading.where(level: 4): x => block(above: 0.75em, below: 0.25em, sticky: true)[
  #text(size: 9.9pt, weight: "bold", x.body)
]
#let horizontalrule = line(length: 100%, stroke: 0.35pt + luma(170))
#let partbanner(label_text) = {
  block(
    above: 0pt,
    below: 6pt,
    fill: luma(242),
    inset: (x: 8pt, y: 4.5pt),
    radius: 2pt,
    width: 100%,
    text(size: 8.5pt, weight: "bold", fill: luma(55), tracking: 0.04em)[#upper(label_text)],
  )
}
#let booktable(columns: auto, align: left, headers: (), rows: ()) = {
  set text(size: 8.4pt)
  set par(leading: 0.46em)
  block(above: 0.55em, below: 0.7em, breakable: true)[
    #table(
      columns: columns,
      align: align,
      inset: (x: 4.5pt, y: 4pt),
      stroke: (x, y) => (
        top: if y == 0 { 0.85pt + luma(40) } else if y == 1 { 0.5pt + luma(70) } else { 0.25pt + luma(215) },
        bottom: 0.25pt + luma(215),
        left: none,
        right: none,
      ),
      fill: (x, y) => if y == 0 { luma(246) } else { none },
      table.header(..headers.map(h => strong(h))),
      ..rows.flatten(),
    )
    #v(-4pt)
    #line(length: 100%, stroke: 0.85pt + luma(40))
  ]
}

#align(left)[
  #text(size: 8.5pt, weight: "bold", fill: luma(90), tracking: 0.05em)[ELEDGERCARE RESEARCH PACKET WP-0048 · INDEPENDENT AI MATHEMATICAL REVIEW]
  #v(3pt)
  #text(size: 18pt, weight: "bold")[Combined Independent Mathematical Referee Report]
  #v(2pt)
  #text(size: 10.5pt, style: "italic", fill: luma(60))[Final Verdict and Preserved Rounds 1–3 Record for Papers I and II]
  #v(6pt)
  #block(
    fill: luma(247),
    stroke: (left: 2pt + luma(70)),
    inset: (x: 9pt, y: 7pt),
    width: 100%,
  )[
    #set text(size: 8.8pt)
    #set par(leading: 0.48em)
    *Referee role & model*: Independent non-author AI referee (`eld-rd-reviewer`, branch `review/wp-0048-papers`), local conversation initialized with *Gemini 4 Neon (XHigh)* (`--model gemini-4-neon-xhigh`, `--effort xhigh` requested; observed initialization disclosed without hidden effort attestation). This is an *independent AI review*, not journal peer review or human endorsement. \
    *Final audited author edition*: Deliverable commit `4ee42f641b2c3cfbac24f5f4128614d8384e4480`, definitive author response `493c09911cefdc77e90ccd28dc574992b39a159b`, and author report WP-0048 / 001 at `639c602d5b1110f43d0824647a731224be287fe0`. \
    *Paper I Final Verdict*: *ACCEPT (Publication-ready)* — 27 pp., SHA-256 `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`. \
    *Paper II Final Verdict*: *ACCEPT (Publication-ready)* — 20 pp., SHA-256 `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`. \
    *Preserved review rounds included in full*: Final Verdict (`final-verdict.md`), immutable Round 1 (`first-review.md`, `df6c34b1`), immutable Round 2 (`revision-review.md`, `f06222f3`), and immutable Round 3 (`proof-return.md`, `f83982f1`). Unbroken machine-copyable SHA-256 hashes remain in the companion Markdown records.
  ]
]

#v(4pt)
#outline(title: [Contents], depth: 2, indent: 1.2em)
#pagebreak()


#partbanner("Part I — Final Verdict (Final Edition)")

= Final Independent Mathematical Referee Verdict --- WP-0048 Manuscript Pair
<final-independent-mathematical-referee-verdict-wp-0048-manuscript-pair>
== 1. Attribution, Review Independence, and Edition Binding
<attribution-review-independence-and-edition-binding>
- #strong[Independent AI review notice]: This document is the final independent non-author mathematical referee verdict issued by role `eld-rd-reviewer` on branch `review/wp-0048-p​apers`. It is an #strong[independent AI review], not journal peer review, academic accreditation, or human endorsement.
- #strong[Referee session and model disclosure]: Continuing the original local conversation opened in Round 1, initialized with #strong[Gemini 4 Neon (XHigh)] (requested CLI flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`). Observed initialization is reported honestly without certifying hidden backend effort. All analysis, counterexamples, rederivations, independent finite checks, and verdicts are authored exclusively by this non-author referee. No manuscript, author checker, or author report was written or amended by the referee. No OCR engine, live neural model, GPU, training run, or network call was executed.
- #strong[Preserved manuscript authorship]:
  - #strong[Claude Opus 5.5 (`eld-owner-probe`)]: Original author of both submitted manuscripts (`4875fb3070f7fa29​fd48a7356b3e2cef​d4906379`) and their initial 193-assertion checker; rewrote Paper I and expanded `finite-checks.py` to 241 assertions (`a45932c37fdef6a6​c6e6ef242ff74c0c​d52b6a71`, preserved unmodified across a quota interruption); applied the four final local edits (`4ee42f641b2c3cfb​ac24f5f4128614d8​384e4480`), wrote the definitive `author-response.md` (`493c09911cefdc77​e90ccd28dc574992​b39a159b`), and published the author research report WP-0048 / 001 (`639c602d5b1110f4​3d0824647a731224​be287fe0`).
  - #strong[eLedgerCare coordinator (Codex)], coauthor under explicit user authorization: Revised Paper II after Round 1, edited Paper I's displayed definitions, weighting qualification, and decision language, implemented all seven Round-2 corrections (`421e3b9316cb7865​c14921aaaa599a81​f09835ae`), authored `carry_checks.py`, `edition_checks.py`, and the preserved Appendix A response (`b49b59003deeafba​22994e331dfa02a7​84aea891c808fc43​ba589f0d348dac3a`), and verified primary bibliography identifiers against publisher records.
  - #strong[Formatting disclosure for the compiled PDF]: The companion typeset PDF `docs/reviews/WP-​0048/Referee-rep​ort.pdf` and its standalone Typst source `docs/reviews/WP-​0048/Referee-rep​ort.typ` were assembled mechanically from the four unedited referee Markdown reports using `docs/reviews/WP-​0048/build_refer​ee_pdf.py`, adapted from the coordinator-supplied optional mechanical formatter (`make_report.py`, using isolated Pandoc `3.9` via `pypandoc-binary 1.17` and Typst `0.14.9` / compiler `0.14.2`). The formatter renders Markdown tables as repeating-header Typst booktabs tables and inserts print-only zero-width break opportunities into long raw hashes while leaving all four Markdown source records intact with unbroken machine-copyable hashes. Authorship of every review word, equation, counterexample, and verdict remains exclusively the independent referee's.
- #strong[Preserved immutable referee history]:
  - Round 1 (`first-review.md`, `referee_checks.py`): commit `df6c34b118414329​ad9fbc25800a652d​18f34979` (`3240afdcf6c44df5​d439e44522c3d6fa​0dc6848ea6e3facf​b1c5750b6d29cb41`, `83071ee3168e4456​76c1614cd2df4e0b​4b23762f93b99461​93f1af017b9eab88`) --- #strong[unchanged].
  - Round 2 (`revision-review.md`, `revision_checks.py`): commit `f06222f39c7605c3​4d3c8eab426b8e42​643f9360` (`e93dd1363a2f68eb​1a59adb185d6f888​e93c563c87edca46​eedb092807b4ff86`, `8922c84d2600619d​bc383037249dde55​85ed4cc62e4ed7c2​88095b8a1839b251`) --- #strong[unchanged].
  - Round 3 (`proof-return.md`, `proof_checks.py`): commit `f83982f1203ba3b1​e353dfbd2012356e​da15e42a` (`4a90c647029db0c6​898140183a2bffbb​50a5b59ea6b93e94​477b711a28b73c54`, `2d7e3068836fec82​7b0aca606c812d6c​517484a33a5d3f6e​86b04e9288578d20`) --- #strong[unchanged].

#horizontalrule

== 2. Separate Final Publication-Readiness Verdicts
<separate-final-publication-readiness-verdicts>
The final-edition PDFs at deliverable commit `4ee42f641b2c3cfb​ac24f5f4128614d8​384e4480` (packaged with `author-response.md` at `493c09911cefdc77​e90ccd28dc574992​b39a159b` and author report `/001` at `639c602d5b1110f4​3d0824647a731224​be287fe0`) are #strong[not byte-identical] to the Round-3 accepted PDFs (`cdb94a74...` and `ab73edcc...`). Between Round 3 and the final freeze, the original author applied four exact local corrections (`F1`--`F4`: all three non-blocking proof-return copy-edits identified in Round 3 plus one coordinator-verified JMLR URL) without altering any theorem, proof, equation, numerical result, or finite checker. Each change was audited independently on its own merits against source diffs, deterministic rebuilds, and rendered pages.

#booktable(
  columns: (3.4fr, 2.15fr, 0.95fr, 0.95fr, 0.95fr),
  align: (left, left, right, left, left),
  headers: ([Manuscript], [Exact Final PDF SHA-256 (`4ee42f64` / `639c602d`)], [Pages / Bytes], [Final Verdict], [Remaining Material Issues],),
  rows: (
    (table.cell(breakable: false)[#strong[Paper I]: #emph[Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields]], table.cell(breakable: false)[`ed4afb0c37484f02​f9555dba13041c22​b1ec9ac00b9f6923​7f29465b5313bf5b`], table.cell(breakable: false)[27 pp.~/ 828,670 B], table.cell(breakable: false)[#strong[ACCEPT (Publication-ready)]], table.cell(breakable: false)[#strong[None]],),
    (table.cell(breakable: false)[#strong[Paper II]: #emph[Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops]], table.cell(breakable: false)[`52c91fe6261a59fd​40f34426e863a495​e45becc64213213e​945cafcd7c237556`], table.cell(breakable: false)[20 pp.~/ 616,177 B], table.cell(breakable: false)[#strong[ACCEPT (Publication-ready)]], table.cell(breakable: false)[#strong[None]],)
  ),
)

Both manuscripts are mathematically sound, internally consistent, cleanly typeset, deterministically reproducible, and rigorously scoped to their proved theorems, constructed finite examples, and read-only archival bounds. No major, moderate, or readability-breaking defect remains in either paper.

#horizontalrule

== 3. Exact Cryptographic Lineage and Final-Artifact Verification
<exact-cryptographic-lineage-and-final-artifact-verification>
=== 3.1 Four-Stage Manuscript Lineage
<four-stage-manuscript-lineage>

#booktable(
  columns: (1.09fr, 2.15fr, 2.15fr, 2.15fr, 1.3fr),
  align: (left, left, left, left, left),
  headers: ([Edition], [Reference Commit / Archive], [Paper I PDF SHA-256 (Pages)], [Paper II PDF SHA-256 (Pages)], [Referee Verdict],),
  rows: (
    (table.cell(breakable: false)[Round 1 --- Original submission (Claude)], table.cell(breakable: false)[`4875fb3070f7fa29​fd48a7356b3e2cef​d4906379`], table.cell(breakable: false)[`fd0f957a0d791c8a​72b2f9b681f9c93d​af20330b6d246c95​4d323488ecf4f478` (20)], table.cell(breakable: false)[`dfac2f11906656ba​b222a256d9416e1c​b481d98cbdbba26c​069bd2d09fb0696a` (15)], table.cell(breakable: false)[I: Major Revision; II: Major Revision (`df6c34b1`)],),
    (table.cell(breakable: false)[Round 2 --- Interim revision (Claude + Codex)], table.cell(breakable: false)[`e28142f797690318​fef6368e29167254​f71c9076` (`revised-for-revi​ew.zip`)], table.cell(breakable: false)[`a3939a435a7f650b​c319887699fa8631​d7a0b93d2b3ce403​11e5427a3bb450ae` (27)], table.cell(breakable: false)[`b4389bd7641a19cd​758a25a7fe566627​ddcd3dd19a858454​9852261f6d34663f` (19)], table.cell(breakable: false)[I: Minor Revision; II: Major Revision (`f06222f3`)],),
    (table.cell(breakable: false)[Round 3 --- Proof-return (Codex corrections)], table.cell(breakable: false)[`421e3b9316cb7865​c14921aaaa599a81​f09835ae` (`corrected-review​-submission.zip`)], table.cell(breakable: false)[`cdb94a74cad83a31​87bbc60a5578bb55​be7bb25d57d3a9af​b4e4c3251ebb78cc` (27)], table.cell(breakable: false)[`ab73edcc9d3b2106​f2500f85319497c8​b9d5e41a04350279​59dfbafa7a724ff9` (20)], table.cell(breakable: false)[I: Accept; II: Accept (`f83982f1`)],),
    (table.cell(breakable: false)[#strong[Final Edition] (accepted + Claude final edits `F1`--`F4`)], table.cell(breakable: false)[Deliverable `4ee42f641b2c3cfb​ac24f5f4128614d8​384e4480`\; response `493c09911cefdc77​e90ccd28dc574992​b39a159b`\; `/001` `639c602d5b1110f4​3d0824647a731224​be287fe0`], table.cell(breakable: false)[`ed4afb0c37484f02​f9555dba13041c22​b1ec9ac00b9f6923​7f29465b5313bf5b` (27)], table.cell(breakable: false)[`52c91fe6261a59fd​40f34426e863a495​e45becc64213213e​945cafcd7c237556` (20)], table.cell(breakable: false)[#strong[I: Accept; II: Accept] (this verdict)],)
  ),
)

=== 3.2 Byte-for-Byte Verification of All 13 Final Files (`639c602d`)
<byte-for-byte-verification-of-all-13-final-files-639c602d>
Every file in `manifest.json` was hashed independently and verified byte-for-byte against `git show 639c602d5b1110f4​3d0824647a731224​be287fe0:<path>` (13/13 exact matches):

#booktable(
  columns: (1.07fr, 0.55fr, 2.15fr, 1.61fr),
  align: (left, right, left, left),
  headers: ([Repository Path], [Bytes], [Independently Verified SHA-256], [Independent Audit],),
  rows: (
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-I.pd​f`], table.cell(breakable: false)[828,670], table.cell(breakable: false)[`ed4afb0c37484f02​f9555dba13041c22​b1ec9ac00b9f6923​7f29465b5313bf5b`], table.cell(breakable: false)[Byte-identical rebuild, 27 pp., 0 warnings, 0 overflows, 0 broken links],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-II.p​df`], table.cell(breakable: false)[616,177], table.cell(breakable: false)[`52c91fe6261a59fd​40f34426e863a495​e45becc64213213e​945cafcd7c237556`], table.cell(breakable: false)[Byte-identical rebuild, 20 pp., 0 warnings, 0 overflows, 0 broken links],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-I.ty​p`], table.cell(breakable: false)[94,526], table.cell(breakable: false)[`0e3f94e9623bfc01​d5b7ee7d8c32f974​7e410ce13fb9aff1​b13aec36607d30c7`], table.cell(breakable: false)[3 targeted prose edits (`F1`, `F2`); 0 subscript-call hits],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-II.t​yp`], table.cell(breakable: false)[69,424], table.cell(breakable: false)[`78a96d2d3fc9dad7​65ed064795e4fb26​5507de25f8ae7a89​aaa9eebdeb9a998c`], table.cell(breakable: false)[1 closing-note edit (`F3`); 0 subscript-call hits],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/style.typ`], table.cell(breakable: false)[4,946], table.cell(breakable: false)[`a2559101504cd588​ad2044ed80b5c32b​9603145ea60e7e3a​63834a365705c1b8`], table.cell(breakable: false)[Byte-identical to Round 3],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/refs.bib`], table.cell(breakable: false)[7,245], table.cell(breakable: false)[`ddaad23e63507092​cadd4ec1ea363b28​df5ce62816e94816​bc59c5baab78b7b0`], table.cell(breakable: false)[1 verified JMLR URL added (`F4`: `cawley2010`)],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/build.py`], table.cell(breakable: false)[4,679], table.cell(breakable: false)[`17bbab612575eee6​28132c8a88d19ed8​884ed69be90f9169​8bf30973aece67b9`], table.cell(breakable: false)[Byte-identical; `--check-only` exits 0],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/finite-che​cks.py`], table.cell(breakable: false)[59,665], table.cell(breakable: false)[`e84f9c936274caf0​4cc9b963c1a9015a​81a7a9a0d48d6847​b0e753a36dfdc5c2`], table.cell(breakable: false)[Byte-identical; 241/241 author checks pass (`python -I -S -B`)],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/carry_chec​ks.py`], table.cell(breakable: false)[1,458], table.cell(breakable: false)[`932f9e79a1611d2a​f367f45bf9df376d​b954d9de286cdd3f​935a7cd061ca61ca`], table.cell(breakable: false)[Byte-identical; 5 explicit + 1,248 exhaustive scans pass],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/edition_ch​ecks.py`], table.cell(breakable: false)[1,863], table.cell(breakable: false)[`ea45e95473aa3639​6b1b06f758512c58​59222155abc22bc2​f37f234b608d449b`], table.cell(breakable: false)[Byte-identical; passes (`python -I -S -B`)],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/README.md`], table.cell(breakable: false)[3,082], table.cell(breakable: false)[`c4cb5a45dbada24d​544bf2af225b5934​ca3edbd0de59f953​cd8c9f3359c02ebb`], table.cell(breakable: false)[Updated authorship and bibliography verification attribution],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/author-res​ponse.md`], table.cell(breakable: false)[49,097], table.cell(breakable: false)[`38bd84911886acd5​fbdf8c5ec1ae513c​b8764ddb80be12d7​f4d8d00f3b8ac8e2`], table.cell(breakable: false)[Definitive item-by-item response + verbatim Appendix A (`b49b5900...`)],),
    (table.cell(breakable: false)[`docs/agent-repor​ts/eld-owner-pro​be/WP-0048/001_2​026-12-04_resear​ch_eld-owner-pro​be.md`], table.cell(breakable: false)[14,136], table.cell(breakable: false)[`151756d9a30af7dc​62005efb4cbe2af8​97607a9bda152b3f​8f9234044a539dea`], table.cell(breakable: false)[Author `/001` report verified consistent with deliverables],)
  ),
)

#horizontalrule

== 4. Independent Audit of the Final-Stage Changes (`421e3b93` to `4ee42f64`)
<independent-audit-of-the-final-stage-changes-421e3b93-to-4ee42f64>
A full line-by-line unified diff between Round 3 (`421e3b93...`) and the final edition (`4ee42f64...`), coupled with a 110-dpi page-by-page pixel comparison and high-DPI (165-dpi) visual inspection of every altered page, establishes that #strong[only four local edits] touched the manuscript sources:

+ #strong[`F1` --- Paper I, §6.1, p.~11 (paragraph after Thm. 19)]: Replaced the residual Round-2 sentence with: #emph["If the selected branch is invalid but the stock call is valid, Theorem 9 rolls back: $omega_i^r$ is the stock winner, committed with the stock cache entry. Only if both are invalid does the step halt, with $omega_i^r = tack.t$, which no gold encoding matches."] --- #strong[Verified]: completely resolves the surface tension with Definition 17 on the same page.
+ #strong[`F2` --- Paper I, §9.2 p.~18 (`_Deployment_`) & §10.2 p.~20]: Updated `_Deployment_` to #emph["The deployment-selected parameters $theta_S^(upright(d e p))$"] and §10.2 to #emph["a conventionally trained checkpoint ($theta_S$ or $theta_S^(upright(d e p))$)"]. #strong[Verified]: eliminates the symbol ambiguity against `_Selector_` (p.~17) and Table 3 (p.~19).
+ #strong[`F3` --- Paper II, p.~20 (#emph[Sources and reproducibility])]: Escaped `\;` after the `#link(...)` call so Typst renders the semicolon cleanly instead of terminating code mode, and aligned #emph["manuscript reservation"] to #emph["manuscript assignment"]. #strong[Verified visually] on p.~20; Paper II pages 1--19 are #strong[100% pixel-identical] to Round 3 (`ab73edcc...`).
+ #strong[`F4` --- `refs.bib` & Paper I p.~27 Ref. \[11\]]: Added the coordinator-verified JMLR URL (`https://www.jmlr​.org/papers/v11/​cawley10a.html`) to `cawley2010`, plus transparent authorship and bibliography-check attribution in `README.md`. #strong[Verified visually] on Paper I p.~27; Paper I pages 1--10 and 21--26 are #strong[100% pixel-identical] to Round 3 (`cdb94a74...`), while pages 11--20 reflow cleanly by at most two lines with zero orphaned headings, zero equation collisions, and no theorem, table, or numbered equation changing page.

#horizontalrule

== 5. Complete Accounting of All Round-1 (20) and Round-2 (7) Referee Items
<complete-accounting-of-all-round-1-20-and-round-2-7-referee-items>
Every item raised across `first-review.md` (`df6c34b1...`) and `revision-review.md` (`f06222f3...`) was rechecked against the final edition (`4ee42f64...`), the definitive `author-response.md` (`493c0991...`), and executable finite checks.

=== 5.1 Paper I --- Complete Disposition (`P1-M1`--`P1-M6`, `P1-m1`--`P1-m4`, `P1-R1`--`P1-R3`)
<paper-i-complete-disposition-p1-m1p1-m6-p1-m1p1-m4-p1-r1p1-r3>

#booktable(
  columns: (0.55fr, 2.36fr, 1.85fr, 3.4fr),
  align: (left, left, left, left),
  headers: ([ID], [Summary of Objection], [Final Location (`ed4afb0c`, 27 pp.)], [Independent Verification & Disposition],),
  rows: (
    (table.cell(breakable: false)[`P1-M1`], table.cell(breakable: false)[Missing premises in field/document exactness and $ell_(upright(T F)) < ln 2 arrow.r.double.long E \( v \)$], table.cell(breakable: false)[§6.1 Def. 17, Eq. (7), Lem. 18, Thm. 19 (pp.~10--12); §6.2 Prop. 20, Cor. 21 (p.~12); §7.7 (p.~15); §8 Prop. 22, Rem. 23 (pp.~15--16)], table.cell(breakable: false)[#strong[Resolved.] Byte-stream first-hit formulation with carry $c$, right-hand residual $r_(upright(t a i l))$, zero-length encoding, $nu$-preimages, $T_(upright(r e m))$, stock-arm/guard/processor premises in Prop. 22, and document-level $\( W \) and \( L \)$ verified in `proof_checks.py` and `carry_checks.py`.],),
    (table.cell(breakable: false)[`P1-M2`], table.cell(breakable: false)[Cor. 14 breaks under identical nonlinear processors, $0 \/ 0$ division, reversed tie strictness], table.cell(breakable: false)[Cor. 14 (p.~9), Rem. 15 (p.~10)], table.cell(breakable: false)[#strong[Resolved.] Restricted to difference-preserving processors, $j in cal(A) \\ { a }$ with $w_j eq.not w_a$, corrected `<` vs.~`<=` tie strictness, and added $L_P$-Lipschitz remark reproducing our $rho = 2$ counterexample.],),
    (table.cell(breakable: false)[`P1-M3`], table.cell(breakable: false)[Vacuous $bb(E) \[ D_f divides f \] = D_f$ in Eq. (17) and conflation of $Delta_w$ with $Delta_(upright(p o o l))$], table.cell(breakable: false)[§11.2 Eqs. (17)--(19) (p.~21); §11.3 Prop. 26 (p.~22)], table.cell(breakable: false)[#strong[Resolved.] Distinct $Delta_(upright(e q))$, $Delta_(upright(p o o l))$, and size-conditional $Delta_w \( n_1 \, dots.h \, n_m \)$ with two-stratum verification (`0`, `-2/5`, `-1/5`), plus sharpened $2 n_max$ ratio interval in Prop. 26(3) under $1 lt.eq n_f lt.eq n_max$ a.s.],),
    (table.cell(breakable: false)[`P1-M4`], table.cell(breakable: false)[Training/selector confounds, single-pass weighting, serial BPTT, missing $I_D$ and $Delta_(upright(r e c i p e))^(=)$, seed randomness], table.cell(breakable: false)[§9.1--9.3 Lem. 24, Eqs. (11)--(14) (pp.~16--18); §10.1--10.3 Table 3, Eq. (15), Prop. 25 (pp.~19--20)], table.cell(breakable: false)[#strong[Resolved (single-seed conditional scope explicit).] Fixed-parameter importance weighting (honestly disclosing reshuffled SGD conditional bias), serial Layer-$L$ BPTT vs.~`stop_gradient`, $P_(upright(t r))$ with delimiters, M1/M2 confounds, $I_S \, I_D \, Delta_(upright(r e c i p e))^(=)$, range-$Lambda$ Prop. 25, and explicit §10.3 scope note that multi-seed intervals require an undeveloped two-factor analysis.],),
    (table.cell(breakable: false)[`P1-M5`], table.cell(breakable: false)[Thm. 9 halt gap, serial repeat calls vs.~disjoint branches, incomplete (D1)/(D3) and Lem. 8], table.cell(breakable: false)[Def. 7, Lem. 8, Thm. 9 (pp.~6--8); Thm. 10, Cor. 11 (p.~8)], table.cell(breakable: false)[#strong[Resolved.] Explicit halt preserving $sigma_t$ on double invalidity, valid rollback reusing call 0 ($Q = 2$), full-step determinism (D1), routing/seeding (D3), and routing/mask/cross-attention inputs in Lem. 8.],),
    (table.cell(breakable: false)[`P1-M6`], table.cell(breakable: false)[Holm intervals, Hoeffding vs.~rare-harm sample size, false $R lt.eq G$ falsification, sign test for $n_f > 1$], table.cell(breakable: false)[§11.3--11.6 (pp.~22--23); §12 (p.~24); §14 (pp.~25--26)], table.cell(breakable: false)[#strong[Resolved.] Bonferroni intervals vs.~Holm tests, exact Clopper--Pearson rare-harm bound \[14\] (`m=2,995` vs.~`5,991,465`), range-2 post-selection (`0.2448`), sign test restricted to $n_f = 1$ (`-1/8` mean / `0.6172` reversal cited), point estimates separated from refutation (`0.3173` at $Delta = + 0.02$), and exact $n_(upright(d i s)) = 0$ bound `0.0295`.],),
    (table.cell(breakable: false)[`P1-m1`], table.cell(breakable: false)[Spillover and $kappa^(\( 0 \))$-commit variant unconstructed], table.cell(breakable: false)[§7.7--7.8 (p.~15); §11.6 (p.~23)], table.cell(breakable: false)[#strong[Resolved.] Two-field spillover (`17|17|` vs.~`17|71|`) and $kappa^(\( 0 \))$-commit variant (`517/343/212` grid diffs) added and verified.],),
    (table.cell(breakable: false)[`P1-m2`], table.cell(breakable: false)[WP-0043 / WP-0041 / WP-0011 provenance conflation], table.cell(breakable: false)[Rem. 16 (p.~10); §13 (p.~25); `README.md`], table.cell(breakable: false)[#strong[Resolved.] F07 margins attributed to WP-0043 stock observer (`0/1` pairs, `0/5` capture rows), WP-0011 unified, and `README.md` aligned.],),
    (table.cell(breakable: false)[`P1-m3`], table.cell(breakable: false)[Checker duplicate live-cache bug and 8-char SHA], table.cell(breakable: false)[`finite-checks.py`\; Note on sources (pp.~26--27)], table.cell(breakable: false)[#strong[Resolved.] Private copies committing $b^(*) = 1$ in `finite-checks.py`\; full 40-char SHAs in closing note.],),
    (table.cell(breakable: false)[`P1-m4`], table.cell(breakable: false)[Symbol collisions, unused `vaswani2017`, bibliography metadata], table.cell(breakable: false)[Notation throughout; References (p.~27)], table.cell(breakable: false)[#strong[Resolved.] Colliding symbols renamed; `vaswani2017` removed; Clopper--Pearson, Howard, Chaloner--Verdinelli DOIs and Cawley--Talbot JMLR URL added (bibliography records checked by coordinator). Breakable theorem splits defended reasonably; zero orphaned headings.],),
    (table.cell(breakable: false)[`P1-R1`], table.cell(breakable: false)[Delimiter-straddling token breaks Prop. 20 `iff`], table.cell(breakable: false)[§6.1--6.2 (pp.~10--12); §8 (p.~15)], table.cell(breakable: false)[#strong[Resolved.] Generalized to carried start, first-hit $tau_e \( c \, zeta \)$, right residual $r_(upright(t a i l))$, and zero-length encoding; 5 controls + 1,248 scans + referee UTF-8/overlap/zero-length checks pass.],),
    (table.cell(breakable: false)[`P1-R2`], table.cell(breakable: false)[Sec. 9.1 vs.~9.2 selector clash & free-running realized counts], table.cell(breakable: false)[§4.4 (p.~8); §9.1--9.2 (pp.~16--18); Table 3 (p.~19); §10.2 (p.~20); §12 (p.~24)], table.cell(breakable: false)[#strong[Resolved.] Conventional training never executes repeat; arm-symmetric $theta_S \, theta_D$ separated from deployment $theta_S^(upright(d e p)) \, theta_D^(upright(d e p))$ (including final `F2` cleanup); realized counts $T_r \, n_(P \, r)$ indexed by arm.],),
    (table.cell(breakable: false)[`P1-R3`], table.cell(breakable: false)[Eq. (19) Typst spacing, rollback consistency, Prop. 26(3) width, bibliography/README], table.cell(breakable: false)[p.~11; Eq. (19) (p.~21); Prop. 26(3) (p.~22); p.~27; `README.md`], table.cell(breakable: false)[#strong[Resolved.] Eq. (19) rendered cleanly; rollback aligned in Def. 17 and (via `F1`) post-Thm. 19 prose; Prop. 26(3) tightened to exact $2 n_max$\; `refs.bib` and `README.md` fixed.],)
  ),
)

=== 5.2 Paper II --- Complete Disposition (`P2-M1`--`P2-M7`, `P2-m1`--`P2-m3`, `P2-R1`--`P2-R4`)
<paper-ii-complete-disposition-p2-m1p2-m7-p2-m1p2-m3-p2-r1p2-r4>

#booktable(
  columns: (0.55fr, 2.62fr, 1.53fr, 3.4fr),
  align: (left, left, left, left),
  headers: ([ID], [Summary of Objection], [Final Location (`52c91fe6`, 20 pp.)], [Independent Verification & Disposition],),
  rows: (
    (table.cell(breakable: false)[`P2-M1`], table.cell(breakable: false)[Unstated no-repeat-cell filter flipping $b = 2 \, 3$ optima; imprecise latent-state statement], table.cell(breakable: false)[Thm. 8, Eqs. (6)--(7) (pp.~6--7); §6 (p.~7)], table.cell(breakable: false)[#strong[Resolved.] Feasible set $cal(A) \( eta \)$ with $min nothing = + oo$ and deterministic tie-breaking explicit; §6 states each cell available at most once under the table kernels; full history vs.~latent augmentation clarified.],),
    (table.cell(breakable: false)[`P2-M2`], table.cell(breakable: false)[Thm. 14 sequential-regret gap (zero KL with regret `9/5`) and $P_G$ notation clash], table.cell(breakable: false)[§7 Thm. 14, Eqs. (8)--(11), Exs. 15--16 (pp.~9--11)], table.cell(breakable: false)[#strong[Resolved.] Thm. 14 scoped to common-policy terminal regret with padded chain-rule KL (Eq. 10) including $\( H \, R_0 \)$ and $A_t$\; separate two-policy regret bound Eq. (11) $J_P \( u_Q \) - J_P \( u_P \) lt.eq C \( d \( u_Q \) + d \( u_P \) \)$ independently verified exact and sharp for $upright(T V) in \[ 0 \, 1 \/ 2 \]$\; zero-KL stopping counterexample (`9/5`, `293/100`, `707/200`) included.],),
    ([`P2-M3`], [Redundant Table 5 interaction, missing strong one-shot/Blackwell ceiling, hybrid kernel, split leakage, Eq. (9) control-crop clash], [§8.1--8.2 Def. 17, Eqs. (12)--(13), Thm. 18 (pp.~11--14); §9.1--9.3 Eqs. (14)--(16), Tables 5--6 (pp.~14--16)], [#strong[Resolved.] Replaced by common-parameter fixed-crop training $times$ depth factorial (Eq. 14), strong one-shot comparator $r_S^(+)$, Blackwell pixel ceiling, distinct adaptive policy $times$ reader interaction (Eq. 15) with joint-law requirements for hybrids, separate 5-way family partition (Table 6), and trigger-gated Eq. (16) (`3/50` vs.~`2/25`). (Author transparently notes the numeric same-cost illustration remains in `finite-checks.py` rather than prose --- not an error.)],),
    (table.cell(breakable: false)[`P2-M4`], table.cell(breakable: false)[Value-only crop kernel misses misbound-box trap (`81/82` vs.~`9/10`)], table.cell(breakable: false)[§6.3--6.4 (pp.~8--9); §9.1 (p.~14)], table.cell(breakable: false)[#strong[Resolved.] Independent row/column box registration stated as explicit premise and misbinding trap quantified (`9/100` critical post rate).],),
    (table.cell(breakable: false)[`P2-M5`], table.cell(breakable: false)[Prop. 4(c) seed/cost gaps, Prop. 7(a) ties, Thm. 18 nonempty space / $0^0$ / $alpha$ overload], table.cell(breakable: false)[Prop. 4 (p.~4); Prop. 7 (p.~6); Thm. 18 (p.~13); Table 4 (p.~14)], table.cell(breakable: false)[#strong[Resolved.] Independent master seed and nonnegative costs in Prop. 4(c); fixed total order on tied postable values and abstention default in Prop. 7(a); nonempty complete space, $k in bb(N)_0$, $0^0 := 1$, and separate scalar symbol $beta$ in Thm. 18/Table 4.],),
    (table.cell(breakable: false)[`P2-M6`], table.cell(breakable: false)[One-sided/one-sample/marginal F1, Stage-1 $n_f > 1$ sign test and false falsification, Holm/pooling defects], table.cell(breakable: false)[§10 Eqs. (17)--(18) (pp.~16--18); §12 (p.~19)], table.cell(breakable: false)[#strong[Resolved.] Two-sided stratified two-sample Eq. (18) (`0.096` at 400/400) with `9/10` vs.~`(1, 3/5)` Simpson blind-spot example; range-$Lambda$ Eq. (17); rare-harm Clopper--Pearson \[15\]; sign test restricted; point estimates separated from refutation.],),
    (table.cell(breakable: false)[`P2-M7`], table.cell(breakable: false)[Draft Eq. (6) tag overprinting display], table.cell(breakable: false)[Eqs. (6)--(7) (p.~6)], table.cell(breakable: false)[#strong[Resolved.] Split cleanly into Eqs. (6) and (7) with zero overprint.],),
    (table.cell(breakable: false)[`P2-m1`], table.cell(breakable: false)[Archival provenance & WP-0019 Windows OCR scope], table.cell(breakable: false)[§11 (pp.~18--19)], table.cell(breakable: false)[#strong[Resolved.] WP-0043, WP-0011, WP-0047, WP-0019 (`67.77 ms/page`, `42/60`), and WP-0040 (`0` physical families) cleanly scoped and attributed.],),
    (table.cell(breakable: false)[`P2-m2`], table.cell(breakable: false)[Symbol overloads ($pi \, a \, Z \, R \, alpha$)], table.cell(breakable: false)[§§4--10], table.cell(breakable: false)[#strong[Resolved.] Distinct symbols used consistently throughout.],),
    (table.cell(breakable: false)[`P2-m3`], table.cell(breakable: false)[Underbrace spacing, abbreviated SHAs, DOIs], table.cell(breakable: false)[§9; Closing note & References (p.~20)], table.cell(breakable: false)[#strong[Resolved.] Underbrace removed; full 40-char SHAs and DOIs present; closing-note semicolon restored (`F3`).],),
    (table.cell(breakable: false)[`P2-R1`], table.cell(breakable: false)[22 Typst subscript-call corruptions and 3 garbled p.~16 ratios], table.cell(breakable: false)[pp.~6, 10, 12, 17--18], table.cell(breakable: false)[#strong[Resolved.] All 22 formulas and 3 ratios visually verified crisp; `0` subscript-call defects remain.],),
    (table.cell(breakable: false)[`P2-R2`], table.cell(breakable: false)[Range-2 Eq. (17) misused on range-4 interactions (`17.69%` miscoverage); missing rare-harm & paired cost bounds], table.cell(breakable: false)[§10 Eq. (17) & #emph[Rare harms and cost ceilings] (p.~17)], table.cell(breakable: false)[#strong[Resolved.] Generalized to contrast range $Lambda$ (`0.1358`/`0.2716`, `2,952`/`11,805`, exact miscoverage `0.17694194` vs.~`0.00589105`), exact Clopper--Pearson (`2,995`), and single-arm $\[ 0 \, C_a \]$ vs.~paired paid-arm $\[ - C_a \, C_a \]$ (width $2 C_a$).],),
    (table.cell(breakable: false)[`P2-R3`], table.cell(breakable: false)[Omitted checkpoint-selection criterion & $Phi_psi$ vs.~$theta$ clash], table.cell(breakable: false)[§8.1--8.2 Eq. (13) (pp.~12--13); Table 6 (p.~16)], table.cell(breakable: false)[#strong[Resolved.] Shared $Phi_theta$\; explicit symmetric and deployment selectors; finite-grid optimism $sqrt(ln \( 2 M_v \/ alpha \) \/ \( 2 m_v \))$ and exact $2 times$ ranking-regret bound verified.],),
    (table.cell(breakable: false)[`P2-R4`], table.cell(breakable: false)[Dangling `"part 3"`, Thm. 8 proof $cal(A) \( eta \)$/ties, missing MAC dims, learned-score residual width], table.cell(breakable: false)[pp.~7, 11, 14--15, 18], table.cell(breakable: false)[#strong[Resolved.] `"the KL bound"` fixed; Thm. 8 proof aligned; exact §9.1 MAC dimensions reproduce every integer (`924,590,080` vs.~`1,053,564,928`, ratio `1.1395`); conditional width-1 vs.~unconditional width-2 learned-score residual distinction verified mathematically exact (`0.00589105` vs.~`0.17694194`).],)
  ),
)

#horizontalrule

== 6. Epistemic Summary: Proved, Checked, Reproduced, and Open Scope Limits
<epistemic-summary-proved-checked-reproduced-and-open-scope-limits>
+ #strong[Author executable checks re-run by referee on exact final sources (`python -I -S -B`, stdlib only)]:
  - `finite-checks.py`: #strong[241/241] assertions passed (exit 0).
  - `carry_checks.py`: #strong[5] explicit boundary controls + #strong[1,248] exhaustive byte scans passed (exit 0).
  - `edition_checks.py`: all range-$Lambda$, exact binomial miscoverage, Clopper--Pearson, 1,224 ratio-tuple, and 8-field checks passed (exit 0).
  - `build.py --check-only`: verified embedded fonts, zero raster images, page numbering, metadata, and exact final SHA-256 digests (`ed4afb0c...` and `52c91fe6...`).
+ #strong[Independent referee executable checks (`python -I -S -B`, stdlib only, zero external reads)]:
  - `referee_checks.py` (`df6c34b1`): #strong[11,019/11,019] assertions passed (exit 0).
  - `revision_checks.py` (`f06222f3`): #strong[48/48] assertions passed (exit 0).
  - `proof_checks.py` (`f83982f1`): #strong[3,374/3,374] assertions passed (exit 0).
  - Total independent referee assertions executed and passing across Rounds 1--3: #strong[14,441].
+ #strong[Independent build, syntax, and visual audits]:
  - Both final `.typ` sources recompiled independently to byte-identical PDFs (`typst 0.14.9` / compiler `0.14.2`, `--ignore-system-​fonts`, 0 warnings).
  - Full PDF layout/link/math-syntax scans confirmed 0 margin overflows, 0 broken internal links, 0 unresolved references, and 0 subscript-call parsing errors.
  - Visual inspection confirmed every changed page (Paper I pp.~11--20, 27; Paper II p.~20) plus pixel-identity of all unchanged pages against Round 3.
+ #strong[Confirmed open scope limits (not errors)]:
  - #strong[No empirical measurements]: Both manuscripts remain strictly mathematical/theoretical with finite constructed examples and read-only archival citations (`0` physical families admitted, `0` qualified native captures, `0` measured neural OCR gains or latencies). Every empirical performance hypothesis awaits prospective evaluation.
  - #strong[Conditional inference scope]: Confidence intervals in both papers are conditional on frozen trained/selected/calibrated objects; a two-factor seed $times$ family interval for multi-seed averages (Paper I §10.3) and unequal-cap paid-arm cost ranges ($\[ - C_(a \, 2) \, C_(a \, 1) \]$ of width $C_(a \, 1) + C_(a \, 2)$) remain outside the stated single-seed and matched-cap derivations.
  - #strong[Author reservations recorded honestly]: Paper II's worked same-cost comparison (`1609/500` adaptive vs.~`1619/500` fixed pair with `0.044` vs.~`0.0325` expected critical wrong posts) lives in `finite-checks.py` rather than prose; internal provenance labels (`WP-0043`, `WP-0019`, etc.) remain in outward prose to preserve exact auditability.
  - #strong[Bibliography external verification]: Publisher DOI/JMLR checks were conducted by the coordinator (not online by the manuscript author or by this offline referee); no cited external empirical result was replicated.

#horizontalrule

#emph[The three immutable prior referee reports (`first-review.md`, `revision-review.md`, and `proof-return.md`) follow in full in the compiled PDF edition `docs/reviews/WP-​0048/Referee-rep​ort.pdf`.]

#pagebreak()

#partbanner("Part II — Original First Referee Report (Frozen Round 1)")

= Independent First Mathematical Referee Report --- WP-0048 Manuscript Pair
<independent-first-mathematical-referee-report-wp-0048-manuscript-pair>
== 1. Attribution, Scope, and Frozen Submission Binding
<attribution-scope-and-frozen-submission-binding>
- #strong[Role and independence]: Independent non-author mathematical referee (`eld-rd-reviewer`), branch `review/wp-0048-p​apers`, worktree `w048-referee`. No authorship of either manuscript, no modifications to any manuscript or build file, no subagents, no live model/OCR/GPU/training/network side effects.
- #strong[Referee session disclosure]: Fresh local Antigravity CLI conversation initialized with #strong[Gemini 4 Neon (XHigh)] (requested flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`). Actual observed initialization is reported honestly; hidden backend effort is not directly inspectable and is not certified.
- #strong[Status of this document]: First-round standalone scholar-facing mathematical referee report only. It is neither journal peer-review acceptance, human endorsement, nor a final-edition verdict (no `/002` canonical report yet).
- #strong[Referee base commit]: `b592da6f9abcffdf​d7645c5f3c07e5cc​cef1e2a2` (parent base `ab87698f28960454​c15622015d300e9c​b69dc135` in `jackgumpe/eledge​rcare`).
- #strong[Frozen author submission audited]: Git commit `4875fb3070f7fa29​fd48a7356b3e2cef​d4906379` (authored by `eld-owner-probe` / Claude Opus 5.5), staged at `C:\Users\jackg\e​LedgerCare-Speed​\WP-0048\referee​\input-draft`.
- #strong[Independent artifact & hash verification]: All 9 files in `manifest.json` were hashed independently with SHA-256 and verified byte-for-byte against BOTH `input-draft` and `git show 4875fb3070f7fa29​fd48a7356b3e2cef​d4906379:<path>`. Both PDFs were also independently recompiled from their Typst sources (Typst binding `0.14.9`, compiler `0.14.2`, `--ignore-system-​fonts`, output written only to private scratch) with zero compiler warnings and byte-identical SHA-256 hashes:

#booktable(
  columns: (1.03fr, 0.55fr, 0.55fr, 2.15fr, 0.95fr),
  align: (left, right, right, left, left),
  headers: ([Submission Artifact], [Pages], [Bytes], [Independently Verified SHA-256], [Deterministic Rebuild],),
  rows: (
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-I.pd​f`], table.cell(breakable: false)[20], table.cell(breakable: false)[617,842], table.cell(breakable: false)[`fd0f957a0d791c8a​72b2f9b681f9c93d​af20330b6d246c95​4d323488ecf4f478`], table.cell(breakable: false)[Byte-identical, 0 warnings],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-II.p​df`], table.cell(breakable: false)[15], table.cell(breakable: false)[554,464], table.cell(breakable: false)[`dfac2f11906656ba​b222a256d9416e1c​b481d98cbdbba26c​069bd2d09fb0696a`], table.cell(breakable: false)[Byte-identical, 0 warnings],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-I.ty​p`], table.cell(breakable: false)[---], table.cell(breakable: false)[63,718], table.cell(breakable: false)[`fa09518b9158e8a2​5aa0acff9ed6a9bf​ea78dff83e4a1572​cb9131f36349f923`], table.cell(breakable: false)[Matches commit & manifest],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/Paper-II.t​yp`], table.cell(breakable: false)[---], table.cell(breakable: false)[49,567], table.cell(breakable: false)[`e878e9002dcebf00​3ee11b25aeedb1ea​ff9a0cace9ad28c4​b2c0c017f1127f4b`], table.cell(breakable: false)[Matches commit & manifest],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/finite-che​cks.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[37,143], table.cell(breakable: false)[`d783dcd337c034d5​d096fdecb991e9c0​18695cb39afd9c5e​1eb4e7f783bc9119`], table.cell(breakable: false)[193/193 checks pass],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/build.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,679], table.cell(breakable: false)[`17bbab612575eee6​28132c8a88d19ed8​884ed69be90f9169​8bf30973aece67b9`], table.cell(breakable: false)[`--check-only` exits 0],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/refs.bib`], table.cell(breakable: false)[---], table.cell(breakable: false)[7,186], table.cell(breakable: false)[`a0e1fb6c068828ef​205cd900e17ae608​3be7ba8f3456e262​5e093c38dfa491f8`], table.cell(breakable: false)[Matches commit & manifest],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/style.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,898], table.cell(breakable: false)[`d7b31e63a034d9f3​d62473b67c4e16b6​f34d6cce9b38e15f​a79b6a01e3e3a8b8`], table.cell(breakable: false)[Matches commit & manifest],),
    (table.cell(breakable: false)[`docs/research/WP​-0048/README.md`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,379], table.cell(breakable: false)[`c424426c5113dd1d​7c530209ded9011d​4ffd34e87d247fe6​2079fe521efd1727`], table.cell(breakable: false)[Matches commit & manifest],)
  ),
)

#horizontalrule

== 2. Executive Summary and Separate Verdicts
<executive-summary-and-separate-verdicts>
Both manuscripts were read in full across their Typst sources, extracted page text, and every rendered page sheet (`Paper-I-pp01-04.png` through `Paper-I-pp17-20.png`, `Paper-II-pp01-04​.png` through `Paper-II-pp13-15​.png`, plus high-DPI PyMuPDF bounding-box and glyph-overlap audits).

=== Strict Epistemic Separation of Evidence
<strict-epistemic-separation-of-evidence>
+ #strong[Author checks (`finite-checks.py`, `build.py`)]: Executed under isolated base Python (`python -I -S -B`): all #strong[193] author assertions passed; `build.py --check-only` confirmed embedded fonts, zero raster images, and page numbers.
+ #strong[Independent referee calculations (`docs/reviews/WP-​0048/referee_che​cks.py`)]: Written from scratch in pure Python standard library (`python -I -S -B`, #strong[11,019] assertions passed, zero external file reads). Part A independently re-derived every constructed numerical figure in both papers (confirming the author's rational arithmetic conditional on the script's exact code); Part B constructed #strong[10 new quantitative counterexamples and boundary audits] (5 per paper) demonstrating genuine mathematical gaps, unstated assumptions that change decisions/optima, and statistical overstatements.
+ #strong[Prior repository empirical records (read-only at pinned base `b592da6f...`)]: Audited directly against `docs/agent-repor​ts/eld-coordinat​or/WP-0011/007_.​..`, `docs/coordinatio​n/WP-0041/replay​-gate.json`, `docs/research/WP​-0041/source.jso​n`, `docs/coordinatio​n/WP-0043/dispos​ition.json`, `docs/agent-repor​ts/eld-coordinat​or/WP-0043/004_.​..`, `docs/coordinatio​n/WP-0047/dispos​ition.json`, and `CURRENT.md` (including WP-0019). Neither manuscript reports new empirical measurements, and both honestly disclaim measured efficacy; however, several provenance attributions to earlier project records need correction.

=== Separate Per-Paper Recommendations and Issue Counts
<separate-per-paper-recommendations-and-issue-counts>

#booktable(
  columns: (3.4fr, 0.95fr, 0.95fr, 0.95fr, 3.4fr),
  align: (left, left, right, right, left),
  headers: ([Manuscript], [Verdict], [Major Issues], [Minor Issues], [Central Reason for Verdict],),
  rows: (
    (table.cell(breakable: false)[#strong[Paper I]: #emph[Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields]], table.cell(breakable: false)[#strong[Major Revision]], table.cell(breakable: false)[6 (`P1-M1`--`P1-M6`)], table.cell(breakable: false)[4 (`P1-m1`--`P1-m4`)], table.cell(breakable: false)[Strong architecture and clean worked rational examples, but formal statements fail under unstated premises (Prop. 19, Thm. 17, Cor. 14, Thm. 9--10), Eq. (17) collapses identically to $0 gt.eq t$ via $bb(E) \[ D_f divides f \] = D_f$, training/selector identification has structural confounds, and statistical/falsification claims contain $> 100 times$ sample-size and false-falsification errors.],),
    (table.cell(breakable: false)[#strong[Paper II]: #emph[Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops]], table.cell(breakable: false)[#strong[Major Revision]], table.cell(breakable: false)[7 (`P2-M1`--`P2-M7`)], table.cell(breakable: false)[3 (`P2-m1`--`P2-m3`)], table.cell(breakable: false)[Coherent Bayesian decision framing, but contains a severe rendering collision in Eq. (6) (p.~6), an unstated no-repeat-cell constraint whose removal flips the budget-2 optimal action and values, a Theorem 14 sequential-Bellman regret gap (zero KL with large regret) and internal notation contradiction, an algebraically redundant Table 5 interaction contrast, a mechanism-ignoring row-misbinding trap, and F1/Stage-1 statistical defects.],)
  ),
)

#horizontalrule

== 3. Detailed Referee Report --- Paper I
<detailed-referee-report-paper-i>
#strong[Title]: #emph[Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields] \
#strong[Verdict]: #strong[Major Revision]

=== 3.1 Strengths
<strengths>
- Clean conceptual separation of post-training (parameter intervention) vs.~output-fed final-block repeat (computation-graph intervention), with the content-neutral duplicate control properly motivated to isolate physical compute and expose stateful defects.
- Theorem 12 (change-of-winner on common support with deterministic tie order, p.~8) is algebraically tight and independently verified over all 15,625 grid points (5,415 winner changes, 65 boundary transitions at $m = 2 epsilon.alt$, 0 violations).
- Section 7's exact two-dimensional rational decoder (Table 2, p.~10) cleanly demonstrates cache-only recovery (Doc A), cache-only regression (Doc B), wrong-label sharpening into a critical posting (Doc C), and shared-cache corruption. Every number in Table 2 and the 2,401-document grid (174 first-token-agree / field-differ documents) reproduces independently.
- Epistemic discipline is clear in distinguishing proved, worked, and hypothetical claims and in declining to claim empirical benefit from the unmeasured F07 field or mapping-only records.
- Zero unresolved Typst labels (`@ref` audit: 74 references, 0 missing) and clean typography without glyph collisions.

=== 3.2 Major Issues (Paper I)
<major-issues-paper-i>
==== `P1-M1` --- False / Incomplete Statements of Proposition 19 (Parts 1 & 2), Theorem 17, and Corollary 18(a)
<p1-m1-false-incomplete-statements-of-proposition-19-parts-1-2-theorem-17-and-corollary-18a>
- #strong[Pointers]: Paper I, p.~3 (Def. 2), p.~5 (Sec. 3.4), p.~8 (Rem. 15), p.~9 (Def. 16, Thm. 17, Cor. 18), p.~12 (Prop. 19, Eq. 9).
- #strong[Mathematical defect and referee counterexamples (`referee_checks.py`: `P1_C2`)]:
  + #strong[Proposition 19, Part 2 is false as stated]: The theorem statement asserts that under greedy decoding, a field-forced prefix, and $\| Z \( v \) \| = 1$, $ell_(upright(T F)) \( theta \; phi.alt \) < ln 2 arrow.r.double.long Y_phi.alt = 1$. It omits four required premises: (i) stock-arm decoding (not repeat, whose linked caches diverge from teacher-forced states), (ii) guard membership $z_i^(*) in cal(A)_i$ for all $i = 1 \, dots.h \, n + 1$ (smuggled into the proof on p.~12 without being assumed in the statement), (iii) absence of non-order-preserving score processors between raw softmax $p_theta$ in Eq. (9) and greedy decision $upright(w i n) \( s_i \, cal(A)_i \)$, and (iv) sufficient remaining length cap $n + 1 lt.eq T_(upright(r e m))$.
    - #emph[Counterexample A (guard exclusion)]: $v = upright("\"11\"")$, $z^(*) = \( upright("\"1\"") \, upright("\"1\"") \, upright("\"|\"") \)$, raw gold probabilities $\( 9 \/ 10 \, 9 \/ 10 \, 9 \/ 10 \)$ give $ell_(upright(T F)) = - 3 ln \( 0.9 \) approx 0.3161 < ln 2 approx 0.6931$, yet a 1-gram no-repeat guard sets $cal(A)_2 = { upright("\"7\"") \, upright("\"|\"") }$, forcing greedy emission `"17|"` and $Y_phi.alt = 0$.
    - #emph[Counterexample B (score-processor mismatch)]: Step-1 raw logits $\( 3 \, 2.2 \, - 10 \)$ yield raw $p_theta \( z_1^(*) \) approx 0.6900 > 1 \/ 2$ and (with $p_2 = 0.999$) $ell_(upright(T F)) approx 0.3721 < ln 2$\; under a standard repetition penalty $rho = 1.5$ applied to previously seen $z_1^(*)$, the processed logit drops to $2.0 < 2.2$, flipping the winner so $Y_phi.alt = 0$.
  + #strong[Theorem 17 and Proposition 19, Part 1 omit normalization $nu$, delimiter atomicity, length cap, branch validity, and parser prefix-locality]:
    - Definition 2 (p.~3) defines $v_phi.alt$ after a predeclared normalization $nu$ (explicitly citing removal of thousands separators, which is non-injective: $nu \( upright("\"1,000\"") \) = upright("\"1000\"")$). Definition 16 (p.~9) defines $Z \( v \)$ as token sequences whose decoded concatenation equals $v$ (without $nu$). Thus even when $\| Z \( upright("\"1000\"") \) \| = 1$, emitting `"1,000"` achieves $Y_phi.alt = 1$ while violating Proposition 19 Part 1 on $z^(*) \( upright("\"1000\"") \)$.
    - Theorem 17 implicitly assumes the closing delimiter is a single atomic token $e in cal(V)$ that never merges with field characters in BPE tokenization and never appears inside $z$, that $n + 1$ fits within the length cap, and that no branch fails validity (Thm. 9).
    - #emph[Counterexample C (post-delimiter structural corruption in the paper's own toy decoder)]: On evidence $p = \[ \( 2 \, - 2 \) \, \( 1 \, 0 \) \, \( - 4 \, - 4 \) \, \( 1 \, 1 \) \]$ with $P = { 1 }$, BOTH stock and repeat emit the exact field `17|` at steps 1--3 with strictly positive margins (`2, 2/3, 21/2` vs.~`3/4, 4/3, 89/8`), satisfying every forced-linked-state condition of Theorem 17. Yet at step 4 (after the closing delimiter `|`), the altered step-1 cache entry $kappa^(\( 1 \)) = \( 1 \/ 2 \, - 3 \/ 2 \) eq.not \( 2 \, - 2 \)$ flips step 4 from `"1"` (margin `1/10`) to `"7"` (margin `3/10`). For any whole-table parser $Pi \( y \)$ (such as HTML `<td>...</td></tr​></table>` parsing invoked on p.~5) where post-delimiter corruption causes `unparseable` or `unaligned`, $Y_phi.alt = 0$ even though Theorem 17's conditions hold verbatim!
  + #strong[Corollary 18(a) (p.~9) imprecision]: States the hypothesis for "two arms $r \, r'$", then refers to "the stock path $z$" and "half the stock margin", leaving unstated that one arm must be the stock arm, that each arm's score is evaluated at its #emph[own] forced linked state $sigma_i^r$ vs.~$sigma_i^(r')$ along the common token prefix $z_(< i)$ (including the closing delimiter $i = n + 1$), and that post-delimiter parsing must also remain intact (likewise in Remark 15, p.~8).
- #strong[Significance]: Directly affects the exactness characterization and the formal link between training loss and free-running field exactness.
- #strong[Required correction]: Explicitly state all missing hypotheses in Definition 16, Theorem 17, Corollary 18(a), and Proposition 19 (stock-arm scope for Prop. 19; $z_i^(*) in cal(A)_i$\; raw-vs-processed score agreement; length-cap feasibility; $nu$-preimage definition of $Z \( v \)$\; atomic non-merging delimiter $e in.not z$\; and parser prefix-locality, or else state Theorem 17 strictly as characterizing #emph[local field emission] rather than whole-document `Y_phi = 1`).

==== `P1-M2` --- Corollary 14 Breaks Under Identical Nonlinear Score Processors, Divides by Zero, and Reverses Strictness
<p1-m2-corollary-14-breaks-under-identical-nonlinear-score-processors-divides-by-zero-and-reverses-strictness>
- #strong[Pointers]: Paper I, p.~8 (Cor. 14 and the following paragraph).
- #strong[Mathematical defect and referee counterexample (`referee_checks.py`: `P1_C1`)]:
  + #strong[False claim on identical score processors]: The prose immediately following Corollary 14 claims that "any score processor that edits scores before the decision (a repetition penalty, a page guard that writes $- oo$) must be identical in both arms, or part 4 applies." This is #strong[false] for a multiplicative repetition penalty $rho > 1$ (which scales negative logits by $rho$ and divides positive logits by $rho$): even when #strong[identical] in both arms on a common support, it is non-shift-invariant and expands negative-logit perturbations by factor $rho$, invalidating $delta_j - delta_a = \( w_j - w_a \)^top \( N \( h' \) - N \( h \) \)$.
    - #emph[Exact counterexample]: Let $w_a = \( 1 \, 0 \) \, w_j = \( 0 \, 1 \)$ ($parallel w_j - w_a parallel_2 = sqrt(2)$), $N \( h \) = \( - 1 \, - 5 \/ 2 \)$, $N \( h' \) = \( - 13 \/ 10 \, - 5 \/ 2 \)$ ($parallel N \( h' \) - N \( h \) parallel_2 = 3 \/ 10$), with identical repetition penalty $rho = 2$ on repeated token $a$ and common support $cal(A) = { a \, j }$. Then $s^(upright(p r o c)) = \( - 2 \, - 5 \/ 2 \)$ (winner $a$, $m_j^(upright(p r o c)) = 1 \/ 2$, $m_j^(upright(r a w)) = 3 \/ 2$), while $s' ""^(upright(p r o c)) = \( - 13 \/ 5 \, - 5 \/ 2 \)$ (winner flips to #strong[$j$]!). Yet $parallel N \( h' \) - N \( h \) parallel_2 = 0.3$ is strictly below BOTH $m_j^(upright(p r o c)) \/ parallel w_j - w_a parallel_2 approx 0.3536$ AND $m_j^(upright(r a w)) \/ parallel w_j - w_a parallel_2 approx 1.0607$.
  + #strong[Division by zero & domain omission]: The minimum $min_(j eq.not a) m_j \/ parallel w_j - w_a parallel_2$ omits $j in cal(A) \\ { a }$ (over all $cal(V)$, forbidden tokens can have $m_j < 0$) and produces $0 \/ 0$ whenever $w_j = w_a$ (which cannot overtake $a$ because $a prec j$ already resolved the tie and $delta_j - delta_a equiv 0$).
  + #strong[Reversed strictness parenthetical]: For $a prec j$, Theorem 12 Part 2 requires strict excess $delta_j - delta_a > m_j$ to change winner, so #strong[weak] inequality $parallel N \( h' \) - N \( h \) parallel_2 lt.eq m_j \/ parallel w_j - w_a parallel_2$ preserves $a$ (verified on $N \( h \) = \( 1 \, 0 \) \, N \( h' \) = \( 1 \/ 2 \, 1 \/ 2 \)$ where equality holds and $a = 0$ still wins). The parenthetical "\(with the strictness of part 2 when $a prec j$)" attached to a `<` inequality points in the wrong direction.
- #strong[Significance]: Undermines the geometry bound whenever a real decoder applies a repetition penalty (a standard component explicitly cited on p.~8).
- #strong[Required correction]: Restrict Corollary 14 to raw linear-head scores (or additive shift/mask-only processors that preserve differences on $cal(A)$, or incorporate the Lipschitz constant $L_P$ of the score processor), restrict the minimum to ${ j in cal(A) \\ { a } : w_j eq.not w_a }$, and fix the tie-strictness direction.

==== `P1-M3` --- Equation (17) and the Field-Weighted Estimand Collapse Identically via $bb(E) \[ D_f divides f \] = D_f$
<p1-m3-equation-17-and-the-field-weighted-estimand-collapse-identically-via-mathbbed_f-mid-f-d_f>
- #strong[Pointers]: Paper I, p.~15--16 (Sec. 11.2, Prop. 20, Eq. 17).
- #strong[Mathematical defect and referee verification (`referee_checks.py`: `P1_C5`)]:
  - Section 11.2 defines the field-weighted estimand as $Delta_w = sum_f w_f bb(E) \[ D_f divides f \]$ with $w_f = n_f \/ sum_g n_g$, and Eq. (17) bounds $bb(P) (lr(|sum_f w_f \( D_f - bb(E) \[ D_f divides f \] \)|) gt.eq t) lt.eq 2 exp \( - t^2 \/ \( 2 sum_f w_f^2 \) \)$.
  - For deterministic arms on frozen checkpoints $theta$, $D_f$ is a #strong[deterministic function of the family $f$]. Consequently $bb(E) \[ D_f divides f \] = D_f$ almost surely! Thus $Delta_w$ collapses to the sample statistic $hat(Delta)$ itself, and the left-hand side of Eq. (17) is identically $bb(P) \( 0 gt.eq t \) = 0$ for all $t > 0$.
  - Even if corrected from $bb(E) \[ D_f divides f \]$ to the size-conditional expectation $bb(E) \[ D_f divides n_f \]$, two subtleties remain that change interpretation: (a) $Delta_w \( n_1 \, dots.h \, n_m \) = sum_(j = 1)^m w_j bb(E) \[ D_(f_j) divides n_j \]$ is a #strong[sample-dependent random target], not a fixed parameter of $frak(F)$\; and (b) its expectation differs from the population field-weighted ratio $Delta_(upright(p o o l)) = bb(E) \[ n_f D_f \] \/ bb(E) \[ n_f \]$. In our two-stratum verification (`P1_C5`: $n = 1$ with $bb(E) \[ D divides 1 \] = + 1 \/ 2$ and $n = 9$ with $bb(E) \[ D divides 9 \] = - 1 \/ 2$, equal probability $1 \/ 2$), $Delta_(upright(e q)) = 0$, $Delta_(upright(p o o l)) = - 2 \/ 5$, yet for $m = 2$ the random target $Delta_w \( n_1 \, n_2 \) in { + 1 \/ 2 \, - 2 \/ 5 \, - 1 \/ 2 }$ has expectation $- 1 \/ 5 eq.not Delta_(upright(p o o l))$!
- #strong[Significance]: Renders Eq. (17) mathematically vacuous as printed and conflates a random size-conditional target with the population pooled ratio.
- #strong[Required correction]: Replace $bb(E) \[ D_f divides f \]$ with $bb(E) \[ D_(f_j) divides n_(f_j) \]$ (conditioning explicitly on the size vector $\( n_1 \, dots.h \, n_m \)$ under independent $\( f_j \, n_j \)$), explicitly distinguish this size-conditional estimand from the population ratio $Delta_(upright(p o o l)) = bb(E) \[ n_f D_f \] \/ bb(E) \[ n_f \]$, and note that bounding $hat(Delta) - Delta_(upright(p o o l))$ requires bounded $n_f$ and a ratio concentration bound.

==== `P1-M4` --- Incomplete Identifiability in Single-Pass Conventional Training, Depth-Aware Training, Selector Alignment, and Matched Compute
<p1-m4-incomplete-identifiability-in-single-pass-conventional-training-depth-aware-training-selector-alignment-and-matched-compute>
- #strong[Pointers]: Paper I, pp.~12--14 (Sec. 9.1--9.2, Eq. 10--12, Sec. 10.1, Table 3), p.~17 (Sec. 12).
- #strong[Structural and mathematical defects]:
  + #strong[Single-pass sampling vs.~family weighting contradiction (Sec. 9.1, pp.~12--13)]: Eq. (10) omits document-length / $sum_t lambda_t$ normalization (so long documents and larger $lambda$ silently alter effective gradient scale across families and arms). Worse, p.~13 states BOTH "for a minibatch $cal(B)_k$ sampled by family" AND "`One pass` means every training document is visited once, so the number of steps is $S = ceil.l N_(upright(t r)) \/ \| cal(B) \| ceil.r$." When family sizes $\| cal(D)_f \|$ differ, these two procedures are incompatible: visiting every document once in $S$ steps weights families by $\| cal(D)_f \|$ (requiring noisy inverse-size reweighting rather than family sampling), whereas sampling uniformly by family revisits small families and under-visits large ones.
  + #strong[Depth-aware training leaves causal-cache backpropagation and compute unspecified (Sec. 9.2, p.~13; Sec. 12, p.~17)]: Because later positions $t' > t$ attend to $kappa_t^(\( 1 \))$ (which depends on $h_t^(\( 0 \)) = B_L \( a_t \; C_(< t)^L \, t \)$), whenever multiple positions in $P_(upright(t r)) \( D \)$ occur in one document, #strong[Layer $L$ loses sequence-parallel teacher forcing] and forms a serial recurrence chain of length $\| P_(upright(t r)) \( D \) \|$. The paper does not specify whether gradients propagate through $kappa_t^(\( 1 \))$ into earlier $h_t^(\( 0 \))$ (full BPTT through Layer-$L$ cache) or are stopped (`stop_gradient` on $kappa_t^(\( 1 \))$). Those are two distinct optimization algorithms with different gradients, memory, and stability; moreover, pricing depth-aware training as merely "$+ \| P_(upright(t r)) \|$ final-block passes" understates wall-clock/memory overhead under serial cache unrolling. In addition, Sec. 9.2 defines $P_(upright(t r)) \( D \)$ as "all value tokens of numeric fields" (omitting the closing delimiter `</td>`), whereas Sec. 4.5 (p.~7) and Sec. 14 (p.~18) include the closing delimiter at inference --- an internal train--test mismatch.
  + #strong[Selector-arm confounding in Table 3 (pp.~13--14)]: $theta_S$ is selected on validation using the stock arm ($r = 0$), whereas $theta_D$ is selected using the repeat arm ($r = 1$). Consequently, $Delta_(upright(o b j)) = mu \( theta_D \, 0 \) - mu \( theta_S \, 0 \)$ confounds the training objective with selector-arm alignment (evaluating $theta_D$ off-selector while evaluating $theta_S$ on-selector). Similarly, Table 3 omits the depth-aware interaction contrast $I_D = Delta_(upright(r e p)) \( theta_D \) - Delta_(upright(r e p)) \( theta_S \)$, does not match inference compute in $Delta_(upright(r e c i p e)) = mu \( theta_D \, 1 \) - mu \( theta_S \, 0 \)$, and under compute matching (M2) confounds extra steps with a changed cosine-decay horizon and multi-pass data repetition. Finally, Sec. 10.1 mentions $R$ training seeds as a random factor, yet Sec. 11 provides zero cross-classified (seed $times$ family) uncertainty quantification.
- #strong[Significance]: Directly affects whether the $3 times 3$ design identifies the claimed training, objective, and interaction contrasts cleanly.
- #strong[Required correction]: Resolve the family-sampling vs.~single-pass definition and normalize Eq. (10); specify exact gradient flow (`BPTT` vs.~`stop_gradient`) and delimiter inclusion in $P_(upright(t r)) \( D \)$\; either match selector arms for off-deployment contrasts or explicitly disclose selector-arm confounding in Table 3 (and add $I_D$); separate training-compute matching from epoch repetition/schedule change; and state explicitly that Sec. 11 intervals are conditional on fixed checkpoints (or supply the multi-seed interval).

==== `P1-M5` --- Theorem 9 Rollback/Branch-Order Gaps, Theorem 10 Incomplete Determinism & Routing Scope, and Lemma 8 Omissions
<p1-m5-theorem-9-rollbackbranch-order-gaps-theorem-10-incomplete-determinism-routing-scope-and-lemma-8-omissions>
- #strong[Pointers]: Paper I, pp.~5--7 (Sec. 3.2, Def. 6--7, Lem. 8, Thm. 9--10, Cor. 11), p.~14 (Sec. 10.2), p.~18 (Sec. 14).
- #strong[Mathematical defects]:
  + #strong[Theorem 9 (p.~6)]: Under (P3), when both the selected branch and the stock branch are invalid, the arm performs `"else mark the field failed"` without committing any token. Conclusions (a) ("every cache holds exactly $t$ entries") and (b) ("guard state equals $G \( g_t \, y_t \)$") are #strong[false] in that failure branch, which the proof omits. Moreover, for the repeat arm ($K = 1 \, R = 2$), the second call depends sequentially on $h^(\( 0 \))$ from the first call; hence (P1)'s disjoint-branch condition and conclusion (c) ("not on the order in which the branches were evaluated") conflate independent candidate branches (e.g., Duplicate $b in { 0 \, 1 }$) with sequential physical calls inside Repeat. Evaluating Stock and Repeat as two disjoint branches under (P1) would cost $R = 3$ physical calls, breaking the $R = 2$ compute parity claimed in Definition 7 and Section 4.5.
  + #strong[Theorem 10 (p.~7)]: Assumption (D1) assumes determinism #strong[only] of $B_L$, omitting determinism of the vision encoder/prefill ($sigma_1$), blocks $1 \, dots.h \, L - 1$, normalization $N$, linear head $W$, score processors, and guard transition $G$ --- all of which execute at every step (and non-determinism in earlier layers/prefill is a documented phenomenon in the repository's own WP-0023/WP-0025 history). Furthermore, Theorem 10 is proved only for a fixed predeclared set $P$, whereas Section 10.2 and Section 14 apply stock--duplicate parity to state-dependent routing rules $rho \( sigma_t \)$ (and randomized budget-matched rules with probability $q$, which also require per-position RNG isolation).
  + #strong[Lemma 8 (p.~6)]: Stated as an "if and only if" condition, yet omits cross-attention encoder states (present in TrOCR, cited as the paradigm in Sec. 1.1), causal/sliding-window attention mask length $t$, and sparse/DASH routing index caches (present in the motivating Baidu Unlimited-OCR-2 architecture inspected in `docs/research/WP​-0041/source.jso​n`, where `dash_router = entmax_topk_perl​ayer` maintains layer-level routing/index cache entries beyond $2 times H times d_h$ K/V tensors).
- #strong[Significance]: Weakens the core systems/formal-semantics guarantees (atomic commit, content-neutral duplicate, architectural well-definedness).
- #strong[Required correction]: Restrict Theorem 9(a)--(c) to non-halted commits (stating explicitly that on double-invalidity decoding halts with $sigma_t$ intact) and distinguish sequential physical calls inside Repeat from disjoint candidate branches (explaining how rollback reuses call 0's $\( h^(\( 0 \)) \, kappa^(\( 0 \)) \)$ to maintain $R = 2$). Expand (D1) in Theorem 10 to full step/prefill determinism and extend the induction explicitly to deterministic state-dependent routing $rho \( sigma_t \, s^(\( 0 \)) \)$ (and isolated per-position RNG for random $q$). Tighten Lemma 8 to include read-only encoder/cross-attention inputs, mask length $t$, and any layer-$L$ sparse/routing cache state.

==== `P1-M6` --- Statistical & Decision-Rule Errors: Holm Confidence Fallacy, $> 100 times$ Sample-Size Understatement in (D2), Sign-Test Mean Reversal, and False-Falsification Overstatement
<p1-m6-statistical-decision-rule-errors-holm-confidence-fallacy-100times-sample-size-understatement-in-d2-sign-test-mean-reversal-and-false-falsification-overstatement>
- #strong[Pointers]: Paper I, p.~4 (Sec. 2.3), p.~13 (Eq. 13), p.~16--19 (Sec. 11.3, 11.5, 12, 14).
- #strong[Mathematical defects and referee calculations (`referee_checks.py`: `P1_C4`)]:
  + #strong[Holm confidence-bound fallacy (Sec. 11.3 p.~16, Sec. 12 D1 p.~17)]: Holm's step-down procedure (Holm 1979) controls FWER for #emph[hypothesis tests], NOT simultaneous shifted lower confidence bounds across arbitrary parameter values (replacing Bonferroni interval half-widths with Holm step-down widths breaks simultaneous coverage unless inverted solely at the null boundary $delta_min$ for testing $H_(0 \, j) : Delta_j lt.eq delta_min$).
  + #strong[$> 100 times$ sample-size understatement for Decision Rule (D2) (p.~17)]: Line 460 claims that the hypothetical thresholds (D1: $delta_min = 0.02$\; D2: $kappa_max = 0.001$) `"require tens of thousands of families under (16)"`. In fact, certifying an upper Hoeffding bound $lt.eq 0.001$ on critical-rate change in $\[ - 1 \, 1 \]$ even at zero observed harm requires #strong[$m = 5 \, 991 \, 465$ families (one-sided $alpha = 0.05$)] or #strong[$m = 7 \, 377 \, 759$ families (two-sided $alpha = 0.05$)] --- roughly #strong[6--7.4 million families], over two orders of magnitude larger than "tens of thousands"! (Two-sided half-width $0.02$ for D1 alone requires $m = 18 \, 445$.)
  + #strong[False-falsification overstatement in Section 14 (p.~19)]: `"R <= G falsifies a frozen-checkpoint benefit for this population and rule"` contradicts (F2) on p.~17 (which requires upper confidence bound $< delta_min$ or statistically significant excess of regressions) and confuses a noisy sample point estimate with refutation. Under Paper I's own planning scenario ($m = 100 \, d = 0.10$), a genuinely helpful treatment with:
    - $rho = 0.60$ ($Delta = + 0.020$, equal to the paper's own illustrative $delta_min$!) yields $R lt.eq G$ with probability #strong[$31.73 %$]\;
    - $rho = 0.65$ ($Delta = + 0.030$) yields $R lt.eq G$ with probability #strong[$21.22 %$]\;
    - $rho = 0.70$ ($Delta = + 0.040$) yields $R lt.eq G$ with probability #strong[$12.91 %$]\;
    - even $rho = 0.80$ ($Delta = + 0.060$, 4:1 recoveries) yields $R lt.eq G$ with probability #strong[$3.31 %$].
  + #strong[Sign test vs.~equal-family mean reversal for $n_f > 1$ (Sec. 11.3, p.~16)]: When $n_f > 1$, the sign test tests whether the #emph[median] discordant family is positive ($bb(P) \( D_f > 0 divides D_f eq.not 0 \) > 1 \/ 2$), NOT whether $Delta_(upright(e q)) = bb(E) \[ D_f \] > 0$. In `P1_C4` ($n_f = 10$, 75% of discordant families have $D_f = + 1 \/ 10$ and 25% have $D_f = - 4 \/ 5$), the true mean is #strong[strictly negative] ($Delta_(upright(e q)) divides upright("disc.") = - 1 \/ 8 < 0$), yet at $D = 20$ discordant families the one-sided $alpha = 0.05$ sign test rejects $H_0$ in the "positive" direction with probability #strong[$61.72 %$]! (In Section 14, $n_f = 1$ avoids this because $D_f in { - 1 \, 0 \, + 1 }$, but Section 11.3 states the sign test for general $n_f$ without this restriction.)
  + #strong[Post-selection range mismatch (Sec. 11.5 p.~17 & Sec. 9.1 p.~13)]: Eq. (13) applies to validation rates in $\[ 0 \, 1 \]$ (range $1$, $t = 0.1224$ for $M = 10 \, n_v = 200$, valid only for equal-family weights; unequal weights replace $n_v$ with $n_(v \, upright(e f f))$). Section 11.5 cites Eq. (13) for post-selection on test outcomes without noting that paired differences $D_f in \[ - 1 \, 1 \]$ have range $2$, #strong[doubling] the optimism bound to $t = 0.2448$ (and requiring $4 times$ the families).
- #strong[Significance]: Directly governs experimental power, stopping decisions, and sample-size feasibility.
- #strong[Required correction]: Separate Holm hypothesis testing of $H_(0 \, j) : Delta_j lt.eq delta_min$ from simultaneous confidence intervals; correct the (D2) sample-size statement to millions (or motivate variance-adaptive/Bernstein bounds); align Section 14's stopping language with (F2) (observing $R lt.eq G$ gives #emph[no positive evidence] and fails to justify the factorial, rather than "falsifying" $Delta > 0$); restrict Section 11.3's directional sign-test equivalence to $n_f = 1$ (or symmetric/median estimands); and specify range-2 scaling for test post-selection on $D_f$.

=== 3.3 Minor Issues, New Boundary Probes, and Provenance Notes (Paper I)
<minor-issues-new-boundary-probes-and-provenance-notes-paper-i>
- #strong[`P1-m1` (New toy-decoder probes: downstream multi-field spillover & $kappa^(\( 0 \))$-commit variant, Sec. 4.1 p.~6, Sec. 7 p.~10, Sec. 11.5 p.~16--17)]:
  - Section 11.5 argues in prose that $bb(E) \[ D divides not S \] = 0$ fails under autoregressive cache drift, without demonstrating it. Extending Paper I's own toy decoder to a 2-field document (`P1_C3`, evidence $\[ \( 2 \, - 2 \) \, \( 1 \, 0 \) \, \( - 4 \, - 4 \) \; \( 1 \, 1 \) \, \( 1 \, 0 \) \, \( - 4 \, - 4 \) \]$, $e \( upright("\"|\"") \) = \( 0 \, 0 \)$, repeat only at step 1 inside Field 1), BOTH stock and repeat emit exact `"17|"` for Field 1 with strict positive margins, while Field 2 (outside $S$, no repeat applied, label `"17"`) is exact `"17|"` under stock (margins `1/10, 2/3, 76/7`) but flips to wrong `"71|"` under repeat (margins `3/10, 1/6, 171/14`). Thus $D divides S = 0$ while $D divides not S = - 1$.
  - Evaluating the $kappa^(\( 0 \))$-commit variant noted on p.~6 (`P1_C3`) on Documents A, B, C eliminates Doc A's recovery (`11`) and Doc B's regression (`71`) while #strong[preserving Doc C's critical wrong posting] (`71`, margins `15/4, 10/3, 21/2`); across the 2,401-document grid, $kappa^(\( 1 \))$-commit vs.~$kappa^(\( 0 \))$-commit disagree on #strong[212] documents (`stock` vs.~$kappa^(\( 1 \))$: 517; `stock` vs.~$kappa^(\( 0 \))$: 343). Including or referencing this sensitivity strengthens the claim that cache-commit policy is a substantive treatment choice.
- #strong[`P1-m2` (Project-record provenance inaccuracies, Rem. 15 p.~8, Sec. 13 p.~18, `README.md` line 91)]:
  - The five F07 processed-score margins (`10.875, 15.1875, 13.5625, 15.375, 13.875`) came from #strong[WP-0043] (stock-observer verification, 2026-11-27, `docs/coordinatio​n/WP-0043/dispos​ition.json`), NOT WP-0041 (one-field feasibility, 2026-11-26, which had 0 native score rows) as `README.md` line 91 states. Moreover, WP-0043's strict runtime/capture qualification returned verdict #strong[`M`] (`0/1` qualified public pairs, `0/5` qualified capture rows due to the Windows venv `sys.orig_argv[0]` redirector mismatch), while accepting only the observed public/score-byte comparisons; Remark 15 and Section 13 should note this qualification boundary accurately.
  - Section 13 (p.~18) writes `"Elsewhere, a mapping change moved pooled field matches from 42/92 to 69/92..."`. In `docs/agent-repor​ts/eld-coordinat​or/WP-0011/007_.​..`, `42/92 -> 69/92` (`0.50 -> 0.75` equal-family) is the #strong[same] 3-family, 12-document study (4 variants $times$ 23 fields = 92) that includes the `0/23` unfamiliar-wording variant, comparing two already-frozen mappers (`B0` vs.~existing `mapping-v1`), not a separate study `"Elsewhere"`.
- #strong[`P1-m3` (Code-manuscript discrepancies & provenance SHA)]:
  - In `finite-checks.py` (lines 101, 123--128), `dup` commits branch `b=0` (`h0`, computed on live `cache`) after asserting `h_dup == h0`, whereas Definition 7 (p.~6) and Section 14 Step 1 (p.~18) explicitly require private copies for both branches and committing branch $b^(*) = 1$. Also, `finite-checks.py` line 5 uses a slightly mismatched title ("Autoregressive Field Reading" vs.~"Autoregressive Reading of Printed Fields").
  - The Closing Note (p.~19) abbreviates the repository SHA to 8 characters (`b592da6f`); providing the full 40-character SHA (and distinguishing parent base `ab87698f...` from reservation `b592da6f...`) matches project reporting norms.
- #strong[`P1-m4` (Symbol collisions, layout polish, and bibliography verification)]:
  - Reuse of symbols across sections: $nu$ (string normalization in Def. 2 vs.~AdamW second moment $nu_k$ in Eq. 11--12), $mu$ (AdamW first moment $mu_k$ in Eq. 11--12 vs.~population rate $mu \( theta \, r \)$ in Sec. 10), $epsilon.alt$ (RMSNorm constant p.~5 vs.~score perturbation bound Thm. 12 vs.~AdamW constant Eq. 12), and $lambda$ (field token weight Eq. 10 vs.~weight decay $lambda_(upright(w d))$ Eq. 12 vs.~utility weights $lambda_X \, lambda_L$ p.~17).
  - Unverified bibliographic metadata (honestly disclosed in `README.md`): verify DOIs (`10.52202/085713-​1380`, `10.1609/aaai.v37​i11.26538`, etc.) against primary sources before final edition; remove unused `vaswani2017` from `refs.bib` if uncited. Page breaks split Definition 7 (pp.~5--6), Theorem 9 (pp.~6--7), and Proposition 20 (pp.~15--16) awkwardly; tightening spacing is advisable.

#horizontalrule

== 4. Detailed Referee Report --- Paper II
<detailed-referee-report-paper-ii>
#strong[Title]: #emph[Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops] \
#strong[Verdict]: #strong[Major Revision]

=== 4.1 Strengths
<strengths-1>
- Principled separation of #emph[printed truth] from #emph[arithmetic consistency], formalized cleanly in Proposition 3 (no silent correction, p.~3) and concretized in the 58-total invoice (authentic printed mistake $H_4$, row misbinding $H_5$, out-of-support catch-all $H_tack.t$).
- Clear filtration framing distinguishing the archived image $X$ from selector knowledge $cal(G)_t$, explicit zero-likelihood refutation (Proposition 6, p.~5), and a clean worked demonstration of same-source smudge dependence vs.~naive conditional independence (Table 3, p.~8) and support failure without an alarm (Example 16, p.~10).
- Every rational figure in Section 6, Table 3, Example 15, Example 16, and Table 4 reproduces independently in exact rational arithmetic (conditional on the unstated single-crop-per-cell rule discussed in `P2-M1`).
- Zero unresolved Typst cross-references (55 references, 0 missing) and honest disclosure of unmeasured empirical quantities.

=== 4.2 Major Issues (Paper II)
<major-issues-paper-ii>
==== `P2-M1` --- Unstated No-Repeat-Cell Constraint in Theorem 8 and Example 13 Flips Both the Optimal Policy and Bellman Values
<p2-m1-unstated-no-repeat-cell-constraint-in-theorem-8-and-example-13-flips-both-the-optimal-policy-and-bellman-values>
- #strong[Pointers]: Paper II, p.~6 (Thm. 8, Eq. 6, final paragraph of Sec. 5), pp.~7--8 (Sec. 6.3, Ex. 13), `finite-checks.py` lines 488--490.
- #strong[Mathematical defect and referee recalculation (`referee_checks.py`: `P2_C1`)]:
  - Theorem 8 (Eq. 6) minimizes over bare $min_a$ without an available-action set $cal(A) \( eta \)$ (and without the empty-set convention $min nothing = + oo$ when $b$ exceeds the number of uncropped cells). Section 6.3 defines a stationary $q = 9 \/ 10$ kernel (`Now let each crop return the printed value with probability q = 9/10...`) without ever stating either (i) that each cell may be cropped at most once, or (ii) that the crop reader is deterministic on a fixed cell crop so a second crop of the same cell returns $O_2 = O_1$ with probability $1$.
  - Yet `finite-checks.py` (line 489) silently filters `if cell in taken: continue`!
  - #strong[Decision-changing recalculation (`P2_C1`)]: Removing the unstated `cell not in taken` filter under Section 6.3's literal $q = 9 \/ 10$ kernel changes #strong[both] the optimal policy and the optimal values:
    - Budget $b = 2$: optimal first acquisition #strong[flips from `i2` (`1609/500 = 3.218`) to `i1`] (cropping `i1` twice, value #strong[`59/20 = 2.950`])!
    - Budget $b = 3$: optimal value drops from #strong[`57533/20000` (`2.8767`)] to #strong[`387131/160000` (`2.4196`)] (cropping `i2`, then `i1` after `"23"` or repeating `i2` after `"25"`).
  - Additionally, the last sentence of Section 5 (p.~6: `"for same-source readings the state must include the latent pixel state, or the kernel's history dependence is lost"`) is imprecise: in Theorem 8, the state $\( pi \, eta \)$ #strong[already includes the full history $eta$], which suffices to evaluate $kappa_a \( o divides h \, eta \) = bb(P) \( O_t = o divides H = h \, A_t = a \, eta \)$ by integrating out the latent pixel state $Z$. Our independent check (`P2_C1`) verifies that sequential Bayes updates with $kappa \( 16 divides 18 \, nothing \) = 2 \/ 5$ and $kappa \( 16 divides 18 \, \( 16 \, dots.h \) \) = 4 \/ 5$ reproduce Table 3 (`6/41, 24/199, 96/971`) identically. Augmenting the #emph[hypothesis space] $cal(H) mapsto cal(H) times cal(Z)$ is what renders the kernel history-independent so $pi$ alone becomes a Markov sufficient statistic.
- #strong[Significance]: An unstated assumption directly alters Example 13's claimed optimal first action and every multi-step Bellman value.
- #strong[Required correction]: Introduce an explicit history-dependent available-action set $cal(A) \( eta \)$ (with $min nothing = + oo$) in Theorem 8; state explicitly in Section 6.3 that each cell is cropped at most once (justified by deterministic single-crop reading per cell, Proposition 4(a)), and clarify the distinction between carrying $eta$ vs.~augmenting $cal(H)$ with latent pixel state $Z$.

==== `P2-M2` --- Theorem 14 Does Not Bound Sequential Bellman Regret, Contradicts Its Own Notation for $P_G \, Q_G$, and Omits Stopping-Time & Support Conditions
<p2-m2-theorem-14-does-not-bound-sequential-bellman-regret-contradicts-its-own-notation-for-p_g-q_g-and-omits-stopping-time-support-conditions>
- #strong[Pointers]: Paper II, p.~1 (Abstract), p.~9 (Thm. 14, proof, and "Out of support" paragraph), p.~13 (F1).
- #strong[Mathematical defects and referee counterexample (`referee_checks.py`: `P2_C2`)]:
  + #strong[Critical gap: terminal regret vs.~sequential Bellman regret]: Theorem 14 Part 4 assumes both $P$ and $Q$ share the #strong[same fixed acquisition policy], bounding only the #emph[terminal posting regret] $bb(E)_P \[ rho_P \( a_Q \( G \) \) - rho_P \( a_P \( G \) \) \]$. It does #strong[not] bound the total sequential Bellman regret $V_P \( pi_Q^(*) \) - V_P \( pi_P^(*) \)$ when the $Q$-Bellman policy $pi_Q^(*)$ chooses suboptimal crops or stops at the wrong time!
    - #emph[Zero-KL / large-regret counterexample (`P2_C2`)]: On Paper II's own 58-total invoice ($pi_0$, $L_W = 20 \, L_A = 1 \, c = 1 \/ 10$), suppose true $P$ is exact ($q_P = 1$) while misspecified $Q$ underestimates crop quality ($q_Q = 1 \/ 2$, uninformative). Then $pi_Q^(*)$ #strong[stops immediately at $t = 0$] ($tau = 0$, empty history $G = nothing$). Along $pi_Q^(*)$'s realized history, $upright(K L) \( P_(H \, G) parallel Q_(H \, G) \) = 0$, so Theorem 14 Parts 3--4 certify #strong[zero regret]. Yet the true sequential Bellman regret $V_P \( pi_Q^(*) \) - V_P \( pi_P^(*) \)$ is #strong[$9 \/ 5 = 1.80$] ($b = 1$), #strong[$293 \/ 100 = 2.93$] ($b = 2$), and #strong[$707 \/ 200 = 3.535$] ($b = 3$) review units per invoice!
    - #emph[Converse (overconfident $Q$)]: If $Q$ assumes $q_Q = 1$ while true $P$ has $q_P = 1 \/ 2$, at $b = 1$ $pi_Q^(*)$ pays acquisition cost $1 \/ 10$ to crop `i1` and trusts the coin flip as exact, incurring true expected loss $88 \/ 5 = 17.6$ vs.~optimal stop loss $4$ --- a sequential regret of #strong[$68 \/ 5 = 13.6$] review units (composed of wasted acquisition cost plus catastrophic wrong postings).
  + #strong[Internal notational contradiction inside Theorem 14 (p.~9)]: The theorem statement defines $P_g \, Q_g$ as #strong[posteriors over $H$ given $g$], and writes $bb(E)_P \[ upright(K L) \( P_G parallel Q_G \) \]$ in Part 3. Three lines later, the proof writes $upright(K L) \( P_(H \, G) parallel Q_(H \, G) \) = upright(K L) \( P_G parallel Q_G \) + bb(E)_P \[ upright(K L) \( P_(H \| G) parallel Q_(H \| G) \) \]$, suddenly using the exact same symbols $P_G \, Q_G$ for the #strong[marginal laws of $G$]!
  + #strong[Stopping-time, action-conditioning, zero-likelihood, and multi-field scaling omissions]:
    - Part 4 writes $sum_t bb(E)_P \[ upright(K L) \( P \( O_t divides H \, eta_(t - 1) \) parallel Q \( O_t divides H \, eta_(t - 1) \) \) \]$ without the random stopping indicator $bb(1) \[ tau gt.eq t \]$ (for adaptive $tau lt.eq b$) and without conditioning on $A_t$ (required if the policy can randomize).
    - Parts 1--2 fix a history $g$ without requiring $Q \( G = g \) > 0$ (otherwise $Q_g$ is undefined). The "Out of support" paragraph (p.~9) asserts `"Part 2 still holds"` when $i_2 = 28$ under a model lacking $H_tack.t$, which holds only on events with $Q \( G = g \) > 0$ (like the constrained reader of Ex. 16) after embedding $Q_g$ on the enlarged hypothesis space, and fails if an unconstrained reader emits `"28"` with $Q \( O = upright("\"28\"") \) = 0$ (where Prop. 6's abstain fallback governs instead).
    - For multi-field terminal decisions $S \( pi \) = sum_(j in J) S_j \( pi \)$, the joint loss range is $R = \| J \| L_W$ ($80$ on the 4-cell invoice, not $20$ as in single-field Ex. 15).
    - \(Note: we independently verified that the constant $2 R$ in Part 2 #emph[is] sharp in general at $P_g = \( 1 \, 0 \) \, Q_g = \( 1 \/ 2 \, 1 \/ 2 \)$, $upright(T V) = 1 \/ 2$, regret $= 20 = 2 R dot.op upright(T V)$.)
- #strong[Significance]: Overstates what Theorem 14 protects against when kernels are misspecified in an adaptive Bellman loop, and introduces an internal symbol contradiction in the proof.
- #strong[Required correction]: Explicitly scope Theorem 14 to #emph[fixed-policy terminal posting regret] and state clearly that sequential policy-selection regret $V_P \( pi_Q^(*) \) - V_P \( pi_P^(*) \)$ is #strong[not] controlled by $upright(K L) \( P_(H \, G) parallel Q_(H \, G) \)$ along $pi_Q^(*)$ (or derive a separate uniform-over-policies / Bellman value-perturbation bound); disambiguate $P_(H \| G)$ vs.~$P_G$\; add $bb(1) \[ tau gt.eq t \]$ and $A_t$ in Part 4; add $Q \( G = g \) > 0$ in Parts 1--2; and clarify multi-field $\| J \| L_W$ scaling.

==== `P2-M3` --- Experimental Design Flaws: Algebraically Redundant Interaction Contrast in Table 5, Fixed-Pixel Reader Confounding, Off-Policy Hybrid Kernel Ambiguity in Eq. (8), Validation Double-Dipping, and Eq. (9) Contradiction
<p2-m3-experimental-design-flaws-algebraically-redundant-interaction-contrast-in-table-5-fixed-pixel-reader-confounding-off-policy-hybrid-kernel-ambiguity-in-eq.-8-validation-double-dipping-and-eq.-9-contradiction>
- #strong[Pointers]: Paper II, pp.~10--12 (Sec. 8.1--8.2, Sec. 9.1--9.3, Table 5, Eq. 8, Table 6, Eq. 9), p.~14 (Sec. 12).
- #strong[Mathematical and design defects (`referee_checks.py`: `P2_C5`)]:
  + #strong[Table 5 Row 3 (`Interaction`) is algebraically identical to Row 1 (`Reader`)]: Table 5 (p.~11) defines `Selection` as $Delta_(upright(s e l)) \( r \) = mu \( pi_(upright(f i x)) \, r \) - mu \( pi_nothing \)$ and `Interaction` as $Delta_(upright(s e l)) \( r_A \) - Delta_(upright(s e l)) \( r_S \)$. Because $mu \( pi_nothing \)$ takes no crops and does not depend on $r$, it cancels identically: $ Delta_(upright(s e l)) \( r_A \) - Delta_(upright(s e l)) \( r_S \) equiv mu \( pi_(upright(f i x)) \, r_A \) - mu \( pi_(upright(f i x)) \, r_S \) equiv upright("Row 1 (‘Reader‘)") . $ The genuine policy-by-reader interaction is $\[ mu \( pi_(upright(a d)) \, r_A \) - mu \( pi_(upright(f i x)) \, r_A \) \] - \[ mu \( pi_(upright(a d)) \, r_S \) - mu \( pi_(upright(f i x)) \, r_S \) \]$ (whether the stronger reader changes the value of #emph[adaptivity]).
  + #strong[Fixed authentic pixels vs.~stronger one-shot reader confounding (Sec. 8.1--8.2 vs.~Prop. 4(c))]: $r_A$ is post-trained after $r_S$ with extra parameters $psi$, extra training compute, and $K times$ test-time compute, yet Table 5 compares $r_A$ only to $r_S$ without a compute-/capacity-matched stronger one-shot baseline $r_S^(+)$ (e.g., deeper/wider one-shot reader or $K$-fold one-shot ensemble on the identical crop bytes $z$). Moreover, the paper never connects Section 8.2 back to its own #strong[Proposition 4(c)] (Blackwell's theorem): because both $r_S \( z \)$ and $r_A \( z \)$ are functions of the #strong[identical fixed pixels $z$], $r_A$ adds zero pixel information and can never beat the Bayes-optimal one-shot reader $r^(*) \( z \)$ --- any gain on identical pixels can only reflect approximation/optimization suboptimality of $r_S$.
  + #strong[Off-policy hybrid identification ambiguity in Eq. (8) (p.~12)]: Decomposing $mu \( pi_(upright(a d)) \, r_A \) - mu \( pi_(upright(a d)) \, r_S \) = \[ mu_A \( cal(P)_S \) - mu_S \( cal(P)_S \) \] + \[ mu_A \( cal(P)_A \) - mu_A \( cal(P)_S \) \]$ ignores the symmetric Oaxaca--Blinder decomposition (which differs by the path-by-reader interaction) AND leaves unspecified which observation kernel drives Bayes posting in the hybrid $mu_A \( cal(P)_S \)$. Because $cal(P)_S$ was chosen adaptively from $r_S$'s readings on pixels $Z$, $r_A$'s readings on those same pixels are conditionally dependent on $r_S$'s selection event given $H$\; therefore $r_A$'s kernel $kappa_A$ (calibrated under $pi_(upright(f i x))$ or $cal(P)_A$) is #strong[miscalibrated] for $mu_A \( cal(P)_S \)$!
  + #strong[Validation split reuse in Table 6 (p.~12)]: Validation families are used first to select checkpoints of $r_S$ and $r_A$ (creating selection optimism bounded on p.~10), and then reused to select the posting gate, cost conversion, budget, and matched-cost level for $pi_(upright(f i x))$ vs.~$pi_(upright(a d))$, contaminating policy tuning with overfitted reader accuracy.
  + #strong[Eq. (9) contradiction with $pi_(upright(f i x))$ (p.~12 vs.~pp.~11, 14)]: Section 9.3 asserts `"Crop policies leave untriggered documents untouched (the page reading is fixed), so the second term [P(no trigger) E[D | no trigger]] is zero here."` That directly contradicts the paper's own $pi_(upright(f i x))$ (p.~11 & p.~14 Stage 1: `"every cell in a violated relation, plus one randomly chosen control cell per document"`), which crops untriggered documents (`P2_C5` gives a concrete example moving $Delta$ from `3/50` to `2/25`)! Eq. (9) also mixes document-level trigger probability with Section 10's family-level estimand $bb(E) \[ D_f \]$.
- #strong[Significance]: Directly compromises identifiability of the claimed reader, interaction, and adaptive contrasts.
- #strong[Required correction]: Replace Table 5 Row 3 with the genuine adaptivity-by-reader interaction; add a compute-/capacity-matched stronger one-shot comparator $r_S^(+)$ (and state the Blackwell ceiling on fixed pixels $z$); specify the hybrid posting kernel and symmetric path decomposition in Eq. (8); split checkpoint selection from policy hyperparameter tuning (or bound the joint selection bias); and restrict $bb(E) \[ D divides upright("no trigger") \] = 0$ in Eq. (9) to strictly trigger-gated policies with zero crops on untriggered documents.

==== `P2-M4` --- Mechanism Inconsistency in Section 6 and the Row-Misbinding Box-Anchor Trap
<p2-m4-mechanism-inconsistency-in-section-6-and-the-row-misbinding-box-anchor-trap>
- #strong[Pointers]: Paper II, p.~3 (Sec. 2.2), pp.~7--8 (Table 2, Sec. 6.3, Ex. 12), `finite-checks.py` lines 438--444.
- #strong[Mathematical defect and referee counterexample (`referee_checks.py`: `P2_C3`)]:
  - Section 2.2 (p.~3) rightly emphasizes that hypotheses carry #emph[mechanisms] because a column/row misbinding and a glyph confusion predicting the same printed value induce different crop kernels. Yet Section 6.3 (`kern(h, cell, q)`) ignores mechanism completely, assigning $H_5$ (row-3 misbinding: `17` was the quantity column, clean amount is `19`) the exact same $1 \/ 10$ glyph-confusion error rate as a degraded digit.
  - Worse, Section 6 never models the critical operational failure of row/column misbinding: what if the crop box $Gamma_(i_3)$ is anchored to the page reader's #strong[misbound] bounding box (the quantity cell showing clean `"17"`) rather than a geometry-corrected amount column?
  - #emph[Exact counterexample (`P2_C3`)]: Suppose under $H_5$, $Gamma_(i_3)$ re-crops the misbound quantity box and therefore reads `"17"` with probability $9 \/ 10$ (and `"19"` with probability $1 \/ 10$), while the model $Q$ uses Section 6.3's value-only kernel (`"19"` with prob $9 \/ 10$ under $H_5$). When the crop returns `"17"` (which occurs with true probability $9 \/ 10$ overall and $9 \/ 10$ given $H_5$), model $Q$ computes $pi_Q \( i_3 = 17 \) = 81 \/ 82 > 19 \/ 20$ and #strong[confidently posts wrong value `"17"`]! Yet the true posterior is $pi_P \( i_3 = 17 divides O_(i_3) = 17 \) = 9 \/ 10 < 19 \/ 20$, under which #strong[abstaining] is Bayes optimal (true posting risk $= 2$, regret $= 1$ review unit, critical wrong-posting rate $= 9 \/ 10$ given $H_5$ and $9 \/ 100$ overall on cell $i_3$)!
- #strong[Significance]: Exposes an assumption that silently converts a high-confidence crop verification into a 90% critical wrong posting whenever box localization shares the initial binding error.
- #strong[Required correction]: Explicitly state the box-localization independence premise required for a crop of $i_3$ to distinguish $H_5$ (e.g., cropping a wider row context or table-grid column geometry independent of the misbound token box), and make Section 6.3's kernel reflect mechanism (or explicitly acknowledge that Section 6.3 simplifies to a value-only kernel and note the box-anchor failure mode).

==== `P2-M5` --- Missing Independence & Adaptive-Stopping Hypotheses in Proposition 4(c), Non-Unique Argmax in Proposition 7(a), and Edge Cases in Theorem 18
<p2-m5-missing-independence-adaptive-stopping-hypotheses-in-proposition-4c-non-unique-argmax-in-proposition-7a-and-edge-cases-in-theorem-18>
- #strong[Pointers]: Paper II, pp.~3--6 (Sec. 3.1, Prop. 4, Eq. 4, Prop. 7), pp.~10--11 (Thm. 18, Table 4).
- #strong[Mathematical defects (`referee_checks.py`: `P2_C5`)]:
  + #strong[Proposition 4(c) (p.~4)]: Section 3.1 defines $O = r_a \( Gamma_a \( X \) \, xi \)$ without ever stating that reader randomness $xi$ is conditionally independent of $H$ given $X$ (or $\( xi_1 \, dots.h \, xi_t \) perp perp \( H \, X \)$), yet the proof invokes "independent reader randomness". Moreover, proving that no #emph[adaptive] policy beats observing $X$ requires: (i) proving by induction that $H - X - cal(G)_tau$ is a Markov chain for any $cal(G)_t$-stopping time $tau lt.eq b$, and (ii) explicitly invoking $c \( a divides eta \) gt.eq 0$ (since observing $X$ incurs zero acquisition cost). Proposition 4(a) should also note that losses depend only on $\( a \, h \)$ and are integrable.
  + #strong[Proposition 7(a) (p.~5)]: Eq. (4) requires only $0 < L_A < L_W$, yet Proposition 7 defines $hat(v)_j = arg max_(v eq.not tack.t) pi \( v_j = v \)$ with no tie-breaking rule between tied postable values! Whenever $L_A gt.eq L_W \/ 2$ (e.g.~$L_A = 12 \, L_W = 20$ with $pi \( 16 \) = pi \( 18 \) = 1 \/ 2$, `P2_C5`), posting risk is $10 < 12 = L_A$ so posting beats abstention while $arg max$ has two maximizers. Uniqueness of $hat(v)_j$ is guaranteed automatically if and only if $L_A lt.eq L_W \/ 2$ (so posting requires posterior $> 1 \/ 2$).
  + #strong[Theorem 18 (p.~10) & Table 4 (p.~11)]: Banach's fixed-point theorem requires $\( cal(S) \, d \)$ to be #strong[nonempty] as well as complete; $k_0 = min { k : alpha^k d \( s_0 \, s^(*) \) < r }$ should specify $k in bb(N)_0$ with $0^0 := 1$ at $alpha = 0$. In Table 4, $alpha = - 1$ is used as a signed scalar coefficient despite Theorem 18 defining $alpha in \[ 0 \, 1 \)$ as a contraction constant (and Sections 8.1/10 using $alpha = 0.05$).
- #strong[Significance]: Leaves formal gaps in three of the paper's named propositions/theorems.
- #strong[Required correction]: State $\( xi_t \) perp perp \( H \, X \)$ and $c gt.eq 0$ and complete the stopping-time Markov-chain argument in Proposition 4(c); either add $L_A lt.eq L_W \/ 2$ or specify deterministic tie-breaking among postable values in Proposition 7(a); and add nonemptiness, $k in bb(N)_0$ ($0^0 = 1$), and a distinct scalar symbol (e.g.~$beta$ or $lambda$) in Table 4.

==== `P2-M6` --- Calibration Check (F1) Blind Spot & Missing Two-Sample Uncertainty, Sign-Test Reversal in Stage 1, and Statistical Overstatements
<p2-m6-calibration-check-f1-blind-spot-missing-two-sample-uncertainty-sign-test-reversal-in-stage-1-and-statistical-overstatements>
- #strong[Pointers]: Paper II, pp.~13--14 (Sec. 10, Eq. 10, D1--D4, F1--F4, Sec. 12).
- #strong[Mathematical defects and referee calculations (`referee_checks.py`: `P2_C4`, `P1_C4`)]:
  + #strong[Marginal / one-sided blind spot of Falsifier (F1) (p.~13)]: F1 checks only whether the aggregate observed exact-reading rate on conflict-selected crops falls #emph[below] the calibrated kernel's value by more than a Hoeffding band.
    - #emph[Exact blind-spot counterexample (`P2_C4`)]: If 75% of conflict-selected crops are on cell $i_3$ (true $q_P = 1$) and 25% are on cell $i_2$ (true $q_P = 3 \/ 5$), the aggregate accuracy is $3 / 4 \( 1 \) + 1 / 4 \( 3 \/ 5 \) = 9 \/ 10$, #strong[identically matching] $q_Q = 9 \/ 10$ (zero expected F1 discrepancy even as $m arrow.r oo$!), while Example 15's severe cell-level miscalibration (expected regret $63 \/ 50$ and confident wrong posting on $i_2$) passes completely undetected.
    - Because F1 is one-sided ("falls below"), it also never flags an #emph[underconfident] kernel, which `P2_C2` proves can induce $1.80$--$3.535$ review units of sequential Bellman regret!
    - Because the calibrated kernel $hat(q)_(upright(c a l))$ is estimated on a finite calibration sample of $m_(upright(c a l))$ families, comparing $hat(q)_(upright(t e s t))$ to $hat(q)_(upright(c a l))$ requires a #strong[two-sample] Hoeffding band $sqrt(1 / 2 ln \( 2 \/ alpha \) \( m_(upright(c a l))^(- 1) + m_(upright(t e s t))^(- 1) \))$ ($sqrt(2) approx 1.4142 times$ wider when $m_(upright(c a l)) = m_(upright(t e s t))$), not a one-sample test band.
  + #strong[Stage 1 sign-test vs.~equal-family mean reversal (Sec. 12, p.~14)]: Stage 1 selects `"one document and its assigned fields"` per family ($n_f > 1$) and decides by a one-sided sign test on discordant families. As proven in `P1_C4`, when $n_f > 1$, the sign test tests median sign, not $Delta_(upright(e q)) > 0$: a distribution with $Delta_(upright(e q)) divides upright("disc.") = - 1 \/ 8 < 0$ rejects at $alpha = 0.05$ with probability $61.72 %$ at $D = 20$.
  + #strong[False-falsification overstatement (Sec. 12, p.~14)]: `"Regressions at least as numerous as recoveries falsify the refinement hypothesis on identical crops"` contradicts (F2) on p.~13 (`upper confidence bound` $lt.eq 0$) and has a $31.73 %$ false-falsification probability at $m = 100 \, d = 0.10 \, rho = 0.60$ ($Delta = + 0.02$).
  + #strong[Holm intervals & size-weighted target (Sec. 10, p.~13)]: Same Holm hypothesis-testing vs.~simultaneous-CI distinction as `P1-M6`, and the size-weighted Hoeffding band targets the random size-conditional estimand $sum_j w_j bb(E) \[ D_(f_j) divides n_j \]$, not the population ratio $bb(E) \[ n_f D_f \] \/ bb(E) \[ n_f \]$.
- #strong[Significance]: Allows severe cell-level or underconfident miscalibration to pass (F1) unchecked, understates calibration-check variance by $sqrt(2)$, and misstates Stage 1's decision/falsification guarantees.
- #strong[Required correction]: Make (F1) two-sided and stratified by cell/mechanism/confusion class (or test proper scoring rules / calibration error across strata) using a two-sample Hoeffding band; either restrict Stage 1's sign test to $n_f = 1$ (matching Paper I Sec. 14) or clarify that it tests median family sign alongside the mean CI; replace Section 12's point-count "falsifies" sentence with alignment to (F2); and tighten Holm and size-weighting statements.

==== `P2-M7` --- Severe Layout Defect: Equation (6) Overflows Left Margin and Collides Directly With Tag `(6)` on Page 6
<p2-m7-severe-layout-defect-equation-6-overflows-left-margin-and-collides-directly-with-tag-6-on-page-6>
- #strong[Pointers]: Paper II, PDF p.~6 (Thm. 8, Eq. 6), `Paper-II.typ` line 146.
- #strong[Observed visual & PyMuPDF evidence]: `Paper-II.typ` line 146 writes `$ V_0 (pi, eta) &= S(pi),   V_b (pi, eta) &= min{...}, $` with two alignment ampersands `&` and #strong[no line break `\`]. Typst sets both equations on a single over-wide line: `V_0` overhangs the left text margin (`x = 91.1pt` vs.~body margin `93.6pt`), and the equation tag `(6)` (`x = 504.3..518.4pt`) is stamped #strong[directly on top of] the closing delimiters `]}` (`x = 500.6..517.8pt`) and comma `,` (`x = 517.8..520.9pt`), making the end of the central Bellman equation illegible in the frozen PDF.
- #strong[Significance]: Visually corrupts the paper's centerpiece recursion in the final typeset PDF.
- #strong[Required correction]: Insert an explicit line break (`\`) between the $V_0$ and $V_b$ equations (and verify via rendered-page inspection and PyMuPDF bbox audit that no text/math spans overlap or exceed the `93.6..518.4pt` text frame).

=== 4.3 Minor Issues and Provenance Notes (Paper II)
<minor-issues-and-provenance-notes-paper-ii>
- #strong[`P2-m1` (Project-record provenance & scope precision, Sec. 11 pp.~13--14, `README.md` line 91)]:
  - As in `P1-m2`: F07 margins came from #strong[WP-0043] (joint qualification `M`, capture rows `U`), not WP-0041 (`README.md` line 91); WP-0011's `42/92 -> 69/92` is the same 3-family study as `0/23`, not `"Elsewhere"`.
  - Section 11 ("What remains unmeasured", p.~14) states categorically `"crop costs and latencies... are all unmeasured."` In the repository record, #strong[WP-0019] (`CURRENT.md`) #emph[did] measure fixed-crop latency (`67.77 ms/page`) and fresh-page accuracy (`42/60` critical IDs) for Windows OCR on 12 fresh pages, whereas #strong[WP-0039/WP-0040] recorded zero admitted physical families for the arithmetic-conflict reread pipeline. Scoping the statement to #emph["for the target neural crop readers and arithmetic-conflict reread pipeline"] keeps the claim exact.
- #strong[`P2-m2` (Heavy symbol overloading)]:
  - $pi \, pi_0$ denote priors/posteriors (Sec. 2--7) AND $pi_nothing \, pi_(upright(f i x)) \, pi_(upright(a d))$ denote acquisition policies (Sec. 9--12);
  - $a$ denotes an acquisition (Sec. 3--6), a terminal decision action (Thm. 14), AND the abbreviation `a` for abstain (Table 4);
  - $Z$ denotes the latent pixel state (Sec. 3.2 & 6.4) AND the Bayesian normalizing constant (Eq. 3, Prop. 6, Thm. 8);
  - $R$ denotes loss range (Thm. 14) AND recoveries (Sec. 10);
  - $alpha$ denotes contraction constant (Thm. 18), signed scalar parameter `-1` (Table 4), AND significance level `0.05` (Sec. 8.1, 10).
- #strong[`P2-m3` (Minor typography, SHA abbreviation, and bibliography)]:
  - Minor extra space inside the left underbrace of Eq. (8) (p.~12: `reader effect on the path of  r_S`); Closing Note uses abbreviated 8-char SHA `b592da6f`\; verify unverified DOIs/metadata in `refs.bib` before final edition.

#horizontalrule

== 5. Cross-Paper Summary of Assumptions That Change Decisions & Unresolved Limitations
<cross-paper-summary-of-assumptions-that-change-decisions-unresolved-limitations>
=== Assumptions Whose Violation Directly Changes Decisions
<assumptions-whose-violation-directly-changes-decisions>

#booktable(
  columns: (0.55fr, 1.84fr, 3.25fr),
  align: (left, left, left),
  headers: ([Paper], [Assumption / Omission], [Concrete Decision Impact (Verified in `referee_checks.py`)],),
  rows: (
    (table.cell(breakable: false)[I], table.cell(breakable: false)[Identical multiplicative repetition penalty (`P1-M2`)], table.cell(breakable: false)[Flips greedy token despite $parallel N \( h' \) - N \( h \) parallel_2$ strictly below Corollary 14's bound (`0.3 < 0.3536`).],),
    (table.cell(breakable: false)[I], table.cell(breakable: false)[Guard membership / score processor / post-delimiter parser locality (`P1-M1`)], table.cell(breakable: false)[Turns $ell_(upright(T F)) < ln 2$ (`0.3161`) or exact local field `17|` into $Y_phi.alt = 0$.],),
    (table.cell(breakable: false)[I], table.cell(breakable: false)[Cache commit choice $kappa^(\( 1 \))$ vs.~$kappa^(\( 0 \))$ (`P1-m1`)], table.cell(breakable: false)[Alters `212/2401` toy-grid fields; removes Doc A recovery and Doc B regression while keeping Doc C wrong posting.],),
    (table.cell(breakable: false)[I], table.cell(breakable: false)[Unmodeled autoregressive spillover $bb(E) \[ D divides not S \]$ (`P1-m1`)], table.cell(breakable: false)[Neutral $D divides S = 0$ on Field 1 conceals regression $D divides not S = - 1$ on untouched Field 2.],),
    (table.cell(breakable: false)[I], table.cell(breakable: false)[Family-level critical-rate bound (D2) at $kappa_max = 0.001$ (`P1-M6`)], table.cell(breakable: false)[Requires `5.99M–7.38M` families under Hoeffding, not "tens of thousands" --- infeasible without variance-adaptive bounds or revised threshold.],),
    (table.cell(breakable: false)[II], table.cell(breakable: false)[Hidden single-crop-per-cell constraint (`P2-M1`)], table.cell(breakable: false)[Removing it flips budget-2 optimal crop `i2 -> i1` (`3.218 -> 2.950`) and cuts budget-3 value (`2.8767 -> 2.4196`).],),
    (table.cell(breakable: false)[II], table.cell(breakable: false)[Policy-coupled kernel misspecification (`P2-M2`)], table.cell(breakable: false)[Underconfident $Q$ stops at $tau = 0$ with `KL = 0` (Thm. 14 bound `= 0`), yet loses `1.80–3.535` review units/invoice.],),
    (table.cell(breakable: false)[II], table.cell(breakable: false)[Box-localization independence on misbound rows (`P2-M4`)], table.cell(breakable: false)[Re-cropping a misbound box makes $Q$ post wrong `"17"` at `81/82` confidence (`90%` critical error under $H_5$).],),
    (table.cell(breakable: false)[II], table.cell(breakable: false)[Stratum-level calibration (`P2-M6`)], table.cell(breakable: false)[Aggregate accuracy `9/10` passes (F1) with zero discrepancy while leaving `63/50` expected regret on cell `i2`.],)
  ),
)

=== Unresolved Limitations of Offline Mathematical Review
<unresolved-limitations-of-offline-mathematical-review>
+ #strong[No empirical claims certified]: This review verifies finite synthetic mathematics, proofs, typeset artifacts, and read-only historical repository records only. Real-world recovery/regression frequencies, neural crop accuracy, calibration stability under distribution shift, GPU determinism/latency, and training-seed variance remain completely unmeasured.
+ #strong[Primary bibliographic DOIs not checked online]: Because this review executes with zero network access, external DOI resolution (e.g.~`10.52202/085713-​1380`, `10.1609/aaai.v37​i11.26538`) could not be independently queried and remains the author's obligation before final edition.
+ #strong[Immutable first-round artifact]: This report and its pure-Python verifier `docs/reviews/WP-​0048/referee_che​cks.py` are committed intact for coordinator transmission to the manuscript author. A separate final-edition verification will be conducted only after the exact revised manuscripts, rebuilt PDFs, and itemized author response are returned.

#pagebreak()

#partbanner("Part III — Interim Revision Re-Examination (Frozen Round 2)")

= Independent Interim Revision Referee Report --- WP-0048 Manuscript Pair
<independent-interim-revision-referee-report-wp-0048-manuscript-pair>
== 1. Attribution, Scope, and Frozen Revision Binding
<attribution-scope-and-frozen-revision-binding>
- #strong[Role and session]: Continuing independent non-author mathematical referee (`eld-rd-reviewer`, branch `review/wp-0048-p​apers`), local conversation initialized with #strong[Gemini 4 Neon (XHigh)] (requested flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`\; observed initialization disclosed honestly without hidden effort attestation).
- #strong[Status]: Substantive second-round (interim) referee re-examination conducted during an interruption of the original Claude author. First-round artifacts (`docs/reviews/WP-​0048/first-revie​w.md` and `docs/reviews/WP-​0048/referee_che​cks.py`, commit `df6c34b118414329​ad9fbc25800a652d​18f34979`) remain immutable and unchanged. This report does not alter manuscript bytes, does not issue a `/002` canonical report, and does not presume final-edition acceptance once the original author resumes.
- #strong[Frozen interim submission audited]: Integration commit `e28142f797690318​fef6368e29167254​f71c9076`, archive `docs/coordinatio​n/WP-0048/revise​d-for-review.zip` (738,388 bytes; SHA-256 `66d80d09ff0493f0​eeb3da1078e65b35​9864b034c5a58e97​9a7befbf9c8ffc8a`). Authorship of the interim revision as declared in `manifest.json`: Claude revised Paper I and expanded `finite-checks.py`, with coordinator edits to Paper I display markup, fixed-parameter sampling scope, and harm decision language; coordinator revised Paper II from Claude's original with Claude's expanded checker and wrote `response.md`.
- #strong[Independent byte and rebuild verification]: Every enclosed file was verified byte-for-byte against both the frozen Git archive and `manifest.json`. Both revised PDFs were independently recompiled from their Typst sources (Typst binding `0.14.9` / compiler `0.14.2`, system fonts ignored) to byte-identical SHA-256 hashes with zero compiler warnings and zero missing cross-references (`Paper-I.typ`: 106 refs, 0 missing; `Paper-II.typ`: 56 refs, 0 missing).

#booktable(
  columns: (0.95fr, 0.55fr, 0.55fr, 2.15fr, 1.0fr),
  align: (left, right, right, left, left),
  headers: ([Frozen Interim Artifact], [Pages], [Bytes], [Independently Verified SHA-256], [Independent Check],),
  rows: (
    (table.cell(breakable: false)[`Paper-I.pdf`], table.cell(breakable: false)[27], table.cell(breakable: false)[826,993], table.cell(breakable: false)[`a3939a435a7f650b​c319887699fa8631​d7a0b93d2b3ce403​11e5427a3bb450ae`], table.cell(breakable: false)[Byte-identical rebuild, 0 warnings],),
    (table.cell(breakable: false)[`Paper-II.pdf`], table.cell(breakable: false)[19], table.cell(breakable: false)[596,039], table.cell(breakable: false)[`b4389bd7641a19cd​758a25a7fe566627​ddcd3dd19a858454​9852261f6d34663f`], table.cell(breakable: false)[Byte-identical rebuild, 0 warnings],),
    (table.cell(breakable: false)[`Paper-I.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[91,930], table.cell(breakable: false)[`396216be9619aa46​c950328b238b908f​c3549f568dfd15d4​462afa67b8402d22`], table.cell(breakable: false)[Matches Git zip & manifest],),
    (table.cell(breakable: false)[`Paper-II.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[64,899], table.cell(breakable: false)[`100befe30879d0fb​11ac12135ce84dea​4262bfcda0fc2d4b​f09d260e6a51c200`], table.cell(breakable: false)[Matches Git zip & manifest],),
    (table.cell(breakable: false)[`finite-checks.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[59,665], table.cell(breakable: false)[`e84f9c936274caf0​4cc9b963c1a9015a​81a7a9a0d48d6847​b0e753a36dfdc5c2`], table.cell(breakable: false)[241/241 author checks pass (`python -I -S -B`)],),
    (table.cell(breakable: false)[`response.md`], table.cell(breakable: false)[---], table.cell(breakable: false)[8,753], table.cell(breakable: false)[`97cf7c5770f4e274​9df3740c6e7df149​4116875a875c30b6​d45b756356f1be11`], table.cell(breakable: false)[Matches Git zip & manifest],),
    (table.cell(breakable: false)[`style.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,946], table.cell(breakable: false)[`a2559101504cd588​ad2044ed80b5c32b​9603145ea60e7e3a​63834a365705c1b8`], table.cell(breakable: false)[Matches Git zip & manifest],),
    (table.cell(breakable: false)[`refs.bib`], table.cell(breakable: false)[---], table.cell(breakable: false)[7,186], table.cell(breakable: false)[`a0e1fb6c068828ef​205cd900e17ae608​3be7ba8f3456e262​5e093c38dfa491f8`], table.cell(breakable: false)[Unchanged from Round 1],),
    (table.cell(breakable: false)[`build.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,679], table.cell(breakable: false)[`17bbab612575eee6​28132c8a88d19ed8​884ed69be90f9169​8bf30973aece67b9`], table.cell(breakable: false)[`--check-only` exits 0],)
  ),
)

- #strong[Independent referee rechecks]: Executed in `docs/reviews/WP-​0048/revision_ch​ecks.py` (`python -I -S -B`, stdlib only, #strong[48/48] assertions passed, no external files read, no OCR/model/GPU/training/network activity), keeping referee checks distinct from the author's 241 checks and from read-only repository records.

#horizontalrule

== 2. Separate Interim Verdicts
<separate-interim-verdicts>

#booktable(
  columns: (0.71fr, 2.15fr, 0.95fr, 1.11fr, 3.4fr),
  align: (left, left, left, left, left),
  headers: ([Manuscript], [Exact PDF SHA-256], [Interim Verdict], [Outstanding Issues], [Summary Assessment],),
  rows: (
    (table.cell(breakable: false)[#strong[Paper I]], table.cell(breakable: false)[`a3939a435a7f650b​c319887699fa8631​d7a0b93d2b3ce403​11e5427a3bb450ae`], table.cell(breakable: false)[#strong[Minor Revision]], table.cell(breakable: false)[2 moderate (`P1-R1`, `P1-R2`), 1 minor (`P1-R3`)], table.cell(breakable: false)[All 6 Round-1 major and 4 minor issues are genuinely and rigorously resolved. Core proofs (Thm. 9, 10, 12, 19; Cor. 14, 21; Lem. 18, 24; Prop. 22, 25, 26; Sec. 11.4 Clopper--Pearson rare-harm bound) verify cleanly. Three short targeted fixes remain: a delimiter-straddling edge case in Prop. 20's `iff`, a Sec. 9.1 vs.~9.2 selector wording contradiction, and a Typst subscript slip in Eq. (19).],),
    ([#strong[Paper II]], [`b4389bd7641a19cd​758a25a7fe566627​ddcd3dd19a858454​9852261f6d34663f`], [#strong[Major Revision]], [3 major (`P2-R1`--`P2-R3`), 1 minor (`P2-R4`)], [Core Bayesian/Bellman/Blackwell/two-policy mathematics (Thm. 8, Prop. 4(c), Prop. 7, Thm. 14, Eq. 10--11, Eq. 18, Thm. 18) is now mathematically sound and verified independently. However, the PDF cannot pass in its present state due to: (1) pervasive Typst math rendering corruption affecting #strong[22 expressions] across pp.~6, 10, 12, and 16 (including #strong[3 mathematically garbled ratios] on p.~16 and 5 broken display equations); (2) invalid application of range-2 Eq. (17) to range-4 interactions (`Eq. 14`, `Eq. 15`, actual miscoverage #strong[17.69%] at nominal 5% for $m = 400$) plus missing rare-harm and cost-range bounds in Sec. 10; and (3) an omitted checkpoint-selection criterion in Sec. 8/Table 6 alongside a $theta$ vs.~$Phi_psi$ mismatch.],)
  ),
)

#horizontalrule

== 3. Paper I --- Item-by-Item Re-Examination
<paper-i-item-by-item-re-examination>
=== 3.1 Disposition of Round-1 Issues (All 10 Addressed)
<disposition-of-round-1-issues-all-10-addressed>

#booktable(
  columns: (0.71fr, 0.95fr, 3.4fr),
  align: (left, left, left),
  headers: ([Round-1 ID], [Status], [Independent Verification of Remedy],),
  rows: (
    ([`P1-M1`], [#strong[Substantively resolved] (1 edge case in `P1-R1`)], [Def. 17, Lem. 18 (prefix-free gold encodings with $nu$-preimages and multi-token delimiter $e$), Thm. 19 (field-local event with length cap $T_(upright(r e m))$), Cor. 21 (stock-path stability at each arm's own forced state), and Prop. 22 (four explicit premises for $ell_(upright(T F)) < ln 2 arrow.r.double.long E \( v \)$, Rem. 23 counterexamples) are sound. Only Prop. 20's document-level `iff` retains a delimiter-straddling token edge case (`P1-R1`).],),
    (table.cell(breakable: false)[`P1-M2`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Cor. 14 (p.~9) restricts to difference-preserving processors, excludes $w_j = w_a$ from division, limits rivals to $cal(A) \\ { a }$, and corrects tie-strictness ($Delta_N < beta_j$ if $j prec a$, $Delta_N lt.eq beta_j$ if $a prec j$). Rem. 15 (p.~10) gives the repetition-penalty counterexample and valid coordinatewise $L_P$-Lipschitz bound (`3/5 >= 1/4`, independently verified).],),
    ([`P1-M3`], [#strong[Resolved] (markup slip in `P1-R3`)], [Sec. 11.2 (p.~21) cleanly separates $Delta_(upright(e q))$, $Delta_(upright(p o o l))$, and random size-conditional $Delta_w \( n_1 \, dots.h \, n_m \)$ with the two-stratum verification (`0, -2/5, -1/5`). Prop. 26 Parts 1--3 are mathematically valid (dividing ${ \| overline(Z) \| lt.eq t }$ by $overline(n) > 0$ inside the probability event requires no extra union bound; see `P1-R3` for Eq. 19 Typst spacing and $n_f gt.eq 1$ / $2 n_max$ precision).],),
    ([`P1-M4`], [#strong[Substantively resolved] (wording clash in `P1-R2`)], [Eq. (11) normalizes by $sum_t lambda_t$. Lem. 24 (p.~16) proves importance-weighted single-pass unbiasedness at fixed $theta$ and honestly discloses conditional bias of reshuffled SGD (independently verified over all $5 ! = 120$ permutations in `revision_checks.py`: exact `25/4` at every position, conditionally biased on `5/5` starts at step 2). Sec. 9.3 specifies closing delimiters in $P_(upright(t r)) \( D \)$, serial Layer-$L$ recurrence, exact BPTT vs.~`stop_gradient`, and M1/M2 confounds. Table 3 adds $I_D$ and $Delta_(upright(r e c i p e))^(=)$, Prop. 25 gives exact range-$Lambda$ bounds (`Lambda=2` main, `Lambda=4` interaction: `0.1358` vs.~`0.2716` at $m = 400$), and Sec. 10.2--10.3 scope the pilot and training-seed randomness. Only Sec. 9.1 vs.~9.2 selector wording needs reconciliation (`P1-R2`).],),
    (table.cell(breakable: false)[`P1-M5`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Def. 7 distinguishes candidate branches from serial physical calls inside Repeat (reusing call 0 for rollback at $Q = 2$); Lem. 8 adds routing caches, causal mask length $t$, and cross-attention $E$\; Thm. 9 adds explicit halt on double invalidity with $sigma_t$ intact; Thm. 10 expands (D1) to full step determinism and (D3) to state-dependent and document/position-seeded routing.],),
    ([`P1-M6`], [#strong[Resolved]], [Sec. 11.3 separates Bonferroni simultaneous intervals from Holm step-down tests using exact valid one-sided Hoeffding $p$-values; restricts sign-test mean equivalence to $n_f = 1$ (citing `-1/8` mean / `0.6172` rejection for $n_f > 1$); Sec. 11.4 introduces exact Clopper--Pearson rare-harm bound on $pi_(upright(n e w))$ (`m=2,995` vs.~`5,991,465` Hoeffding, independently verified); Sec. 11.6 gives range-2 post-selection optimism (`0.2448`); Sec. 12 & 14 remove false point-estimate falsification (`P(R <= G) = 0.3173` at $Delta = + 0.02$) and add exact $n_(upright(d i s)) = 0$ bound `0.0295` at $m = 100$.],),
    (table.cell(breakable: false)[`P1-m1`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Sec. 7.7 (2-field spillover, `17|17|` vs.~`17|71|`) and Sec. 7.8 ($kappa^(\( 0 \))$-commit variant, `517/343/212` grid diffs) added and verified.],),
    (table.cell(breakable: false)[`P1-m2`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Rem. 16 and Sec. 13 accurately attribute the five F07 margins to WP-0043's stock-only score comparison (`0/1` qualified pairs, `0/5` qualified capture rows) and unify WP-0011's `0/23` and `42/92 -> 69/92` into one study. (`README.md` is outside this zip and must match in the final edition.)],),
    (table.cell(breakable: false)[`P1-m3`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[`finite-checks.py` now uses private copies for both duplicate branches and commits $b^(*) = 1$\; Note on sources (p.~26) gives full 40-char SHAs.],),
    (table.cell(breakable: false)[`P1-m4`], table.cell(breakable: false)[#strong[Resolved] (see `P1-R3`)], table.cell(breakable: false)[Overloaded symbols cleaned up ($epsilon_(upright(r m s)) \, epsilon_(upright(a d a m)) \, sans(m)_k \, sans(v)_k \, chi \, Q \, Gamma \, 𝜚 \, n_(upright(d i s)) \, Lambda_X \, Lambda_L$); Li, Geiping, Blackwell, and Hoeffding checked by coordinator against primary records.],)
  ),
)

=== 3.2 Outstanding / New Issues (Paper I)
<outstanding-new-issues-paper-i>
- #strong[`P1-R1` (Moderate --- Proposition 20 `iff` fails under delimiter-straddling tokens; pp.~10--12)]:
  - #emph[Location]: Paper I, Def. 17 (pp.~10--11) and Prop. 20 (pp.~11--12).
  - #emph[Smallest distinguishing case (`revision_checks.py`: `P1_R1_straddling​_delimiter`)]: Let $cal(V)_o = { upright("\"17\"") \, upright("\"|\\n\"") }$, delimiter $e = upright("\"|\"")$, $v = upright("\"17\"")$, $nu = upright(i d)$. If an arm emits $\( upright("\"17\"") \, upright("\"|\\n\"") \)$ (common in BPE tokenizers that merge `</td>\n` or `</td><td>` into one token), the decoded string is `"17|\n"`. Under Prop. 20's parser assumption (`ends at the first subsequent occurrence of e`), the extracted content is `"17"`, so $Y_phi.alt = 1$. Yet under Def. 17, $cal(Z) \( v \)$ requires $upright(d e c) \( zeta \) = u e$ (ending exactly with $e$); `"17|\n"` does not end with `"|"`, so $E^r \( v \)$ is #strong[False], refuting Prop. 20's `iff`. (A symmetric failure occurs if a token straddles the opening delimiter, e.g., `"<td>1"`, leaving no state $sigma_(upright(s t a r t))^r$ just after the opening delimiter.)
  - #emph[Required fix]: State explicitly in Def. 17 / Prop. 20 that no ordinary token contains $e$ strictly before its end (and no token straddles the opening delimiter boundary), or generalize the last token of $cal(Z) \( v \)$ to allow trailing characters after the unique first occurrence of $e$.
- #strong[`P1-R2` (Moderate --- Section 9.1 vs.~Section 9.2 selector contradiction; pp.~16--17)]:
  - #emph[Location]: Paper I, Sec. 9.1 (p.~16) vs.~Sec. 9.2 Selector (p.~17) and Table 3 (p.~19).
  - #emph[Issue]: Sec. 9.1 states `"The conventional recipe never executes the repeat"`, yet Sec. 9.2 selects $theta_S$ by maximizing the arm-symmetric criterion $1 / 2 \( A^(upright("stock")) + A^(upright("repeat")) \)$ on validation, which executes the repeat arm on $theta_S$. Moreover, selecting $theta_S$ using retrofitted repeat performance can pick a suboptimal stock-arm checkpoint for the deployable conventional baseline, biasing $Delta_(upright(t r a i n)) = mu \( theta_S \, 0 \) - mu \( theta_0 \, 0 \)$ and $Delta_(upright(r e c i p e)) = mu \( theta_D \, 1 \) - mu \( theta_S \, 0 \)$ against conventional fine-tuning.
  - #emph[Required fix]: Scope Sec. 9.1 to conventional #emph[training] (not validation selection), and declare unambiguously which selector governs deployable comparisons ($Delta_(upright(t r a i n)) \, Delta_(upright(r e c i p e))$) vs.~factorial symmetry ($Delta_(upright(o b j)) \, I_D$), keeping both reported.
- #strong[`P1-R3` (Minor --- Typesetting and statement precision; pp.~11, 21--22)]:
  + #strong[Eq. (19) (p.~21)]: `Paper-I.typ` line 505 writes `Delta_w(n_1,dots​,n_m) &= sum_j w_j mu_D(n_j)` without spaces before `(`, so Typst renders $Delta_(w \( n_1 \, dots.h \, n_m \)) = sum_j w_j mu_(D \( n_j \))$ (absorbing both argument lists into subscripts). Insert a space before `(` in both terms.
  + #strong[Def. 17 / Thm. 19 (p.~11)]: Clarify that $omega_i^r \( zeta \) = tack.t$ denotes a #emph[halting] (double-invalid) step, whereas a valid stock rollback under Thm. 9(P3) yields the rolled-back stock winner and commits $kappa^(\( 0 \))$.
  + #strong[Prop. 26 Part 3 (p.~21)]: State $n_f gt.eq 1$ a.s. explicitly (ensuring $overline(n) > 0$ and well-defined $D_j$). Note also that for fixed $Delta_(upright(p o o l)) in \[ - 1 \, 1 \]$, $n_j \( D_j - Delta_(upright(p o o l)) \) in \[ - n_max \( 1 + Delta_(upright(p o o l)) \) \, n_max \( 1 - Delta_(upright(p o o l)) \) \]$ has exact width $2 n_max$ (`revision_checks.py`), so the printed $4 n_max$ is valid but $2 times$ conservative.
  + #strong[Final-edition hygiene]: Confirm `README.md` (absent from this interim zip) fixes the WP-0041/WP-0043 margin attribution and confirm remaining unverified DOIs/unused `vaswani2017` in `refs.bib`.

#horizontalrule

== 4. Paper II --- Item-by-Item Re-Examination
<paper-ii-item-by-item-re-examination>
=== 4.1 Disposition of Round-1 Issues
<disposition-of-round-1-issues>

#booktable(
  columns: (0.95fr, 0.95fr, 3.4fr),
  align: (left, left, left),
  headers: ([Round-1 ID], [Status], [Independent Verification of Remedy],),
  rows: (
    (table.cell(breakable: false)[`P2-M1`], table.cell(breakable: false)[#strong[Resolved] (markup broken in `P2-R1`)], table.cell(breakable: false)[Thm. 8 introduces explicit history-dependent $cal(A) \( eta \)$ with $min nothing = + oo$\; Sec. 6 (p.~7) explicitly restricts each cell to one query in the budget tables; Sec. 6.3 ("Two changes of premise", p.~9) reports the independent-repeat optima (`59/20` starting at `i1` for $b = 2$, `387131/160000` for $b = 3$) and Sec. 5 (p.~7) clarifies history marginalization vs.~latent-state augmentation.],),
    ([`P2-M2`], [#strong[Mathematically resolved] (markup broken in `P2-R1`\; dangling ref in `P2-R4`)], [Thm. 14 (pp.~9--10) scopes the posterior TV/KL bound to fixed-policy terminal regret, requires positive history probability under $P$ and $Q$, distinguishes lower-case posteriors $p_G \, q_G$ from capital marginals $P_G \, Q_G$ in Eq. (9), gives exact stopping-time/action-conditioned KL chain rule in Eq. (10) (independently matched to direct KL `0.6131` to $< 10^(- 12)$), adds $\| J \| L_W$ scaling, and introduces the valid two-policy sequential bound Eq. (11) $J_P \( u_Q \) - J_P \( u_P \) lt.eq C \( d \( u_Q \) + d \( u_P \) \)$ alongside the `9/5, 293/100, 707/200` counterexample. Independently verified Eq. (11) on underconfident ($b = 1 . .3$), overconfident ($b = 1$: regret `68/5`), and a new disjoint-support zero-likelihood case (`regret=23/100 <= 801/50` when $upright(K L) = oo$).],),
    ([`P2-M3`], [#strong[Partially resolved] (`P2-R3` remains)], [Redundant Table 5 interaction replaced by the 6-cell identical-pixel factorial Eq. (14) plus paid policy $times$ reader interaction Eq. (15); strong one-shot challenge $r_S^(+)$ and Blackwell ceiling added; off-policy hybrid caveats added; Table 6 splits Reader validation from Policy validation; Eq. (16) restricts zero untriggered effect to strictly gated policies (`3/50` vs.~`2/25` with control crops). However, Reader-validation checkpoint selection is now unspecified and Eq. (13) retains an undefined $Phi_psi$ (`P2-R3`).],),
    (table.cell(breakable: false)[`P2-M4`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Sec. 6.3 (pp.~8--9) explicitly states the independent amount-column registration premise and works the misbound-quantity-box trap (`81/82` vs.~true `9/10`, regret `1`, population wrong-post prob `9/100`).],),
    (table.cell(breakable: false)[`P2-M5`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[Prop. 4(c) (p.~4) specifies the independent master seed, bounded losses, and complete inductive stopping-time simulator proof with $c gt.eq 0$\; Prop. 7 (p.~6) specifies fixed total tie-order on postable values and empty-candidate abstention; Thm. 18 (p.~13) adds nonemptiness, $k in bb(N)_0$, $0^0 := 1$, and renames Table 4's signed coefficient to $beta$.],),
    ([`P2-M6`], [#strong[Partially resolved] (`P2-R2` remains)], [Eq. (18) (p.~17) introduces a mathematically valid two-sided, stratified, two-sample Hoeffding calibration band ($t_s = sqrt(1 / 2 ln \( 2 J_s \/ alpha \) \( m_c^(- 1) + m_t^(- 1) \))$, verified `0.0960` at $m_c = m_t = 400$), citing the `3/4, 1/4` aggregate blind spot; Sec. 10 separates Holm tests from Bonferroni intervals, notes the random size-conditional target, restricts sign-test claims for $n_f > 1$, and removes Sec. 12's false point-estimate falsification. However, Sec. 10/12 misapplies range-2 Eq. (17) to range-4 interactions and omits rare-harm and cost-range bounds (`P2-R2`), while p.~16 garbles three inline ratio formulas (`P2-R1`).],),
    (table.cell(breakable: false)[`P2-M7`], table.cell(breakable: false)[#strong[Original collision resolved; new markup defect (`P2-R1`)]], table.cell(breakable: false)[Splitting Bellman into Eq. (6) and Eq. (7) eliminates the Round-1 `(6)` tag collision and left-margin overhang, but introduces subscript-call corruptions across Eq. (6)--(7) and elsewhere (`P2-R1`).],),
    (table.cell(breakable: false)[`P2-m1`--`P2-m3`], table.cell(breakable: false)[#strong[Resolved]], table.cell(breakable: false)[WP-0043 (`M`, `0/1`, `0/5`), WP-0011, WP-0019 (`67.77 ms/page`, `42/60`), and WP-0040 provenance accurately stated; policy/range/scalar symbols disambiguated; Eq. (8) underbrace removed; full 40-char SHAs provided.],)
  ),
)

=== 4.2 Outstanding / New Issues (Paper II)
<outstanding-new-issues-paper-ii>
- #strong[`P2-R1` (Major --- Pervasive Typst math rendering corruption breaking 22 formulas across pp.~6, 10, 12, 16)]:
  - #emph[Locations and exact rendered defects] (visually confirmed on the frozen PDF `b4389bd7...` at 250 DPI and programmatically cataloged):
    + #strong[Three mathematically garbled inline ratios on p.~16 (Sec. 10, `Paper-II.typ` line 372)]: unparenthesized Typst `/` binds tighter than sums and expectations, rendering:
      - `sum_f n_f D_f / sum_f n_f` as $sum_f n_f D_f / sum_f n_f$\;
      - `w_f=n_f/sum_g n_g` as $w_f = n_f / sum_g n_g$\;
      - `bb(E)[n_f D_f]/bb(E)[n_f]` as $bb(E) frac(\[ n_f D_f \], bb(E)) \[ n_f \]$.
    + #strong[Nineteen subscript-absorbed function calls] (Typst parses `_x(y)` as a subscript `x(y)` unless separated by a space `_x (y)` or parenthesized `_(x)(y)`):
      - #strong[Page 6, Thm. 8, Eqs. (6)--(7)] (lines 148, 150): $Q_(b \( a \; pi \, eta \))$ (twice) and $V_(b \( pi \, eta \))$\;
      - #strong[Page 10, Thm. 14, Eq. (8) & proof] (lines 241, 242, 247): $r_(p \( d \))$, $p_(g \( h \))$ (twice), $q_(g \( h \))$, $r_(p \( d_q \))$, $r_(p \( d_p \))$, $r_(q \( d_q \))$ (twice), $r_(q \( d_p \))$ (twice);
      - #strong[Page 10, Two-policy bound, Eq. (11) & proof] (lines 257--258): $J_(P \( u_Q \)) - J_(P \( u_P \))$, $J_(Q \( u_Q \))$, $J_(Q \( u_P \))$\;
      - #strong[Page 12, Sec. 8.1 & Eq. (12)] (lines 280, 282, 285): $E_(theta \( z \))$, $s_0 = F_(theta \( E_(theta \( z \)) \))$, and $L_(k \( theta \; z \, y \))$.
  - #emph[Required fix]: Parenthesize numerators/denominators (or use escaped inline `\/`) on p.~16, insert spaces before `(` in all 19 subscripted function calls, rebuild, and visually audit every modified equation in the rendered PDF.
- #strong[`P2-R2` (Major --- Invalid range-2 confidence bound applied to range-4 interactions `Eq. 14` & `Eq. 15`, plus missing rare-harm and cost-range bounds; pp.~14, 16--18)]:
  - #emph[Location]: Paper II, Sec. 9.1 (Eqs. 14--15, p.~14), Sec. 10 (Eq. 17 & "Predeclared decisions", pp.~16--17), and Sec. 12 (p.~18).
  - #emph[Smallest distinguishing case (`revision_checks.py`: `P2_R2_interactio​n_range4_violati​on`)]: Sec. 12 directs: `"run the six common-family cells of (14) ... Use (17) and the calibration audit above for the locked decision."` Yet Eq. (17) ($t_alpha = sqrt(2 ln \( 2 \/ alpha \) \/ m)$) assumes family differences of range $2$ ($\[ - 1 \, 1 \]$), whereas four-cell interactions $I_(upright(t r a i n)) = \( M_(a \, K) - M_(a \, 0) \) - \( M_(s \, K) - M_(s \, 0) \)$ (Eq. 14) and $I_(upright(p o l i c y))$ (Eq. 15) take family-level values $D_f^I in \[ - 2 \, 2 \]$ of #strong[range 4]. Take $n_f = 1$ with $\( Y_(a \, K) \, Y_(a \, 0) \, Y_(s \, K) \, Y_(s \, 0) \) = \( 1 \, 0 \, 0 \, 1 \)$ ($D_f^I = + 2$) or $\( 0 \, 1 \, 1 \, 0 \)$ ($D_f^I = - 2$) with probability $1 \/ 2$ each ($bb(E) \[ D_f^I \] = 0$). At $m = 400$, Eq. (17) gives nominal 95% half-width $0.1358$, whose #strong[exact two-sided miscoverage probability is `0.1769` (17.69% --- over $3.5 times$ the nominal 5% rate!)]. Valid range-4 Hoeffding requires $sqrt(8 ln \( 2 \/ alpha \) \/ m)$ (`0.2716` at $m = 400$, exact miscoverage `0.0059`\; `11,805` families vs.~`2,952` for half-width `0.05`).
  - #emph[Related decision-rule omission (Sec. 10, p.~17)]: "Predeclared decisions" requires simultaneous upper confidence bounds below the critical-risk ceiling $kappa_max$ and added-cost ceiling, yet states no range-$b c_max$ cost interval and no rare-harm Bernoulli/Clopper--Pearson bound on family-level new critical events (unlike Paper I Sec. 11.4; under Eq. 17 alone, $kappa_max = 0.001$ still needs `5,991,465` families).
  - #emph[Required fix]: State the general range-$Lambda$ contrast bound $sqrt(Lambda^2 ln \( 2 \/ alpha \) \/ \( 2 m \))$ (with $Lambda = 2$ for pairwise contrasts, $Lambda = 4$ for interactions Eq. 14 & Eq. 15), give the bounded-range cost interval (range $b c_max$), and add the exact rare-harm bound for $kappa_max$ (matching Paper I Sec. 11.4).
- #strong[`P2-R3` (Major --- Unspecified reader-validation checkpoint selection criterion and $theta$ vs.~$Phi_psi$ contradiction; pp.~12--15)]:
  - #emph[Location]: Paper II, Sec. 8.1 (p.~12), Sec. 8.2 Eq. (13) (pp.~12--13), Sec. 9.1 Eq. (14) (p.~14), Table 6 (p.~15).
  - #emph[Issue]: (1) Table 6 instructs `"Select one checkpoint per recipe, plus the strong one-shot challenge, before calibration"`, but revised Sec. 8 omits the checkpoint selection metric (and selection-optimism bound) completely. If the conventional recipe $s$ is selected by validation accuracy at $k = 0$ while depth-aware recipe $a$ is selected at $k = K$, the factorial interaction $I_(upright(t r a i n)) = A_a - A_s$ in Eq. (14) suffers the exact selector-arm confound resolved in Paper I Sec. 9.2. (2) Sec. 8.1 mandates a common weight-tied parameter vector $theta in bb(R)^p$ for both readers, yet Eq. (13) immediately writes $Phi_psi \( s_k \, z \)$ with an undefined parameter symbol $psi$.
  - #emph[Required fix]: State the exact Reader-validation checkpoint selection criterion (addressing arm symmetry vs.~deployment-arm selection, plus selection optimism) and reconcile $Phi_psi$ with the common parameter vector $theta$ (or define $psi subset.eq theta$ explicitly).
- #strong[`P2-R4` (Minor --- Dangling reference, proof detail, and self-contained MAC specification; pp.~7, 11, 14, 17)]:
  + #strong[Page 11 (`Out of support`, line 266)] still refers to `"part 3"` of Theorem 14 after Theorem 14's numbered parts were removed; replace with `"the KL bound"`.
  + #strong[Page 7 (Thm. 8 proof, line 156)]: write `acquires some a in A(eta)` (and note tie-breaking toward stopping / fixed cell order if deterministic deployment is intended).
  + #strong[Page 14 (Sec. 9.1, line 327)]: the illustrative MAC counts (`847,249,408` etc., independently verified in `revision_checks.py`) omit the underlying dimensions (`d=512, n_u=64, n_s=16, patch=16, ch=3, layers=4, alphabet=96`) from the PDF text; state them in one parenthetical phrase so the PDF is self-contained.
  + #strong[Page 17 (Sec. 10, line 376)]: for a frozen learned model's calibration audit on independent families, note explicitly that $Y - hat(p) in \[ - hat(p) \, 1 - hat(p) \]$ has length $1$ (giving one-sample Hoeffding $sqrt(ln \( 2 J_s \/ alpha \) \/ \( 2 m_(upright(a u d i t)) \))$). Also verify remaining unverified DOIs in `refs.bib` before final edition.

#horizontalrule

== 5. Scope Limits Preserved
<scope-limits-preserved>
No empirical accuracy, latency, calibration, or training-seed outcome is established by either manuscript or by this offline mathematical re-examination. Final-edition byte verification and a combined referee PDF await the original author's resumption, final revisions, and complete itemized response.

#pagebreak()

#partbanner("Part IV — Proof-Return Verification (Frozen Round 3)")

= Independent Proof-Return Referee Report --- WP-0048 Manuscript Pair
<independent-proof-return-referee-report-wp-0048-manuscript-pair>
== 1. Attribution, Scope, and Exact Edition Binding
<attribution-scope-and-exact-edition-binding>
- #strong[Role and session]: Continuing independent non-author mathematical referee (`eld-rd-reviewer`, branch `review/wp-0048-p​apers`), local conversation initialized with #strong[Gemini 4 Neon (XHigh)] (requested flags: `--model gemini-4-neon-xhigh`, `--effort xhigh`\; observed initialization disclosed honestly without hidden effort attestation).
- #strong[Review stage]: Round-3 proof-return verification addressing all seven Round-2 items (`P1-R1`--`P1-R3` and `P2-R1`--`P2-R4`). Prior referee artifacts remain immutable and untouched: Round 1 (`docs/reviews/WP-​0048/first-revie​w.md`, `docs/reviews/WP-​0048/referee_che​cks.py`, commit `df6c34b118414329​ad9fbc25800a652d​18f34979`) and Round 2 (`docs/reviews/WP-​0048/revision-re​view.md`, `docs/reviews/WP-​0048/revision_ch​ecks.py`, commit `f06222f39c7605c3​4d3c8eab426b8e42​643f9360`). This report does not alter manuscript bytes, does not write a `/002` canonical report or final-edition referee PDF, and does not presume final-branch publication prior to original-author confirmation.
- #strong[Frozen proof-return submission audited]: Integration commit `421e3b9316cb7865​c14921aaaa599a81​f09835ae`, archive `docs/coordinatio​n/WP-0048/correc​ted-review-submi​ssion.zip` (756,834 bytes; SHA-256 `2a11006aff95e08d​301314d09041fab7​4423a7481a7a498f​6091e078c456f5d5`).
- #strong[Independent byte, rebuild, and layout verification]: Every file in the frozen submission matched both `manifest.json` and the committed Git archive byte-for-byte (13/13 files). Both PDFs were independently recompiled from their Typst sources (Typst binding `0.14.9` / compiler `0.14.2`, isolated scratch workspace) to byte-identical SHA-256 hashes with zero warnings, zero margin overflows, zero broken internal cross-references, and zero remaining Typst subscript-call parsing bugs (`_[A-Za-z0-9]+(` count = `0` in both `.typ` files).

#booktable(
  columns: (0.95fr, 0.55fr, 0.55fr, 2.15fr, 1.42fr),
  align: (left, right, right, left, left),
  headers: ([Frozen Proof-Return Artifact], [Pages], [Bytes], [Independently Verified SHA-256], [Independent Check],),
  rows: (
    (table.cell(breakable: false)[`Paper-I.pdf`], table.cell(breakable: false)[27], table.cell(breakable: false)[827,479], table.cell(breakable: false)[`cdb94a74cad83a31​87bbc60a5578bb55​be7bb25d57d3a9af​b4e4c3251ebb78cc`], table.cell(breakable: false)[Byte-identical rebuild, 0 warnings, 0 layout defects],),
    (table.cell(breakable: false)[`Paper-II.pdf`], table.cell(breakable: false)[20], table.cell(breakable: false)[616,173], table.cell(breakable: false)[`ab73edcc9d3b2106​f2500f85319497c8​b9d5e41a04350279​59dfbafa7a724ff9`], table.cell(breakable: false)[Byte-identical rebuild, 0 warnings, 0 layout defects],),
    (table.cell(breakable: false)[`Paper-I.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[94,323], table.cell(breakable: false)[`23503f5bdbffb8de​e55c126c75702e3a​e1ce6fb21a9056bc​2782268bfbbb702d`], table.cell(breakable: false)[Matches Git archive & manifest; 0 subscript-call hits],),
    (table.cell(breakable: false)[`Paper-II.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[69,424], table.cell(breakable: false)[`3b76c3f77ad20ce5​0a4052073d6bb531​d72aad22b4bc8209​2d0b2beaacd8198b`], table.cell(breakable: false)[Matches Git archive & manifest; 0 subscript-call hits],),
    (table.cell(breakable: false)[`style.typ`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,946], table.cell(breakable: false)[`a2559101504cd588​ad2044ed80b5c32b​9603145ea60e7e3a​63834a365705c1b8`], table.cell(breakable: false)[Matches Git archive & manifest],),
    (table.cell(breakable: false)[`refs.bib`], table.cell(breakable: false)[---], table.cell(breakable: false)[7,183], table.cell(breakable: false)[`cacb2eea7baf4bed​16f5716e82c0554a​5ae5285cd770f076​1098cee5e9c758db`], table.cell(breakable: false)[Matches Git archive & manifest],),
    (table.cell(breakable: false)[`build.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[4,679], table.cell(breakable: false)[`17bbab612575eee6​28132c8a88d19ed8​884ed69be90f9169​8bf30973aece67b9`], table.cell(breakable: false)[`--check-only` exits 0],),
    (table.cell(breakable: false)[`finite-checks.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[59,665], table.cell(breakable: false)[`e84f9c936274caf0​4cc9b963c1a9015a​81a7a9a0d48d6847​b0e753a36dfdc5c2`], table.cell(breakable: false)[Author check: 241/241 pass (`python -I -S -B`)],),
    (table.cell(breakable: false)[`carry_checks.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[1,458], table.cell(breakable: false)[`932f9e79a1611d2a​f367f45bf9df376d​b954d9de286cdd3f​935a7cd061ca61ca`], table.cell(breakable: false)[Author check: 5 controls + 1,248 scans pass (`python -I -S -B`)],),
    (table.cell(breakable: false)[`edition_checks.py`], table.cell(breakable: false)[---], table.cell(breakable: false)[1,863], table.cell(breakable: false)[`ea45e95473aa3639​6b1b06f758512c58​59222155abc22bc2​f37f234b608d449b`], table.cell(breakable: false)[Author check: passes (`python -I -S -B`)],),
    (table.cell(breakable: false)[`README.md`], table.cell(breakable: false)[---], table.cell(breakable: false)[2,555], table.cell(breakable: false)[`a9e7eb9b21324573​b5eae68179c1c7c6​0fe903d7474f741c​142e99406762795d`], table.cell(breakable: false)[Matches Git archive & manifest],),
    (table.cell(breakable: false)[`author-response.md`], table.cell(breakable: false)[---], table.cell(breakable: false)[13,421], table.cell(breakable: false)[`b49b59003deeafba​22994e331dfa02a7​84aea891c808fc43​ba589f0d348dac3a`], table.cell(breakable: false)[Matches Git archive & manifest],),
    (table.cell(breakable: false)[`manifest.json`], table.cell(breakable: false)[---], table.cell(breakable: false)[1,436], table.cell(breakable: false)[`01bd14eb67eae583​ac21960eec042a55​b304e5d680543f56​1bb33038fc2649db`], table.cell(breakable: false)[Matches Git archive],)
  ),
)

- #strong[Independent referee checks]: Executed in `docs/reviews/WP-​0048/proof_check​s.py` (`python -I -S -B`, Python stdlib only, #strong[3,374/3,374] assertions passed, zero external reads, zero OCR/model/GPU/training/network activity), distinct from the authors' three scripts (`finite-checks.py`, `carry_checks.py`, `edition_checks.py`) and from prior read-only repository records.

#horizontalrule

== 2. Separate Publication-Readiness Verdicts
<separate-publication-readiness-verdicts>

#booktable(
  columns: (0.95fr, 2.15fr, 0.97fr, 0.95fr, 3.4fr),
  align: (left, left, left, left, left),
  headers: ([Manuscript], [Exact Audited PDF SHA-256], [Publication-Readiness Verdict], [Remaining Claim-Changing or Readability-Breaking Issues], [Summary Basis],),
  rows: (
    ([#strong[Paper I] (27 pp.)], [`cdb94a74cad83a31​87bbc60a5578bb55​be7bb25d57d3a9af​b4e4c3251ebb78cc`], [#strong[Publication-ready (Accept)]], [#strong[None]], [All three Round-2 items (`P1-R1`--`P1-R3`) and all ten Round-1 items are mathematically resolved and independently verified. Byte-stream carried-start / first-hit / zero-length semantics, rollback definitions, symmetric vs.~deployment checkpoint separation, Eq. (19) typography, and the sharpened $2 n_max$ ratio interval in Prop. 26(3) all hold. Two tiny non-blocking copy-edits are noted in Section 4 for optional polish if the author edits before final lock.],),
    ([#strong[Paper II] (20 pp.)], [`ab73edcc9d3b2106​f2500f85319497c8​b9d5e41a04350279​59dfbafa7a724ff9`], [#strong[Publication-ready (Accept)]], [#strong[None]], [All four Round-2 items (`P2-R1`--`P2-R4`) and all ten Round-1 items are completely resolved and visually verified. All 22 previously garbled formulas and ratios now typeset cleanly; range-$Lambda$ contrasts, exact miscoverage, Clopper--Pearson rare-harm limits, paired cost ceilings, symmetric/deployment checkpoint selection, exact MAC dimensions, conditional vs.~marginal learned-score residuals, and Eq. (11)'s two-policy regret bound are mathematically verified.],)
  ),
)

#horizontalrule

== 3. Item-by-Item Verification of Revised Obligations
<item-by-item-verification-of-revised-obligations>
=== 3.1 Paper I (`P1-R1`--`P1-R3`)
<paper-i-p1-r1p1-r3>
+ #strong[`P1-R1` --- Carried start, first-hit closing delimiter, right-hand residual, and zero-length encoding (Sec. 6.1--6.2, Sec. 8; pp.~10--12, 15)]: #strong[Resolved.]
  - #emph[Rederivation]: Definition 17 now operates on byte strings with nonempty ordinary-token byte strings and nonempty closing delimiter $e$, starting at the real token-boundary snapshot $sigma_(upright(s t a r t))^r$ after the token ending the opening delimiter, carrying its trailing suffix $c$ (possibly empty). The first-hit index $tau_e \( c \, zeta \) in { 0 \, 1 \, dots.h \, \| zeta \| \, oo }$ defines preceding value bytes $u$ (required to decode validly under the declared encoding) and retained right-hand residual $r_(upright(t a i l))$, with $cal(Z)_c \( v \) = { zeta in V_o^(*) : tau_e \( c \, zeta \) = \| zeta \| \, thin nu \( u \) = v }$.
  - #emph[Boundary checks (`proof_checks.py`)]: Verified all five author controls plus referee edge cases: (i) zero-length hit $zeta = epsilon$ with $T_(upright(r e m)) = 0$ (where $cal(Z)_c \( v \) = { epsilon }$ for exact carry `17|x` and $cal(Z)_c \( v \) = nothing$ for wrong carry `19|x`, and Prop. 22's empty sum $ell_(upright(T F)) = 0 < ln 2$ holds vacuously); (ii) empty value `u = b""` with right residual `|rest`\; (iii) overlapping delimiter `aa` with carry `a` and token `ab` governed by first hit (`u = b""`, `r_tail = b"b"`); (iv) multi-byte UTF-8 split validly across carry and token (`0xC2` + `0xA3 17|x` $arrow.r$ `£17`) versus truncated invalid UTF-8 (`0xC2` + `|x`, rejected); and (v) Lemma 18 prefix-freeness including the empty prefix, Theorem 19 equivalence, Proposition 20's document-level `iff`, and Corollary 21.
+ #strong[`P1-R2` --- Symmetric vs.~deployment checkpoint selection and realized free-running cost counts (Sec. 4.4, 9.1--9.2, Table 3, Sec. 12; pp.~8, 16--19, 24)]: #strong[Resolved.]
  - #emph[Verification]: Section 9.1 now states unambiguously that the conventional training pass never executes the repeat. Section 9.2 retains arm-symmetric checkpoints $theta_S \, theta_D$ for the nine-cell factorial ($I_S \, Delta_(upright(o b j)) \, I_D$) while defining separate deployment checkpoints $theta_S^(upright(d e p))$ (stock-only validation) and $theta_D^(upright(d e p))$ (repeat-arm validation) for $Delta_(upright(t r a i n)) \, Delta_(upright(r e c i p e))^(=) \, Delta_(upright(r e c i p e))$ in Table 3, explicitly flagging selection-procedure effects. Sections 4.4 and 12 distinguish matched calls #emph[per selected position] from arm-specific realized free-running counts $T_r \, n_(P \, r)$ ($L T_r$ vs.~$L T_r + n_(P \, r)$, reported per arm).
+ #strong[`P1-R3` --- Eq. (19) typography, rollback semantics, sharpened Prop. 26(3), `refs.bib`, and `README.md` (pp.~11, 21--22, 27)]: #strong[Resolved.]
  - #emph[Visual & rebuild check]: Eq. (19) (p.~21) renders cleanly as $Delta_w \( n_1 \, dots.h \, n_m \) = sum_j w_j mu_D \( n_j \)$ with zero subscript collapse. Paper I fits cleanly on 27 pages.
  - #emph[Rollback check]: Definition 17 (p.~11) now sets $omega_i^r \( zeta \) = tack.t$ only when the step halts (both candidates invalid), and specifies that a valid rollback uses the stock winner and stock cache entry $kappa^(\( 0 \))$, making $upright(C o m m i t)_r$ and Theorem 19 consistent with Theorem 9(P3) (`proof_checks.py` confirms valid rollback can satisfy $E^r \( v \)$ while double-invalid halt fails $E^r \( v \)$). (See Section 4 for one non-blocking prose echo below Theorem 19.)
  - #emph[Sharpened Prop. 26(3) rederivation (p.~22)]: Assuming $1 lt.eq n_f lt.eq n_max$ a.s., each centered numerator term $Z_j = n_j \( D_j - Delta_(upright(p o o l)) \)$ satisfies $bb(E) \[ Z_j \] = 0$ and lies in $\[ - n_max \( 1 + Delta_(upright(p o o l)) \) \, thin n_max \( 1 - Delta_(upright(p o o l)) \) \]$, whose width $2 n_max$ is exact and independent of $Delta_(upright(p o o l))$. Dividing ${ \| m^(- 1) sum_j Z_j \| lt.eq 2 n_max sqrt(ln \( 2 \/ alpha \) \/ \( 2 m \)) }$ by $overline(n) gt.eq 1$ inside the event proves $\| hat(Delta) - Delta_(upright(p o o l)) \| lt.eq \( 2 n_max \/ overline(n) \) sqrt(ln \( 2 \/ alpha \) \/ \( 2 m \))$ and recovers Part 1 identically at $n_max = 1$ (verified in `proof_checks.py`).
  - #emph[Bibliography & provenance]: Unused `vaswani2017` removed; `clopper1934` added with DOI (`10.1093/biomet/2​6.4.404`); DOIs added for `chaloner1995` and `howard1966`\; `README.md` accurately separates WP-0043 score records from WP-0041 provenance.

=== 3.2 Paper II (`P2-R1`--`P2-R4` and Two-Policy Bound)
<paper-ii-p2-r1p2-r4-and-two-policy-bound>
#block[
#set enum(numbering: "1.", start: 4)
+ #strong[`P2-R1` --- Typesetting of all 22 affected formulas and ratios (pp.~6, 10, 12, 17)]: #strong[Resolved.]
  - #emph[Visual inspection]: Every single Round-2 target was visually checked at high resolution on the rendered PDF pages: Eq. (6)--(7) (`Q_b(a; \pi, \eta)`, `V_0(\pi, \eta)`, `V_b(\pi, \eta)`, `V_{b-1}(u_{a,o})`, p.~6); Eq. (8)--(11) (`r_p(d)`, `p_g(h)`, `q_g(h)`, `r_p(d_q)`, `r_p(d_p)`, `r_q(d_q)`, `r_q(d_p)`, `J_P(u_Q)`, `J_P(u_P)`, `J_Q(u_Q)`, `J_Q(u_P)`, p.~10); §8.1 and Eq. (12) (`E_\theta(z)`, `F_\theta(E_\thet​a(z))`, `L_k(\theta; z, y)`, p.~12); and all three p.~17 ratios (`(\sum_f n_f D_f)/(\sum_f n_f)`, `w_f = n_f/(\sum_g n_g)`, `\mathbb{E}[n_f D_f]/\mathbb{E}[​n_f]`), plus Eq. (18) (p.~18). All render crisply with unambiguous precedence and zero overlaps.
+ #strong[`P2-R2` --- Range-$Lambda$ contrasts, exact miscoverage, rare harms, and paired cost ceilings (Sec. 10, p.~17)]: #strong[Resolved.]
  - #emph[Rederivation (`proof_checks.py`)]: Eq. (17) generalizes to $overline(D) plus.minus Lambda sqrt(ln \( 2 \/ alpha \) \/ \( 2 m \))$ for any contrast $sum_i c_i = 0$ with $Lambda = sum_i \| c_i \|$. All reported widths and sample sizes verify exactly ($Lambda = 2$: `0.3507` at $m = 60$, `0.1358` at $m = 400$, `2,952` for `0.05`\; $Lambda = 4$ for Eqs. 14--15: `0.2716` at $m = 400$, `11,805` for `0.05`), as do the exact $plus.minus 2$ binomial miscoverage probabilities (`0.17694194` for narrow width vs.~`0.00589105` for valid width).
  - #emph[Rare harms & cost ceilings]: Exact Clopper--Pearson upper bound $1 - alpha^(1 \/ m)$ (`2,995` for $p lt.eq 0.001$ at one-sided $alpha = 0.05$) properly upper-bounds family critical-rate increase. Single-arm family-mean charge and zero-baseline increments in $\[ 0 \, C_a \]$ ($C_a = b c_max$) take width $C_a$, while paired differences between two paid arms in $\[ - C_a \, C_a \]$ explicitly take width $2 C_a$.
+ #strong[`P2-R3` --- Checkpoint selection and shared parameter vector $theta$ (Sec. 8.1--8.2, pp.~12--13)]: #strong[Resolved.]
  - #emph[Verification]: Eq. (13) now uses shared $Phi_theta$. Section 8.1 specifies the arm-symmetric Reader-validation selector for Eq. (14) (mean of $k = 0$ and $k = K$ exact-string rates, earliest-step tie-break), the separate deployment-depth pairing (explicitly labeled for selection-procedure effects), the finite-grid simultaneous deviation bound $sqrt(ln \( 2 M_v \/ alpha \) \/ \( 2 m_v \))$ without independence across candidate scores, and the exact factor-of-2 ranking-regret bound $A_(j^(*)) - A_(hat(j)) lt.eq 2 t$ (tightness verified in `proof_checks.py`).
+ #strong[`P2-R4` --- Dangling reference, Thm. 8 proof, MAC dimensions, and conditional vs.~marginal learned-score residuals (pp.~7, 11, 14--15, 18)]: #strong[Resolved.]
  - #emph[Dangling reference & Thm. 8]: `"part 3"` on p.~11 is replaced by `"the KL bound"`. Theorem 8's proof (p.~7) uses feasible set $cal(A) \( eta \)$ (consistent with $min nothing = + oo$ on p.~6) and states deterministic tie-breaking (stop first, then fixed query order).
  - #emph[MAC ledger verification (`proof_checks.py`)]: Using the exact dimensions newly stated on p.~14 ($P = 64$ patches of $16 times 16 times 3$, $d = 512$, $L = 4$ encoder layers with $d_(upright(f f)) = 2048$, $T = 16$ readout positions, $V = 96 + 1 = 97$), every reported integer reproduces identically: encoding $64 dot.op 768 dot.op 512 + 4 \( 4 dot.op 64 dot.op 512^2 + 2 dot.op 64^2 dot.op 512 + 2 dot.op 64 dot.op 512 dot.op 2048 \) = 847 \, 249 \, 408$\; cached K/V $2 dot.op 64 dot.op 512^2 = 33 \, 554 \, 432$\; tied visual pass $16 \( 2 dot.op 512^2 + 2 dot.op 64 dot.op 512 + 2 dot.op 512 dot.op 2048 \) = 42 \, 991 \, 616$\; readout $16 dot.op 512 dot.op 97 = 794 \, 624$\; $k = 0$ total $924 \, 590 \, 080$\; $k = 3$ total $1 \, 053 \, 564 \, 928$\; ratio $1.139494 approx 1.1395$.
  - #emph[Conditional vs.~marginal learned-score residuals (p.~18)]: The authors' mathematical qualification of our Round-2 remark is #strong[exact and accepted]. Conditional on prespecified covariates and frozen predictions $p_j$, each binary residual $Y_j - p_j in \[ - p_j \, 1 - p_j \]$ has width #strong[1], giving valid conditional half-width $sqrt(ln \( 2 J_s \/ alpha \) \/ \( 2 m_(upright(a u d i t)) \))$ centered at the sample-conditional mean $1 / m sum_j \( mu_j - p_j \)$ (`proof_checks.py`: exact miscoverage `0.00589105 <= 0.05` at fixed $p_j = 1 \/ 2$). Unconditionally across random families with varying predictions $p_j in \[ 0 \, 1 \]$, residuals can span $\[ - 1 \, 1 \]$ of width #strong[2], where misusing width 1 yields `0.17694194` miscoverage on balanced Rademacher residuals while width 2 restores `0.00589105 <= 0.05` --- exactly as Section 10 now states.
+ #strong[Two-policy regret bound re-check (Paper II, Eq. 11, p.~10)]: #strong[Verified exact and sharp.]
  - #emph[Rederivation (`proof_checks.py`)]: For bounded total trajectory loss $f in \[ 0 \, C \]$ ($C = b c_max + \| J \| L_W$) shared across $P$ and $Q$, shifting by $C \/ 2$ gives $\| J_P \( u \) - J_Q \( u \) \| lt.eq C thin upright(T V) \( L_P^u \, L_Q^u \) = C thin d \( u \)$. Inserting $J_Q \( u_Q \) - J_Q \( u_P \) lt.eq 0$ proves $J_P \( u_Q \) - J_P \( u_P \) lt.eq C \( d \( u_Q \) + d \( u_P \) \)$, and `proof_checks.py` verifies exact attainment for every $upright(T V) = epsilon in \[ 0 \, 1 \/ 2 \]$.
]

#horizontalrule

== 4. Unresolved Issues, Optional Copy-Edits, and Scope Limits
<unresolved-issues-optional-copy-edits-and-scope-limits>
- #strong[Remaining claim-changing or readability-breaking errors]: #strong[None] in Paper I; #strong[None] in Paper II.
- #strong[Optional non-blocking proof-stage copy-edits] (do not alter any theorem, proof, or verdict; noted solely in case the original author edits before final-branch confirmation):
  + #emph[Paper I, p.~11 (commentary four lines below Thm. 19)]: `"If a step is invalid, \omega_i^r = \bot, and by Theorem 9 the arm commits the stock tuple or halts."` --- This echoes pre-revision wording; since Definition 17 (same page) already states $omega_i^r \( zeta \) = tack.t$ #emph[only] when the step halts (while a valid rollback uses the stock winner and stock cache entry), tightening this commentary line to `"If both candidates are invalid (step halt), \omega_i^r = \bot and by Theorem 9 the arm halts"` eliminates minor surface tension with Definition 17.
  + #emph[Paper I, p.~18 (`_Deployment_` paragraph) & p.~20 (Sec. 10.2)]: `_Deployment_` writes $theta_S$ where `_Selector_` (p.~17) and Table 3 (p.~19) designate $theta_S^(upright(d e p))$ for conventional deployment; similarly Sec. 10.2 refers to `"the conventional checkpoint \theta_S"` when listing contrasts that include both $theta_S$ and $theta_S^(upright(d e p))$.
  + #emph[Paper II, p.~20 (]Sources and reproducibility#emph[)]: Missing punctuation between the base SHA and `"the manuscript reservation is ..."`.
- #strong[Confirmed scope limits (not errors)]:
  - #emph[Purely mathematical / synthetic status]: Both manuscripts prove formal properties and verify finite constructed examples; zero physical documents, neural weights, OCR outputs, hardware latencies, or empirical gains are executed or claimed (`0` physical families, `0` qualified native captures).
  - #emph[Conditional inference scope]: Confidence intervals in both papers are conditional on frozen trained/selected/calibrated objects; multi-seed training variance (Paper I Sec. 10.3) and unequal-cap paid-arm cost differences (where paired cost range generalizes from $\[ - C_a \, C_a \]$ of width $2 C_a$ to $\[ - C_(a \, 2) \, C_(a \, 1) \]$ of width $C_(a \, 1) + C_(a \, 2)$) lie outside the stated single-seed and matched-cap derivations and are honestly bounded.
  - #emph[Support and parser assumptions]: Paper I Prop. 20 assumes an opening-to-first-closing-delimiter parser (with whole-document condition $\( W \)$ retained for non-prefix-local parsers); Paper II Thm. 14's KL bound requires $P_(H \, G) lt.double Q_(H \, G)$ on a common policy, and Eq. (11)'s two-policy bound requires path-law control on the unchosen policy $u_P$ as well as $u_Q$.

#horizontalrule

== 5. Verification Ledger
<verification-ledger>

#booktable(
  columns: (1.83fr, 0.98fr, 1.49fr, 1.01fr),
  align: (left, left, left, left),
  headers: ([Check Layer], [Executor], [Result], [Scope],),
  rows: (
    (table.cell(breakable: false)[Frozen archive vs.~`manifest.json` & Git `421e3b93...`], table.cell(breakable: false)[Referee], table.cell(breakable: false)[#strong[13/13] exact SHA-256 matches], table.cell(breakable: false)[Byte integrity of proof-return submission],),
    (table.cell(breakable: false)[Author finite checkers (`finite-checks.py`, `carry_checks.py`, `edition_checks.py`)], table.cell(breakable: false)[Author scripts re-run by referee (`python -I -S -B`)], table.cell(breakable: false)[#strong[Exit 0] (241 checks; 5 controls + 1,248 scans; edition checks)], table.cell(breakable: false)[Author constructed examples],),
    (table.cell(breakable: false)[Deterministic Typst rebuild + `build.py --check-only` + PyMuPDF/regex audit], table.cell(breakable: false)[Referee], table.cell(breakable: false)[#strong[Byte-identical] both PDFs, 0 warnings, 0 overflows, 0 broken refs, 0 subscript-call bugs], table.cell(breakable: false)[Typography, layout, cross-references],),
    (table.cell(breakable: false)[Visual page inspection], table.cell(breakable: false)[Referee], table.cell(breakable: false)[#strong[26 high-DPI pages + 5 contact sheets] inspected], table.cell(breakable: false)[All modified/formerly corrupted equations and tables],),
    (table.cell(breakable: false)[Independent Round-3 finite checks (`docs/reviews/WP-​0048/proof_check​s.py`)], table.cell(breakable: false)[Referee (`python -I -S -B`, stdlib only)], table.cell(breakable: false)[#strong[3,374/3,374 assertions passed]], table.cell(breakable: false)[Independent rederivation & boundary cases],),
    (table.cell(breakable: false)[Prior immutable referee suites (`referee_checks.py`, `revision_checks.py`)], table.cell(breakable: false)[Referee (`python -I -S -B`)], table.cell(breakable: false)[#strong[11,019/11,019 and 48/48 passing] (unchanged)], table.cell(breakable: false)[Continuity across Rounds 1--3],)
  ),
)
