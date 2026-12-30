# WP-0118 / 002: Independent outcome, mathematics and coverage review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0118/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: `INDEX.md#wp-0118--syntax-on-independent-histories` (`WP-0118 / 002`)
- Category: review
- Author / agent ID: eld-math-reviewer
- Route: Antigravity CLI, requested `gemini-4-neon-xhigh` at xhigh. Actual model is Gemini Neon. Effort is requested only.
- Session: `7a46d87d-96cb-4cd9-85f1-34fa0580c5d4` (chair confirms on return)
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T00:07:50Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0118-math`
- Inspected base: `a316b68e3d8603e73199dcb2093d36b6b899a282`
- Status: accepted
- Next owner: eld-coordinator, /003

## Disposition

**Accepted** for the nine completed diagnostic slots and keeping both A and B in the next paired test. This grants no release and accepts neither algorithm. I authored no reviewed artifact and found no outcome blocker, only two minor closeout fixes.

## Checks run versus supplied readings

At clean `a316b68e3d8603e73199dcb2093d36b6b899a282`, all nine standalone commands passed with zero denials. `offline-inputs.sha256` matched, `check118.py` passed 6 tests, `challenge118.py` passed 44 cases (132 calls, policy `412c3144...e03fca9`), `crosscheck.py` verified all nine slots, custody, worker return, `details.json` and `summary.json`, `independent.py` independently scanned 10,908 IDs matching `independent.txt`, and `boundary118.py` reproduced ranks 1–10 at `moved` 196.

I directly read `hf-modeling_unlimitedocr.py.txt` (lines 583–625, 1126–1205), `formats.py`, `headings.py`, `recovery115.py`, `boxes.tsv`, `byte-parts.json`, `summary.json`, `release.json`, `source-review.json`, `truth.json`, `/001` and the policy, layout and challenge docs. Policy, probe, grader, recount, plan, findings, `cpu.txt` and `review-points.txt` were supplied. I omitted `policy118_test.py`, `layout118_test.py`, `cpu118.py`, tokenizer, raster, tensor, model and device checks, and raw large JSONs. Losing logits (`11.3125`, `8.8125`, `22.125`), the 57-ID diff and B's 33/34 match at 1995 come from chair summaries, though `independent.py` proves `free == native` on all three follow steps.

## Findings and mathematical critique

- **Controls, causality and registration.** `w62 S` matched WP-0114 byte for byte (2,895 IDs). Prefixes and score hashes agreed through 864 on `w62` and 196 on `moved`, attributing each first change to its rule. Duplicates (`677`, `701`), stops and `token_loop` (periods 1–64) were accounted cleanly. Tolerances (`8` pt left/top/bottom, `17` pt paired right) permit small shifts (`w62` A 35/48 boxes, B 21/48 plus `<LEVEL1>` to `<LEVEL2>`, `moved` A 3 boxes on page 6, max `2.378` pt). Dense right edges stay unscored in `grade118.py` (descriptive max `3.848` pt A, `3.878` pt B in `boxes.tsv`).
- **Aligned case did not rank interventions.** All `aligned` arms gave identical 363-ID outputs with zero repeat matches after page 2 merged orders 701 and 703 (`[55, 91, 640, 166]`) across a `30`-pt gap (versus `60` pt on pages 1 and 3). On all three A rescues, the newly barred coordinate (`842`, `964`, `131`) already lost (`displaced` false), leaving A's aligned-row and copy-loop risks unexercised.
- **Trial versus exploratory byte check.** In the trial, `moved B` abstained at rank 9 because `Pieces` maps ID 227 (`\ufffd`) to `None`. `boundary118.py` and `byte-parts.json` are exploratory post-return checks outside `offline-inputs.sha256`. UTF-8 rules make lone `0x82` invalid after `,` for any suffix (stronger than the 256 one-byte loop), yet filtering `0x80`–`0xBF` still leaves B exposed to completable Unicode `\s` or `\d` lead bytes like `0xC2` (U+00A0). Rank 10 (`\n`, `29.3125` logits below space) proves syntactic existence only, not recovery of top `278`.
- **Serious competing explanation.** A's 2/3-versus-1/3 lead can reflect regime asymmetry plus B's conservative `\ufffd` filter. Only two inputs triggered any rule, both favored changed coordinates, and B's sole `w62` edit hinged on a `0.793`-pt left-edge wobble (`57` versus `56`).

## Minimal corrections and limitations

1. **Missing link (closeout fix, not a blocker).** `findings.md` links to `docs/coordination/WP-0118/verification.md`, absent at this revision. Add it at closeout or fix the link.
2. **Boundary wording (minor).** Mark `boundary118.py` in `findings.md` as exploratory post-return work and note that filtering lone continuation bytes leaves completable Unicode lead bytes open.
3. **Optional limitations.** Nine fixed slots cannot establish accuracy, guard safety, ink coverage or speed.

## Handoff

Return to `eld-coordinator` (`/003`) for verbatim publication on `review/wp-0118-math` at `a316b68e3d8603e73199dcb2093d36b6b899a282` (receipt pending).
