# WP-0126 / 002 · Outcome and limit review

- **Report path** `docs/agent-reports/eld-math-reviewer/WP-0126/002_2026-12-30_review_eld-math-reviewer.md`
- **Reservation** `INDEX.md`, WP-0126 / 002
- **Category** review
- **Author** `eld-math-reviewer`
- **Model and effort** Requested Gemini 4 Neon at xhigh (served variant and effective effort not exposed)
- **Environment** Antigravity CLI on Linux, session auto-assigned and recorded by chair
- **Published by** `eld-coordinator`, receipt pending
- **Timestamp** 2026-12-30T16:36:21Z
- **Repository and branch** `jackgumpe/eledgercare`, `review/wp-0126-math`
- **Inspected base** `2448052287ae7ef072e1fb4c0e68c9644577924b`
- **Related reports** WP-0126 / 001 (`4829638920c62327e1f6d18c98ac83efc9ee5c1b`), 004, 005, 006 (`3849e8eeadbe1a7d7d388fbba37822abff207f3e`), 007 (`2aaec2f8511f22b003aba46b591f1dba1a1538fe`)
- **Status** accepted
- **Next owner** `eld-coordinator`

## Disposition

**Accept.** No release blocker or mandatory correction found. This independent review covers WP-0126 outcomes, CPU diagnoses, and retaining I with A as reference. I authored no reviewed code or memos. The 18-slot run met every custody, lease, memory, disk, and event limit (30 events, 7,418 MiB peak). Only the tested hypotheses failed.

## Findings

**Outcomes, ceiling, and costs.** On challenges, I, P, V, and A passed 24/24 orders (12/12 pages, 4/4 windows, 72/72 lines). L fell to 16/24 (8/12, 0/4) on all four Maple pages. S and peak K (`peak126.py`) matched at 18/24 (9/12, 1/4), losing y404, y444, and y464 Maple. `offset` had no fork (6/6 all, identical L/I/A), `prior` passed 6/6 except L (4/6), and A matched WP-0122 rasters, 378 IDs, and text. Zero rescues exist (0/12 challenges, 0/6 controls). Buffered prediction used 12 prompts and 4,566 forwards (8/3,048 challenges) vs I's 6 and 2,268 (4/1,512).

**Masks, margins, and bound.** `recount126.py`, `cross126.py`, and `claims126.py` reproduce 18 slots, 30 decisions, masks, and softmax masses. `probe126.py` and `worker126.py` pair L/I at `j=196`, route at `j+1` inside I's second guard without grades or future text, and bind digests before A. `grid126.py` confirms endpoints `+2.9375`/`-1.8125` and leads `+4.1875`, `+0.8125`, `+6.46875`, `+3.5`, falsifying decline via the `+5.65625` y444 jump with all leads above `ln 2`. Checking `/001`'s bound confirms `1/2<=q<=1` and `d>=0` require two non-restarts and `d<=ln 2` for `P!=V`. Every L emitted `BLOCK` (`128828`) at 197 (`q_L` 0.0363–0.0470), leaving zero quiet pairs. K scored unemitted token `30` on every L and its counterexample proves harmful switches. `/006` corrected `/004`'s WP-0125 /003 link.

**Counterfactual repair.** `repair126.py` reproduces 54 native grades. Opener deletion (R/K) restores all five failed L pages while LF-to-space (W) fixes none (16-edge Maple 703 MAE 2.9164 vs 3.1144 pt for I/A). Edits confirm parser rejection on fixed strings, borrow post-restart boxes, earn no credit, and do not prove native continuation.

## Verification, limits, and handoff

Dispatch supplied routing docs, `assignment.md`, `plan.md`, `alternatives.md`, `findings.md`, core scripts, and logs. I read `grade126.py`, `recount126.py`, `cross126.py`, `claims126.py`, `rescue.md`, `layout.md`, `peak.md`, `repair.md`, tests, `worker126.py`, `brief.typ`, `cross.txt`, checksum lists, `source-review.json`, `return.json`, `trial-1.json`, `release.json` (lines 1-150), `/001`, `/004`–`/007`, WP-0125 `/002`, WP-0123/0124 selectors.

At clean HEAD `2448052287ae7ef072e1fb4c0e68c9644577924b`, I ran all 19 standalone commands (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, three `sha256sum` checks, `predict125_test.py`, `layout126_test.py`, `rescue126_test.py`, `rescue126.py WP-0125`, `check126.py`, `grid126.py endpoints`, `recount126.py`, `cross126.py`, `claims126.py`, `rescue126.py`, `grid126.py`, `peak126.py`, `repair126.py`). All 19 exited 0, zero denials, matching archived logs.

**Optional limitations (non-blocking).** Live GPU runs, tokenizer, rasters, tensors, `cpu126.py`, `prepare126.py`, `parts126.py`, `brief.pdf`, and raw large JSONs remain chair-verified only. Shared flanks preclude population inference, and zero quiet pairs leave `d<=ln 2` untested.

**Handoff.** `eld-coordinator` may publish this report verbatim on `review/wp-0126-math` (receipt pending) and close WP-0126 retaining immediate I.
