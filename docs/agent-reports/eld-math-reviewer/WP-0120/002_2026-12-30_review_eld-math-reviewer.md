# WP-0120 / 002 · Independent mathematical and evidence review

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0120/002_2026-12-30_review_eld-math-reviewer.md` · **Category** review · **Author** `eld-math-reviewer`
- **Reservation** INDEX WP-0120 /002 · **Status** `accepted` · **Next owner** `eld-coordinator` (/003)
- **Route** Requested Gemini 4 Neon `xhigh` via Antigravity CLI. Active model Gemini Neon, applied effort not exposed, session `aea23f1b-2f55-4494-af36-932f03ffaf6a` recorded by chair.
- **Environment** Offline Linux CPU, isolated CPython 3.12 · `2026-12-30T01:10:41Z`
- **Checkout** `jackgumpe/eledgercare` · `review/wp-0120-math` · `w120-gemini` · inspected `f9da6905cfdd9fdb0e69098d986a859d3e055e22` (sole change is this report, chair publishes verbatim, receipt pending)

## Disposition and summary

**Accepted with no release blockers.** Keep A as comparator, test horizontal spacing first for B generation, keep lazy one-step rollback (`W1`) as strongest competitor, and keep the duplicate-opening view as a separate offline diagnostic. My WP-0119 /002 review proposed splitting 196 and 197 offline, and I authored no WP-0120 work.

## Mathematical and evidence checks

All nine archived decisions reproduced on scores, repeat and page masks, and ranks. At WP-0119 196, horizontal spacing picks ID `262` (two spaces) at ranks 44 aligned (2.25 below newline) and 12 moved (4.0625 below) before any unknown, impossible-byte, or control barrier, with verified seven-ID `<FORK>` witnesses, while preserving `w62` 864–865 (`262` then `883`) and A controls (`171`, `319`).

Both held rules fail 0/2 on WP-0119. Immediate digits stop at unknown prefixes (ranks 345, 156), still stop at ID `174` (`0xEF`, fullwidth-digit prefix, ranks 676 and 156) after the 17,651-prefix Unicode 15.0 proof leaves 78 open prefixes, and break `w62` 864 at added ID `128819` (rank 52). Vetoing `<BLOCK>` at 197 stops at `<PAGE>` (rank 3 on both). Below barriers, unterminated `171` fixes `{171}` inside aligned `[167, 179]`, whereas single-digit `1` or `\uff11` (111 tops) misses moved `[314, 326]` and `0` leaves all 999 tops open.

Omitting `ids[197:202]` yields reversible 379-ID views passing 6/6 orders and 703 tops (`210.739 pt` aligned, `389.622 pt` moved) with zero 35-ID repeats, while omitting `ids[191:197]` recreates four aligned hits and one moved hit. Raw B stays 4/6. Views lack generated logits and cannot block stale tops or copied payloads without truth.

Fable's bound `0 <= E[F] - E[W1] <= (1-q)d` holds under determinism, shared early stopping, and a double-alarm fallback not reverting to a discarded `c1` cache (recomputation breaks non-negativity). Its `F extra = 1` on `w62` 864 assumes an unverified second survivor before rank 52.

## Strongest objection

Ranking horizontal spacing above `W1` rests on avoiding rollback complexity, not empirical separation. Both pick `262` on all three completed B histories, yet no post-`262` continuation exists on WP-0119 (where `262` makes zero numeric progress and can still restart) and no control tests a working newline that horizontal spacing permanently discards.

## Verification, gaps, and optional edits

Supplied readings covered routing, `assignment.md`, `plan.md`, `choices.md`, `rank120.py`, `independent.py`, `results.txt`, `countercheck.txt`, `/007`, and WP-0118/WP-0119 pins. Directly read `/004`–`/006`, contributing memos and scripts, `test120.py`, `offline-inputs.sha256`, `formats.py`, `headings.py`, `bytes119.py`, `probe118.py`, `grade119.py`, and `layout119.py`. Executed all ten exact commands (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, `sha256sum --check --quiet docs/coordination/WP-0120/offline-inputs.sha256`, and `python3 -I -B` on `progress120.py`, `watch120.py`, `alternatives120.py`, `rank120.py`, `test120.py`, and `independent.py`). All exited zero on clean `review/wp-0120-math` at `f9da6905cfdd9fdb0e69098d986a859d3e055e22`, verifying 518 offline hashes and matching `results.txt` and `countercheck.txt`. No denials occurred. Tokenizer extraction behind `pieces.json` outside archived `parts` and past rank 1024 stays chair-verified by scope (all policy choices stopped by rank 676).

Optional non-blocking edits are stating the fallback and `w62` second-survivor premises on Fable's bound, noting `rank120.py` bundles the byte proof into `horizontal` (`take@37` on `118/8/196` versus stopping at rank 9 under unchanged uncertainty), and verifying or softening the unlogged five-prefix count on aligned 196 when adding `verification.md` and the PDF.
