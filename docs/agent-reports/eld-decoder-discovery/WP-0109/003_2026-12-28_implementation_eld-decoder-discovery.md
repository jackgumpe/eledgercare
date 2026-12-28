# WP-0109 / 003 · Five-way timing order and savings interaction

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/884cbfb762e964ea3fc8421e624cf98a1e590853/INDEX.md#L2705) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T17:20:31Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0109-clock` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w109-discovery` |
| Base revision | `884cbfb762e964ea3fc8421e624cf98a1e590853` |
| Deliverable revision | `a9e88237e54d19c74875bf966cf89b298a4b2adb` |
| Previous report | None in WP-0109 |
| Related work | I authored [WP-0108 /003 store checks](https://github.com/jackgumpe/eledgercare/blob/d1fc2174c6b1a16f4497a1fab72e76b660d9ef4d/docs/agent-reports/eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md), WP-0107 /003, WP-0106 /003 and WP-0105 /003. This module adapts the previous chair protocols. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 after integration |

## Summary

All 20 orders matched the previous scheduling algorithm. Seven CPU tests passed. On 10,000 synthetic panels the decisions matched the previous rule with ten blocks, and a separate calculation reproduced the interaction. These are author checks. Actual timings remain unknown.

## Objective and acceptance criteria

Implement [WP-0109 /003](../../../coordination/WP-0109/assignment.md) for packed, direct, gate, up and both. Require balanced positions for one row and for joint plus split, paired block differences, strict decision thresholds, signed savings interaction and rejection of malformed panels. Keep measurements and eligibility with the chair.

## Change inventory

| Action | Exact path or external resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0109/clock109.py` | `ARMS`, `BLOCKS`, `timing_order`, `screen`, `interaction` |
| Added in deliverable | `docs/research/WP-0109/clock109_test.py` | Position counts, reversals, strict thresholds, pairing and malformed inputs |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md` | Author verification and handoff |
| Local scratch | `~/eLedgerCare-Speed/WP-0109/discovery` | Private temporary root, mode 0700. No retained output needed. |

No model, GPU, installation, service, shared ledger or remote changes.

## Decisions and rationale

For $k=0,1,2,3,4$, block $2k$ rotates the five names left by $k$. Two-row panels append the same order with `-split`. Block $2k+1$ reverses the complete list. Over the five even blocks every arm occupies each position in its half once. Reversal moves it through the other half once. For one row both passes cover the same five positions, giving two visits each.

For block $i$ let $d_i$ equal control time minus candidate time, both in nanoseconds over the same panel. Let $r$ be the larger of their two within-series ranges. Faster requires all ten $d_i>0$ and median greater than $r$. Slower applies the same rule to $-d_i$. Otherwise the result is unresolved. Comparing the sum of the fifth and sixth sorted differences with $2r$ preserves the strict boundary. Nine savings of 2 ns and one of 4 ns against a constant control yield a median and range both equal to 2 ns, hence unresolved.

For each block compute $(gate_i-both_i)-(packed_i-up_i)$ before taking any median. A gate time of 90 ns falling to 80 ns saves 10 ns. Packed at 100 ns falling to 95 ns saves 5 ns. The interaction is +5 ns. Direct must be present for a complete panel but contributes no term. The result keys are `blocks_ns`, `median_ns`, `min_ns` and `max_ns`. Whole medians are integers and half-nanosecond values use numeric division. The denominator is one matched panel per block. A positive interaction by itself cannot establish a speedup since both savings might be negative.

## Verification

The checkout began clean. The following checks ran on the frozen source. For independent review use private scratch and check the integrated source blobs before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0109/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
set -e
base=884cbfb762e964ea3fc8421e624cf98a1e590853
candidate=a9e88237e54d19c74875bf966cf89b298a4b2adb
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3 -I -B -S docs/research/WP-0109/clock109_test.py -v
python3 -I -B -S - <<'PY'
import random, sys
from statistics import median
sys.path[:0] = ["docs/research/WP-0109", "docs/research/WP-0108"]
import clock109 as c
import protocol108 as prev
for n in (1, 2):
    for i in range(10):
        assert c.timing_order(c.ARMS, n, i) == prev.timing_order(c.ARMS, n, i)
prev.BLOCKS = 10
rng = random.Random(109)
totals = {"faster": 0, "slower": 0, "unresolved": 0}
for _ in range(10000):
    times = {}
    for arm in c.ARMS:
        base = rng.randrange(100, 201)
        times[arm] = [base + rng.randrange(30) for _ in range(10)]
    a, b = times["gate"], times["both"]
    d = c.screen(a, b)
    assert d == prev.screen(a, b)
    totals[d["outcome"]] += 1
    v = [a[i] + times["up"][i] - b[i] - times["packed"][i] for i in range(10)]
    assert c.interaction(times) == dict(blocks_ns=v, median_ns=median(v),
                                        min_ns=min(v), max_ns=max(v))
print(totals)
PY
git status --porcelain
```

Exit zero. Only the two source paths appeared. Whitespace and final cleanliness checks passed. The seven tests included tied blocks, direction reversals, bad shapes and types, and a panel where the median paired difference is 15 ns while the difference of medians is 25 ns. The seeded comparison yielded 2,675 faster, 2,701 slower and 4,624 unresolved screens. Changing the prior block count was confined to this Python process.

## Review map

Inspect [the source diff](https://github.com/jackgumpe/eledgercare/compare/884cbfb762e964ea3fc8421e624cf98a1e590853...a9e88237e54d19c74875bf966cf89b298a4b2adb) alongside [WP-0107 order](../../../research/WP-0107/protocol107.py) and [WP-0108 screen](../../../research/WP-0108/protocol108.py). Check block matching and separate population selection at the call site.

## Risks, disagreements, and unfinished work

Order balance cannot remove arbitrary drift or carryover. Input validation checks names, block counts and positive integer times. Only the caller can ensure all five series refer to the same window, width, repetition and block order. This descriptive screen provides no statistical inference. No live model, timing or GPU checks ran.

## Handoff

Chair publication and remote confirmation are pending. Independent /004 review of the exact integrated candidate is next.
