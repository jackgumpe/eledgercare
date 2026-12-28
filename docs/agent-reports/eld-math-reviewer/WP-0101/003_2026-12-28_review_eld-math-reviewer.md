# WP-0101 / 003 · Independent evidence and cost reconstruction

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0101/003_2026-12-28_review_eld-math-reviewer.md`
- Reservation: `INDEX.md`, WP-0101 /003
- Category: review
- Author: `eld-math-reviewer`
- Route: Requested `gemini-4-neon-xhigh` at `xhigh`. Workspace shows Gemini Neon (XHigh), backend identity and applied effort unattested.
- Environment: Antigravity CLI, Linux, session `06bbb08f-6116-4f1f-8dab-0eb8331fa175` (chair-recorded)
- Timestamp: `2026-12-28T04:59:13Z`
- Repo / branch: `jackgumpe/eledgercare`, `review/wp-0101-evidence` (`w101-gemini`)
- Inspected base: `912ab785db1065c8486a813d9343b809f692739f`
- Related: WP-0101 /001, /002, WP-0100 /005
- Status: accepted
- Next owner: `eld-coordinator` (verbatim publication pending)

## Summary

**Accepted.** Frozen evidence supports WP-0101's conclusion that causal prefix drafting kept serial retained state across both windows while slowing five of six timed pairs. No release blockers or corrections are needed. I authored none of this work.

## Sources and verification

Dispatch supplied routing, plan, `summary.json`, `findings.md`, `recount.py`, `challenge.py`, `proposal.py`, `design.py`, `judgment.py`, and `oracle.md`. I read `oracle.py`, `check.py`, `probe.py`, `page_worker.py`, `page_lease.py`, `WP-0100/transaction.py`, `release.json`, `source-review.json`, six custody/platform receipts, and /001 and /002 myself. Zero denials occurred, no model or GPU ran, and trial blobs were checked via scripts.

Clean HEAD (`git status --short --branch`, `git rev-parse HEAD`, `date -u`) and all five Python checks exited 0. `oracle.py` passed 4,094 controls and digests, `check.py` passed 20 fixtures and 9 corruptions, `WP-0100/primed/recount.py` confirmed 9/9 runs and the cold-start gap, `WP-0101/recount.py` reproduced `summary.json` verbatim (custody, 8 audits, 6 pairs), and `challenge.py` caught 12 rotary, 1 staged, 1 stop, and 2 timed guard corruptions.

## Reconstruction

- **Counts and partitions.** `w09` splits 210 decisions into 100 singles, 37 hits, 36 misses (173 rounds, 246 rows, 2,952 visits, terminal abstention). `w02` splits 2,878 into 571 singles, 981 hits, 344 misses, 1 first-row stop (1,897 rounds, 3,223 rows, 38,676 visits). In `probe.py`, a draft mismatch clears `pending`, logs `miss`, and calls `propose` immediately on the corrected prefix, covering all 36 `w09` and 344 `w02` post-miss steps. `w02` starts above 1,024 span 1,149 rounds and 704 hits (1,853 decisions, 1,026 to 2,878), proving the 1,024 hit covered 1,024 and 1,025. Cross-page `streamed` slices (`end+1` to `t`) split all 73 `w09` (49 earlier, 24 same) and 1,326 `w02` attempts (525 earlier, 801 same). Length buckets and 17/22 checkpoints match, with final snapshots hashing full KV and router-index caches.
- **Timing and cost.** Recomputing all six pairs from raw nanoseconds reproduces every delta on `w09` (+12.61%, -3.33%, +16.21%, +10.28%, median +11.45%, 40.329 vs 43.708 s) and `w02` (+10.17%, +11.66%, median +10.91%, 240.285 vs 266.509 s). Pair 2 won only because serial slot 11 spiked to 11.426 s (vs 9.481 to 9.858 s elsewhere) while predictive stayed 11.045 s. With $c \le T_A/D$, totals bound $q_{\text{eff}}/c \ge 1+H/B+(D/B)(T_B-T_A)/T_A$, at least 1.98 on `w02` (break-even 1.740) and 1.75 on `w09` (1.507).
- **Scalar reads and next test.** `transaction.py` adds 25 `pos.item()` calls per attempt (1 entry, 24 in layers), totaling 1,825 (`w09`) and 33,150 (`w02`). Closing the 9.89 ms (`w02`) and 11.57 ms (`w09`) gaps needs 0.40 to 0.46 ms net stall per read merely to break even. Since `dual` still runs width-1 attention, router graphs, and MLP sequentially plus 50 clones and 24 concatenations per attempt, dropping `pos.item()` isolates sync cost cleanly but alone is unlikely to beat serial.

## Limitations, not blockers

1. `judgment.status` labels failed serial timing slots (8, 11, 13, 14, 16, 19) `difference`, not `inconclusive` (untriggered, noted in `findings.md`).
2. Timed runs omit logit/layer hashes, and audits snapshot 17/22 checkpoints, not every step.
3. No adjacent repeats occur, tying $k=1$ and $k=2$, and two observed synthetic windows do not generalize to bare decoding or new documents.

## Handoff

No corrections required. Future work can optionally fix `judgment.status` on serial timing slots and separate sync removal from width-2 compute sharing. This report is my only change, receipt pending from `eld-coordinator`.
