# WP-0100 / 003 Independent reconstruction and disposition

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0100/003_2026-12-27_review_eld-math-reviewer.md`
- Reservation: INDEX.md WP-0100/003
- Category: review
- Author: eld-math-reviewer
- Route: Gemini 4 Neon, xhigh requested, observed effort not exposed
- Session: Antigravity CLI `a402d86b-8ed8-409f-b7ac-b9d1e0e37466` (chair records return)
- UTC: 2026-12-27T18:39:47Z
- Branch: `jackgumpe/eledgercare` `review/wp-0100-evidence`
- Inspected base: `935fc9720006195bfca5187288dc1856ed82798a`
- Related: WP-0100/002, WP-0100/005
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted. The narrow w09 finite agreement and stated limits hold across both runs, with no blockers or required edits.** I authored no reviewed code or evidence.

## Verification

| Exact command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0100/recount.py` | Slot 0 inconclusive, 6 coordinate IDs differ from choice 59 |
| `python3 -I -B docs/research/WP-0100/check.py` | Passed, 9 schedules, 108 layer histories |
| `python3 -I -B docs/research/WP-0100/control.py` | Passed, guards, budgets and t=69 leak caught |
| `python3 -I -B docs/research/WP-0097/verifier/check.py` | Passed, w09 transitions reproduced |
| `python3 -I -B docs/research/WP-0100/primed/recount.py` | Passed, 9 slots matched, SHA-256 `e11df50163f4d3001adad6dd28cc2e3a429e23e00fc6b37ba0b00836b2fd96d4` |

Routing, assignment, plans, design, judgment, findings and primed recount were supplied. Independently I ran `date -u`, `git status --short --branch` (clean), `git rev-parse HEAD` (matched), all five Python checks, and inspected `transaction.py`, `probe.py`, `control.py`, `page_worker.py`, `page_lease.py`, reviews 002 and 005, releases, receipts, trial JSONs and WP-0098 `opening.json`.

## Reconstruction

- **Unwarmed obstruction.** Slot 0 began 63.7 ms after load without warm-up and halted before slot 1 (211 forwards, 2,520 visits, no staged row). Non-coordinate text matched WP-0092 while 6 coordinate IDs shifted by 1 from choice 59. All 211 raw and guarded score digests already differed from primed slot 0 at choice 0, before cached decoding. Calling it inconclusive is exact since no repeat ran.
- **Startup and causality.** Primed startup matched WP-0098 `output-0.json` (`75044bef0af24ff55ee6d61af0adf2362e7b98f02960bcc29db899c21b7d4da4`, 57 tokens), cutoff and selector fixtures, and both controls matched WP-0092 and each other. Monotonic clocks show a reboot after WP-0098 (668,521 s versus 11,622 s) and 387.5 s between WP-0100 openings. Separate launches confound startup with runtime variation, leaving causality open.
- **Rejection and stops.** Five hits used 210 physical inputs and 209 singleton forwards each. Slot 3 (t=69, wrong PAGE) staged length 897, width 29, page 2, offset 274, blocks 8-17 with distinct 12-layer rotary, kv, router and summary digests, dropped it, and resumed with 201 (page 1, offset 343, blocks 0-8) through PAGE at 898 matching control 0. Slot 7 (t=209) committed 64839 at 1037 then EOS (210 inputs). Slot 8 (t=210) staged 1038 then EOS (211 inputs, 210 forwards, 210 streamed, no row 211).
- **Hidden work.** Totals are 1,890 committed and 1,892 physical inputs, 22,704 visits, 1,887 native forwards plus 7 paired calls (1,894 versus 1,899 serial), 1,899 vocabulary decisions and 1,080 sampled layer states. No speed or population claim follows because attention, experts and vocabulary heads stay singleton and misses add work.

## Limitations and checks not run

No blockers exist and optional limits stand. Active 35-gram bans and budgets ran only in CPU controls (primed raw and guarded digests agree from choice 142). Offline records hold digests and totals, not raw tensors, per-visit position logs or numerical validation of discarded rows. No `check.py --cpu`, model or GPU work ran.

## Handoff

This report is my only change, returned inline for verbatim publication by `eld-coordinator` on `review/wp-0100-evidence`, receipt pending. Next owner is `eld-coordinator` for WP-0100/004.
