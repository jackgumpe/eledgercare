"""Reconstruct host intervals from saved events. No hardware or model dependencies."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from statistics import median
from struct import pack, unpack

ROOT = Path(__file__).resolve().parents[3]
RECORD = ROOT/"docs/research/WP-0074/evidence"
META = ROOT/"docs/coordination/WP-0074"
SOURCE = ROOT/"research/astra/sources"


def pinned(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError(str(path))
    return data


def require(test, why):
    if not test:
        raise ValueError(why)


def bindings():
    config = json.loads(pinned(SOURCE/"hf-config.json.txt",
            "607d130a70d5af5a35329aa237acd68651f45504c62cc7ced981066f4e781126"))
    expected = dict(n_routed_experts=64,num_experts_per_tok=6,ep_size=1,topk_method="greedy",
                    num_hidden_layers=12,first_k_dense_replace=1,moe_layer_freq=1)
    require(all(config[k]==v for k,v in expected.items()),"gate")
    moe = pinned(SOURCE/"hf-_sparse_base_impl.py.txt",
            "86da9c5638704bb9338575040568a97b3e10820bbeb426f51c07e866f3423ccd").decode().splitlines()
    decode = pinned(SOURCE/"hf-modeling_deepseekv2.py.txt",
            "24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2").decode().splitlines()
    for lines,sites in ((moe,{572:"sorted=False",752:"new_zeros",755:"argsort",790:".cpu().numpy()",
                              794:"enumerate",800:"expert(",804:"torch.cat",816:"new_x[idxs]",821:".sum("}),
                        (decode,{475:"k_all.float",476:"v_all.float",509:"past_kv.update",516:"torch.cat"})):
        for line,fragment in sites.items():
            require(fragment in lines[line-1],f"site {line}")


# The original report grouped packing through recombination. Keep its parts separate.
APPEND = ("main_history","router_history")
HISTORY = APPEND+("casts",)
SCHEDULE = ("sort_pack","count_read","dispatch")
DISPATCH = SCHEDULE+("combine",)


def measure(deep, light, saved):
    labels = Counter()
    elapsed = Counter()
    edges = deep["choices"]
    marks = deep["marks"]
    steps = sorted(map(int,marks))
    require(len(steps)==16 and steps==saved["sample_steps"],"sample")
    total = sum(edges[j+1][0]-edges[j][0] for j in steps)
    for j in steps:
        prev = edges[j][0]
        rows = marks[str(j)]
        require(len(rows)==401,"callback count")
        elapsed["other"] += rows[0][0]-prev
        for (a,kind),(b,_) in zip(rows,rows[1:]+[[edges[j+1][0],"end"]],strict=True):
            require(prev<=a<=b,"interval nesting")
            labels[kind] += 1
            elapsed[kind] += b-a
            prev = b
    require(sum(elapsed.values())==total==saved["total_ns"] and
            dict(elapsed)==saved["detail_ns"],"event reconstruction")
    for name,n in dict(main_history=192,router_history=192,casts=192,sort_pack=176,
                       count_read=176,dispatch=1232,combine=176,expert_call=1056).items():
        require(labels[name]==n,name)
    controls = [sum(x["choices"][j+1][0]-x["choices"][j][0] for j in steps) for x in light]
    require(len(controls)==6 and sorted(controls)==sorted(saved["controls_ns"]),"matched steps")
    shift = total-median(controls)
    require(shift==saved["shift_ns"],"shift")
    group = lambda names:sum(elapsed[k] for k in names)
    require(group(DISPATCH)==saved["regions_ns"]["expert_dispatch"] and
            group(APPEND)==saved["regions_ns"]["history"],"original boundaries")
    excess = sum(labels[k] for k in SCHEDULE)-sum(labels[k] for k in HISTORY)
    require(excess==1008,"extra anchors")
    h = group(HISTORY)
    gap = group(SCHEDULE)-h
    print(f"  slot {deep['slot']:2}  sample {total/1e6:.3f} ms  shift {shift/1e6:.3f} ms")
    print("  shares (%)", " ".join(f"{k}={100*elapsed[k]/total:.3f}" for k in HISTORY+DISPATCH))
    print(f"  expanded history {100*h/total:.3f}%  pre-combine {100*group(SCHEDULE)/total:.3f}%"
          f"  full dispatch {100*group(DISPATCH)/total:.3f}%")
    print(f"  difference {gap/1e6:.3f} ms  equal-cost crossover {gap/excess/1000:.3f} us/anchor")
    return (abs(shift),group(DISPATCH)-group(APPEND),group(DISPATCH)-h,
            gap,elapsed["dispatch"]-h,elapsed["sort_pack"]-h)


def observed():
    manifest = json.loads(pinned(META/"checks.json",
        "50230a53ccbf6d22bea0de5129c43d4dec354c583257a68a86953414cb6753a2"))["files"]
    summary = json.loads(pinned(META/"summary.json",
        "cd00561b748461927d68cbfa23802e5382cd9272aef7d25b2015ac35492cdcfc"))
    def trace(i):
        name = f"trace-{i}.json"
        return json.loads(pinned(RECORD/name, manifest[name]))
    for case in ("short","order","boundary"):
        record = summary["cases"][case]
        p,n = record["prompt"],record["tokens"]
        old = n*p+n*(n-1)//2
        require(old==sum(p+j for j in range(n)),"prefix sum")
        print(f"{case}  P={p}  N={n}  prior router payload {12*128*4*old:,} bytes")
        selected = [trace(t["slot"]) for t in summary["pages"]
                    if t["case"]==case and t["mode"] in ("D","B")]
        deep = [t for t in selected if t["arm"]=="D"]
        light = [t for t in selected if t["arm"]=="B"]
        require(len(deep)==2 and all(t["case"]==case for t in selected),"profile population")
        results = [measure(t,light,profile) for t,profile in zip(deep,record["profiles"],strict=True)]
        shifts,*diffs = zip(*results)
        print(f"  max shift {max(shifts)/1e6:.3f} ms, smaller gaps (ms)",
              " ".join(f"{k}={min(v)/1e6:.3f}" for k,v in zip(
                  ("original","expanded","pre-combine","loop","pack"),diffs,strict=True)))


def single_row():
    """Integer labels only. No model code, timing, device calls or speed estimate."""
    ids = (1,4,7,11,30,63)
    for iteration,gate in enumerate(permutations(ids),1):
        counts = [int(e in gate) for e in range(64)]
        scan = [e for e,n in enumerate(counts) if n]
        perm = sorted(range(6),key=gate.__getitem__)
        require(scan==[gate[j] for j in perm] and scan==list(ids),"visit order")
        require([j//6 for j in perm]==[0]*6,"one source row")
        restored = [None]*6
        for j,e in zip(perm,scan,strict=True):
            restored[j] = e
        require(tuple(restored)==gate,"gate order")
    require(iteration==720,"permutations")
    # One token's expert order does not select the correct rows for two tokens.
    repeated = ids+ids
    permutation = sorted(range(12),key=repeated.__getitem__)
    require([j//6 for j in permutation]==[0,1]*6,"two-token example")
    # Illustrate one possible binary32 reduction order, not a hardware prediction.
    single = lambda x:unpack("f",pack("f",x))[0]
    left = lambda a,b,c:single(single(a+b)+c)
    require((left(2**24,1,-2**24),left(2**24,-2**24,1))==(0.,1.),"association")
    print("720 single-row orders passed. Two-row and rounding counterexamples verified.")


if __name__=="__main__":
    bindings()
    single_row()
    observed()
