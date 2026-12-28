# WP-0104 / 002 · Separate launch sharing from expert reuse

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0104/002_2026-12-28_research_eld-decoder-systems.md`
- **Sequence** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/97e0d427aeb063af4d93aad10c3c70d5e2a8323f/INDEX.md#L2635) and [assignment](../../../coordination/WP-0104/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`, consistent with the chair's earlier dispatch. The runtime exposed Codex and the session ID. Exact backend and applied effort were not independently visible to me.
- **Environment** Linux shell, Git 2.43.0, Python 3.12.3 standard library
- **Publisher** Local commits by author. Unchanged publication by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T06:43:40Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0104-device` in `/home/eledgercare/dev/eledgercare-worktrees/w104-systems`
- **Base** `97e0d427aeb063af4d93aad10c3c70d5e2a8323f`
- **Deliverable** `2bab32aad992bdfb304cdb2eafb7875c3ba86a14`
- **Previous report** None in WP-0104
- **Related work** [WP-0103 /004](../../eld-coordinator/WP-0103/004_2026-12-28_verification_eld-coordinator.md), [WP-0102 /002](../WP-0102/002_2026-12-28_research_eld-decoder-systems.md), [WP-0101 /001](../WP-0101/001_2026-12-28_implementation_eld-decoder-systems.md) at the base above
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` and `eld-math-reviewer`

## Summary

First test a disjoint pair, comparing one twelve-slot grid per stage with two six-slot grids and the paired-count control. Include the improved serial singleton. The second GPU design reuses a weight tile across distinct row accumulators. I authored this proposal and the earlier offline oracle. I did not consult current co-investigators or independently review this candidate.

## Objective and acceptance criteria

Compare two device schedules with paired host returns. Charge the serial comparator for its own improvements, distinguish zero overlap from weight reuse, preserve numerical and branch identity and supply a falsifiable crossover.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0104/device.md` | Schedules, arithmetic, limits and separating experiment |
| Added afterward | `docs/agent-reports/eld-decoder-systems/WP-0104/002_2026-12-28_research_eld-decoder-systems.md` | Reproduction and additional boundary checks |

Only local commits and the owned checkout changed. No external effects or push.

## Decisions and rationale

In the memo's constructed case paired counts beat the old serial A on dense C but lose to improved A. Under the same additive assumptions expert dispatch requires mean overlap M > ((G/11 − Xa)/B − s + v)/u when u is positive. This follows by setting the expert gap below zero. On dense the threshold is 3.4006 for P and 1.9620 for C. Both short thresholds exceed six and are impossible under these assumed costs. The times assigned to individual operations are hypothetical.

A reused expert table illustrates a race. If both old rows selected experts 0 through 5 and the new second row selects 6 through 11, leaving old entries intact makes both expert 0 and expert 6 write row one, slot zero. Clear before filling, and ensure all old consumers have finished.

## Verification

I ran these checks at the clean deliverable, with Bash pipefail for both comparisons.

| Check | Result |
| --- | --- |
| `git diff --check HEAD^ HEAD`, `git diff --name-status HEAD^ HEAD`, `git status --short --branch` | Clean. Only the memo was added. |
| `python3 -I -B docs/research/WP-0103/recount.py` piped to `diff - docs/coordination/WP-0103/summary.json` | Exit 0, exact match |
| `python3 -I -B docs/research/WP-0103/budget.py` piped to `diff - docs/coordination/WP-0103/budget.json` | Exit 0, exact match |
| `python3 -I -B docs/coordination/WP-0103/challenge.py` | Both windows rejected altered positions, reversed attempts, timed leaks and invalid series. Boundary tests passed. |
| Python pathlib link inspection and `git diff --exit-code cdbb5005403d3a1a4ec0eb48fc64913932865754 HEAD -- docs/coordination/WP-0103/{summary,budget}.json research/astra/sources/{hf-config.json,hf-_sparse_base_impl.py}.txt` | All local memo targets present. Evidence and two source snapshots unchanged. |

The following Python checks ran through `python3 -I -B -`. Integer labels test row and slot recovery. The last four outputs for each case in the first script compare paired counts to improved A, slots to improved A, then expert dispatch at zero and two common experts to improved A.

```python
import json
from pathlib import Path
from itertools import permutations, product

def verify(routes):
    # Distinct integer inputs expose any row or slot being reused.
    direct = {(r,j): 100*r + e for r,row in enumerate(routes) for j,e in enumerate(row)}
    owners = {(e,r): j for r,row in enumerate(routes) for j,e in enumerate(row)}
    restored = {(r,j): 100*r + e for (e,r),j in owners.items()}
    assert restored == direct
    return direct

for routes in product(permutations(range(4),2),repeat=2):
    verify(routes)
for m in range(7):
    a = tuple(range(6))
    b = tuple(reversed(range(6-m,12-m)))
    assert len(set(a)|set(b)) == 12-m
    y = verify((a,b))
    if m:
        assert a[5] in b and y[0,5] != y[1,b.index(a[5])]
verify((tuple(range(6)),))
print("144 small pairs, seven overlap levels, one singleton")

cfg = json.loads(Path("research/astra/sources/hf-config.json.txt").read_text())
assert [cfg[k] for k in ("ep_size","hidden_size","moe_intermediate_size",
    "first_k_dense_replace","num_hidden_layers","n_routed_experts","num_experts_per_tok")] == [1,1280,896,1,12,64,6]
size = 3 * cfg["hidden_size"] * cfg["moe_intermediate_size"] * 2
print(size, 2*size/2**20)
folder = Path("docs/coordination/WP-0103")
audit = json.loads((folder/"summary.json").read_text())["passed_audits"]
stats = next(x["stats"] for x in audit if x["case"] == "w02" and x["arm"] == "C")
D,B,X = (stats[k] for k in ("decisions","attempts","misses"))
cost = json.loads((folder/"budget.json").read_text())["w02"]
for arm in ("original_gap_ms","remaining_gap_ms"):
    G = cost[arm]
    q = G - 11*B*.8
    slots = G - 11*(X*.2+B*.6)
    print(arm, [round(x,3) for x in (q, q+11*D*.2, slots, slots+11*B*.1, slots-11*B*.1)])
```

All 144 ordered small pairs, seven overlap levels and the singleton passed. The dimension check returned 6,881,280 bytes per expert and 13.125 MiB per two ideal reuses. Dense residuals in milliseconds were [1343.354, 7674.954, 3501.554, 4960.154, 2042.954] for P and [−754.964, 5576.636, 1403.236, 2861.836, −55.364] for C.

```python
from pathlib import Path
import json
data=json.loads(Path('docs/coordination/WP-0103/budget.json').read_text())
for case,D,B,X in (('w09',210,73,36),('w02',2878,1326,345)):
    for arm in ('original_gap_ms','remaining_gap_ms'):
        gap=data[case][arm]
        threshold=((gap/11-X*.2)/B-.6+.1)/.1
        print(case,arm,round(threshold,4))
old={(e,r):j for r in range(2) for j,e in enumerate(range(6))}
new={(e,r):j for r in range(2) for j,e in enumerate(range(6*r,6*r+6))}
assert len(new)==12 and len(old|new)==18
assert (old|new)[0,1]==(old|new)[6,1]==0
```

## Review map

Inspect [the exact change](https://github.com/jackgumpe/eledgercare/commit/2bab32aad992bdfb304cdb2eafb7875c3ba86a14), [memo](../../../research/WP-0104/device.md), [native expert arithmetic](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L505-L824), [pair](../../../research/WP-0103/checked.py) and [measured budgets](../../../coordination/WP-0103/budget.json). Challenge the private address table lifetime, intermediate rounding, choice of comparator and transferability of the additive model.

## Risks, disagreements and unfinished work

Live route overlap, exact kernel arithmetic, memory traffic and timing remain unknown. There was no model or device execution, installation or live implementation. Two checks of optional historical WP-0080 paths found them absent in this checkout. No inference depends on them. The first filesystem report-link check also found three historical reports absent from this sparse checkout. Their exact paths were verified in the base Git tree. All assigned WP-0103 checks ran.

## Handoff

The chair can publish the two commits unchanged and bind them for source and mathematics review. Remote verification and independent disposition remain pending. No automatic live release.
