# WP-0116 / 006 · An adaptive check for immediate divergence

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0116/006_2026-12-29_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/19ed0b5b314cfbba2bd616967e6af966e183d129/INDEX.md#L2805) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-29T21:22:47Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0116-adaptive` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w116-adaptive` |
| Base revision | `19ed0b5b314cfbba2bd616967e6af966e183d129` |
| Deliverable revision | `3fcf791c76f840b2144181468b49260eb184c8e1` |
| Previous report | None in WP-0116 |
| Related work | I authored [WP-0115 /007](https://github.com/jackgumpe/eledgercare/blob/92f8217ef6278f5fb2e9730f0dfeb5ca152ff73b/docs/agent-reports/eld-decoder-discovery/WP-0115/007_2026-12-29_research_eld-decoder-discovery.md), WP-0113 /003 clocks and earlier WP-0105 through WP-0112 work. I did not author this capture. |
| Status | ready-for-review |
| Next owners | eld-math-reviewer /002 then eld-coordinator /003 |

## Summary

The matched observation resolves the local ranking I previously identified as unknown. Restoring space at that fixed decision would change the greedy winner. The following step remains unknown. My adaptive proposal requires the next free winner to diverge before commitment. I favor testing the narrower syntax rule first for these header failures. This is an offline author proposal.

## Objective and acceptance criteria

The [panel](../../../coordination/WP-0116/panel.md) requests a causal rule, failures on genuine repeats and loops, explicit cost and recovery, competing proposals and a falsifiable test. No implementation, generation, fitting or live change.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0116/adaptive.md` | State, rule, proof, counterexamples, exchange and conditional preference |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0116/006_2026-12-29_research_eld-decoder-discovery.md` | Author checks and provenance |

No scratch files, installations, model, GPU, shared ledger, remote, service or production changes.

## Decisions and rationale

I sent the initial single-step rule and the high-confidence loop objection to the chair before the exchange. The chair relayed /004's strict syntax check, /005's provisional spatial check and the chair's legal-newline alternative. A rank-only intervention risks disrupting page 69 where the native coordinate was valid. Syntax has the narrower trigger. Both whitespace choices can precede a stale coordinate. The spatial test observes more but must support longer rollback. The memo spells out what evidence would reverse my preference.

## Verification

The worktree started clean. I ran the following commands against the memo commit. When reviewing an integrated source, confirm its blob before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0116/adaptive"
set -eo pipefail
base=19ed0b5b314cfbba2bd616967e6af966e183d129
memo=3fcf791c76f840b2144181468b49260eb184c8e1
test "$(git rev-parse HEAD)" = "$memo"
git diff --check "$base" "$memo"
git diff --name-status "$base" "$memo"
python3 -I -B -S docs/coordination/WP-0116/crosscheck.py | diff -u docs/coordination/WP-0116/crosscheck.txt -
python3 -I -B -S - <<'PY'
from pathlib import Path
import json
memo = Path("docs/research/WP-0116/adaptive.md").read_text()
exec(memo.split("```python\n")[1].split("```")[0])
for gap in range(35, 992):
    h = key + [223] + [842]*(gap-35) + key
    if gap == 991:
        assert bans(h) == []
    else:
        assert bans(h) == [223] and h[35] in bans(h + [223])
print("Checked 956 spacings and the first expired match")
read = lambda p: json.loads(Path(p).read_bytes())
p = read('docs/coordination/WP-0115/pieces.json')['parts']
x = read('docs/research/WP-0116/evidence/output-w62.json')['token_ids']
y = read('docs/research/WP-0115/evidence/output-w23.json')['token_ids']
assert bans(x[:864]) == [223] and bans(x[:865]) == [30802]
assert x[864:866] == [223,32718] and p["30802"] == "842" and p["32718"] == "883"
assert bans(y[:1996]) == [33415] and y[1996] == 7792
assert bans(x[:1995]) == [223] and bans(x[:1995]+[223]) == [33415]
assert p["33415"] == "964" and p["7792"] == "107"
pairs = read("docs/coordination/WP-0115/pairs.json")
assert len(pairs) == 8
for item in pairs:
    d = item['candidate']
    print(item['order'], d['matched'], d['conflict'], d['emitted'])
summary = read("docs/coordination/WP-0115/summary.json")["replays"][-1]
a,b = summary["decisions"]
assert a["position"] == 864 and a["page_only"]["token"] == 223
assert b["position"] == 865 and b["page_only"]["token"] == 32718
assert a["page_only"]["ties"] == b["page_only"]["ties"] == 1
assert b["issued"]["score"] - b["conflict_score"] == 28.1875
PY
git status --porcelain
```

Exit zero. The memo was the only changed path, whitespace checks passed and status was clean. The WP-0116 reconstruction matched its archived receipt byte for byte. The toy example rejected the repeated continuation and accepted the divergent one. All 956 eligible nonoverlap spacings and the first expired match passed. The eight candidate pairs reproduced the recorded exclusions. The fixed page 186 prefix plus an algebraically appended space would ban 964 at the next step. This was a history calculation only. No scoring of that branch occurred.

## Review map

Inspect [the exact diff](https://github.com/jackgumpe/eledgercare/compare/19ed0b5b314cfbba2bd616967e6af966e183d129...3fcf791c76f840b2144181468b49260eb184c8e1), [measurement](../../../coordination/WP-0116/summary.json), [eight pairs](../../../coordination/WP-0115/pairs.json) and [geometry limits](../../../research/WP-0115/layout.md). Check both the first and second free choices, ordering of restoration, the per-page bound and the distinction between a changed winner and recovery.

## Risks, disagreements, and unfinished work

A legitimate longer duplicate can fail the second-step check. A loop changing one coordinate can pass it. No execution cost, safe rollback or correction of page 186 has been demonstrated. A later controlled comparison would need exact text, duplicate multiplicity, strict structure, normal stops, layout and all failures. No new experiment is released.

## Handoff

Chair publication and remote confirmation remain pending. /002 assesses the claims at the integrated freeze before /003 synthesis.
