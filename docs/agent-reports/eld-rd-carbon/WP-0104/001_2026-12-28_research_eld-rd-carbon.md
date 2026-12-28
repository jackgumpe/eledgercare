# WP-0104 / 001 · When two rows select the same expert

- Report path `docs/agent-reports/eld-rd-carbon/WP-0104/001_2026-12-28_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/97e0d427aeb063af4d93aad10c3c70d5e2a8323f/INDEX.md#L2634) · [Assignment](../../../coordination/WP-0104/assignment.md)
- Research · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a` · requested `gpt-6.3-astra` at `max`. The session exposes no separate provider confirmation of actual backend or applied effort.
- Local Bash · Git 2.43.0 · Python 3.12.3 standard library · `2026-12-28T06:43:31Z`
- `jackgumpe/eledgercare` · `research/wp-0104-grouping` · `/home/eledgercare/dev/eledgercare-worktrees/w104-team`
- Base `97e0d427aeb063af4d93aad10c3c70d5e2a8323f` over common parent `b76ed94986a86f0ba99654179a5bfe48362c5792`
- Deliverable `49c4cdae32a33d3605bbd2ef7438b6cc7c5c105e`
- Previous [WP-0103 /001](../WP-0103/001_2026-12-28_research_eld-rd-carbon.md) at `36e992a81496b1be060c469c49f70db613c83ad8` · Related [WP-0103 /004](../../eld-coordinator/WP-0103/004_2026-12-28_verification_eld-coordinator.md) at base
- Status ready-for-review · Next owners `eld-owner-probe` and `eld-math-reviewer`. Unchanged publication by `eld-coordinator` pending.

## Summary

Test adjacent singleton calls against selective batching, accounting separately for paired count returns. Consider shared weight tiles if a native batch changes bytes. The projected ranking depends on overlap, exposed cost and packing overhead, none measured for expert pairs. This is author verification of independent proposals. I also authored the preceding position audit.

## Objective and acceptance criteria

Supply competing mechanisms with a rank reversal, preserve row and slot identity under ties, reconstruct thresholds against A for P and C, challenge recovery and define a separating test. Use only pinned source and CPU records.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0104/grouping.md` | Ranking, proof, boundary examples and selection criteria |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0104/001_2026-12-28_research_eld-rd-carbon.md` | Source pins, checks and handoff |

Local commits only. No network operation, checkpoint access, GPU use, environment change, production edit, shared ledger edit or push.

## Decisions and rationale

Both expert inputs exist after the second attention update. Moving attention ahead of its dependency would invalidate the experiment. Preserve the gate at width one and carry the original destination through packing, processing and scatter. Pairing equal expert IDs still admits a row swap. A separate adjacency control tests how much a changed order alone contributes. Weight-tile sharing requires a separate numerical demonstration.

## Verification

At the deliverable I ran these commands from the worktree root.

```bash
set -eo pipefail
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
python3 -I -B docs/research/WP-0103/recount.py | diff - docs/coordination/WP-0103/summary.json
python3 -I -B docs/research/WP-0103/budget.py | diff - docs/coordination/WP-0103/budget.json
python3 -I -B docs/coordination/WP-0103/challenge.py
git diff --exit-code cdbb5005403d3a1a4ec0eb48fc64913932865754 HEAD -- docs/coordination/WP-0103/{budget,summary}.json docs/research/WP-0103/{checked,probe,recount,budget}.py docs/research/WP-0100/transaction.py research/astra/sources/hf-{config.json,_sparse_base_impl.py}.txt
git ls-tree HEAD research/astra/sources/hf-{_sparse_base_impl.py,config.json}.txt
```

The memo was the sole added path. Both WP-0103 results reproduced byte for byte. The challenge for each window rejected 50 altered positions, reversed attempts, 12 timed leaks and four invalid series. Both comparison boundaries, tied block and slowdown controls passed. Selected code and records matched reviewed WP-0103 results revision `cdbb5005403d3a1a4ec0eb48fc64913932865754`. The model source and configuration Git blobs were `3291637638c1366b7b6cd20fd53b6efafcea8a65` and `a1ea89c4c965d5c5bd5c77b21b928aa710aa7af6` for Unlimited OCR 2 revision `0480966938291445591f69f08a13b041c073a96a`.

The integer exercise tests slot recovery before weighting. Reversing equal-ID packing order while using the matching scatter must preserve all slots. Reversing only one group's outputs must change both weighted answers. The cutoff substitution represents a different choice at the same score. The separate FP32 example tests arithmetic order.

```bash
python3 -I -B - <<'PY'
from itertools import permutations, product, groupby
from struct import pack, unpack
def route(a,b,reverse=False,swap=None):
    n=len(a)
    assert n==len(b)==len(set(a))==len(set(b))
    ids=a+b
    x=(1,2)
    order=sorted(range(2*n),key=lambda q:(ids[q],-q if reverse else q))
    grouped=[None]*(2*n)
    calls=0
    for e,indices in groupby(order,key=ids.__getitem__):
        qs=list(indices)
        assert len(qs) in (1,2)
        batch=[100*x[q//n]+e for q in qs]
        if e==swap:
            batch.reverse()
        for q,val in zip(qs,batch,strict=True):
            assert grouped[q] is None
            grouped[q]=val
        calls+=1
    expected=[100*x[q//n]+e for q,e in enumerate(ids)]
    assert calls==2*n-len(set(a)&set(b))
    if swap is None:
        assert grouped==expected
    return tuple(sum((n-s)*grouped[n*j+s] for s in range(n)) for j in (0,1))
pairs=0
for a,b in product(permutations(range(4),2),repeat=2):
    assert route(a,b)==route(a,b,True)
    pairs+=1
for common in range(7):
    for b in permutations(tuple(range(common))+tuple(range(6,12-common))):
        a=(5,3,1,4,2,0)
        assert len(set(a)&set(b))==common
        assert route(a,b)==route(a,b,True)
        pairs+=1
a,b=(7,2),(3,7)
assert route(a,b)==(316,613) and route(a,b,swap=7)==(516,513)
assert route((7,4),b)[0]==318
def f(x):
    return unpack("f",pack("f",x))[0]
z=2**24
assert f(f(z+1)-z)==0 and f(f(z-z)+1)==1
print(pairs,"pairs, both tie orders, swap, cutoff substitution and FP32 passed")
PY
```

Passed 5,184 pairs, each with two tie orders. These comprise all 144 ordered two-of-four pairs and 720 permutations for each of seven intersection sizes with one fixed six-slot first row and one second-row set per size. The swapped outputs produced 516 and 513 instead of 316 and 613. Changing the second selected expert from 2 to 4 changed 316 to 318 with unchanged weights.

I reconstructed the overlap thresholds from all raw block times in the verified summary. Ratios of totals equal ratios of means because each arm has four requests.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
import json
def read(p):
    return json.loads(Path(p).read_bytes())
cfg=read("research/astra/sources/hf-config.json.txt")
assert (cfg["topk_method"],cfg["scoring_func"],cfg["routed_scaling_factor"],cfg["norm_topk_prob"])==("greedy","softmax",1,False)
assert (cfg["num_hidden_layers"],cfg["first_k_dense_replace"],cfg["moe_layer_freq"],cfg["num_experts_per_tok"],cfg["n_routed_experts"])==(12,1,1,6,64)
assert 3*cfg["hidden_size"]*cfg["moe_intermediate_size"]*2==6881280
s=read("docs/coordination/WP-0103/summary.json")
for a in s["passed_audits"]:
    if a["arm"]!="C": continue
    name=a["case"]
    b,d,x=[a["stats"][k] for k in ("attempts","decisions","misses")]
    blocks=s["performance"][name]["blocks"]
    assert len(blocks)==4
    times={k:sum(r[k]["ns"] for r in blocks) for k in "APC"}
    def limit(k):
        return 6*(d+x)*(times[k]-times["A"])/(b*times[k])
    print(name,66*(d+x),11*b,*(round(z,6) for z in (limit("C"),limit("P"),limit("C")/.375)))
    assert (3 < limit("C")/.375 < 4) if name=="w02" else (limit("C")/.375 > 6)
assert .25*2-.75 < 0 < .25*4-.75
PY
```

Passed. Columns give window, individual routed calls, attempted layer pairs, threshold for C, threshold for P and required mean overlap for C under the illustrative cost assumptions.

```text
w09 16236 803 2.403713 2.441994 6.409901
w02 212718 14586 1.149036 1.349509 3.064096
```

The thresholds in the memo are rounded. Use the unrounded expression for a decision. Six slots times eleven routed layers give 66 contributions for each post-prompt row. Each discard adds one row, even at the first-row stop. Every guess has eleven opportunities to group two routes. The prompt and separate shared module are outside these counts but inside the full request clock. In the illustrative dense case, the right side for C divided by 0.375 is about 3.0641 of six slots. The analogous short requirement exceeds the six-slot maximum.

## Review map

[Exact diff](https://github.com/jackgumpe/eledgercare/compare/97e0d427aeb063af4d93aad10c3c70d5e2a8323f...49c4cdae32a33d3605bbd2ef7438b6cc7c5c105e) · [Proposal](../../../research/WP-0104/grouping.md) · [Expert loop](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L824) · [Measured budgets](../../../coordination/WP-0103/budget.json). Inspect the two distinct kinds of ties and the separate addition of the shared expert.

## Risks, disagreements, and unfinished work

The numerical examples assume additive exposed costs, fixed proposals and a single rank. Integer routing does not establish native BF16 equality, cache residency or savings. True overlap, per-call exposed times and traffic require later measurements. No model, device comparison or new implementation ran.

## Handoff

The runtime reviewer should challenge shape, weight precision and branch isolation. The mathematics reviewer should reconstruct the stop-inclusive denominators, thresholds and rank reversal. The chair receives both local commits for unchanged publication and remote verification. No implementation acceptance or execution release follows.
