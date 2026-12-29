# WP-0116 / 004 · Protect a legal box prefix

- Report path `docs/agent-reports/eld-rd-carbon/WP-0116/004_2026-12-29_research_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/19ed0b5b314cfbba2bd616967e6af966e183d129/INDEX.md#L2803) · [Panel](../../../coordination/WP-0116/panel.md) · [Assignment](../../../coordination/WP-0116/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T21:21:41Z`
- `jackgumpe/eledgercare` · branch `research/wp-0116-syntax` · `/home/eledgercare/dev/eledgercare-worktrees/w116-syntax`
- Base `19ed0b5b314cfbba2bd616967e6af966e183d129` · frozen evidence `3cda46ee7b589613939bc4f86bc4b75b83844b6b`
- Deliverable `a305a60d52b8ce63511d4bcd8b2e30da4fb44f9b`
- Previous [WP-0115 /005](../WP-0115/005_2026-12-29_research_eld-rd-carbon.md) at `2faa91834d90d3356dc94189e67195178b22c7f1` · related [WP-0115 /004](../../eld-coordinator/WP-0115/004_2026-12-29_verification_eld-coordinator.md) at `5042e5426082759c23aebc15dc8ed8e76cc4558f`
- Status ready-for-review · Next owner `eld-math-reviewer` /002 followed by `eld-coordinator` /003 for synthesis and unchanged publication. Remote confirmation pending.

## Summary

A strict coordinate needs a digit after optional whitespace. The proposed rule restores the page-only space winner once per distinct suffix when the native fallback makes a legal header impossible. This is an offline proposal with author checks only. I authored the register, earlier boundary analysis, recovery scorer, cross-page memo and components of WP-0105 and WP-0107 through WP-0111.

## Objective and acceptance criteria

Provide a causal alternative to native repetition prevention and the three historical exceptions. State action, abstention, costs, limits, genuine repeats, a loop counterexample, a competing interpretation and a discriminating check.

## Change inventory

| Action | Path | Contents |
|---|---|---|
| Added | `docs/research/WP-0116/syntax.md` | Rule, proof, counterexample, panel comparison and Python predicate |

Only this report follows as metadata. No model, GPU, hardware query, service, package installation, external research, other checkout or shared edit. No persistent scratch.

## Decisions and rationale

I inspected the public guard, strict readers, WP-0114 summaries, WP-0115 pairs, findings, layout and conflict evidence and WP-0116 plan, summary and reconstruction. The chair identified a viable newline under the existing ban. I added the comparison at the fixed history including the implied next exclusion. The chair relayed the spatial and adaptive approaches after receiving my independent position. I compared the cost and scope of spatial rollback and the effect of a second legitimate collision under the one-token page budget.

## Verification

Executed on the exact memo commit.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 19ed0b5b314cfbba2bd616967e6af966e183d129 HEAD
git diff --name-status 19ed0b5b314cfbba2bd616967e6af966e183d129 HEAD
python3 -I -B --version
git show HEAD:docs/research/WP-0116/syntax.md | sed -n '/^```python$/,/^```$/p' | sed '1d;$d' | python3 -I -B -
python3 -I -B docs/coordination/WP-0116/crosscheck.py | diff -u docs/coordination/WP-0116/crosscheck.txt -
python3 -I -B - <<'PY'
import ast, json, re, subprocess
from pathlib import Path
source = subprocess.check_output(["git","show","HEAD:docs/research/WP-0015/astra/formats.py"])
node, = [s for s in ast.parse(source).body if isinstance(s,ast.Assign) and getattr(s.targets[0],"id",None)=="BLOCK"]
rule = re.compile(ast.literal_eval(node.value.args[0]))
for sep in ("", " ", "\n", ", ", "poly"):
    ok = rule.fullmatch(f"<BLOCK>text[56,{sep}107, 624, 140]<FORK>") is not None
    assert ok == (sep in ("", " ", "\n"))
read = lambda f: json.loads(Path(f).read_bytes())
parts = read('docs/coordination/WP-0115/pieces.json')['parts']
keys = set()
for packet in (114,116):
    for row in read(f'docs/coordination/WP-0{packet}/summary.json')['replays']:
        w,j = row['window'],row['position']
        stream = read(f'docs/research/WP-0{packet}/evidence/output-w{w:02}.json')
        x = stream['token_ids']
        mask = {x[i] for i in range(max(0,j-1024)+34,j) if x[i-34:i]==x[j-34:j]}
        if 223 not in mask:
            assert row['page']==4
            continue
        assert mask == {223}
        assert row['page_only' if packet==114 else 'unrestricted']['token']==223
        key=tuple(x[j-34:j])
        assert (w,key) not in keys
        keys.add((w,key))
        assert ''.join(parts[str(t)] for t in key).endswith('<BLOCK>text[56,')
        assert parts[str(x[j])] in (',','poly')
        print(row['page'],j,x[j])
assert len(keys)==4
assert parts['201']=='\n'
for t in (223,201):
    y=x[:1995]+[t]
    hits=[(i,y[i]) for i in range(1006,1996) if y[i-34:i]==y[-34:]]
    assert hits==([(1910,33415)] if t==223 else [])
    print(t,hits)
PY
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result | Evidence |
|---|---|---|
| Revision, diff and predicate | One memo, clean status and whitespace. Constructed branching and repeat-budget assertions passed. | Pinned memo |
| WP-0116 reconstruction | Matched saved output byte for byte, including the 27.875 logit gap | [Reconstruction](../../../coordination/WP-0116/crosscheck.txt) |
| Grammar and records | Bare digits, space and newline pass. Doubled comma and letters fail. Four distinct blocked-space histories at 447, 656, 864 and 1995. Only space retains the next exclusion on ID 33415. | Reproducible command above, [eight pairs](../../../coordination/WP-0115/pairs.json) |

## Review map

Check the [diff](https://github.com/jackgumpe/eledgercare/compare/19ed0b5b314cfbba2bd616967e6af966e183d129...a305a60d52b8ce63511d4bcd8b2e30da4fb44f9b), [grammar](../../../research/WP-0015/astra/formats.py#L66), [masks](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623) and [measurement](../../../coordination/WP-0116/summary.json). The sparse desk lacked the grammar file on disk. Git supplied its unchanged bytes directly.

## Risks, disagreements, and unfinished work

A valid header can still precede a fabricated row. Unknown token boundaries require abstention. The proof covers only the immediate prefix. The preference over newline remains unmeasured. No decoder implementation, model continuation, page recovery or speed test was authorized or performed.

## Handoff

The exact memo is ready for /002 and chair synthesis. Both commits remain local pending unchanged publication and remote confirmation.
