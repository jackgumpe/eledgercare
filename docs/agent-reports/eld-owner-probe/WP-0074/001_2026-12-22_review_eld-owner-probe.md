# WP-0074 / 001: Source review of the Linux summary validation series before release

- Report path: `docs/agent-reports/eld-owner-probe/WP-0074/001_2026-12-22_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0074 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`), requested effort high, exposed effort not confirmed
- Execution environment: Claude Code CLI, session `342c196e-9b6a-476a-9594-1c4768d0aa18`
- Published by: eld-coordinator on my behalf, receipt pending
- Timestamp: 2026-12-22T03:15:36Z (from `date -u`)
- Repository / branch: jackgumpe/eledgercare, review/wp-0074-runtime, worktree w074-claude
- Base and inspected revision: `671921b7b6ade175bfa3e155050bbfe925dd62a3`
- Status: changes-requested
- Next owner: eld-coordinator

## Summary

This is an independent source review. I wrote none of the reviewed code. I found one material release blocker. On a fully successful series the supervisor would still report a timeout and exit nonzero, which would spend the sole lease without admissible evidence. The rest of the source is consistent with the plan.

## Operations performed by me

| Command | Result |
| --- | --- |
| `date -u` | Tue Dec 22 03:15:36 UTC 2026 |
| `git status --short --branch` | `## review/wp-0074-runtime`, clean |
| `git rev-parse HEAD` | `671921b7b6ade175bfa3e155050bbfe925dd62a3` |
| `python3 -I -B docs/research/WP-0074/check.py` | `PASS. Inputs, 49 slots, masks, anchors, paired gates, clocks and negative fixtures.` |

I also used Grep to look at the WP-0074 sources and at the predecessor lease scripts in WP-0066 through WP-0073. Everything else listed above came to me from the dispatch. I did not run Torch, the GPU, the model, `--torch-cpu` or `report.py`.

## Material blocker

`docs/research/WP-0074/page_lease.py:151` still checks completion with `start-10.json`. That file name comes from WP-0071's 11-slot series (`WP-0071/page_lease.py:150`). Each earlier lease points to its own final slot, for example `start-6` for 7 slots and `start-24` for 25 slots. WP-0074 has 49 slots. After slot 10 there are 38 more requests, including the order and three-page boundary cases. The completion check requires those 38 requests to finish within 360 s of slot 10's start. A normal run would almost certainly take longer, and the supervisor would then record "slot or verification timeout" instead of "complete". `report.py` would reject that series as incomplete.

**Minimal correction:** change line 151 to `start-48.json`. Better still, derive the name from the last attempted index or from `release["slots"]-1`. Add a negative and a positive test of this completion path to `check.py`. The current fixture only tests the single deadline call. After the fix, re-freeze the source and rerun `check.py`.

## Items reviewed without blockers

- **Lifetime.** `install` refuses to start if the module is already substituted. It swaps only the decode function's global `_block_scores_infer`, using a copied globals dict, and restores it in `finally`. It also clears engines and unregisters the witness target. `records()` checks the refresh positions against `refresh(P,N)` for all 12 layers. The cold-start and unwind fixtures pass on the CPU path, as I read the code. I did not execute that path.
- **Page transition.** `Parity` records the live `block_cand` on both G and H and compares it with `candidates()`. The boundary fixture checks that block 8 straddles pages and that the allowed columns move at the page change.
- **Parity.** The cached summary is compared without its active column (`[:,:-1]`), which matches the masking proof. Presence, scores, decisions, attention and the append-only key prefix are compared at every visit. The per-layer digests are checked again in `report.py`.
- **Anchors and clocks.** `bodies()` confirms the line-1177 choice anchor and every `SITES` line against the pinned sources. The reuse function shares the stock decode code object, so line events fire in B and D. The sampled steps exclude the first decode and every block crossing.
- **Gate and guards.** A, B and D are refused until every case's gate has passed. Each output digest must match its case's stock reference. The disk, log, memory and foreign-compute guards match the plan.

## Optional limitations

1. The worker calls `release_check` again and needs more than 2600 s still left on the lease when it starts. Admission therefore needs a few seconds of margin beyond the 2600 s, not just exactly 2600 s.
2. The full suite must fit within 2400 s, including the two profiled D runs per case. Nothing measured yet supports that budget for the three-page boundary case.
3. Timed A and B calls both run the witness and the choice clock. Monitoring overhead is roughly symmetric between them but has not been measured.

## Disposition

**Not ready for release at 671921b7.** After the one-line correction, a matching test and a fresh `check.py` pass on the new frozen source, I see no further source blocker. That is conditional on the chair's own installation, raster and CPU tensor checks.

## Handoff

Next owner is eld-coordinator, to correct, re-freeze and either re-review or record an accepted disposition. The only change I authored is this report. Remote publication receipt is pending.