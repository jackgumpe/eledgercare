# WP-0112 / 003 · When a speculative row displaces an independent window

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0112/003_2026-12-29_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/INDEX.md#L2745) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library with CUDA hidden |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-29T05:12:38Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0112-decoding` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w112-discovery` |
| Base revision | `d1ce7cf62696238dbef58d4bce972023ac32baba` |
| Deliverable revision | `a59ea0e24241071d762c2ac844522e1e76b81bc9` |
| Previous report | None in WP-0112 |
| Related work | I authored [WP-0111 /003 clocks](https://github.com/jackgumpe/eledgercare/blob/7d7815a50d1c2f61eca6db8474fa3319ea4e2bec/docs/agent-reports/eld-decoder-discovery/WP-0111/003_2026-12-28_implementation_eld-decoder-discovery.md) and WP-0105 through WP-0110 /003. Independent first proposal. No other WP-0112 proposal read. |
| Status | ready-for-review |
| Next owners | eld-owner-probe /005 and eld-math-reviewer /006 |

## Summary

Pair adjacent independent windows for their expert work. Allow an early burst in a likely long window when committed page markers suggest spare capacity later. Each guess has a possible cost in displaced real pairs. Two perfect attempts can save two rounds or add two rounds. This is an author calculation on hypothetical schedules. No device result follows.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0112/assignment.md) requests a familiar rival and a creative alternative to a single speculative follower. Require causal access, exact acceptance, recovery, a reversal, a falsifier, previous negative evidence and a limited observation on the longer synthetic register before any new experiment.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0112/decoding.md` | Mechanism, assumptions, cost identity, examples and limits |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0112/003_2026-12-29_research_eld-decoder-discovery.md` | Author calculation and handoff |

No runtime, device, model, product, fixture, evaluation corpus, installation, service, shared ledger or remote changes. No scratch files required.

## Decisions and rationale

The proposal separates shared work on guaranteed rows from work on a guessed prefix. Its decision-changing term is the number of real pairs destroyed, multiplied by the advantage of a pair over two singletons. For fixed attempts this cost depends on how many other decisions remain in each window. The page transition rule uses committed evidence as an imperfect predictor of this imbalance. The true future lengths enter the analysis only.

## Verification

The branch began clean. The initial check tried `from clocks111 import N` after adding `docs/research/WP-0111` to the isolated Python path. Import stopped with `FileNotFoundError` for `WP-0086/evidence/document-0.json`, absent from this checkout. The calculation requires only the count literal. I read it from the pinned module as syntax without executing its stock audit. The following check ran against the unchanged memo.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
set -e
base=d1ce7cf62696238dbef58d4bce972023ac32baba
candidate=a59ea0e24241071d762c2ac844522e1e76b81bc9
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3 -I -B -S - <<'PY'
from pathlib import Path
from itertools import product
import ast
src = ast.parse(Path('docs/research/WP-0111/clocks111.py').read_text())
node = next(n for n in src.body if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'N')
N = dict(zip((f'w{i:02}' for i in range(1,17)), ast.literal_eval(node.value.args[0].args[1]), strict=True))
text = Path('docs/research/WP-0112/decoding.md').read_text()
assert 650 <= len(text.split()) <= 1000
assert len(N) == 16 and sum(N.values()) == 6105 and N['w02'] == 2878
prior = Path('docs/research/WP-0103/findings.md').read_text()
assert '981 / 345' in prior and '571 / 1,326' in prior
assert 1326 - 981 == 345
assert [(sum(N.values()) + x + 1)//2 for x in [0, 345]] == [3053, 3225]

def timeline(events, B):
    ordinary = joint = 0
    for e in events:
        if e == 'S':
            if B > 0:
                B -= 1
                joint += 1
            else:
                ordinary += 1
    return ordinary + B, joint

cases = 0
for length in range(1, 8):
    for events in product('SHX', repeat=length):
        h, x = events.count('H'), events.count('X')
        m = h+x
        A = len(events)+h
        a = A-m-h
        for B in range(1, 10):
            singles, joint = timeline(events, B)
            assert singles == abs(a-B) and joint == min(a,B)
            lost = min(A,B)-joint
            if A >= B:
                assert lost == max(0,m+h-(A-B))
            for s,p,v,r,L in [(1,1,1,0,0),(5,8,6,3,2),(4,11,7,2,1)]:
                baseline = min(A,B)*p + abs(A-B)*s
                hybrid = singles*s + joint*p + m*v + x*r + L
                assert baseline-hybrid == (m+h)*s-m*v-x*r-L-(2*s-p)*lost
                assert 2*(singles+joint+m) >= A+B+x
                cases += 1
for events, B, expected in [('SSHHSS',3,(8,6)),('SHH',5,(5,7))]:
    A = len(events)+events.count('H')
    rounds = sum(timeline(events,B))+events.count('H')
    assert (max(A,B),rounds) == expected
    print(A,B,max(A,B),rounds)
print('cost checks',cases,'words',len(text.split()))
PY
git status --porcelain
```

Exit zero. The two outputs were `8 3 8 6` and `5 5 5 7`. The program checked 88,533 cost cases across all strings of one to seven events, nine partner lengths and three price tuples. S is an ordinary decision, H a hit consuming two decisions and X a miss consuming one. These are abstract event patterns, including ones the proposed trigger would never issue. All checked counts and cost differences matched. The 905-word memo was the only deliverable path. Whitespace and status checks passed.

## Review map

Inspect [the diff](https://github.com/jackgumpe/eledgercare/compare/d1ce7cf62696238dbef58d4bce972023ac32baba...a59ea0e24241071d762c2ac844522e1e76b81bc9) with [WP-0103](../../../research/WP-0103/findings.md) and [WP-0111](../../../research/WP-0111/findings.md). Challenge cache isolation, legal callbacks, real-pair displacement and the difference between expert qualification and whole-generation clocks.

## Risks, disagreements, and unfinished work

The 464 MiB allocator margin may rule out a second live context. The marker trigger may select the wrong window. No serial equivalence, branch recovery, observed hit rate or duration was tested here. The trigger and prices remain hypothetical. Any future comparison must also improve the matched serial control when adopting shared storage changes.

## Handoff

Chair publication and remote verification are pending. /005 and /006 review the discussion. The longer synthetic register remains first. Preserve existing ordered emitted IDs for offline reconstruction without extra timed work. No successor is released.
