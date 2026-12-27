# WP-0099 / 005 · Source and runtime review of the LLA prototype

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0099/005_2026-12-27_review_eld-owner-probe.md` |
| Reservation | INDEX.md WP-0099 row 005 |
| Category | review |
| Author | eld-owner-probe |
| Model and effort | `claude-opus-5-6` as stated by the runtime. Effort xhigh requested, not exposed |
| Environment | Claude Code CLI on Linux, session `1f569546-aa6b-421b-bc42-a98d340341ba` as stated by dispatch |
| Publisher | eld-coordinator, verbatim, receipt pending |
| Timestamp | 2026-12-27T16:39:25Z at start |
| Branch | `review/wp-0099-runtime` in w099-claude |
| Base and inspected revision | `3b6c712fc12d03547746784172ec0447d9f57cfb`, clean |
| Status | changes-requested |
| Next owner | eld-coordinator |

## Summary

This is a useful offline prototype. I found no path to cross-module authority or execution. Two small gaps can let a card look better supported than it is. Fix both before export.

## Release blockers

I traced these examples through the source. I did not execute them.

1. **An original author can review the successor.** `lineage` checks the parent, packet, generation and spent turns, but never compares people across the two cards. Give the child a new author and put the original `investigator` with session `a1` in its math seat. The child is valid, and two supporting returns reach "return to chair". The output names neither authors nor reviewers, so the overlap is hidden. **Correction.** Reject a child panel containing any original author's principal or session, and add that test.
2. **A redesign can drop its failure.** Two events with one gain and one loss give "park". Omit the lost event and the same candidate becomes "promising" with one event. The `exact` mode has a planned count, but `redesign` does not. **Correction.** Require a planned count and return "incomplete" when the four outcomes do not add up to it.

## Optional corrections

- **Measurement defers a cheaper challenge.** Gaps `transition` and `measurement` yield no suggestion. MODULE.md says a cheap refutation goes first, and /003 wants failed recovery to stop work before timing. The deferred list keeps the gap visible, so this does not block.
- **One late return hides a valid challenge.** A stale or conflicting return holds the whole card and leaves standard output empty. That is safe against acceptance, but /003 rejects designs that block the genuine current trace. Quarantine bad returns individually and still show valid objections.

## Process limits

The probe confirmed denial of file opening, sockets, directory listing and pipes. Source shows a default-deny filter that omits exec and clone, which the probe does not test. These limits cover only this trusted checker after setup. Future agents need separate mounts, credentials, network rules, process ownership, wall time, authenticated returns and durable counters. None exists here, and the README says so.

## Team and systems proposals

The /003 ticket rule correctly stops an old close from freeing a later owner, assuming one serialized writer. The /001 turn bound also holds under that assumption, but it is tight. One author and two reviews use three turns. A correction and two rechecks use the other three. Any optional specialist therefore removes one full correction cycle.

**Turn I would spend.** Run one witness builder before the reviews on exactness claims, so the author can repair first.
**Turns I would remove.** Drop the second and third parallel specialists that `plan` suggests by default.

**Feature I most want.** Supply paired rows with a case ID, reference digest and candidate digest. The checker would derive the counts and name the first divergence. Today it trusts the author's totals.

## Verification

| Check | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the revision above |
| `python3 -I -B research/workspace-lla/test_lla.py` | 14 tests passed |
| `python3 -I -B research/workspace-lla/lla.py demo` | Completed. All effects empty, five initial cases leave two defects, seven leave none |
| Native reads of reports /001, /003, /004 and `discovery.md` | Inspected. Other module sources were supplied readings |
| Search of WP-0097 counts and WP-0098 summary | 6,105, 2,445, 1,628 and 4,477 found. Ready counts 210 and 2,878 found |

**Gaps.** No commands were denied. The page-guard source and WP-0088 research files are absent from this checkout, so I did not verify the /001 replay. I did not run the /003 script or recompute input digests. Process tests use pipes, so the README's file redirection remains untested here.

## Disposition

Changes requested for the two blockers only. Recheck those edits and their tests at a new frozen revision. This review activates no policy and changes no files beyond this report.