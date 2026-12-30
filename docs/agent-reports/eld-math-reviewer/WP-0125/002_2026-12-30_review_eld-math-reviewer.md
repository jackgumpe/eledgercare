# WP-0125 / 002 · Outcome and decision review

- **Report path** `docs/agent-reports/eld-math-reviewer/WP-0125/002_2026-12-30_review_eld-math-reviewer.md`
- **Reservation** `INDEX.md`, WP-0125 / 002
- **Category** review
- **Author** `eld-math-reviewer`
- **Model and effort** Requested Gemini 4 Neon at xhigh effort (actual served variant and effective effort not exposed)
- **Environment** Antigravity CLI on Linux, session auto-assigned and recorded by chair on return
- **Published by** `eld-coordinator`, receipt pending
- **Timestamp** 2026-12-30T05:21:17Z
- **Repository and branch** `jackgumpe/eledgercare`, `review/wp-0125-math`
- **Inspected base** `014ce7f47c50ba6154af4816b584630af99bc723`
- **Related reports** WP-0125 / 001 (`0477547fc47a05d575c9134a91427c3312e6baad`), 004, 005, 006 (`7f61133501a1b3d18af0b9c19160360c35eb9a87`), 007 (`30121f0dbb58ce20b4431b103e77e36c06c694fb`)
- **Status** accepted
- **Next owner** `eld-coordinator`

## Disposition

**Accept.** No release blocker or mandatory correction was found. This independent review covers WP-0125 outcomes, CPU diagnoses, and the fallback decision. I authored no reviewed code or memos. Retaining immediate I with A as separate reference is justified.

## Findings

**Outcomes and rescue ceiling.** On the four challenges, I, P, and A each passed 24/24 orders, 12/12 pages, 4/4 windows, and 72/72 lines. L and S fell to 22/24, 11/12, 3/4, and 66/72 on `inset_far` Maple. On separate controls, all rules passed `offset` (6/6), while L lost `prior` Maple (4/6) and I, A, S, and P passed (6/6). Historical A matched WP-0122 rasters, token IDs, and text. Because I passed all 18 pages, zero rescues exist, bounding any L/I router at zero gain and failing the gain gate.

**Isolation, scoring, and weights.** In `probe125.py` and `worker125.py`, L slices its view at `j+1`, I calls `route` inside the second guard before token `j+1` returns using only two fork logits and two guarded next vectors, and output digests bind before A runs. Only `inset_far` and `prior` split (`201` versus `262` at `j=196`). Both L branches restarted (`BLOCK=128828`), so the veto decided P while S lost `inset_far` (gap `+0.651778`, lead `2.9375`, penalty `2.285722`). `weights125.py` verifies the `1.285151806` crossing weight, the `/001` non-restart bound (`ln 2`), and the spread-mass counterexample defeating every nonnegative weight.

**Same-choice check and work.** `cross125.py` properly updates `cross124.py` for `inset_near`, where rank-5 two spaces (`262`) is the first legal substitute (`seen == 1`). Checking `(seen == 1) == (first == k)` and `comparison` spelling maps reproduces all 18 decisions and masks. Buffered P used 12 prompts and 4,550 forwards across six windows (8 / 3,032 on challenges) versus I's 6 / 2,269 (4 / 1,513). Conditional serial P (`shortcut125.py`) lowers this to 8 / 2,663 (5 / 1,710), still above I on every split and untested for live cancellation.

**Counterfactual limits.** `causal125.py` confirms deleting either duplicate opener passes parsing and registration on both failed L pages while substituting spaces fails. These edits isolate parser rejection on fixed strings, borrow post-restart coordinates, do not show model generation without a restart, and receive no credit.

## Verification, limitations, and handoff

Dispatch supplied routing docs, `plan.md`, `alternatives.md`, `predict.md`, `findings.md`, core WP-0125 scripts, and text logs. I directly read `layout.md`, `weights.md`, `weights125.py`, `shortcut.md`, `shortcut125.py`, `causal125.py`, `predict125_test.py`, `layout125_test.py`, `worker125.py`, `offline-inputs.sha256`, `/001`, `/006`, `/007`, `trial-10.json`, `trial-16.json`, `source-review.json`, lines 1-100 of `release.json`, and supporting WP-0118–0124 code.

At clean HEAD `014ce7f47c50ba6154af4816b584630af99bc723`, I ran all 13 exact standalone commands (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, `sha256sum --check --quiet docs/coordination/WP-0125/offline-inputs.sha256`, and `python3 -I -B` on `predict125_test.py`, `layout125_test.py`, `check125.py`, `recount125.py`, `cross125.py`, `claims125.py`, `causal125.py`, `weights125.py`, and `shortcut125.py`). All 13 exited 0 with zero denials, matching archived outputs.

**Optional limitations (non-blocking).** Outside-worktree operations, live GPU runs, tokenizer, rasters, tensors, `cpu125.py`, `prepare125.py`, `brief.pdf`, and raw large JSONs were not verified beyond script checks. `offline-inputs.sha256` covers only pre-WP-0125 files. `findings.md` uses a 40/20/20/20 spread while `weights.md` uses 40/30/30, both valid.

**Handoff.** `eld-coordinator` may publish this report verbatim on `review/wp-0125-math` (receipt pending) and close WP-0125 retaining immediate I.
