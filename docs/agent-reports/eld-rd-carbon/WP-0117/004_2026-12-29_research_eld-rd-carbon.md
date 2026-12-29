# WP-0117 / 004 · A, restore one barred space on proof of a dead end

- Report path `docs/agent-reports/eld-rd-carbon/WP-0117/004_2026-12-29_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/b07af49989398aa9e8e96917426084cb8af93870/INDEX.md#L2816) · [Debate](../../../coordination/WP-0117/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T23:22:05Z`
- `jackgumpe/eledgercare` · branch `research/wp-0117-rescue` · `/home/eledgercare/dev/eledgercare-worktrees/w117-rescue`
- Base `b07af49989398aa9e8e96917426084cb8af93870` over parent `b77a3172918e0749cec7c9fead53d5f716feee80`
- Deliverable `ae2956a8145ca8eb1b9adb0b3f3fe1285313d26f`
- Previous [WP-0116 /004](../WP-0116/004_2026-12-29_research_eld-rd-carbon.md) at `98919e01919f62d3d4cca3598be54896b4be54e2` · related [WP-0116 /003](../../eld-coordinator/WP-0116/003_2026-12-29_verification_eld-coordinator.md) at `e6a201edc3a1a721e4d5927ba01d0658a79cae6d`
- Status ready-for-review · Next owners `eld-owner-probe` /001 and `eld-math-reviewer` /002 · Publisher and moderator `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

A restores the preferred space only on a proven box syntax failure and enforces an exception budget. I conceded both rivals’ aligned-row objection. A can bar the correct top at the following step. My ranking for a trial remains A, B, C. This is author verification. I wrote the earlier syntax proposal, WP-0115 scorer and cross-page analysis, WP-0114 boundary analysis, synthetic register and earlier research components.

## Objective and acceptance criteria

Submit a separate opening, challenge both relayed rules, answer both attacks and the moderator’s evidence, then provide a checkable memo with action, abstention, cost, limits, falsifier and proposed discriminator. All three rounds preceded writing and committing the memo.

## Change inventory

| Action | Path | Contents |
|---|---|---|
| Added | `docs/research/WP-0117/rescue.md` | Rule, proof, challenges, rebuttal, bounded ranking evidence and deterministic example |

This report follows as metadata. No persistent scratch, services, installs, external research, hardware query, tokenizer execution, inference, shared edit or push.

## Decisions and rationale

I inspected the WP-0116 findings, syntax and alternative proposals, verification, plan, WP-0115 findings, original guard, strict reader and box grammar. The earlier first-character test misses fused errors. I now require a complete stable fragment and budget witness. I inspected the moderator’s scripts at `2348cad29a5707596b9d5160053ad9fd7a04f5a2` and bounded fragment exhibit at `6e75bc86a7e9ac0f668f4e834bf3aafb36ec8c59`. Full-vocabulary digit ranks and the revision to C are attributed to the chair.

## Verification

Executed on the frozen memo. Git supplied read-only evidence absent from the sparse desk. No alternative output was generated.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check b07af49989398aa9e8e96917426084cb8af93870 HEAD
git diff --name-status b07af49989398aa9e8e96917426084cb8af93870 HEAD
python3 -I -B --version
git show HEAD:docs/research/WP-0117/rescue.md | sed -n '/^```python$/,/^```$/p' | sed '1d;$d' | python3 -I -B -
python3 -I -B - <<'PY'
import ast, hashlib, json, re, subprocess
from pathlib import Path
def get(name,rev="HEAD"):
    data=subprocess.check_output(["git","show",rev+":docs/"+name])
    print(name,hashlib.sha256(data).hexdigest())
    return json.loads(data)
src=ast.parse(Path("docs/research/WP-0015/astra/formats.py").read_bytes())
node,=[s for s in src.body if isinstance(s,ast.Assign) and getattr(s.targets[0],"id",None)=="BLOCK"]
block=re.compile(ast.literal_eval(node.value.args[0]))
for t in ("107,", " 107,", "107,,", "۶,", "１０,"):
    assert bool(block.fullmatch("<BLOCK>text[56,"+t+" 624, 140]<FORK>"))==(t!="107,,")
assert (int("۶"),int("１０"))==(6,10)
rows=get("coordination/WP-0117/fragments.json","6e75bc86a7e9ac0f668f4e834bf3aafb36ec8c59")["fragments"]
for page,rank in zip((67,124,184,186),(10,6,2,2)):
    row=rows[str(page)]
    assert len(row)==129 and row[0]==[223,"stable"," "]
    assert all(s=="stable" and v.strip() and not v.lstrip()[0].isdecimal()
               for k,s,v in row[1:rank])
    assert row[rank][1]=="stable" and row[rank][2].isspace()
    assert not any(v.lstrip() and v.lstrip()[0].isdecimal() for k,s,v in row[1:])
    print(page,rank,row[rank])
x=get("research/WP-0116/evidence/output-w62.json")["token_ids"][:1995]
parts=get("coordination/WP-0115/pieces.json")["parts"]
w=x[1073:1083]
assert "".join(parts[str(i)] for i in w)==" 147, 635, 180]<FORK>"
def banned(y):
    return {y[i] for i in range(max(0,len(y)-1024)+34,len(y)) if y[i-34:i]==y[-34:]}
assert not banned(x+[201])
for i,t in enumerate(w):
    assert banned(x)==({223} if i==0 else {33415} if i==1 else set())
    x.append(t)
print("Witness",w)
PY
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result | Evidence |
|---|---|---|
| Revision, diff and example | Clean one-file candidate. With 964, A and B give [107,964]. With 107, they give [108,107]. | [Memo](../../../research/WP-0117/rescue.md) |
| Grammar and bounded ranking | Fused double comma rejected. Bare, padded and both Unicode decimal examples matched. First viable padding ranks 10, 6, 2 and 2. No fragment began a number after stripping padding in the supplied first 128 per site. | Exhibit SHA-256 `ce34ac3c9dfcc407ae67b43c92241c8a658674a9a6deab4352bea0b11c57131e` |
| Earlier header witness | Ten IDs from [1073,1083) fit. Only 223 needs restoration, then 33415 is barred and the following eight masks are empty. Newline leaves the next mask empty. | WP-0116 output SHA-256 `ab265f242c3362d51a826a01eb240f72ae2141a176380e23a057250a9fead7bf`, WP-0115 pieces SHA-256 `3ca1f57795a84288a5930873c0aa3c31dfb9d220868e8db84a92261f63f803ce` |

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/b07af49989398aa9e8e96917426084cb8af93870...ae2956a8145ca8eb1b9adb0b3f3fe1285313d26f), [strict expression](../../../research/WP-0015/astra/formats.py#L66), [measured ranking](../../../coordination/WP-0116/summary.json) and [next mask](../../../coordination/WP-0116/next_mask.txt). Review the two constructed orderings separately from the fixed-prefix observation.

## Risks, disagreements, and unfinished work

A permits a repeated 35-gram and can lose aligned truth. B always preserves the current ban and can expose a wrong old coordinate. C enforces digit progress and can exclude a legal fused number. Neither a syntactic witness nor an immediate rank gives later scores or eventual correctness. Only the chair used the tokenizer. No unmeasured continuation or new experiment was authorized.

## Handoff

Review the exact commit in the integrated argument under /001 and /002. The chair owns /003, unchanged publication and remote verification. Both commits are local only.
