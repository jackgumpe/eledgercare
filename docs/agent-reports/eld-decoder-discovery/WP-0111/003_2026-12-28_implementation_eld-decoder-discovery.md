# WP-0111 / 003 · Document identity and paired clocks

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0111/003_2026-12-28_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/47ea1cb6c4e6d14bb435fa328260aac2dd839118/INDEX.md#L2732) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T19:43:26Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0111-clocks` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w111-discovery` |
| Base revision | `47ea1cb6c4e6d14bb435fa328260aac2dd839118` |
| Deliverable revision | `d1310a1a954cf957204a48e39bbc18bde1731c7c` |
| Previous report | None in WP-0111 |
| Related work | I authored [WP-0110 /003 slot checks](https://github.com/jackgumpe/eledgercare/blob/86b2629dcd4e26e81ef8c8eb301ca2c3c8d7d93d/docs/agent-reports/eld-decoder-discovery/WP-0110/003_2026-12-28_implementation_eld-decoder-discovery.md), [WP-0109 /003 timing](https://github.com/jackgumpe/eledgercare/blob/d67bdb4a0c59d8478c4f748a9733a2998523d3e1/docs/agent-reports/eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md) and WP-0105 through WP-0108 /003. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 after integration |

## Summary

Six CPU tests passed. Each of 96 single-window digest substitutions was rejected. All 57,000 decisions on synthetic panels agreed with a rational arithmetic check. These are author checks on constructed times. No measured speed claim follows.

## Objective and acceptance criteria

Implement the [assigned clock verifier](../../../coordination/WP-0111/assignment.md). Require all six documents, their exact order, stock identities and token counts before summarizing. Include both passes, variation and a descriptive decision for each arm comparison over each window, the dense and other groups and the whole document.

## Change inventory

| Action | Exact path or external resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0111/clocks111.py` | `verify(documents)`, pinned stock identities, elapsed times, rates and paired comparisons |
| Added in deliverable | `docs/research/WP-0111/clocks111_test.py` | Synthetic clocks, reference checks, corruption, neutral and threshold tests |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0111/003_2026-12-28_implementation_eld-decoder-discovery.md` | Author evidence and handoff |
| Local scratch | `~/eLedgerCare-Speed/WP-0111/discovery` | Private temporary root, mode 0700. No retained evidence required. |

No model, GPU, installation, service, shared ledger or remote changes.

## Decisions and rationale

The module checks [the stock document](../../../research/WP-0086/evidence/document-0.json) against SHA-256 `3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396` and uses its ordered list of 16 window digests. The test compares the 6,105 tokens per document with [WP-0092 experiment.N](../../../research/WP-0092/experiment.py) by reading the source literal. Each interval is half-open with nonnegative integer nanosecond endpoints and positive duration. Adjacent intervals may meet. Windows must be ordered and nested within their own disjoint document intervals.

The first block runs stock, current, all. The second reverses this order. Each `arms` table contains `total`, `dense`, `other` and `w01` through `w16`. Total includes gaps. Dense covers w02. Other sums the remaining 15 window durations in each pass. For mean elapsed seconds $t$ and page count $p$, seconds per page is $t/p$ and pooled pages per minute is $60p/t$. The three denominators are 48, 3 and 45 pages respectively. Each individual window has three pages.

The `comparisons` tables are `all_vs_stock`, `current_vs_stock` and `all_vs_current`. For each pass $i$ the saved nanoseconds are $d_i=c_i-a_i$ with control time $c_i$ and candidate time $a_i$. The threshold $r$ is the larger within-arm absolute change across passes. Faster requires both savings positive and $d_1+d_2>2r$. Slower uses the same rule on the negatives. All other results are unresolved. The implementation compares integers. Reduction percent is $100(d_1+d_2)/(c_1+c_2)$. Against 100 ns in both passes, 99 and 97 ns save 2 ns on average, exactly the 2 ns threshold. This remains unresolved. At 99 and 98 ns, the mean saving of 1.5 ns exceeds the 1 ns threshold.

## Verification

The worktree began clean. Commands ran against the frozen commit. For independent review use a private scratch root and confirm both source blobs before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0111/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
set -e
base=47ea1cb6c4e6d14bb435fa328260aac2dd839118
candidate=d1310a1a954cf957204a48e39bbc18bde1731c7c
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3 -I -B -S docs/research/WP-0111/clocks111_test.py -v
git status --porcelain
python3 -I -B -S - <<'PY'
import math, random, sys
from collections import Counter
from fractions import Fraction
sys.path.insert(0, "docs/research/WP-0111")
import clocks111 as c
from clocks111_test import fixture
docs = fixture()
rejected = 0
for doc in docs:
    for row in doc["windows"]:
        original = row["output"]
        row["output"] = "0" * 64
        try:
            c.verify(docs)
        except ValueError:
            rejected += 1
        row["output"] = original
assert rejected == 96
rng = random.Random(111)
count = Counter()
for _ in range(1000):
    durations = {}
    docs = fixture()
    clock = 10**16
    for d in docs:
        clock += rng.randint(0, 100)
        d["start_ns"] = clock
        values = {}
        for w in d["windows"]:
            clock += rng.randint(0, 100)
            w["start_ns"] = clock
            values[w["case"]] = rng.randint(1, 10000)
            clock += values[w["case"]]
            w["end_ns"] = clock
        clock += rng.randint(0, 100)
        d["end_ns"] = clock
        values.update(total=clock - d["start_ns"], dense=values["w02"],
                      other=sum(v for k, v in values.items() if k != "w02"))
        durations.setdefault(d["arm"], []).append(values)
    result = c.verify(docs)
    for key, table in result["comparisons"].items():
        trial, ref = key.split("_vs_")
        for metric, obs in table.items():
            x, y = [d[metric] for d in durations[ref]]
            a, b = [d[metric] for d in durations[trial]]
            m = Fraction(x + y, 2) - Fraction(a + b, 2)
            r = max(abs(x - y), abs(a - b))
            exp = "unresolved"
            if x > a and y > b and m > r:
                exp = "faster"
            if x < a and y < b and m < -r:
                exp = "slower"
            assert obs["outcome"] == exp and obs["mean_delta_ns"] == m
            assert obs["delta_ns"] == [x-a, y-b] and obs["span_ns"] == r
            assert math.isclose(obs["reduction_pct"], float(200*m/(x+y)))
            count[exp] += 1
assert sum(count.values()) == 57000
print(rejected, count)
PY
git status --porcelain
```

Both checks exited zero. The source diff contained only the two named files. Whitespace and status checks passed. The six tests included changed stock bytes, invalid types, count and identity errors, overlap, neutral decisions, gaps and strict thresholds. The separate check rejected 96 corruptions. Of 57,000 synthetic comparisons, 44,155 were unresolved, 6,462 slower and 6,383 faster.

## Review map

Inspect [the exact diff](https://github.com/jackgumpe/eledgercare/compare/47ea1cb6c4e6d14bb435fa328260aac2dd839118...d1310a1a954cf957204a48e39bbc18bde1731c7c), especially `_reference`, `_document`, `_compare`, and the association of passes in `verify`. At integration check that the caller computes hashes over actual serialized outputs and brackets the intended document and window work.

## Risks, disagreements, and unfinished work

The verifier checks recorded identities and clock consistency. It cannot authenticate when a timestamp was taken or which code produced a digest. The paired rule is descriptive. Two passes cannot separate every order effect from an engine change. No live data, qualification or throughput measurement was attempted.

## Handoff

Chair publication and remote confirmation remain pending. /004 reviews the integrated candidate before any device release.
