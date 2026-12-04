# Two mathematical manuscripts (draft for independent review)

| File | Role |
|---|---|
| `Paper-I.typ`, `Paper-I.pdf` | *Supervised Post-Training and Output-Fed Final-Block Depth as Separately Identified Factors in Autoregressive Reading of Printed Fields* |
| `Paper-II.typ`, `Paper-II.pdf` | *Costed Evidence Acquisition for Printed Ledger Fields: Restricted Information, Calibrated Observation Kernels and Anchored Refinement on Pixel-Identical Crops* |
| `style.typ` | Shared typography, theorem environments, equation numbering and references |
| `refs.bib` | Bibliography used by both papers (IEEE style) |
| `finite-checks.py` | Exact rational-arithmetic reproduction of every constructed number in both papers |
| `build.py` | Compiles both papers twice and verifies the PDFs |

Manuscript author: eLedgerCare research role `eld-owner-probe`, written by
Claude Opus 5.5 (Anthropic), an AI system. No human authorship is claimed.

## What the numbers are

Every example in both papers is constructed. These include the toy decoder, the
58-total invoice, the same-source smudge model, the misspecification and
support-failure examples, the scalar refinement model, and the accounting and
planning calculations. None of them is a measurement. No OCR engine, model,
accelerator, GPU, training run or real document was executed or used.

The only project observations quoted are earlier, read-only records,
identified in each paper's closing note: the controlled structured-coverage
diagnosis, the one-field feasibility research and verification, the
stock-observer verification and the runtime-provenance disposition.

## Reproducing the checks

The finite checks need only the Python standard library:

```sh
python -I -S -B finite-checks.py            # prints "all 193 checks passed" on stderr
python -I -S -B finite-checks.py --json OUT # also writes every checked value to OUT
```

The script exits non-zero on the first failed assertion. It uses
`fractions.Fraction` throughout. Decimal figures quoted in the papers, such as
Hoeffding half-widths, power figures and `ln`/`sqrt` values, are rounded to
four places by the script before comparison.

The enumerations it runs are listed below:

- the change-of-winner theorem on a 15,625-case grid: 5,415 winner changes,
  0 violations, 65 boundary changes;
- the forced-state field characterisation on 2,401 documents: 0 mismatches,
  174 documents where the first token agrees but the field differs;
- the finite Bellman recursion for budgets 1 to 3 under the exact and the
  9/10 kernels.

## Rebuilding the PDFs

Requirements: the Python binding `typst==0.14.9`, which reports the bundled
compiler as Typst 0.14.2, and PyMuPDF for verification. The build ignores
system fonts, so the only fonts embedded are those bundled with the compiler:
Libertinus Serif, New Computer Modern Math and DejaVu Sans Mono.

```sh
python -I -S -B build.py --python PATH/TO/python-with-typst [--preview DIR] [--check-only]
```

`build.py` compiles each paper twice, compares SHA-256 values and records
compiler warnings. It then checks with PyMuPDF that:

- all fonts are embedded;
- no raster images are present;
- page numbers are present;
- the metadata is set.

It prints a JSON report and exits 0 only if every check passes. Each source
sets `document(date: none)`, so the PDF carries no creation or modification
date. Rebuilding unchanged sources with the same compiler gives byte-identical
PDFs, and the build observed this for both papers.

Draft build as committed (Python 3.12.10, binding 0.14.9):

| PDF | Pages | SHA-256 |
|---|---|---|
| `Paper-I.pdf` | 20 | `fd0f957a0d791c8a72b2f9b681f9c93daf20330b6d246c954d323488ecf4f478` |
| `Paper-II.pdf` | 15 | `dfac2f11906656bab222a256d9416e1cb481d98cbdbba26c069bd2d09fb0696a` |

A different compiler version may change layout bytes without changing content.

## Known limitations of this draft

- Bibliographic details were written from the author's knowledge, without
  online verification. DOIs are given only where they were supplied or held
  with confidence. The other entries carry an arXiv URL or no identifier.
- Hoeffding intervals are deliberately conservative. Variance-adaptive
  alternatives are mentioned but not developed.
- The F07 processed-score margins quoted in both papers come from the earlier
  one-field feasibility records. They were not recomputed here.
