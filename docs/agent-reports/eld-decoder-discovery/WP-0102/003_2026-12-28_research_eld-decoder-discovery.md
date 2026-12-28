# WP-0102 / 003 · Search the emitted prefix before validating input scalars

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0102/003_2026-12-28_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/679caf55e1c722152939e028c9bdfd5409f8c8e0/INDEX.md#L2611) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Session | OpenAI native Codex `/root/lla_discovery`, thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied model and effort not independently exposed here. |
| Execution environment | Linux shell, Git 2.43.0 and CPython 3.12.10 standard library |
| Published by | Author local commits. Unchanged publication by eld-coordinator pending. |
| Timestamp | 2026-12-28T05:17:53Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0102-overlap` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w102-discovery` |
| Base revision | `679caf55e1c722152939e028c9bdfd5409f8c8e0` |
| Deliverable revision | `77913126fcdea1ed030a00486c9d176eca9837e0` |
| Previous report | None in WP-0102 |
| Related work | [WP-0101 reconstruction](https://github.com/jackgumpe/eledgercare/blob/679caf55e1c722152939e028c9bdfd5409f8c8e0/docs/coordination/WP-0101/verification.md) |
| Status | ready-for-review |
| Next owner | eld-owner-probe /005 and eld-math-reviewer /006 on integration |

## Summary

First investigate the checked host position if immutability can be established. Early history search is legal under the memo's assumptions but can lose time. Author checks only.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0102/assignment.md) asks for a distinct schedule, causality argument, failure case, bound and test priority. Compare traffic and retained work to the two synthetic Linux windows. No implementation or device use.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0102/overlap.md` | Schedule, induction, break-even screen |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0102/003_2026-12-28_research_eld-decoder-discovery.md` | Reproduction and handoff |

Local branch and worktree only. No external resources changed.

## Decisions and rationale

Keep the pending draft private. Using it in the prefix at short choice 70 would replace a real page marker. A synchronous input path might leave no work to cover. Even with 30 microseconds outstanding, the hypothetical 40 microseconds of coordination lose 10 microseconds when lookup costs 50.

## Verification

I inspected the generator, wrapper, transaction, predictor and cited timing records. The worktree began clean. These commands ran on the frozen memo.

```bash
set -eo pipefail
base=679caf55e1c722152939e028c9bdfd5409f8c8e0
candidate=77913126fcdea1ed030a00486c9d176eca9837e0
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3.12 -I -B - <<'PY'
import json, runpy
from pathlib import Path
root = Path("docs/research/WP-0101")
propose = runpy.run_path(str(root/"proposal.py"))["propose"]
performance = json.loads(Path("docs/coordination/WP-0101/summary.json").read_text())["performance"]
for slot in (2, 3, 6, 7):
    row = json.loads((root/f"evidence/trial-{slot}.json").read_text())
    case, k, _ = row["design"]
    ids = row["retained"]["streamed"]
    pending, hits, attempts, proposals = None, 0, 0, []
    for t, token in enumerate(ids, 1):
        if pending is not None and token == pending:
            pending = None
            hits += 1
            continue
        proposal = propose(ids[:t], k)
        proposals.append(proposal)
        pending = proposal[-1]
        attempts += int(pending is not None)
    assert proposals == row["rounds"] and len(proposals) == len(ids)-hits
    physical = len(ids)+attempts-hits
    assert row["graph_calls"] == [physical]*12
    if case == "w09":
        assert proposals[[p[0] for p in proposals].index(70)][-1] == 128828 and ids[70] == 128827
    times = performance[case]
    gap = sum(p["predictive"]["ns"]-p["serial"]["ns"] for p in times["pairs"])
    print(case,k,len(proposals),physical,25*attempts,round(gap/1e6/len(times["pairs"])/len(proposals),3))
for w in range(101):
    for length in range(101):
        late, early = w+length, max(w,length)+40
        assert late-early == min(w,length)-40 <= length
assert 30+50-(max(30,50)+40) == -10
print("10201 schedule checks in microseconds")
PY
git status --porcelain
date -u +%FT%TZ
```

Exit zero. Only the added memo appeared in the diff. All proposals and graph counts matched. Columns below give case, policy, lookups, physical rows per layer, additional source reads and required milliseconds per lookup. Both policies use the same timing gap measured on policy one.

```text
w09 1 173 246 1825 4.883
w09 2 173 246 1825 4.883
w02 1 1897 3223 33150 6.912
w02 2 1897 3223 33150 6.912
10201 schedule checks in microseconds
```

## Review map

Inspect [the diff](https://github.com/jackgumpe/eledgercare/compare/679caf55e1c722152939e028c9bdfd5409f8c8e0...77913126fcdea1ed030a00486c9d176eca9837e0). Check the skip predicate against `probe.call`, the first scalar wait against generator input construction, and the upper bound against matched clocks. In integration compare the memo blob before replaying the Python block.

## Risks, disagreements, and unfinished work

The arithmetic assumes fixed costs. This replay checks saved prefixes and workload counts. Residual queue time, runtime safety and attribution require separately released work. No GPU, processor timing, model run or live mutation test.

## Handoff

Chair publication and remote confirmation remain pending. Bind the integrated revision for separate runtime and mathematical review. Keep serial as the reference.
