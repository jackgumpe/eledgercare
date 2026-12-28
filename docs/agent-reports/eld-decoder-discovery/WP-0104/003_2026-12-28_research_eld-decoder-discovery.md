# WP-0104 / 003 · Sharing work with disjoint routes

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0104/003_2026-12-28_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/97e0d427aeb063af4d93aad10c3c70d5e2a8323f/INDEX.md#L2636) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model and effort | Requested `gpt-6.3-astra` at `xhigh`. Actual backend model and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0 and Python 3.12.10 standard library |
| Published by | Local author commits. Unchanged publication by eld-coordinator pending. |
| Timestamp | 2026-12-28T06:42:59Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0104-independent` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w104-discovery` |
| Base revision | `97e0d427aeb063af4d93aad10c3c70d5e2a8323f` |
| Deliverable revision | `66499320ef2d9c6ad3254ff2e415c48e47162771` |
| Previous report | None in WP-0104 |
| Related work | [WP-0103 /004](https://github.com/jackgumpe/eledgercare/blob/97e0d427aeb063af4d93aad10c3c70d5e2a8323f/docs/agent-reports/eld-coordinator/WP-0103/004_2026-12-28_verification_eld-coordinator.md) and [WP-0103 study](../../../research/WP-0103/findings.md) |
| Status | ready-for-review |
| Next owner | eld-owner-probe /005 and eld-math-reviewer /006 on the integrated candidate |

## Summary

Test paired dense and shared feed-forward networks (F), paired query, key and value projections (Q), and conversion of a shared history prefix once (H). Every design has work to share when the routed experts differ completely. These are independent proposals and author checks. No other current author was consulted.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0104/assignment.md) asks for competing mechanisms, legal dependency order, counterexamples, numerical and cost obligations, and an experiment that can change the ranking. Keep A, P and C separate. Reproduce WP-0103 and challenge the worked examples offline.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0104/independent.md` | Three schedules, numerical risk, conditional budgets and separating test |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0104/003_2026-12-28_research_eld-decoder-discovery.md` | Checks and review handoff |

Only these local files and the owned Git branch changed. No provider, resource, application, shared file or remote changes.

## Decisions and rationale

Try F first because it touches no attention state and keeps each routed calculation separate. H is its strongest challenger at long prefixes. At dense starts 67 and 1,919 the first row has 894 and 2,746 positions respectively. The predicted ordering of F and H reverses under equal cost per logical byte. These are real attempt locations with hypothetical costs. The late rejection also challenges tail isolation. Adding F to expert grouping is safe only if each row receives its shared result once and arithmetic, state and lifetime checks pass.

## Verification

I inspected the configuration and model sources, both verifiers, the wrapper, observer and prior studies. The sparse worktree omitted both historical findings files. After direct reads failed, `git show HEAD:docs/research/WP-0083/findings.md` and `git show HEAD:docs/research/WP-0094/findings.md` supplied the relevant sections at the base. The checkout started clean.

The following commands ran on the committed memo.

```bash
set -eo pipefail
base=97e0d427aeb063af4d93aad10c3c70d5e2a8323f
candidate=66499320ef2d9c6ad3254ff2e415c48e47162771
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3.12 -I -B docs/research/WP-0103/recount.py | diff - docs/coordination/WP-0103/summary.json
python3.12 -I -B docs/research/WP-0103/budget.py | diff - docs/coordination/WP-0103/budget.json
git status --porcelain
python3.12 -I -B - <<'PY'
import json, struct
from pathlib import Path
def read(path):
    return json.loads(Path(path).read_bytes())
c = read("research/astra/sources/hf-config.json.txt")
d, layers = c["hidden_size"], c["num_hidden_layers"]
assert d == 1280 == 128*c["num_attention_heads"] == 128*c["num_key_value_heads"]
assert (layers,c["first_k_dense_replace"],c["moe_layer_freq"]) == (12,1,1)
m = [c["intermediate_size"]] + [c["moe_intermediate_size"]*c["n_shared_experts"]]*(layers-1)
F = sum(3 * d * width * 2 for width in m)
Q = sum(3 * d * d * 2 for _ in m)
H = layers * 2 * d * (2+4)
assert (F,Q,H) == (203980800,117964800,184320)
assert F > 1000*H > Q and 3000*H > F and F//H+1 == 1107
def fp(x):
    return struct.unpack("f",struct.pack("f",x))[0]
a = 2**24
assert fp(fp(a+1)-a) == 0 and fp(a+fp(1-a)) == 1
# Scalar analogue of 10 heads with a private final slot.
for n in (1,896,1106,1107,3000):
    storage = [float("nan")]*(10*(n+1))
    for i in range(10):
        start = i*(n+1)
        storage[start:start+n] = [i]*n
    def read_head(i, stride):
        return storage[i*stride:i*stride+n]
    assert all(read_head(i,n+1) == [i]*n for i in range(10))
    assert read_head(1,n) != [1]*n
    for i in range(10):
        storage[(i+1)*(n+1)-1] = -1
        assert read_head(i,n+1) == [i]*n
summary = read("docs/coordination/WP-0103/summary.json")
for slot in (3,7):
    obs = read(f"docs/research/WP-0103/evidence/trial-{slot}.json")
    case,arm,block = obs["design"]
    assert (arm,block) == ("C",0)
    guesses = {t:(draft,v) for (t,_,_,draft),v in
               zip(obs["rounds"],obs["verdicts"],strict=True) if draft is not None}
    sizes = [827+t for t in guesses]
    if case == "w02":
        assert guesses[1919] == (128828,"miss") and guesses[1920] == (128828,"hit")
        assert obs["retained"]["streamed"][1919] == 128827
    rows = summary["performance"][case]["blocks"]
    gaps = [sum(r[k]["ns"]-r["A"]["ns"] for r in rows)/len(rows)/1e6 for k in "PC"]
    b = len(sizes)
    print(case,b,sum(H*n>F for n in sizes),[round(g/b,3) for g in gaps],
          [round(z/1e9,3) for z in (F*b,Q*b,H*sum(sizes))])
    if case == "w02":
        assert round(gaps[1]-8*b,3) == 305.836
        print("early hit and late miss",next(t for t,(_,v) in guesses.items() if v=="hit"),1919)
PY
```

Both invocations exited 0. Recount and budget matched their stored JSON byte for byte. Only the memo appeared in the diff. The tests reconstructed both orderings of the FP32 sum, exercised a poisoned unused tail and detected the intentionally wrong head stride on five lengths. The layout test uses one scalar per position and head. Actual tensor storage, copies and arithmetic were not exercised.

| Window | Attempts | H exceeds F in logical bytes | P tie ms per attempt | C tie ms per attempt | F, Q, H ideal GB avoided per request |
| --- | ---: | ---: | ---: | ---: | --- |
| Short | 73 | 0 | 18.301 | 17.975 | 14.891, 8.611, 12.788 |
| Dense | 1,326 | 1,247 | 9.813 | 8.231 | 270.479, 156.421, 580.676 |

The table counts every proposal in the respective C audit, including discards. One GB is a billion bytes summed over the attempt starts. The dense first hit was 67. Choice 1,919 rejected ID 128828 before its hit at 1,920.

## Review map

Inspect [the full diff](https://github.com/jackgumpe/eledgercare/compare/97e0d427aeb063af4d93aad10c3c70d5e2a8323f...66499320ef2d9c6ad3254ff2e415c48e47162771) and [dependency and stride claims](https://github.com/jackgumpe/eledgercare/blob/66499320ef2d9c6ad3254ff2e415c48e47162771/docs/research/WP-0104/independent.md#L11-L33). Check the ordering at `checked_dual`, `_dash_decode_forward`, `_decode_attend` and `DeepseekV2MoE.forward`. In an integrated checkout compare the memo blob and omit the author-only HEAD assertion.

## Risks, disagreements, and unfinished work

The logical byte model assumes a full weight traversal per singleton and equal exposed cost per byte. Cached weights, layout copies or different matrix reductions could reverse the recommendation. No observation yet establishes route overlap, a time saving or exact live results. No device, checkpoint, production, installation or live experiment was authorized or attempted.

## Handoff

The chair can publish the unchanged commits and bind the integrated revision to /005 and /006. Request independent inspection of the two singleton visits, FP32 scratch lifetime and the ranking change. Remote publication and confirmation remain pending.
