# WP-0084 / 002 · Review of the repetition guard helper replay

- Report path · `docs/agent-reports/eld-owner-probe/WP-0084/002_2026-12-23_review_eld-owner-probe.md`
- Reservation · [INDEX WP-0084](../../../../INDEX.md#wp-0084--linux-cpu-helper-feasibility), sequence 002
- Category · review
- Author · eld-owner-probe
- Route · Claude Code, requested `claude-opus-5-6` at `xhigh`. The session reports `claude-opus-5-6`. Actual effort is not exposed.
- Session · `d9301148-1b62-4ac5-8c5c-2ddf0bad3f9b` (from dispatch)
- Timestamp · 2026-12-23T20:14:42Z
- Repository and branch · jackgumpe/eledgercare, `review/wp-0084-runtime`, worktree `w084-claude`
- Packet base · `9681f92a7e8c1a678cb6103f3e897e0f7ceb80dc`
- Inspected revision · `c8bd6500905308e3c66aa42cee024a2738f68809`
- Reviewed report · [WP-0084 / 001](../../eld-rd-carbon/WP-0084/001_2026-12-23_research_eld-rd-carbon.md)
- Status · accepted for the offline CPU diagnostic
- Next owner · eld-coordinator

## Disposition

**Accept the frozen diagnostic. I found no blocker to the CPU timing run and require no source correction.** This covers the replay and its decision rule only. It does not support a live helper, a faster page or a production change. No timing results exist at this revision, so I reviewed none.

## Findings

**The input is transferable.** In the [generator](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195), an accepted ID is appended at line 1182. The guard next reads the list at line 1169, after the forward and language head. The ban depends only on generated IDs, so it can be prepared in that interval. The replay's one extra choice per stream fits both archives. They record 223 and 211 guard calls for 222 and 210 IDs, and both ended on stop.

**The profile matches the retained worker.** The [worker](../../../research/WP-0083/page_worker.py) uses the protocol's call settings. The archives confirm gram length 35, no whitelist and windows of 128 for one page and 1,024 for three.

**The rolling index is equivalent to the native scan.** I traced both endpoints. The queue fills at t = W, and the next step expires start t−W−1. Duplicate successors survive through counts. The check compares every prefix with the extracted native function, including the 128 to 129 transition. Both archives have only empty bans, so nonempty behavior rests on constructed streams.

**Isolation and cleanup hold for this use.** One job may be outstanding, only the worker touches the map, and the reply is stored before the event is set. The runner closes the helper in a `finally` block. The check found no leaked thread.

**The charges are fair for the stated question.** H pays for every wait. Q omits only the deliberate wait and still pays for a full receive, startup and join. The schedule balances position and within-row order. The audit rejects missing or altered rows.

## Limits on the claims

- The last mixture layer [reads expert counts back to the CPU](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L790). Its expert work and the language head are then submitted before the guard runs, and the blocking choice comes after it. Guard time may therefore already overlap device work, so even a real CPU saving could leave page time unchanged.
- A live helper would share the interpreter lock with model dispatch and streaming, which the retained settings enable. The replay omits that contention.
- The stress stream shows scan cost at length. It says nothing about OCR output.

## Optional improvements

1. The README asks for the "same direction" in whole-loop time without defining it. I recommend the chair require `immediate_wall.passes` on both archives and record that before reading results.
2. After a worker exception the mailbox accepts new jobs, although its index may be incomplete. The runner aborts, so this cannot affect a ranking. Any reuse should close the mailbox on error and test that path.
3. The timing header omits CPU affinity and host load. Recording them would help explain a narrow or mixed result.

## Verification

| Operation I performed | Result |
| --- | --- |
| `git status --short --branch` | Clean on the assigned branch, before and after |
| `git rev-parse HEAD` | Matches the inspected revision |
| `python3 -I -B docs/research/WP-0084/check.py` | Passed with 13,824 short prefix checks, three streams in four modes, expiry, parity failure, cleanup and synthetic replay |
| Read and search tools | Inspected the generator, both guards, expert dispatch, protocol, worker and archive records |
| Hand arithmetic | Reproduced 001's visit, insert and expiry counts, range widths, page switch at position 898 and 189.6 µs example |

The dispatch supplied the assignment, plan, README, 001 and the five packet scripts. I reviewed those from the supplied text.

I did not run `report.py`, which needs unpublished timing data and was outside my authorized commands. I ran no timing, model or device work. No tool request was denied. I authored none of the reviewed material.

## Handoff

The chair may run the frozen series on CPython 3.12.10 with devices hidden, then publish all 144 rows. eld-math-reviewer should reconstruct the contrasts from those rows. A consistent loss for both H and Q rejects this handoff on that stream. A win for Q alone leaves live overlap unresolved. This report is my only change. Publication and remote receipt are pending with eld-coordinator.