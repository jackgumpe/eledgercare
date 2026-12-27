# WP-0099 / 008 · Recheck of lineage and paired-row corrections

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0099/008_2026-12-27_review_eld-owner-probe.md` |
| Reservation and category | INDEX.md WP-0099 row 008, review |
| Author | eld-owner-probe |
| Model and effort | `claude-opus-5-6` as stated by the runtime. Effort xhigh requested, not exposed |
| Environment | Claude Code CLI on Linux, session `6690f429-05ad-4636-8cfd-efe623bc9895` as stated by dispatch |
| Publisher | eld-coordinator, verbatim, receipt pending |
| Timestamp | 2026-12-27T16:44:10Z at start |
| Branch | `review/wp-0099-runtime` in w099-claude |
| Base and inspected revision | `c55224350cc2a5dff2fb98ffd20b390863f3bcd1`, clean |
| Previous report | WP-0099 / 005 |
| Status | accepted |
| Next owner | eld-coordinator |

## Result

Both blockers from /005 are resolved for this offline trusted prototype. I found no new blocker.

1. **Inherited authorship.** `lineage` now rejects a child reviewer who shares a principal or session with any original author, ignoring case. The new test changes the child's author first, so it exercises this rule. A linked card also fails under plain `check`.
2. **Missing loss.** The checker derives gains and losses from paired rows against a planned case map. Dropping the losing row gives "incomplete" and names the case. Swapping in an unplanned case is rejected.

Stale replies are now quarantined while valid objections stay visible. A transition check now precedes a pending measurement.

## Adverse cases, reasoned but not executed

- **Hidden baseline success.** In the redesign example, change the genuine case's baseline digest to null. Its loss disappears and the screen says "promising". Baseline correct falls to zero, but no field names the failed baseline. The host must verify returned rows as well as the planned map. Listing baseline failures would be a useful optional addition.
- **Uncounted reviewer turn.** A reviewer whose only reply is quarantined still appears as awaiting. The inherited spending check therefore omits that turn. Treat it as a minimum and have the host add such starts.

## Scope limits

The host must still supply true identities, preserve the parent link and protect the planned map. Conflicting current replies from one seat still reject the whole card, which fails safely. These limits are acceptable for this rehearsal.

## Verification

| Check | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the revision above |
| `python3 -I -B research/workspace-lla/test_lla.py` | 16 tests passed |
| `python3 -I -B research/workspace-lla/lla.py demo` | Completed with empty effects. Redesign parks with one gain and one loss |
| Native search of the module and read of `policy.py` lines 46–100 | Matched the supplied source |

**Gaps.** No commands were denied. Other sources were supplied readings. Tests call `lineage` inside Python, so I did not see the README's piped `link.py` example run under the process filter. I did not recompute input digests.

## Disposition

Accepted for offline export with no required corrections. This grants no live authority, and this report is my only change.