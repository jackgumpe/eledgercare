# Disposition of the Linux scheduling paper

The document is accepted as a proposal. The [first edition](https://github.com/jackgumpe/eledgercare/tree/669e05728c1870029efd3af5c961925a336a886b/docs/research/WP-0095) remains in history. The [final paper](../../research/WP-0095/scheduling.pdf) at `a2075afd9826069639f408b67a3433ca1309b458` includes corrections made in response to the independent inspection.

## Review and amendment

| Review | Finding and disposition |
| --- | --- |
| [Opus /001](../../agent-reports/eld-owner-probe/WP-0095/001_2026-12-26_review_eld-owner-probe.md) · [receipt](source-review.json) | Required the issue-order correction. Accepted the history and limitations. See the counterexample on page 4. |
| [Neon /002](../../agent-reports/eld-math-reviewer/WP-0095/002_2026-12-26_review_eld-math-reviewer.md) · [receipt](math-review.json) | Reconstructed the single-task reversal, graph ranking failure, pipeline and phase examples, mask counts and timing scales. Requested clarification of multi-operation ordering, pool-specific lifetimes and raw versus balanced medians before any future challenge. |
| [Opus /004](../../agent-reports/eld-owner-probe/WP-0095/004_2026-12-26_review_eld-owner-probe.md) · [receipt](runtime-recheck.json) | Accepted the FIFO correction, capacity and other changes. Recommended explicit repetition of the issue times, adjustment of phase subscripts and corrected page numbers. All three editorial corrections are included in the typeset edition. |
| [Neon /005](../../agent-reports/eld-math-reviewer/WP-0095/005_2026-12-26_review_eld-math-reviewer.md) · [receipt](math-recheck.json) | Accepted the amended mathematics. Independently recovered the issue-order example, half-millisecond distinction and timing scales. For any later challenge, retain the fixed dispatch order and gate device admissibility on the earlier issues. |

Only ordinary CPU tasks may fill an earlier gap in the heuristic. Device tasks have to retain their single issuer’s order. The new two-task check obtains 11 ms if a later task can slip past the first and 14 ms with issue order enforced. The first schedule is illegal on this stream. The independent CPU and GPU branches of page 5 still reverse at 4 ms. Half-millisecond ticks also admit the 4.5 ms counterexample to graph ranking. The revision clarifies queue estimation costs, CPU affinity limits and the scale of the pipeline example. Each pool now counts buffers from the start of their producer through the last user. The revised timing note distinguishes median pair differences from medians after balancing opposite orders. Recomputing those latter values gives −7.938 ms for WP-0093 and +12.651 ms for WP-0094.

The independent rechecks apply to `e82651f1f9075aff9f0fe673cfe3a9acff90ed03`. The chair then made the three editorial corrections suggested in /004. Page 6 restates the issue times already fixed in the stream example. Page 8 sets the placement argument outside the phase subscript. Page numbers now appear without the extra leading zero. The unchanged arithmetic checks and the release PDF checks below passed again. Comparing the two renders at 108 dpi outside the footer showed identical body pixels on every page except 6 and 8. I inspected those two pages at higher magnification and verified the argument sizes, subscript placement and all 17 numbered footers. No scheduling rule changed at this step.

The initial Neon process ended with status 143, with no output or session identifier available. Cause and usage are unknown. Both the CLI and wrapper had exited. The checkout was clean. A fresh invocation on the same provider inspected the unchanged first edition. The initial [receipt](math-review.json) records both attempts.

## Checks of the frozen edition

The [manuscript](../../research/WP-0095/scheduling.typ) and [paper](../../research/WP-0095/scheduling.pdf) are from `a2075afd9826069639f408b67a3433ca1309b458`. Their respective SHA-256 digests are `e07eae1be383ed3e69636e12ba990ef6baf5012c7545c4b5b24a5cba2b3cb674` and `c5475480fed96834e22d99fc0781a9a0732250b953232444f7d68f36f57f7a34`.

| Operation | Observed result |
| --- | --- |
| `python3 -I -B docs/research/WP-0095/check.py` under CPython 3.12.3 | All five recorded studies matched. Reconstructed example arithmetic, including the rank counterexample, and enumerated the 66 pairs and 160 triples on distinct cores. Both proposed mask rows cover each ID exactly once. |
| [Rebuild procedure](../../research/WP-0095/README.md) with Python typst 0.14.9, embedded Typst engine 0.14.2 and system fonts disabled | Two clean builds, no warnings and identical PDF bytes. The separate copy also rebuilt by itself. |
| PyMuPDF 1.26.7 document inspection, text extraction, link and outline traversal, page rendering at 144 dpi and visual review of layouts | 18 letter pages, 17 section bookmarks, 40 internal jumps to the intended pages and 22 citation links to ten distinct addresses. No text outside page bounds, no replacement glyphs, no repair or renderer warnings. Matched all five repository targets to their pinned files. Access to those links may require project credentials. |
| `pdffonts scheduling.pdf`, `pdftotext -layout scheduling.pdf <scratch-file>` and `gs -q -dSAFER -dBATCH -dNOPAUSE -dPDFSTOPONERROR -sDEVICE=nullpage scheduling.pdf` in the paper directory, with text extraction directed to private scratch | Six font subsets embedded with Unicode maps, text on all 18 pages and Ghostscript 10.02.1 exit zero. |

Poppler 24.02.0 `pdfinfo` returned zero and reported a type warning on the catalog’s `/Suspects false`. In memory, the same tool warned with false and accepted true or null. The published file retains the original Typst catalog. Both MuPDF and Ghostscript processed it cleanly. This metadata diagnostic did not affect rendering, contents or reproduction. The [Poppler handling of this flag](https://skia.googlesource.com/third_party/poppler/+/fd49d61eff79bcd04dcef5f29ad4b083ece37f92/poppler/Catalog.cc) illustrates the distinction.

No policy was fitted or executed, and no instrumented or ordinary OCR run was made. The arithmetic checks use stored records and constructed examples only.
