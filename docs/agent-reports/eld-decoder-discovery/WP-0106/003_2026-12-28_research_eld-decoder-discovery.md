# WP-0106 / 003 · Separating operand and arithmetic errors

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/413f736c267f4614aaf9597f29f3bf8cd7c94e74/INDEX.md#L2663) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, standard library Python 3.12.3 for checks and Python 3.12.10 for file preparation. CUDA hidden throughout. |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T09:12:18Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0106-isolation` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w106-discovery` |
| Base revision | `413f736c267f4614aaf9597f29f3bf8cd7c94e74` |
| Deliverable revision | `0ddc3fe2add089ac628fbdb3eb981c75df6c5d3c` |
| Previous report | None in WP-0106 |
| Related work | Author of [WP-0105 /003 fixtures](https://github.com/jackgumpe/eledgercare/blob/74311f9caf30ac468b1a142345061012f1132d89/docs/agent-reports/eld-decoder-discovery/WP-0105/003_2026-12-28_research_eld-decoder-discovery.md) and WP-0104 /003. Other authors supplied both schedules and the marker bank. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /005 and eld-math-reviewer /006 on integration |

## Summary

Two synthetic mechanisms produce the first observed BF16 discrepancy. A changed FP32 tree and an incorrect operand each turn `bd31` into `bd30`. First use exact address codes and check the down projection with fixed products. This is an independent proposal and author verification. I did not consult other WP-0106 proposals or independently accept my earlier fixtures.

## Objective and acceptance criteria

Follow the [assignment](../../../coordination/WP-0106/assignment.md). Challenge the rounding hypothesis, exhibit a blind spot in uniform tags, design an exact nonuniform test, and separate fresh differences from downstream propagation using saved observations and Python examples.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0106/isolation.md` | Arithmetic witness, nonuniform address probe, fixed-input comparisons |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md` | Checks and handoff |

Only local files and the owned branch changed. No external effects.

## Decisions and rationale

Count one observation per recorded round, excluding split replays. Each table cell counts rounds by whether any product word and any down word changed. Last columns restrict to rounds with identical product and changed down.

| Population | Neither | Down only | Product only | Both | Changed down words in down-only rounds | Down-only singletons |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| w09 | 16 | 36 | 19 | 102 | 61 | 28 |
| w02 | 124 | 295 | 144 | 1,334 | 562 | 117 |
| Forced | 0 | 0 | 0 | 16 | 0 | 0 |

Here “only” concerns these two stages. Of 471 natural rounds with identical product, 331 still differed at down, including 145 singleton rounds. Their 623 differing down words cannot be attributed to changed product bytes. All forced cases had product differences, so forced cases alone cannot make this comparison. No round showed a fresh SiLU, product, routed or final discrepancy under the corresponding whole-round equal-input screen. This does not exclude fresh errors in a round with differing operands.

## Verification

The checkout began clean. I inspected the pinned trial design, study, kernel, gather, observer and both trial records. I ran the following on the frozen memo.

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
base=413f736c267f4614aaf9597f29f3bf8cd7c94e74
candidate=0ddc3fe2add089ac628fbdb3eb981c75df6c5d3c
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
git status --porcelain
python3 -I -B - <<'PY'
import struct
from itertools import accumulate
def fp(x):
    return struct.unpack(">f", struct.pack(">f", x))[0]
def bf(x):
    u, = struct.unpack(">I", struct.pack(">f", x))
    return (u + 0x7fff + ((u >> 16) & 1)) >> 16
def dot(terms):
    return bf(list(accumulate(terms, lambda a,b: fp(a+b)))[-1])
w = [0.0]*1280
w[0],w[128],w[256],w[384],w[512] = 1.,-2.**-27,-1.,-176/4096,-1/8192
def cancel():
    return dot([w[0], w[256], w[128], w[384], w[512]])
assert dot(w) == 0xbd30 and cancel() == 0xbd31
w[128] = w[129]
assert cancel() == 0xbd30
def tag(m,e,n,k):
    N,K = (1280,896) if m==2 else (896,1280)
    address = ((64*m+e)*N+n)*K+k
    digits = tuple(1 + ((address >> shift) & 127) for shift in range(0,28,7))
    assert sum((x-1)*128**i for i,x in enumerate(digits)) == address
    return digits
assert tag(0,4,71,128) == (1,72,30,3)
assert tag(0,4,71,129)[0] == 2 and tag(0,4,70,128)[1] == 62
scales = {x*256**u for x in range(1,129) for u in range(12)}
assert len(scales)==1536 and all(struct.unpack(">f",struct.pack(">I",bf(s)<<16))[0]==s for s in scales)
seen = set()
for m,(N,K) in enumerate([(896,1280),(896,1280),(1280,896)]):
    assert 64*N*K*2 == 140*2**20
    for e in range(64):
        for n in range(N):
            seen.add(tag(m,e,n,128))
    for k in range(K):
        if k%128 in (0,127):
            tag(m,4,71,k)
    for parity in (0,1):
        dense = [(-1)**(parity+k) for k in range(K)]
        dense[0] *= 2
        total = sum(dense)
        assert total == (-1)**parity
        assert all(bf(total + s*v) != bf(total) for v in dense for s in (-1,1))
assert len(seen) == 64*(896+896+1280)
print("exact witnesses passed",len(scales),len(seen))
PY
python3 -I -B - <<'PY'
import json
from pathlib import Path
base = Path("docs/research/WP-0105/evidence")
data = json.loads((base/"trial-6.json").read_bytes())
assert data["first"]["grid"] == dict(row=0,stage="gate",case="forced-one",offset=1863,
                                      expected=0xbd31,actual=0xbd30)
assert data["cases"]["w02-1002"]["variants"]["grid"][1] == [0,0,0,0,1,0,0]
for group in ("w09","w02","forced"):
    selected = [v for k,v in data["cases"].items() if k.startswith(group+"-")]
    table = [0]*4
    words = singles = other = 0
    for record in selected:
        g,u,h,p,d,z,y = record["variants"]["grid"][1]
        table[2*bool(p)+bool(d)] += 1
        if p == 0 and d:
            words += d
            singles += record["rows"] == 1
        other += bool((not g and h) or (not h and not u and p) or
                      (not d and z) or (not z and y))
    print(group,table,words,singles,other)
PY
```

All exited zero. The saved crosscheck matched byte for byte. The diff contained only the memo and passed whitespace checks. The numerical test printed `exact witnesses passed 1536 196608` for distinct scaled digits and distinct matrix coordinates at column 128. Both input widths passed the dense single-term omission and duplication checks. The stage counts above came from the last command.

## Review map

Inspect [the diff](https://github.com/jackgumpe/eledgercare/compare/413f736c267f4614aaf9597f29f3bf8cd7c94e74...0ddc3fe2add089ac628fbdb3eb981c75df6c5d3c), [slot indexing](../../../research/WP-0105/slot.py), [marker construction](../../../research/WP-0105/challenge105.py#L226-L249) and [stage records](../../../research/WP-0105/evidence/trial-6.json). Verify the integrated memo blob before omitting the author-only HEAD check.

## Risks, disagreements, and unfinished work

The synthetic arithmetic witness and address codes identify possible explanations. The archive lacks raw operands and accumulator traces. No runtime, hardware, model, GPU, compiler or speed check was run. A multi-fault pattern can cancel. Probe instrumentation itself may change the selected code.

## Handoff

The chair may publish unchanged and bind the integrated source for /005 and /006. Please challenge the single-address assumption and the per-stage equal-input analysis. Remote confirmation remains pending.
