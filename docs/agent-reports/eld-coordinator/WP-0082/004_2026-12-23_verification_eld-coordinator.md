# WP-0082 / 004 · Opus routing and the reversed three-page comparison

- **Verification** `docs/agent-reports/eld-coordinator/WP-0082/004_2026-12-23_verification_eld-coordinator.md` · [reservation](../../../../INDEX.md#wp-0082--linux-reversed-order-dispatch-check) `a94c4adc914d265dc3aab7e9955782eb4be43ab5`
- **Author and publisher** eld-coordinator, Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI gpt-6.3-astra max · 2026-12-23T14:46:42Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `532f1618197ce7b67f548ad1755a5527a245ee69` · [previous report](../WP-0081/004_2026-12-23_verification_eld-coordinator.md)
- **Reviewed source** `e8ad7dcb18bb9582c6ead491dad412e4fdb6b913` · [release](../../../coordination/WP-0082/release.json) `2a3d92b9d2d664861f67108c255c9f6d3f465db5`
- **Evidence** [manifest](../../../coordination/WP-0082/checks.json) `c45bb13693bfddbbaf45d07b01056364bee3fdcd` · **deliverable** [findings](../../../research/WP-0082/findings.md) `53a0df9a80c421a7956f364c8275bf6a5dda1734`
- **Status** accepted for this experiment · next owner Jack

## Routing and scope

Jack selected Claude Opus 5.6 at xhigh for future Opus assignments on this team and asked to continue. I recorded this in the [working agreement](../../../../AGENTS.md#linux-research-team-update-on-2026-12-23-utc) and [current routing](../../../../CURRENT.md#linux-research-team-routing) under the existing independent runtime reviewer ID. No change to the other roles, billing, credentials or global provider settings. Earlier 5.5 and high records remain historical.

I checked `claude --version` and `claude --help`. I used [Anthropic's model ID](https://platform.claude.com/docs/en/models/opus-5-6/overview) and the [Claude Code effort flag](https://code.claude.com/docs/en/cli-reference). A tool-free Claude Code 2.1.354 probe with `--safe-mode --no-session-persistence --model claude-opus-5-6 --effort xhigh --output-format stream-json --verbose --tools ""` returned READY. The [probe receipt](../../../coordination/WP-0082/opus-readiness.json) matches the session and exact model across initialization and usage. A separate [review session](../../../coordination/WP-0082/source-review.json) reported Claude Code 2.1.357. I requested xhigh in both sessions. Neither result independently measured the effective effort.

The [assignment](../../../coordination/WP-0082/assignment.md) covers one fresh comparison on the same three synthetic pages. I prepared the order and analysis code, supervised the series and checked the evidence. This is author verification. The three independent submissions retain their original bytes and attribution.

| Report | Publication | Role |
| --- | --- | --- |
| [Design /001](../../eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md) | `39a43009aeeeea24138b78814615e86b9b590c84` | [Continuing Astra contributor](../../../coordination/WP-0082/design-session.json), gpt-6.3-astra max requested, model and effort unmetered. Adopted the two flanks, opposite signs and counterexamples. |
| [Runtime /002](../../eld-owner-probe/WP-0082/002_2026-12-23_review_eld-owner-probe.md) | `ae4b9a1946b45499158ed912c627e7764e43d6d6` | Claude Code metered claude-opus-5-6. Accepted this source and the new disk budget subject to exact publication and fresh admission. |
| [Reconstruction /003](../../eld-math-reviewer/WP-0082/003_2026-12-23_review_eld-math-reviewer.md) | `76c7b2d1788332e1af3d8eed0d470a120515734a` | [Antigravity](../../../coordination/WP-0082/outcome-review.json), Gemini 4 Neon xhigh requested. Session and usage exposed. Model and effort unmetered. Accepted the unresolved result and zero concentrated episodes. |

I verified each contributor's parent, sole change, branch, author, session, return hash, integration and remote tip. Reviewers ran checks in separate checkouts. The receipts record exposed usage.

## Checks and failures

1. The first offline check at `3cff6afa77937f83b3b1e695ac79275c1934aabf` stopped at the synthetic A trace. The trace named slot 6 while the test still supplied slot 5. I corrected the test, added an explicit rejection of the old slot and froze the reviewed candidate before running all checks. No model ran on that first revision.
2. `python3 -I -B docs/research/WP-0082/check.py` passed. It checks source bindings, worker byte identity, individual pair and phase identity after order reversal, the inherited old timing episode, positive and negative thresholds, uniform shifts, single pauses and disk bounds. The released `operations.cpu_capture` commands with hidden devices verified the WP-0067 instrumentation and fault fixtures. They also exercised 720 CPU permutations, 33 paired dispatches, ties, native prefill, injected divergence and cleanup, 200 routes, 15 weighting rows and 2,520 synthetic attention visits with both page switches.
3. I checked ownership and the release pins, then tested the nonblocking file lock. There were seven graphics entries and no compute jobs. The qualified RTX 5070 Ti had 15,043 MiB free and the filesystem had 16,042,242,048 bytes free. WP-0081's 16 GiB disk floor was specific to that closed series. I proposed a 14 GiB floor for this one with an extra 512 MiB on admission. This preserves a reserve 224 times the 64 MiB private run cap and accommodates a resident runtime without installs. Opus independently accepted the change. Disk and log checks sample use and cannot enforce a continuous filesystem quota. I removed no data.
4. I executed the exact release `operations.unit` and `operations.observe_pids` and verified `systemctl --user show` and `systemd-inhibit --list --no-pager`. The temporary detached user unit had a 2,500 s outer watchdog, 8 s stop timeout and control-group termination. Ubuntu ran the pinned CPython 3.12.10, Torch 2.13.0+cu130, CUDA 13.0 and BF16 checkpoint `0480966938291445591f69f08a13b041c073a96a`. The [terminal record](../../../research/WP-0082/evidence/terminal.json) covers 258.320 s and all 21 slots, with no failed attempt, fallback, missing slot, timeout or retry.
5. `operations.return_check` confirmed the processes absent, inactive unit, no compute jobs, and lock reacquisition and return. Sleep inhibition ended. The [return receipt](../../../research/WP-0082/evidence/return.json) records 127 observations, a peak worker allocation of 7,418 MiB, 16,037,216,256 bytes minimum free disk and 2,082,877 bytes peak sampled private data. I ran the postflight commands with `set -- post82`. The installation, model, worker, notices, inputs and rasters matched the pins before and after.
6. I ran `python3 -I -B docs/research/WP-0082/report.py | cmp - docs/coordination/WP-0082/summary.json` and repeated the offline checks. I separately ran `python3 -I -B "$private/chair/independent.py"` using the raw timestamps, integer arithmetic and rational half-sums. It verified 134 hashes, all 20 stock-equivalent inspection outputs, the clock partition, reversed chronology, exact paired results and each window contrast. Both diagnostics passed the live comparisons of 2,310 schedules and 2,520 attention visits per arm. The [supplementary snippet](../../../research/WP-0082/findings.md#reproduce-offline) counts the slower steps in pair six. It has no part in the decision.

## Decision and review

The six-ID variant won seven of eight pairs. Its median paired saving was 222.564 ms (2.050%) and the total saving was 1.801 s. One negative two-pair block kept the result unresolved. The earlier concentrated delay did not recur under the fixed test. Pair six lost 420.503 ms with a broader decode slowdown. Keep native dispatch as the three-page reference. Lease returned. No successor or application change released. The margin passed by 14.125 ms but the third block mean was −139.909 ms. The slowdown rule also failed. The first comparison's large B12 episode remains unexplained. The absence of a flag in this series has limited power against rare delays, as Opus illustrated. A shared delay can affect both calls. The analysis therefore shows each raw window alongside the paired difference.

Neon independently reconstructed the missing all-positive condition, the order mapping and the absence of concentrated flags. I also checked the 54 MiB drop in sampled free device memory around B16. That movement alone cannot identify a cause. Neon noted that standalone timing replay does not revalidate the source review receipt. The [offline snippets](../../../research/WP-0082/findings.md#reproduce-offline) include a separate receipt check. I executed both. They agree with the live review binding and the original session records.

## Change inventory and handoff

| Scope | Contents |
| --- | --- |
| Root | AGENTS.md for Opus routing. CURRENT.md and INDEX.md for assignment, team routing and closeout. |
| `docs/coordination/WP-0082/` | `assignment.md`, `plan.md`, `rasters.json`, `opus-readiness.json`, `design-session.json`, `source-review.json`, `release.json`, `checks.json`, `summary.json` and `outcome-review.json`. |
| `docs/research/WP-0082/` | `README.md`, `series.py`, `check.py`, `page_worker.py`, `page_lease.py`, `report.py`, `findings.md` and [all recorded files](../../../coordination/WP-0082/checks.json) under `evidence/`. |
| Reports | The three immutable submissions linked above and this subsequent verification. INDEX records /004's publication after commit. |
| Local effects | `~/eLedgerCare-Speed/WP-0082/` contains private CLI receipts, supervisor logs, caches, checks and runtime evidence. The three owned checkouts under `/dev/shm/eld-wp0082-01a2949b/` are temporary. All durable reports are on their verified branches. No persistent service or device lease. |

Production, other applications, training, new dependencies, Windows execution and data outside the assignment were excluded. No larger document or extra optimization was tested. Preserve the [post-priority-five scale checkpoint](../../../research/WP-0081/scale-checkpoint.md). The signed timing here measures one component on one workload. A future combined comparison against unmodified Linux still needs separate evidence and release.
