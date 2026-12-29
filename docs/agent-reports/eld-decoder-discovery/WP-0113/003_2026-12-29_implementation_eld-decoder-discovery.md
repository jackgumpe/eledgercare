# WP-0113 / 003 · Mirrored clocks and offline decision counts

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0113/003_2026-12-29_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/INDEX.md#L2760) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-29T05:57:12Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0113-clocks` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w113-discovery` |
| Base revision | `70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3` |
| Deliverable revision | `03b0c29a34c91398d7cd3e14e1d5f04e55ea621b` |
| Previous report | None in WP-0113 |
| Related work | I authored [WP-0111 /003 clocks](https://github.com/jackgumpe/eledgercare/blob/7d7815a50d1c2f61eca6db8474fa3319ea4e2bec/docs/agent-reports/eld-decoder-discovery/WP-0111/003_2026-12-28_implementation_eld-decoder-discovery.md), [WP-0112 /003 paired work](https://github.com/jackgumpe/eledgercare/blob/66e776d638c2740ba7e19d3ff569ee4c731a1479/docs/agent-reports/eld-decoder-discovery/WP-0112/003_2026-12-29_research_eld-decoder-discovery.md) and WP-0105 through WP-0110 /003. FIFO comes from the [WP-0112 Opus challenge and chair reconstruction](../../../research/WP-0112/README.md). |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 after integration |

## Summary

Eight CPU tests passed. The verifier rejected all 512 individual digest and token mutations. A separate rational calculation reproduced 19,000 synthetic comparisons. The offline two-slot calculation matched a direct simulation on 1,024 small inputs. These are author checks. No live measurements were collected.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0113/assignment.md) requires four complete clocks in Stock, Eleven, Eleven, Stock order. Validate identities, durations, nesting, all 64 windows and the strict two-pass rule. Separate observed elapsed times from hypothetical counts for fixed adjacent pairs and first-in, first-out refill.

## Change inventory

| Action | Exact path or external resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0113/clocks113.py` | `verify(documents)`, stock identities, metrics, comparisons and `_schedules` |
| Added in deliverable | `docs/research/WP-0113/clocks113_test.py` | Synthetic clocks, corruption, thresholds, populations and independent round simulation |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0113/003_2026-12-29_implementation_eld-decoder-discovery.md` | Verification and handoff |
| Local scratch | `~/eLedgerCare-Speed/WP-0113/discovery` | Private temporary root, mode 0700. No retained evidence files required. |

No service, installation, model, GPU, product, remote or shared ledger changes.

## Decisions and rationale

The first Stock pass supplies the window lengths and ordered output hashes for the fresh register. Require lowercase 64-digit hexadecimal SHA-256 strings, exact joined and window agreement, integer token counts from 1 through 23,999 and positive-duration half-open intervals with nonnegative integer nanosecond endpoints. Adjacent endpoints may coincide. Any invalid record prevents comparison.

The `arms` tables contain two chronological durations, their mean and absolute difference. Seconds per page and pages per minute use mean elapsed time and the corresponding page count. Total includes gaps. Groups sum window durations. Four consecutive quarters contain 16 windows each. The four dense windows are 2, 23, 42 and 62. Other covers 60 windows, divided into eight expanded and 52 ordinary. Tail means w63+w64 after the final dense window. P95 and maximum measure ranks 61 and 64 of 64 three-page durations within each pass. A rank may select different windows across passes. Every named window also has an individual row.

In `comparisons.all_vs_stock`, let $d_i$ be Stock minus Eleven nanoseconds for block $i$, and $r$ the larger within-arm absolute change. Faster requires both $d_i>0$ and $d_1+d_2>2r$. Slower applies the rule to the negatives. Equality or mixed signs remain unresolved. For Stock times 100 and 100 against 99 and 97, mean savings and spread both equal 2, so the result is unresolved. Reduction percent divides the sum of savings by the sum of Stock times and multiplies by 100.

The separate `schedules` object counts one retained decision per token because prefill supplies the initial choice and the stop replaces it in the decode count. In unit rounds, fixed pairs take the maximum of each adjacent pair's lengths and sum these maxima. FIFO adds the next length to the smaller current finish round, slot zero first on ties. Each addition records the earliest legal completion given immediate admission. With $D$ decisions and $R$ rounds, the two equations $D=2P+S$ and $R=P+S$ give $P=D-R$ paired rounds and $S=2R-D$ singletons. The capacity floor $\lceil D/2\rceil$ need not be achievable. Lengths 1, 1 and 10 take 11 FIFO rounds despite a floor of six.

## Verification

The branch began clean. Commands ran on the source commit. For independent review use a private scratch root and confirm both source blobs before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0113/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
set -e
base=70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3
candidate=03b0c29a34c91398d7cd3e14e1d5f04e55ea621b
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3 -I -B -S docs/research/WP-0113/clocks113_test.py -v
git status --porcelain
python3 -I -B -S - <<'PY'
from fractions import Fraction
from collections import Counter
import random, sys
sys.path.insert(0, "docs/research/WP-0113")
import clocks113 as c
from clocks113_test import fixture
docs = fixture()
rejected = 0
for d in docs:
    for w in d["windows"]:
        for key, bad in [("output", "b"*64), ("tokens", 23999)]:
            value = w[key]
            w[key] = bad
            try:
                c.verify(docs)
            except ValueError:
                rejected += 1
            w[key] = value
assert rejected == 512
rng = random.Random(113)
outcomes = Counter()
for _ in range(250):
    gap = rng.randrange(50)
    times = [[rng.randint(1, 100000) for _ in range(64)] for _ in range(4)]
    data = fixture(times, gap)
    table = c.verify(data)["comparisons"]["all_vs_stock"]
    samples = []
    for seq in times:
        dense = sum(seq[k] for k in [1, 22, 41, 61])
        extra = sum(seq[::16]) + sum(seq[15::16])
        items = {f"w{i:02}": t for i, t in enumerate(seq, 1)}
        items.update({f"q{i+1}":sum(seq[16*i:16*i+16]) for i in range(4)})
        items.update(total=sum(seq)+65*gap, dense=dense, other=sum(seq)-dense,
                     ordinary=sum(seq)-dense-extra, expanded=extra, tail=seq[62]+seq[63],
                     p95=sorted(seq,reverse=True)[3], max=max(seq))
        samples.append(items)
    assert table.keys() == samples[0].keys()
    for key, row in table.items():
        u, x, y, v = [s[key] for s in samples]
        mean = Fraction(u+v,2) - Fraction(x+y,2)
        spread = max(abs(u-v),abs(x-y))
        outcome = "unresolved"
        if u > x and v > y and mean > spread:
            outcome = "faster"
        if u < x and v < y and -mean > spread:
            outcome = "slower"
        assert row == dict(delta_ns=[u-x,v-y], mean_delta_ns=mean, span_ns=spread,
                           reduction_pct=float(200*mean/(u+v)), outcome=outcome)
        outcomes[outcome] += 1
assert sum(outcomes.values()) == 19000
print(rejected, outcomes)
counts = c._schedules([253,2878,209,209,210,209,209,209,210,209,209,209,211,209,209,253])
assert counts["adjacent"]["rounds"] == 4389 and counts["fifo"]["rounds"] == 3131
print(counts)
PY
git status --porcelain
```

Both checks exited zero. Only the two named source paths appeared. Whitespace and status checks passed. The eight tests exercised neutral outcomes, timing boundaries, malformed evidence including consistent invalid references and 1,024 five-window queues. All 512 additional corruptions were rejected. Exact arithmetic agreed for 14,868 unresolved, 2,170 faster and 1,962 slower synthetic comparisons. The last count check uses the earlier 16 lengths from [WP-0111](../../../research/WP-0111/clocks111.py). It reproduced 4,389 adjacent rounds and 3,131 FIFO rounds with 2,673 and 157 singletons respectively. These counts describe the prior 48-page register only.

## Review map

Inspect [the pinned diff](https://github.com/jackgumpe/eledgercare/compare/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3...03b0c29a34c91398d7cd3e14e1d5f04e55ea621b), especially first-pass validation in `_document`, interval populations in `_GROUPS`, `_compare` and independent event simulation in the tests. At integration check clock boundaries and the serialization used to produce hashes.

## Risks, disagreements, and unfinished work

Equal recorded hashes establish agreement with the recorded reference only. The caller must tie them to actual bytes. Scoring against truth is separate. Two repeats are descriptive. Simulated rounds assume instantaneous admission and equal work per busy slot, without evidence for memory feasibility or speed. No live results or new scheduling implementation were attempted.

## Handoff

Chair publication and remote confirmation are pending. /004 reviews the exact integrated source before any device release.
