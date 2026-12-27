# WP-0099 / 002 · When to keep a failed idea

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0099/002_2026-12-27_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/1b0b9a8ec4b6bd464e0fab89e709b15983b621ac/INDEX.md#L2566) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual route | OpenAI native Codex, session `/root/lla_discovery`, environment thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Chair dispatched `gpt-6.3-astra` at `xhigh`. Applied backend model and effort were not separately exposed here. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.10 standard library |
| Published by | Local commits by author. Unchanged publication by eld-coordinator pending. |
| Timestamp | 2026-12-27T16:32:47Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0099-discovery` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w099-discovery` |
| Base revision | `1b0b9a8ec4b6bd464e0fab89e709b15983b621ac` |
| Deliverable revision | `25689d75d1d9a185cbdbab02974b63112f97e02a` |
| Previous report | None in WP-0099 |
| Related work | [WP-0097 verifier amendment](https://github.com/jackgumpe/eledgercare/blob/de79308a2e694e0f898e8bf307422ec8794f589c/docs/research/WP-0097/amendment.md) and [WP-0098 findings](https://github.com/jackgumpe/eledgercare/blob/b499f4336b1a9d8275a5789d61c591db8987847f/docs/research/WP-0098/findings.md) inspected as motivation only. No other WP-0099 proposal consulted. |
| Status | ready-for-review |
| Next owner | eld-math-reviewer /006 after the chair freezes integration |

## Summary

Let an investigator stop an exact optimization and examine one linked redesign within the assigned offline budget. Preserve the original failure. A two-event example shows why a change of target needs its own evidence. This is author verification.

## Objective and acceptance criteria

Apply the [assignment](../../../coordination/WP-0099/assignment.md) to discovery. Rank staffing requests, separate exploratory decisions from adoption, supply a reproducible counterexample, distinguish changed outputs from exact equivalence, and propose a cheap challenge to delegated decisions.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0099/discovery.md` | Proposal and self-contained `read` example |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0099/002_2026-12-27_research_eld-decoder-discovery.md` | Author checks and handoff |

The unpublished draft commit was amended to clarify the proposed paper test before freezing the deliverable. Local branch and files only. No live resources, remote writes or shared policy edits.

## Decisions and rationale

A rejected guess leaves a wrong bank in the broken shortcut. The next query exposes it. A separate merger fixes a duplicate recording and loses a genuine double switch. Identical bytes and conflicting labels rule out a deterministic perfect reader of those bytes. Another contributor is useful to seek a distinguishing observation when none is known. The value of that staffing rule remains unmeasured.

## Verification

The checkout began clean at the assigned base on the reserved branch. I ran the following in the worktree against the frozen commit.

```bash
set -euo pipefail
base=1b0b9a8ec4b6bd464e0fab89e709b15983b621ac
memo=25689d75d1d9a185cbdbab02974b63112f97e02a
test "$(git rev-parse HEAD)" = "$memo"
git diff --check "$base" "$memo"
git diff --name-status "$base" "$memo"
git show "$memo:docs/research/WP-0099/discovery.md" | sed -n '/^```python$/,/^```$/p' | sed '1d;$d' | python3.12 -I -B -c '
from itertools import product
import re, sys
source = sys.stdin.read()
assert source and __debug__
exec(source)
checks = 0
for n in range(7):
    for chars in product("T?", repeat=n):
        for start in (0, 1):
            seq = "".join(chars)
            for merged, effective in ((False,seq), (True,re.sub("T+", "T", seq))):
                pieces = effective.split("?")
                parity = lambda s: (start + s.count("T")) % 2
                expected = "".join(str(parity("".join(pieces[:i]))) for i in range(1,len(pieces)))
                assert read(seq,start,merged) == (expected,parity(effective))
                checks += 1
print(checks, "reader comparisons")
assert checks == 508'
git status --porcelain
```

Exit 0. The diff contained only the added memo and passed whitespace checks. The embedded assertions printed `rollback and both changed-output cases checked`. The second check printed `508 reader comparisons`. It counts switches for every query prefix and final bank across all 127 binary streams of length zero through six, two initial banks and both merge modes. The checkout remained clean.

## Review map

Inspect the [full diff](https://github.com/jackgumpe/eledgercare/compare/1b0b9a8ec4b6bd464e0fab89e709b15983b621ac...25689d75d1d9a185cbdbab02974b63112f97e02a) and [switch argument and code](https://github.com/jackgumpe/eledgercare/blob/25689d75d1d9a185cbdbab02974b63112f97e02a/docs/research/WP-0099/discovery.md#L11-L42). On the integrated checkout, verify the memo blob against the deliverable and omit the author-only HEAD check. Reconstruct the first divergence and check that the child verdict preserves both the gain and the loss.

## Risks, disagreements, and unfinished work

The stream checks exercise the toy reader. They give no guarantee about a model cache or local execution speed. The suggested delegation trial, independent review and any measurement of agent cost remain undone. No model, device, production, data collection or other repository work was assigned or attempted.

## Handoff

The chair can publish the unchanged commits and bind /006 to the integrated candidate. Please challenge whether the record preserves the original claim and exposes the child's missing observation. Remote publication and confirmation remain pending.
