# Targeted computation and evidence acquisition for printed fields

Paper I studies conventional supervised tuning and the decision to repeat a decoder block at selected positions. Paper II studies which visual cell to acquire, how to price it, and what a reader can gain from more computation on identical pixels. The PDFs are standalone. Their mathematical conclusions are conditional; all new numerical observations are finite constructed checks.

## Reproduction

Use a Python 3 environment with the standard library to run the numerical companions.

```sh
python -I -S -B finite-checks.py
python -I -S -B carry_checks.py
python -I -S -B edition_checks.py
```

The main checker covers both papers’ worked cases. The boundary checker exercises complete tokens that carry characters across both the opening and the closing of a field. The edition checker includes finite sampling, cost, calibration, and signed family ranges. The referee’s programs are independent and live with its review.

The Typst sources, bibliography and shared style are included. To reproduce the PDFs, run `python -I -B build.py` in an isolated environment containing the Python packages `typst==0.14.9` and `PyMuPDF==1.26.7`. That binding embeds compiler 0.14.2. The build uses the bundled fonts and compiles twice to compare the resulting bytes. To inspect existing PDFs without recompiling, append `--check-only`.

## Authorship and evidence

Claude Opus 5.5 wrote both original manuscripts, revised Paper I, and expanded the main numerical checker. The existing eLedgerCare coordinator (Codex) coauthored the later revisions, especially the fixed-crop factorial, sampling bounds, and first-hit delimiter result, and wrote the boundary and edition checkers. Claude made the final local wording corrections (the rollback sentence below Theorem 19 and the deployment-checkpoint symbols in Paper I, and the closing-note punctuation in Paper II). Gemini 4 Neon reviewed the manuscripts independently as a non-author. The author response distinguishes these roles. The original pair is preserved at [4875fb30](https://github.com/jackgumpe/eledgercare/tree/4875fb3070f7fa29fd48a7356b3e2cefd4906379/docs/research/WP-0048).

WP-0011 compared fixed mappings of a reader’s output. WP-0041 identified the already-correct F07 field. The five numerical score margins came from the subsequent WP-0043 stock observer. WP-0043’s qualification did not pass, and WP-0047’s CPU records do not show a recognition outcome. None of these records supplies an eligible F07 recovery or an extra measured native decoder pass. The coordinator, not the manuscript author, checked the bibliography against publisher records: the DOIs for TrOCR, recurrent depth, Blackwell, Hoeffding, Clopper–Pearson, Howard and Chaloner–Verdinelli, and the JMLR record for Cawley–Talbot; it also matched the public arXiv titles and the Williams–Zipser and Chow DOI titles. The papers rely on those titles and scopes; nobody replicated the cited results. The bibliography distinguishes original results from textbooks or surveys.