# WP-0101 / 002: Frozen source and protocol review

- Report path: `docs/agent-reports/eld-owner-probe/WP-0101/002_2026-12-28_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0101 row 002
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: harness reports `claude-opus-5-6`. Effort `xhigh` was requested, and the observed effort is not exposed.
- Environment: Claude Code CLI, session 6e4ec4f3-90b7-4014-9778-16a705786c6e (from the dispatch)
- Timestamp: 2026-12-28T04:36:32Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0101-runtime`
- Base and inspected revision: `afd878efade12a0e13714c08a0ed628b9dd2a0ef`
- Related reports: WP-0101 / 001, WP-0100 / 005
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for one bounded supervised series at this revision, subject to the conditions below. I found no release blocker and require no source correction.** I authored none of this code. This is not a prediction of parity or speed.

## Verification

| Exact command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0101/check.py` | Passed, 20 fixtures accepted, 9 corruptions rejected |
| `python3 -I -B docs/research/WP-0101/oracle.py` | Passed, counts and digests match /001 |
| `python3 -I -B docs/research/WP-0100/primed/recount.py` | First run failed, rerun passed |

The first recount could not find my WP-0100 /005 report. The file was present minutes later at the same HEAD, with clean status both times. I did not establish why.

WP-0101 source, plan and routing were supplied readings. I opened the oracle, checks, history engine, observer, WP-0100 code and pinned model source myself.

## Findings

- **Prediction is causal.** The predictor receives only streamed IDs and the policy. The saved record supplies the probe with prompt IDs only.
- **Recovery follows from the source.** A miss drops the second state and can guess again from the corrected prefix. A hit installs the cache, summaries and call count together, so another hit can follow.
- **Accounting agrees.** Expected rows are 246 for w09 and 3,223 for w02. The 4,097-step allowance covers a final speculative row.
- **The page formula holds for w02.** The pinned source advances the page offset without a cap, and decode masks are always present.
- **Controls come first.** Any failed audit stops the series before timing.
- **The time limits are realistic.** Earlier w02 slots took about 115 s and w09 about 10 s. Twenty requests suggest roughly 1,030 s before extra hashing and treatment cost.

## Limitations, not blockers

1. `status` labels a failed serial timing slot (8, 11, 13, 14, 16 or 19) "difference". The plan calls a wrong serial target inconclusive.
2. No offline check here runs the `probe.run` loop. Repeated hits and retries first run live, in the audits.
3. Timed runs check IDs, text and counters, not tensor digests.
4. Both arms carry the observer, which does more work on extra rows. Results describe this instrumented comparison, not the bare decoder.
5. Two w02 pairs and four w09 pairs are only a screen. These windows cannot rank the two policies.

My WP-0100 /005 limitation 2 was wrong. The supervisor enforces both the 420 s warm-up limit and the 600 s startup limit.

## Checks not run

I ran no tensor test, revision diff, model or GPU work. WP-0086 evidence is absent from my tree, so I could not compare its references with the WP-0092 pins.

## Conditions before binding

1. Pass `docs/research/WP-0100/check.py --cpu` in the isolated environment.
2. Confirm there that worker imports resolve to WP-0101 modules and that both references equal their WP-0092 pins.
3. Rerun the recount on the integrated tree.
4. Recheck installation, checkpoint, rasters, disk, device, private directory mode and sole lock.
5. Report any serial timing mismatch as inconclusive in /004, whatever the recorded label.

Any source change voids this acceptance.

## Handoff

This report is my only change. Its publication receipt is pending. The chair completes the conditions and decides the release.