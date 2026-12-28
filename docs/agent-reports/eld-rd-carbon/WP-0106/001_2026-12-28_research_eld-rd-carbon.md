# WP-0106 / 001 · Can a direct weight copy preserve native projection arithmetic?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/413f736c267f4614aaf9597f29f3bf8cd7c94e74/INDEX.md#L2661) · [Assignment](../../../coordination/WP-0106/assignment.md)
- Research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate provider model and applied effort attestation were not exposed.
- Local Bash · CPython 3.12.3 · CPU only · `2026-12-28T09:14:33Z`
- `jackgumpe/eledgercare` · branch `research/wp-0106-transport` · `/home/eledgercare/dev/eledgercare-worktrees/w106-team`
- Base `413f736c267f4614aaf9597f29f3bf8cd7c94e74` over common parent `42fab53b5948114a5dab4c5e1129ee532471e655`
- Deliverable `cc93a7d7266c45f6e532b4cc51aac9ac1ff7c104`
- Previous [WP-0105 /001](../WP-0105/001_2026-12-28_implementation_eld-rd-carbon.md) at `dadd3a5b435da2142f24256462821ee9572e3025`. Related [WP-0105 /006](../../eld-coordinator/WP-0105/006_2026-12-28_verification_eld-coordinator.md) at `a72024b3b49eae2c2aae133124898bcc2a6b154f`.
- Status ready-for-review · Next owners `eld-owner-probe` and `eld-math-reviewer` · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

I propose comparing direct grouped tensor copies and packed copies with the existing gather before adding retention. A direct path could avoid the duplicate bank. In dense pairs, allowing moves between slots increased eligible reuse from 683 to 2,067 of 15,912 selections. Timing gains remain hypothetical. This is author verification. I previously authored the WP-0105 native-width reference and gather at `5a75f686266f9af72d49221892c97c3aae9d7496`. I am neither their independent reviewer nor the operator of the saved device trials.

## Objective and acceptance criteria

Compare custom Triton transport alternatives while keeping the original native arithmetic, stage checks and route semantics. Give explicit storage, ownership, invalidation, validation, hidden-copy checks, reversal conditions and a deciding experiment. Reconstruct saved records and test the worked example offline.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0106/transport.md` | Packed, direct and retained designs, address proof and cost model |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md` | Author evidence and limits |

No changes outside this worktree, shared metadata edits, installations, network calls or persistent runtime effects.

## Decisions and rationale

Separating transport from arithmetic avoids relying on a particular explanation for the prior grid failure. Even a pure copy still needs a stage comparison because destination alignment could change native dispatch. Width-specific replay accounts for every attempted row. With illustrative costs the dense singleton loses 6,485 microseconds but repeating a single input sixteen times predicts a 660 microsecond gain. Measure changing routes before adopting a cache.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial status, branch, HEAD and reservation | Local checkout at base | Clean and matched assignment | Header |
| Diff, saved source and crosscheck commands below | Frozen deliverable, offline | Only memo added. No whitespace errors or differences in compared source, saved inputs or crosscheck output | [Expected output](../../../coordination/WP-0105/crosscheck.txt) |
| Worked test below | Same, isolated standard library | Passed 3,600 reduced permutations, six-slot example, 64 dispatch IDs, matrix corners, bytes, all route offsets and conditional costs | Output below |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
git diff --exit-code c767bfe10bd7079b31201b02243064927adbf488 HEAD -- docs/research/WP-0105/{evidence,crosscheck.py,resident.py,slot.py,challenge105.py,protocol105.py}
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
python3 -I -B - <<'PY'
from pathlib import Path
from itertools import permutations, product
import json
E = Path("docs/research/WP-0105/evidence")
def read(k):
    return json.loads((E / (k + ".json")).read_bytes())

def assign(old, now):
    assert len(set(now)) == len(now) == len(old) and all(0 <= e < 64 for e in now)
    keep = {e:i for i,e in enumerate(old) if e in now}
    spare = iter(i for i,e in enumerate(old) if e not in now)
    perm = [keep[e] if e in keep else next(spare) for e in now]
    new = list(old)
    for e,j in zip(now,perm,strict=True):
        if e not in keep:
            new[j] = e
    assert sorted(perm) == list(range(len(now))) and [new[j] for j in perm] == list(now)
    return new,perm,len(keep)

assert assign([5,3,7,8,0,1],[9,4,6,2,3,5]) == ([5,3,9,4,6,2],[2,3,4,5,1,0],2)
for a,b in product(permutations(range(5),3),repeat=2):
    assign(a,b)
audit = read("trial-6")
for e in range(64):
    assert [8*g + e%8 for g in range(8) if g == e//8] == [e]
    for N,K in ((896,1280),(1280,896)):
        for n,k in product((0,N-1),(0,K-1)):
            offset = (e*N+n)*K+k
            assert (offset//(N*K),offset//K%N,offset%K) == (e,n,k)
unit = 896*1280*2
assert audit["bank_bytes"] == 64*3*unit == 420*2**20
assert [6*r*3*unit/2**20 for r in [1,2]] == [39.375,78.75]
assert audit["pack_ns"]/4000 == 346.84875
timing = read("trial-7")
assert timing["repeats"] == 16 and "grid" not in str(timing["blocks"])
expected = {"w09":{1:[100,600,14,32],2:[73,876,82,190]},
            "w02":{1:[571,3426,86,208],2:[1326,15912,683,2067]}}
for case,trial in (("w09",2),("w02",5)):
    rows = read("routes-"+case)["ids"][0]
    rec = read("trial-"+str(trial))
    caches,last = {},{}
    counters = {1:[0]*4,2:[0]*4}
    i = 0
    for (t,_,_,d),v in zip(rec["rounds"],rec["verdicts"],strict=True):
        R = 1+int(d is not None)
        assert (R==1) == (v=="single") and audit["cases"][f"{case}-{t}"]["rows"] == R
        c = counters[R]
        c[0] += 1
        for r in range(R):
            route = rows[i]
            i += 1
            key = R,r
            prev = last.get(key,[-1]*6)
            data,_,hits = assign(caches.get(key,[-1]*6),route)
            assert hits == len(set(prev) & set(route))
            c[1] += 6
            c[2] += sum(a==b for a,b in zip(prev,route))
            c[3] += hits
            last[key],caches[key] = route,data
    assert i == len(rows) and counters == expected[case]
    print(case,counters)
savings = [h*10-m*15 for m,_,_,h in counters.values()]
assert savings == [-6485,780] and 6*(16-1)*10-16*15 == 660
print("dense example, microseconds",savings)
PY
```

```text
cc93a7d7266c45f6e532b4cc51aac9ac1ff7c104
A	docs/research/WP-0106/transport.md
w09 {1: [100, 600, 14, 32], 2: [73, 876, 82, 190]}
w02 {1: [571, 3426, 86, 208], 2: [1326, 15912, 683, 2067]}
dense example, microseconds [-6485, 780]
```

## Review map

Read the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/413f736c267f4614aaf9597f29f3bf8cd7c94e74...cc93a7d7266c45f6e532b4cc51aac9ac1ff7c104) and [memo](../../../research/WP-0106/transport.md). Check the native arithmetic in [resident.py](../../../research/WP-0105/resident.py), custom grid in [slot.py](../../../research/WP-0105/slot.py) and storage assumptions in [challenge105.py](../../../research/WP-0105/challenge105.py). [Trial 6](../../../research/WP-0105/evidence/trial-6.json) records the singleton failure. [Trial 7](../../../research/WP-0105/evidence/trial-7.json) supplies no grid timing.

## Risks, disagreements, and unfinished work

These checks test indexing and conditional costs in Python. No kernels were implemented or compiled. Hidden traffic, bit equality, graph lifetime, device memory and latency need separate experiments. The predictive traces cannot establish reuse under serial decoding. GPU, model and integration work stayed on hold.

## Handoff

Reviewers /005 and /006 should inspect the frozen memo against the saved observer and reconstruct the counts and thresholds before the chair decides which comparisons to retain. Local commits only. Unchanged publication and remote verification remain with the chair.
