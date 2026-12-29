# WP-0117 / 005 · B defends retaining all repeat bans

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0117/005_2026-12-29_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/b07af49989398aa9e8e96917426084cb8af93870/INDEX.md#L2817) and [debate brief](../../../coordination/WP-0117/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library, hidden CUDA
- **Publication** Author committed locally. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-29T23:21:32Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0117-survivor` in `/home/eledgercare/dev/eledgercare-worktrees/w117-survivor`
- **Base** `b07af49989398aa9e8e96917426084cb8af93870`
- **Deliverable** `01332a365b2b5de7849a06b17042a33aeca40c0c`
- **Previous report** None by this author in WP-0117
- **Related** [WP-0116 /003](https://github.com/jackgumpe/eledgercare/blob/b07af49989398aa9e8e96917426084cb8af93870/docs/agent-reports/eld-coordinator/WP-0116/003_2026-12-29_verification_eld-coordinator.md) and my [WP-0116 /005](https://github.com/jackgumpe/eledgercare/blob/b07af49989398aa9e8e96917426084cb8af93870/docs/agent-reports/eld-decoder-systems/WP-0116/005_2026-12-29_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /001 and `eld-math-reviewer` /002, then `eld-coordinator` /003

## Summary

I defended B in the moderated exchange and ranked B, A, C for testing. I previously authored WP-0113 occurrence scoring, WP-0115 geometry and WP-0116 spatial analysis. This is author verification of a debate position.

## Objective and acceptance criteria

Specify a causal survivor selection rule, cross-examine both alternatives, answer both challenges and supply a checkable counterexample and falsifier. The chair relayed each round before I wrote the memo.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0117/survivor.md` | Argument, limits and illustrative example |
| Added separately | Report path above | Author evidence |

No external changes.

## Decisions and rationale

The native masks and full-fragment viability test constrain the eligible IDs. Retaining every ban still allows a wrong coordinate after a changed prefix. I conceded both A's copied footer and C's repeated comma. Their examples demonstrate possible losses. The moderator's later observation about C's deep digit ranks and sensitivity to Unicode leaves my ranking unchanged.

## Verification

Run on the frozen deliverable from the assigned sparse desk.

```bash
export CUDA_VISIBLE_DEVICES=''
sed -n '/^```python$/,/^```$/p' docs/research/WP-0117/survivor.md | sed '1d;$d' | python3 -I -B
python3 -I -B - <<'PY'
import base64, hashlib, json, struct, subprocess, zlib
def read(name):
    return json.loads(subprocess.check_output(["git","show","HEAD:docs/"+name]))
parts = read("coordination/WP-0115/pieces.json")["parts"]
for p,w,k,token in [(114,23,10,201),(114,42,6,262),(114,62,2,262),(116,62,2,201)]:
    data = read(f"research/WP-0{p}/evidence/scores-w{w}.json")
    a = data["observations"][-1] if p==116 else data
    v = a["vectors"]["page"]
    buf = zlib.decompress(base64.b64decode(v["zlib_b64"]))
    assert hashlib.sha256(buf).hexdigest() == v["sha256"]
    scores = struct.unpack("<129280f",buf)
    ids = sorted(range(len(scores)),key=lambda i:(-scores[i],i))
    assert ids[k-1] == token and scores[223] == -float("inf")
    print(a["target"]["position"],k,token,scores[token])
out = read("research/WP-0116/evidence/output-w62.json")
x = out["token_ids"][:1995]
def mask(x):
    return {x[i] for i in range(max(0,len(x)-1024)+34,len(x)) if x[i-34:i]==x[-34:]}
assert mask(x)=={223} and mask(x+[223])=={33415} and mask(x+[201])==set()
assert parts["33415"]=="964" and parts["201"]=="\n"
PY
git diff --check b07af49989398aa9e8e96917426084cb8af93870 HEAD
git diff --name-status b07af49989398aa9e8e96917426084cb8af93870 HEAD
git status --short --branch
```

All checks passed. Memo example exited zero. The four vector digests matched. Positions 447, 656, 864 and 1995 yielded the moderator's nominated IDs 201, 262, 262 and 201 at ranks 10, 6, 2 and 2 with scores 11.1875, 13.1875, 13 and 14.875. Appending space excluded 964 next. Appending newline left no repeat match. Diff clean, memo only.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/b07af49989398aa9e8e96917426084cb8af93870...01332a365b2b5de7849a06b17042a33aeca40c0c), [reader](../../../research/WP-0086/headings.py), [box grammar](../../../research/WP-0015/astra/formats.py#L66), [guard](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L625), [fused fragment objection](../../../coordination/WP-0116/verification.md) and [proposal](../../../research/WP-0116/alternative.md).

## Risks, disagreements, and unfinished work

The chair supplied decoded fragment classifications. I did not run a tokenizer or independently certify every higher fragment. The example assumes a finite verdict table. Actual contextual stability, budget witnesses and downstream correctness remain open. No decoder edits, device work, generation or benchmark.

## Handoff

Challenge the integrated argument and evidence before any decision. Preserve the disagreements and conditional ranking. No live step released.
