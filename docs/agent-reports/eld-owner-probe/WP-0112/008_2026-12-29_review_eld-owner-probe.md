# WP-0112 / 008: The revision resolves /005 for discussion

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0112/008_2026-12-29_review_eld-owner-probe.md` |
| Sequence, category, author | 008 · review · eld-owner-probe |
| Model and effort | Environment reports `claude-opus-5-6`. Requested xhigh, applied effort not exposed |
| Session | `ef096132-9e01-4c52-ba57-07d07e891578` from the dispatch, Claude Code CLI |
| Timestamp | 2026-12-29T05:24:45Z at start |
| Repository, branch, worktree | jackgumpe/eledgercare · review/wp-0112-reconciliation · w112-recheck |
| Starting and inspected revision | `b21133279a62585a23c10dd44c7e1b07c850446e` |
| Independence | This role wrote /005 and proposed refill. The chair wrote the revision and code. This is no independent review of /005 |
| Status and next owner | accepted for discussion only · eld-coordinator, then Jack |

## Disposition

**Resolved, with no required change.** The [README](../../../research/WP-0112/README.md) withdraws the performance preference for real pairs, states the timing scale and adds refill. It correctly says that subtracting unlike clocks would not identify a 35 ms wait. That improves on my closing question in /005.

## Findings

- **Refill.** The slot totals are 2,974 and 3,131, giving 157 singletons. The round-by-round simulation agrees. It applies the same policy to the same lengths, so it checks arithmetic and not feasibility.
- **Counterexample.** By hand, lengths 1, 1 and 10 do need eleven rounds. Fixed pairing also needs eleven, and no schedule can beat ten because the last window is serial. The example shows an unreachable floor of six, not a loss to fixed pairing. "Reversal" is slightly strong.
- **Timing scale.** The medians match the [WP-0110 summary](../../../coordination/WP-0110/summary.json), and 1.498 s and 2.596 s follow. The README properly denies that these are predictions or bounds.
- **Comparator sensitivity.** The 79.360 µs gap uses split replay of paired rows. Two isolated dense singleton medians minus the pair median give 54.828 µs, or about 1.035 s and 1.794 s. Those medians come from different rounds, so this shows sensitivity and corrects nothing.
- **Precedent.** [WP-0105](../../../research/WP-0105/findings.md) supports the statement about four natural disjoint pairs on the older gather design.
- **Bindings.** The [expert hook](../../../research/WP-0111/banks111.py) rejects nested binding. The [router harness](../../../research/WP-0091/replay.py) enforces layer order on one binding.

## Checks performed

| Command | Result |
| --- | --- |
| `date -u` | Tue Dec 29 05:24:45 AM UTC 2026 |
| `git status --short --branch` | `## review/wp-0112-reconciliation`, clean |
| `git rev-parse HEAD` | `b21133279a62585a23c10dd44c7e1b07c850446e` |
| `python3 -I -B docs/research/WP-0112/check.py` | No error. All 18 lines match `checks.txt` by reading |

In the worktree I read the README through the revision section, the scheduling code, both hooks, the WP-0110 summary and findings, and the WP-0105 findings. Routing files, /005 and the WP-0111 findings came from the dispatch.

## Residual limits

- Layer 1 clocks on rows from one context may not transfer to other layers, live generation or two windows. The error could run either way.
- Refill omits prefill stalls, output buffering and the memory for a second context.
- I did not recheck the other README sections, raw timing evidence or literature. No hardware, model or network was used, and I changed no files.

## Next action

The chair can take the discussion to Jack. Softening "reversal" is optional. Publication receipt is pending.