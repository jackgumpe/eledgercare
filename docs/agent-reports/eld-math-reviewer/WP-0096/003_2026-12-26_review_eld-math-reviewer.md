# WP-0096 / 003 · Mathematical review of the finite scheduling result

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0096/003_2026-12-26_review_eld-math-reviewer.md`
- Reservation: `INDEX.md`, WP-0096 row 003
- Category: review
- Author: eld-math-reviewer
- Route: Antigravity CLI, requested `gemini-4-neon-xhigh` at `xhigh`, active Gemini Neon extra high, effort requested only
- Session: `39d8d791-53ad-4d2c-84d9-7591b1f61328` (recorded by chair)
- Published by: eld-coordinator, receipt pending
- Timestamp: `2026-12-26T17:52:11Z`
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0096-math`
- Inspected base: `a71ea00c30eee82886c79adffb52f43fe5eae723`
- Related: WP-0096 / 001, WP-0096 / 002
- Status: accepted (known-cost finite result only)
- Next owner: eld-coordinator

## Disposition

**Accept the finite known-cost scheduling result under the WP-0096 contract.** No blockers or corrections are needed. This is an independent review with no prior authorship.

## Checks and readings

At clean `a71ea00c30eee82886c79adffb52f43fe5eae723`, I ran `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `check.py`, `reproduce.py`, and `contrasts.py` (all exited 0). `check.py` matched 128 grids (44 feasible) and replayed 6,121 saved plus 3,398 constructed host steps. `reproduce.py` verified sealed digests, re-solved all 19 cases via `oracle.py`, replayed all three policies identically, and matched `scores.json` and `history.json`. `contrasts.py` passed every family check. I directly read `seal.json`, `prediction.json`, `release.md`, `cases.json`, `answers.json`, `predictions.jsonl`, `note.typ`, `scheduling.typ`, `/001`, and `/002`. Routing, contract, policy, judge, history, oracle, challenge README, findings, and score/history JSON were supplied.

## Mathematical reconstruction

Both `policy.joint` and `oracle.solve` are exact. `joint` enumerates nondecreasing start orders and placements, keeps unread buffers live, preserves GPU FIFO via exclusive positive-duration `I` dispatches, and jumps to the earliest fitting release. `oracle` searches tick starts topologically with a valid tail bound and separate tick validation.

Hand checks verify all 15 optima and 4 rejections. In `d80e`, `c774`, `20b7`, and `9ca2`, `w` first costs $3+\max(2+g,15)$ versus $3+\max(7+g,13)$ for `f` first, reversing from 16 (`f`, $g=5$) through an 18 tie ($g=8$) to 18 (`w`, $g \in \{9,12\}$). On `20b7`, upward rank picks `f` (16 over 14) and finishes at 19, a strict 1-tick win over a completed rank witness. Dependency `15fa` forces 23. Placement (`c5cb`, `93c2`) flips `a` from `J` (9 versus 12, lag 2) to `H` (12 versus 13, lag 6). FIFO (`13ad`, `41fd`, `a7d6`) forces `m` at 9 and `k` at 12, giving 18 and proving limit 17 infeasible. Forced issue order (`75e5`) requires $f_a \le s_b < f_b \le s_a$ (infeasible), while `5b2d` reaches 7. Caps cross feasibility at 10/11 host MiB (`0a76`, `108f`) and 6/7 device MiB (`6723`, `5289`). Waiting to tick 8 solves `0861` in 12 (heuristics abstain). Dropping host cap from 8 to 5 (`cd03`, `59bb`) flips `r` from `H` (14) to `J` (15).

## Custody, denominator, and limits

All policies received one identical anonymous payload without IDs or oracle access. Matching digests in `seal.json`, `prediction.json`, `predictions.jsonl`, and live files confirm candidate persistence. Every column covers all 19 cases, separating abstention from rejection (`joint` 15 optimal and 4 rejected, `rank` 12 optimal, 1 slower, and 6 abstentions with 2 feasible, `name` 9 optimal, 2 slower, and 8 abstentions with 4 feasible).

Non-blocking limits remain. Shared-host custody is procedural, and pre-opening Git chronology was not verified directly under read-only command limits. Only `20b7` separates `joint` from a completed `rank` schedule. All 6,121 saved host decisions had empty masks, so nonempty agreement rests on 8 constructed controls (2,879 masked steps). Unmemoized known-cost search shows neither scaling, online performance, live overlap, nor OCR speedup. No commands were denied, and no writes, GPU, model, or external work occurred.

## Handoff

Publish verbatim on `review/wp-0096-math` (receipt pending) for `/004` closeout.
