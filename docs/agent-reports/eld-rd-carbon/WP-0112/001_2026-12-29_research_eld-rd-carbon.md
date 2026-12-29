# WP-0112 / 001 · Can an expert permutation replace most private weight copies?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0112/001_2026-12-29_research_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/INDEX.md#L2743) · [Assignment](../../../coordination/WP-0112/assignment.md)
- Research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Actual backend model and applied effort were not independently exposed.
- Local Bash · isolated CPython 3.12.3 · CPU only · `2026-12-29T05:14:13Z`
- `jackgumpe/eledgercare` · branch `research/wp-0112-storage` · `/home/eledgercare/dev/eledgercare-worktrees/w112-team`
- Base `d1ce7cf62696238dbef58d4bce972023ac32baba` over common parent `cff46484066dddfdcb51cc731c5ad5b1f88b2308`
- Deliverable `626623ee5385c1c2094f055b1ac729fbc7aed8aa`
- Previous [WP-0111 /001](../WP-0111/001_2026-12-28_implementation_eld-rd-carbon.md) at `2554e62d4818022f73cbb880164c881cb1abb292`. Related [WP-0111 /006](../../eld-coordinator/WP-0111/006_2026-12-28_verification_eld-coordinator.md) at `1362decddbd76ba135e0659883aaf210a3718227`.
- Status ready-for-review · Next owners `eld-owner-probe` and `eld-math-reviewer` · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

A fresh loader could put native parameters directly in packed storage. For an existing worker, I propose matching expert IDs to virtual bank positions to maximize the number of whole pages shared with the originals. This is conditional on independently mappable backing. I previously wrote the resident bank owner and parts of the projection path. This report is author verification of a new proposal.

## Objective and acceptance criteria

Compare two exact layout mechanisms for the measured 4,620 MiB of duplicated weights. Give a testable mapping rule, examples where the preference changes, a graph lifetime requirement, a counterexample and a discriminating observation. Preserve the longer document as the next empirical checkpoint.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0112/storage.md` | Alternatives, matching argument, page geometry and cost bounds |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0112/001_2026-12-29_research_eld-rd-carbon.md` | Frozen checks and limits |

No external changes or runtime modifications.

## Decisions and rationale

Page eligibility depends on matching source and destination offsets. For the synthetic 128 KiB case, bit swapping matches all gate and up positions but only half of down's. On each four-expert group, two experts can satisfy all three placements and two can satisfy at most two. This caps the full score at 160 even when allowing permutations across groups. The repeated four-expert optimum attains the cap. Independent mappings leave 132 MiB of duplicates versus 880 MiB with a single mapping. If the granularity rises to 2 MiB, at least 4,092 MiB remain under this policy. These counts exclude metadata and allocator effects.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial status, branch and dispatch | Base | Clean and matched | Header |
| Frozen diff and whitespace | Deliverable | Only storage memo added. No whitespace errors. | Commands below |
| Pinned summary, page enumeration and toy label recovery | Same, CPU standard library | Passed, including all 24 four-expert permutations and all 64 slots for each illustrated mapping. | Output below |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
python3 -I -B - <<'PY'
from itertools import permutations
from pathlib import Path
import json, sys
print(sys.version.split()[0])
summary = json.loads(Path("docs/coordination/WP-0111/summary.json").read_bytes())
passes = [d for d in summary["passes"] if d["arm"] == "all"]
assert len(passes) == 2
unit = 65536
M = 2*896*1280//unit
assert M == 35 and max(d["peak_reserved"] for d in passes)//2**20 == 11824
for d in passes:
    b = d["banks"]
    assert b["checked_matrices"] == 2112 and b["checked_tensors"] == 33
    assert b["bank_bytes"] == 33*64*M*unit == 4620*2**20
    assert d["expert_calls"] == 67155
    print(b["pack_ns"], b["pack_ns"]/1000/d["expert_calls"])
assert 12288 - 11824 == 464

def pages(j, G):
    return [p for p in range(j*M//G, (j+1)*M//G)
            if j*M <= p*G and (p+1)*G <= (j+1)*M]

def score(source, f):
    return sum(source[e] == j%2 for e,j in enumerate(f))

a = [e//2%2 for e in range(64)]
b = [e%2 for e in range(64)]
identity = list(range(64))
swap = [(e//4)*4 + (e%2)*2 + e//2%2 for e in identity]
assert sorted(swap) == identity
assert [score(s,f) for s in (a,b) for f in (identity,swap)] == [32,64,64,32]
assert all(len(pages(j,2)) == 17 for j in identity)
assert max(2*score(a,f)+score(b,f) for f in permutations(range(4)))*16 == 160
private = lambda hits: (1120-hits*17)//8
assert (private(64),private(32)) == (4,72)
assert (33*private(64),11*(2*private(64)+private(32))) == (132,880)
assert sorted(j*M%32 for j in range(32) if pages(j,32)) == [0,29,30,31]
assert sum(len(pages(j,32)) for j in identity) == 8
assert (140-8*2)*33 == 4092

# Toy bank of 64 experts. Each 64 KiB unit carries a distinct label.
for source,f,want in ((a,swap,32),(b,swap,576),(b,identity,32)):
    bank = [None]*(64*M)
    aliases = set()
    for e,j in enumerate(f):
        for u in range(M):
            bank[j*M+u] = (e,u)
        if source[e] == j%2:
            for page in pages(j,2):
                assert page not in aliases
                aliases.add(page)
                start = page*2-j*M
                assert (source[e]+start)%2 == 0
                assert bank[page*2:page*2+2] == [(e,start),(e,start+1)]
    assert 1120-len(aliases) == want
    assert all(bank[f[e]*M+u] == (e,u) for e in identity for u in range(M))
assert swap[1] != identity[1]
print("page counts, assignments, and label recovery passed")
PY
```

```text
626623ee5385c1c2094f055b1ac729fbc7aed8aa
A	docs/research/WP-0112/storage.md
3.12.3
92662281 1.379826982354255
95728438 1.4254848931576203
page counts, assignments, and label recovery passed
```

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/d1ce7cf62696238dbef58d4bce972023ac32baba...626623ee5385c1c2094f055b1ac729fbc7aed8aa), [memo](../../../research/WP-0112/storage.md), [measured setup and allocator records](../../../coordination/WP-0111/summary.json), [bank owner](../../../research/WP-0111/banks111.py) and [earlier dense loss](../../../research/WP-0103/findings.md).

## Risks, disagreements, and unfinished work

The checks establish geometry and symbolic word identity only. No evidence shows that the current allocator exposes compatible pages or that three mapped lookups would preserve throughput. A stale virtual mapping could fail silently. No model, GPU, runtime, speed test or new evaluation data was used.

## Handoff

After the longer register's timing interval, a joint residue histogram could bound potential matches. Backing rights still require separate evidence. Reviewers /005 and /006 should challenge these conditions and the assignment argument before discussion with Jack. No new optimization test is released. Local commits await unchanged chair publication and remote confirmation.
