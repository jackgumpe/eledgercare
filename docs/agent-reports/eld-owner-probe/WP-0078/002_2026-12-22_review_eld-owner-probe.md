Checks passed. Writing the review report now.

# WP-0078 / 002 · Independent source and runtime review of the variable-width Entmax comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0078/002_2026-12-22_review_eld-owner-probe.md`
- Sequence reservation: [INDEX.md WP-0078 row 002](../../../../INDEX.md#wp-0078--linux-entmax-validation-on-two-single-pages)
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Anthropic Claude Opus 5.5 (`claude-opus-5-5`). High effort was requested but the effective setting is not exposed.
- Execution environment: Claude Code CLI, session `746fdad3-d92c-4425-bcb3-7c72adfc4069`, Linux
- Published by: eld-coordinator, verbatim. Receipt pending.
- Timestamp: 2026-12-22T16:27:20Z (start, from `date -u`)
- Repository / branch: jackgumpe/eledgercare · `review/wp-0078-runtime` · `/home/eledgercare/dev/eledgercare-worktrees/w078-claude`
- Packet base: `6e6642525e895e5ef75e91a1790673895896dc00`
- Inspected candidate: `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4`
- Related reports: WP-0078 / 001 (eld-rd-carbon) at `02b8594f5b00a13b869203ab4abdea77d8981d17`
- Status: accepted for admission
- Next owner: eld-coordinator, then eld-math-reviewer

## Summary

**I admit one supervised conditional series on candidate `9dd0cae0`.** I found no release blockers. I had no part in writing the design, the source or the chair's preflight.

## What the chair supplied and what I did myself

**Supplied by the chair:** the routing files, the plan, the assignment, report 001, and the full text of `series.py`, `page_worker.py`, `page_lease.py`, `comparison.py`, `isolate.py`, `report.py` and `check.py`. The chair also stated that its preflight and a CPU-only parity test over 3,864 synthetic layer visits passed. I did not reproduce either.

**Run by me as separate exact commands:**

| Command | Result |
| --- | --- |
| `date -u` | Tue Dec 22 16:27:20 UTC 2026 |
| `git status --short --branch` | `## review/wp-0078-runtime`, clean before and after |
| `git rev-parse HEAD` | `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4` |
| `python3 -I -B docs/research/WP-0078/check.py` | `PASS. Natural row widths, ordered capture, both timing rules, four schedules and deadlines.` |

**Inspected by me with read tools:** `_infer_route_select` in `research/astra/sources/hf-modeling_deepseekv2.py.txt` at lines 339–362, and `_entmax_threshold_and_support` and `_Entmax15` in `hf-dash_attention.py.txt` at lines 772–814.

## Findings

1. **One-sort contrast.** At line 350 the scores pass through `nan_to_num`, so every value is finite. Line 353 calls `x.topk(M)`, which returns values in descending order. M is `min(16, nblk)` and equals `width(p)`. Shifting by the row maximum and halving keeps that order, so in arm B `Xsrt = X` gives the same cumulative moments, threshold and support as arm A. The only possible byte difference is the order of signed zeros. The probe counts those in A, requires zero in H, and compares X, tau and support rather than the sorted copy. `threshold_code` checks the source digest and that the sort line occurs exactly once. It then checks that the control code matches the native code. No model module is modified.
2. **Natural width and first index.** Line 354 runs before the cut to K, so the probe captures the full first top-k at width M. The probe checks that `(1,1,min(12,M))` is retained after weighting. It also checks the candidate mask against `candidates()`. The width schedule and the swap of rows 107 and 108 are rejected offline by both `verify_local` and `flatten`.
3. **Replay outside timing.** Each timed window contains only a device drain, one call per original row in order, and a final drain. Concatenation, hashing and the byte comparison happen after the clock stops. The capture seals tie the G and H traces to the replay header.
4. **WP-0077 rule.** `decide` is unchanged. My `check.py` run exercised the pass, slowdown, unresolved and malformed cases.
5. **Independent branching.** Each page's request slots run only if that page's own replay result is `advance`. A held page skips only its own A/B slots. `active_slots` covers all four outcomes, and both `terminal.json` and `report.py` require held slots to have no files. Any mismatch raises and stops the whole suite. There is no retry path.
6. **Restoration, lease and deadlines.** The worker checks that the routing tuple is restored after every call. The lease checks the review pin, the clean release commit, unchanged source paths since review, nonblocking `flock`, no foreign compute, and a combined lease window of at most 3,600 s. The supervisor resets the 360 s deadline at `replay-start`, which matches the plan's separate replay limit.

## Release blockers

None.

## Optional limitations

- I did not run `--torch-cpu` or the preflight, and I ran no GPU or device work. The chair's CPU result is their own claim.
- The worker runs `release_check` again, including `until-2600`. If the chair launches right at the edge of the window, the run fails closed. Launch with a few seconds of margin.
- The H slot and its replay together can hold the GPU for up to 720 s. This is within plan.
- Page order is fixed and the two pages have different lengths. Report 001 already discloses that this confounds any width effect.
- `report.py` cannot be checked until evidence exists. eld-math-reviewer covers that.

## Minimal corrections

None required before release.

## Change inventory

The only change is the addition of this report. I made no other writes, commits, pushes, external effects or delegations.

## Handoff

eld-coordinator may bind source `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4` in `source-review.json` with owner `eld-owner-probe` and exit 0, then take one observed sole lease. Any change to that source needs a new independent check before release. eld-math-reviewer reconstructs the resulting evidence. Remote publication receipt is pending with the coordinator.