# WP-0115 / 006 · Field retention and paired box movement

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0115/006_2026-12-29_research_eld-decoder-systems.md`
- **Reservation** [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/a4689233909685fec1822300f322e93e9ffdbcfa/INDEX.md#L2791) and [diagnosis](../../../coordination/WP-0115/diagnosis.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library, hidden CUDA
- **Publication** Author committed locally. Unchanged chair publication and remote verification pending.
- **Timestamp** 2026-12-29T18:38:58Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0115-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w115-layout`
- **Base** `a4689233909685fec1822300f322e93e9ffdbcfa`
- **Deliverable** `469f805d9e2238219944ded37d00527c66f32a6d`
- **Previous report** None by this author in WP-0115
- **Related** [WP-0115 /001](https://github.com/jackgumpe/eledgercare/blob/a4689233909685fec1822300f322e93e9ffdbcfa/docs/agent-reports/eld-rd-carbon/WP-0115/001_2026-12-29_implementation_eld-rd-carbon.md) and my [WP-0113 /002](https://github.com/jackgumpe/eledgercare/blob/a4689233909685fec1822300f322e93e9ffdbcfa/docs/agent-reports/eld-decoder-systems/WP-0113/002_2026-12-29_implementation_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owner** `eld-math-reviewer` /003, followed by `eld-coordinator`

## Summary

I reproduced the chair's geometry from the two sets of four saved outputs. All 288 ordered field texts per arm matched truth. Strict acceptance changed on four pages, including the new rejection of page 186. I previously authored WP-0113 occurrence scoring. This is author verification of an independent diagnostic. Formal review remains open.

## Objective and acceptance criteria

Reconstruct field retention, eligibility for pairing, point scaling, edge changes and title levels. Check what the printed line starts establish and supply a counterexample to full localization.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0115/layout.md` | Findings and standalone reconstruction |
| Added separately | Report path above | Author evidence |

No external changes. The evidence at `02265527f23ffbf6a2a0952a0748f94c59439f96` was unchanged at dispatch.

## Decisions and rationale

Use original raw field boundaries even when strict geometry fails. Compare boxes only when both pages pass. The surviving texts allow pairing by ordinal, keeping repeated values distinct by position. Source baseline starts permit a containment test. They do not bound glyph widths.

## Verification

Executed on the deliverable with CUDA hidden.

```bash
export CUDA_VISIBLE_DEVICES=''
sed -n '/^```python$/,/^```$/p' docs/research/WP-0115/layout.md | sed '1d;$d' | python3 -I -B
python3 -I -B docs/coordination/WP-0115/geometry.py | cmp - docs/coordination/WP-0115/geometry.json
python3 -I -B - <<'PY'
from pathlib import Path
exec(Path("docs/research/WP-0115/layout.md").read_text().split("```")[1][6:])
chair = json.loads(Path("docs/coordination/WP-0115/geometry.json").read_bytes())
for page, data in chair["pages"].items():
    n = int(page)
    for arm, name in zip(arms, ("archive", "candidate")):
        assert ((n,0) in arm) == bool(data[name])
    if "matched" in data:
        values = [peak.get((n,i),0) for i in range(24)]
        m = data["matched"]
        assert m["changed_boxes"] == sum(x>0 for x in values)
        assert m["largest_edge_pt"] == max(values)
        assert m["median_max_edge_pt"] == statistics.median(values)
        assert m["changed_types"] == [[j,types[0][p,j],types[1][p,j]] for p,j in keys if p==n and types[0][p,j]!=types[1][p,j]]
print("all page comparisons matched", a[69,9], b[69,9])
l,u,r,d = b[69,9]
assert l <= 48 < round(61*792/999,3) < r and u < 496 < 516 < d
assert a[69,9][2] > 472 > r and u < 500 < d
print("strip witness", round(61*792/999,3))
PY
git diff --check a4689233909685fec1822300f322e93e9ffdbcfa HEAD
git diff --name-status a4689233909685fec1822300f322e93e9ffdbcfa HEAD
git status --short --branch
cmp docs/research/WP-011{4,5}/evidence/output-w02.json
python3 -I -B - <<'PY'
from pathlib import Path
exec(Path("docs/research/WP-0115/layout.md").read_text().split("```")[1][6:])
scores = json.loads(Path("docs/coordination/WP-0115/recovery.json").read_bytes())
for arm, name in zip(arms, ("archive", "candidate")):
    pages = scores[name]["pages"]
    assert scores[name]["ids"]["matched"] == sum(22 for p in pages if (p["page"],0) in arm)
    assert all(p["boxes"] == [arm[p["page"],i] for i in range(24)] for p in pages if p["ok"])
print("all 480 accepted boxes matched")
PY
```

All checks passed. Control bytes matched. All 480 accepted boxes across both arms and every paired page summary agreed. Of 192 pairs, 72 control boxes stayed fixed and 116 of 120 later boxes moved. The maximum edge change was 3.171 pt on page 69. Page 125's title went from level 2 to 1. Minimum baseline-start inset was 2.018 pt in each arm. Diff clean and memo only.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/a4689233909685fec1822300f322e93e9ffdbcfa...469f805d9e2238219944ded37d00527c66f32a6d) against [fixture positions](../../../research/WP-0113/fixture113.py), [title handling](../../../research/WP-0086/headings.py), [point conversion](../../../research/WP-0015/astra/formats.py#L79) and [paired results](../../../coordination/WP-0115/geometry.json).

## Risks, disagreements, and unfinished work

No discrepancy found in the chair's denominators or projection. The diagnostic recognizes the observed headers only. No ink or downstream usability assessment, causal attribution, inference, hardware work or design selection.

## Handoff

Review at the integrated freeze. Keep the strict failure and diagnostic text retention separate in the chair's synthesis.
