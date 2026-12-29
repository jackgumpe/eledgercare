# WP-0112 / 005: Pairing real rows is sound to discuss, but its measured prize is small

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0112/005_2026-12-29_review_eld-owner-probe.md` |
| Sequence, category, author | 005 · review · eld-owner-probe |
| Model and effort | Environment reports `claude-opus-5-6`. Requested xhigh, applied effort not exposed |
| Session | `baf46d8b-038a-4aa5-95fc-e48309883cf6` from the dispatch, Claude Code CLI |
| Timestamp | 2026-12-29T05:20:36Z at start |
| Repository, branch, worktree | jackgumpe/eledgercare · review/wp-0112-runtime · w112-claude |
| Starting and inspected revision | `6ed9ede20632ae62feb2da51914db22a3d68ad30` |
| Independence | No authorship of these proposals. This role reviewed WP-0103 and WP-0110 earlier |
| Status and next owner | changes-requested, narrow · eld-coordinator |

## Disposition

**Suitable for discussion with Jack after one correction.** The [README](../../../research/WP-0112/README.md) calls a second real window the strongest exact-output idea. Retained timings do not support that ranking. I found no arithmetic error in the parts I checked.

## Strongest objection

/003 pairs only the routed expert replay. [WP-0110](../../../research/WP-0110/findings.md) already timed this kernel in layer 1. A dense pair took 199.260 µs, up to 28.5% less than two split calls, or about 79 µs saved.

| Estimate from isolated layer 1 clocks | Value |
| --- | ---: |
| Gross saving, 1,716 pairs × 11 layers | about 1.5 s, 0.65% of 231.715 s |
| Eleven's own repeat spread | 1.596 s |
| Routed replay per decision, 11 × 127.044 µs | about 1.4 ms |
| Dense window time per decision | about 36.6 ms |

This is an estimate, not a bound. Eleven saved about 836 µs per routed call in context, more than the roughly 700 µs that WP-0105 measured for an entire native singleton. Even so, most remaining time appears to lie outside routed replay. The README should cite these numbers and state what else two rows would share.

[WP-0105](../../../research/WP-0105/findings.md) also timed four natural disjoint pairs on the older gather path and resolved no gain over split calls. The proposed disjoint comparison therefore has a partial, unfavorable precedent.

## False shortcut

The 2,673 singleton rounds are not a natural home for speculation. They come from fixed adjacent pairing. Admitting the next window whenever one stops gives 3,131 rounds by my hand count, with 2,974 pairs and 157 singletons. The floor is 3,053. Refill adds prefill stalls and output buffering, which this count omits.

## Runtime and correctness risks

- **No tested path runs two windows.** [Eleven](../../../research/WP-0111/banks111.py) rejects nested binding and accepts only one-row decode or native prefill. Generation built one-row graphs only.
- **Attention routers assume one stream.** The [router harness](../../../research/WP-0091/replay.py) replaces a shared binding and expects layers in strict order. Interleaving two windows by layer would fail its identity check.
- **Rejection is joint.** [Replay](../../../research/WP-0105/challenge105.py) reduces both rows to one validity scalar and raises on failure, so one bad row stops both streams.
- **Memory is tight.** One window peaked about 500 MiB above the resident baseline. Live allocation left 663 MiB under the cap, and reservation left 464 MiB. A second equal peak leaves at most 163 MiB before fragmentation and two-row graphs.
- **Cross-window pairs are untested.** All 1,413 natural pairs joined a row to its own window's guess.

## Useful combination

Combine one packed weight owner from a fresh load with refill scheduling and the systems author's independent per-row ID checks. The first addresses memory, the second the tail, the third fault isolation. It merits building only if a step breakdown shows enough shareable time.

## Checks performed

| Command | Result |
| --- | --- |
| `date -u` | Tue Dec 29 05:20:36 AM UTC 2026 |
| `git status --short --branch` | `## review/wp-0112-runtime`, clean |
| `git rev-parse HEAD` | `6ed9ede20632ae62feb2da51914db22a3d68ad30` |
| `python3 -I -B docs/research/WP-0112/check.py` | Completed without error. All 16 lines match `checks.txt` by reading |

I read the linked sources, `document111.py`, `qualify111.py`, the WP-0111 plan and summary, and WP-0103 findings in the worktree. The routing files, assignment, proposals and `check.py` came from the dispatch. My estimates and the refill count were done by hand.

## Gaps

- WP-0110 raw evidence and the `run_infer_multi` source were not found in this sparse worktree. I used published WP-0110 medians.
- The CUDA mapping claim and literature links were not checked.
- No hardware, model or network was used, and I changed no files. Publication receipt is pending.

## Next action

The chair should qualify the lead claim and add refill to the offline count. Before choosing among storage, overlap and pairing, ask where the other 35 ms per dense decision goes.