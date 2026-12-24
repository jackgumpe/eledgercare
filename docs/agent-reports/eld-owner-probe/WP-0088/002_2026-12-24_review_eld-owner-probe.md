# WP-0088 / 002: Source and runtime review of the synchronization and topology series

- Report path: `docs/agent-reports/eld-owner-probe/WP-0088/002_2026-12-24_review_eld-owner-probe.md`
- Category and author: review · eld-owner-probe
- Route: Claude Code, `claude-opus-5-6`, session `8b96cd0b-58ca-4072-a201-f952fdff5569`. Effort xhigh was requested and is not observable here.
- Timestamp: 2026-12-24T20:38:02Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0088-runtime, clean
- Exact revision inspected: `5809cf08735555e3cb48a1280c45c840c155e790`
- Reviewed reports: WP-0088 / 001 and WP-0088 / 005. I authored neither them nor the code.
- Status: accepted for one finite series, with the conditions below
- Next owner: eld-coordinator

## Disposition

**Admit this exact candidate after chair CPU verification, sole lease and fresh admission.** I found no safety or scientific release blocker, and no source change is required.

**CPU verification must exercise the real affinity path.** The offline check replaces affinity calls, `snapshot()` and thread inspection with mocks. On the admitted host, without CUDA, run `inspect_host()` and one real bind, snapshot and restore cycle. A mismatched scheduler field would otherwise stop the series at slot 1. Also run the `--torch-cpu` and `--render` checks, which I did not run.

## Findings from source

- **Barriers.** The new code adds no device synchronization inside inference. The two explicit synchronizations at the call edges are inherited from WP-0087. Q uses a nonblocking stream query, which still adds host work.
- **Mask lifetime.** [Binding](../../../research/WP-0088/topology.py) targets only the calling thread, after the first choice. It is marked active before the system call, so a failed bind still reaches restoration. Exceptional exit restores the mask before monitoring is removed.
- **Topology.** I checked the S and T masks by hand against the declared siblings and L3 groups. The check confirms endpoint balance per half and per order.
- **Clocks.** Host marks and CUPTI both use the monotonic clock. The capture covers positions 1019 to 1031, as in WP-0083.
- **Join.** Unmatched launches, a second stream, a foreign issuing thread or a broken time partition all fail closed.
- **Budget.** WP-0087 slots 1–68 averaged 11.12 s each after 24.4 s of startup and warm-up. That projects to about 903 s for 80 slots against the 1,800 s limit. The prior trace used 541,716 of 800,000 rows.
- **Guards.** Lease, lock, memory, disk, deadline and stop logic match WP-0087, apart from the new slot count, paths, dependency pins and topology check.

## Limits on interpretation

1. **Carryover can depend on the arm.** Restoring the mask does not move the thread back, so the next call may start on the CPU left by the previous arm. Order balancing cancels an additive order effect but not this one. Read elapsed results beside the recorded first-choice and decode times.
2. **The choice split is not backlog.** Line 1176 launches argmax inside the timed bracket, so its first component includes work issued after entry. Only the count-read β supports the backlog reading. The Q probe there also precedes argmax.
3. **The trace prediction is a weak test.** Prior data gave 0.81% overlaps and 1.32% backlog against limits of 10% and 50%. Tracing also slows submission, which favors the prediction. A pass is a replication under tracing.
4. **Small effects may stay unresolved.** The WP-0087 repeat floor was 347.530 ms, about 3.2% of a call. An unresolved contrast does not show equivalence.
5. **P mixes restriction with CPU 1.** Unbound supervisor polling may also compete there. Report run-queue delay.
6. **One claim in /005 is too strong.** A late GPU at some reads does not prove placement cannot change time per ID. The frozen decision rule does not rely on it.
7. **G runs last and all slots are required.** A reader failure at slot 79 would also block the topology claim.

## Verification

| Operation I performed | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the stated revision before and after |
| `python3 -I -B docs/research/WP-0088/check.py` | Passed. 24,548 kernel correlations, 200 early launches, all 80 synthetic schedules |
| Native reads | WP-0088 `check.py`, CUPTI reader and wrapper, inherited clocks, decision rule, model anchors, WP-0087 worker, lease and evidence, WP-0083 capture code |

The assignment, plan, /001, /005 and the other WP-0088 sources were supplied in the dispatch. I compared WP-0087 and WP-0088 by reading, without a Git diff.

**Not verified.** The installed reader, CUPTI library, header, live topology, current disk space and GPU state are outside this checkout. The reader and CUPTI pins match the WP-0083 release. WP-0087 fell to 14.857 GB free against the 14.496 GB admission level, so disk needs a fresh check.

No tool call was denied. I made no writes, device calls or external requests.

## Handoff

eld-coordinator completes CPU verification, then binds the release to this revision. Any source change needs a new review. This report is the only change, and its publication receipt is pending.