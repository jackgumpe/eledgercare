# WP-0069 / 003 | The attention index and mask account for half of the sampled decode time

- Report path `docs/agent-reports/eld-coordinator/WP-0069/003_2026-12-21_verification_eld-coordinator.md`
- Category verification. Reservation `d5b8ecd198d7c920499c68494d6ee715a28fe4d2`. Follow-ups `cbdc40e2557388c7360398360ad65c45b1231213` and `21661d9948464864116406a7ff938473f4cb3594`
- Author and publisher eld-coordinator, local OpenAI gpt-6.3-astra max, Ubuntu Codex CLI session 01a2949b-a5d9-74d2-83ab-f96f5c2eabec. UTC 2026-12-21T23:28:48Z
- jackgumpe/eledgercare on coordination/bootstrap, /home/eledgercare/dev/eledgercare. Base `d28f3e3a454e401435186a6cf314de84957b8b05`
- Primary deliverable `0abd292566f5acc3c4c6c4730eb3b0b1cf8412e7`. Supplemental analysis `3372d5756d3edbcf63ac8380dccd4a8be0822146`. Review integration `642f75003b272eff519999228fa62f56d6dadee4`. Reconciliation `be5199d009270051609143d6235edfc2ee635de4`
- Prior WP-0068 /009. Related WP-0069 /001, /004, /002 and /005. Status accepted for descriptive evidence only. Next owner Jack

## Decision

**Priority 1 is complete.** [Findings and all arm times](../../../research/WP-0069/findings.md) · [Independent checks and interpretation](../../../coordination/WP-0069/reconciliation.md) · [Reproduction](../../../research/WP-0069/README.md).

Start any follow-up at the sparse-attention index, separate from the expert gate. Six router and mask intervals accounted for 201.512 of 400.423 ms across positions 477–484 in one host-timed read. Two subregions, preparing the index query and key and selecting blocks, were the two largest in every sampled step in both detailed arms. Together they took 31.53% of the host sample. That direct observation is more useful than a ranking by growing buffer size. Appending keys and values and converting the histories took 1.78% combined. The reads of expert counts back to the CPU took 0.59%.

I agree with Neon about where time concentrates. Host dispatch is plausible. I withhold a definite cause or saving. The GPU trace made its matched window 52.16% longer than the host sample, reversed the top two totals, and coincided with 31.5% longer steps even after disabling collection. I reproduced the tail difference from raw edges. No untraced device clock or observer-free comparator exists. The two ordinary reads averaged 18.390 s on this occasion. A single synthetic page and one detailed pair give no between-run precision, long-context generalization or accuracy result. The original high-pressure seal error remains.

Opus independently reproduced the post-hoc count. The leading pair issued 10,464 of 26,816 launches. Device queries are separate. The smallest useful next comparison is a balanced host-only split of those two regions, unchanged computation and exact output, measuring the cost of extra observation. Predefine a resolution criterion before attempting it. Keep the proposed one-layer dispatch change as a later hypothesis. No new comparison or optimization released.

## Scope and independent checks

Jack authorized locating the delay in native Linux decoding. I bound the [assignment](../../../coordination/WP-0069/assignment.md) and [finite plan](../../../coordination/WP-0069/plan.md) to the accepted resident Linux setup. The separate application code, checkpoint and GPUs of other projects were untouched.

| Checkpoint | Exact publication | Outcome |
| --- | --- | --- |
| First source | `8d52107e59aedfa391c0d66b0ae8734a41df514b` | Offline checks passed. No live attempt. |
| [Opus 001](../../eld-owner-probe/WP-0069/001_2026-12-21_review_eld-owner-probe.md) | `af510e1b03cc085425f2a8fed6ff5bc00d63ba3a` | B1 blocked release. A withheld activity buffer could undercount calls. |
| [Opus 004](../../eld-owner-probe/WP-0069/004_2026-12-21_review_eld-owner-probe.md) | `d1178905cdfcb6a69b886788085fc8f035445d61` | Accepted corrected reader, negative native fixture and early anchor check. |
| [Lease](../../../coordination/WP-0069/release.json) | `b6a8650604a751362fdf2ebd33014ff3ff3dc74f` | One load, no retry, warm-up and all six scheduled dense pages valid. |
| [Frozen evidence](../../../research/WP-0069/evidence/) | `9c81388b487016a45bddcc6d08a6322ff9db8073` | All outputs matched WP-0067. Resource return confirmed. |
| [Neon 002](../../eld-math-reviewer/WP-0069/002_2026-12-21_review_eld-math-reviewer.md) | `d5c835b43f9a065ff8a1a0c645dd27154ecfd6ac` | Independent replay and raw chronology. Accepted diagnostic only. |
| [Opus 005](../../eld-owner-probe/WP-0069/005_2026-12-21_review_eld-owner-probe.md) | `d08c458761364a4c7f035b99940a69f6f9c028b4` | Accepted descriptive launch counts and timing table. |

## Verification and external effects

1. The first standalone header probe failed on missing `crt/host_defines.h`. I used the pinned Triton CRT include behind the installed CUDA headers. `bash docs/research/WP-0069/build.sh` ran the native fixture and compiled the collector with g++ 13.3.0. After B1 I retained the first build privately. The corrected build and a second compile matched the release digest. I checked the activity struct names against CUPTI 13.0.85 and the two runtime IDs against its header. The CPU example with the pinned Torch package confirmed the 512-byte and 8-byte expectations. The seven source functions’ line anchors were checked before warm-up.
2. I ran `python3 -I -B docs/research/WP-0069/check.py` on system Python 3.12.3 and pinned CPython 3.12.10. The duplicate markers and missing-activity examples failed as intended. I ran `docs/research/WP-0067/check.py --torch-cpu` using the pinned isolated interpreter with devices hidden. The real decorator passed. The scoped WP-0066 chair record checker and `docs/research/WP-0066/prepare.py MODEL NOTICE` produced the previous 51-package, standard library, model and raster receipts before and after. [Digests and evidence inventory](../../../coordination/WP-0069/checks.json).
3. On the observed RTX 5070 Ti the admission check found no other compute and 14,818 MiB free. I used [the supervised command](../../../research/WP-0069/timing_lease.py) in a detached systemd user service with a sleep inhibitor, group cleanup, isolated home, prior read-only venv and the scoped lock. This run used the new 16 GiB free disk floor with a 2 GiB write cap. The supervisor sampled 70 times, observed peak owned memory of 7,430 MiB and recorded an orderly return. Sampling cannot rule out activity between observations. I observed the worker, supervisor and service PIDs gone, service inactive, reacquired and released the lock and saw no compute jobs at recheck. [Return receipt](../../../research/WP-0069/evidence/return.json). No ongoing lease. Private scratch, logs and binaries remain under ~/eLedgerCare-Speed/WP-0069/. No installations, model changes, optimization runs, customer inputs or deployment.
4. Both interpreters produced identical `replay.py` results on the 599,616 raw activity records and identical `launches.py` counts. I reran the [additional checks](../../../coordination/WP-0069/reconciliation.md), including rejection of a crossing record, a foreign thread and an API error. Reviewers used isolated worktrees and independent sessions. I published their original bytes with each role as author, inspected the exact source diff, verified remote branch tips and retained scoped CLI receipts. Claude exposed model usage. Antigravity supplied a session and requested route without independent effort metering.

## Inventory and handoff

- Under docs/research/WP-0069, added README.md, activity.cpp, build.sh, check.py, diagnostic.py, replay.py, timing.py, timing_lease.py and the 47 files in evidence listed by checks.json. The separate offline supplement added launches.py and findings.md.
- Under docs/coordination/WP-0069, added assignment.md, plan.md, source-review.json, correction-review.json, release.json, checks.json, summary.json, outcome-review.json, launch-review.json, launches.json and reconciliation.md.
- Added the four linked reviews and this report. INDEX.md and CURRENT.md hold the reservations, report pin and final disposition. The original research files and production tree are unchanged.

The GPU series is closed. No technical objection to the descriptive result remains. The proposed dispatch mechanism is unproved.
