# WP-0103 / 001 · Ownership of the checked position

- Report path `docs/agent-reports/eld-rd-carbon/WP-0103/001_2026-12-28_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/31166390c8d11e692fce9ab15e15d5a4c8bc472c/INDEX.md#L2623) · [Assignment](../../../coordination/WP-0103/assignment.md)
- Research · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a` · requested `gpt-6.3-astra` at `max`, actual backend and applied effort separately unexposed
- Local Bash · Git 2.43.0 · Python 3.12.3 standard library · `2026-12-28T05:33:06Z`
- `jackgumpe/eledgercare` · `research/wp-0103-position` · `/home/eledgercare/dev/eledgercare-worktrees/w103-team`
- Base `31166390c8d11e692fce9ab15e15d5a4c8bc472c` over common parent `b1daa7b1aa581714df24b7d8cbf09cbd14344314`
- Deliverable `07f2c06b1687ccb122ebc6a4b70ddc37fc58c54f`
- Previous [WP-0102 /001](../WP-0102/001_2026-12-28_research_eld-rd-carbon.md) at `8a4286f07257565696fbb49e3b8cc433dac8e3c2`. Related [WP-0102 /005](../../eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md) and [WP-0101 /004](../../eld-coordinator/WP-0101/004_2026-12-28_verification_eld-coordinator.md) at base.
- Status ready-for-review · Next owner `eld-owner-probe` · Unchanged chair publication by `eld-coordinator` pending

## Summary

I found no write to the base in the selected predecessor. The observer retains live aliases. Check independent copies of its values in untimed trials. I proposed this approach in WP-0102 and am an author here. This report cannot accept the implementation.

## Objective and acceptance criteria

Trace the actual position through generation, two-row attention, rotary state, masks, cache updates, substituted scoring and observation. Identify dependencies that could defeat the invariant and reproduce prior CPU challenges without importing Torch or the model.

## Change inventory

| Action | Exact path | Scope |
| --- | --- | --- |
| Added before checks | `docs/research/WP-0103/position.md` | Source audit, conditional invariant and blocker |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0103/001_2026-12-28_research_eld-rd-carbon.md` | Verification and handoff |

Local commits only. Read the permitted WP-0066 cache source without modifying it. No shared edits, network operation, device, checkpoint access, provider change or push.

## Decisions and rationale

The selected score function is installed through arm B and the probe. Following only the stock module would miss the temporary namespace and score observer. Paired physical order must be checked against the proposal visits. A retained reference can hide a write followed by restoration. I recommend separate copies on the same stream and a restored corruption control at all 25 sites.

## Verification

Executed at the deliverable. All historical tests used isolated Python 3.12.3.

```bash
set -eo pipefail
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
python3 -I -B docs/research/WP-0102/check.py | diff - docs/coordination/WP-0102/checks.txt
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B docs/coordination/WP-0101/challenge.py
```

Only the memo was added. Both diffs against published CPU results were empty. [Position challenge](../../../research/WP-0102/check.py#L42-L66) detected all 25 changes with copied integers while aliases and host checks missed all. The [recovery challenge](../../../coordination/WP-0101/challenge.py) rejected twelve stale layer digests, one wrong stage, one mislabeled stop and two simulated timing discrepancies. The serial discrepancy is inconclusive.

```bash
git diff --name-status 912ab785db1065c8486a813d9343b809f692739f HEAD -- research/astra/sources workers/local_ocr docs/research/WP-{0066,0067,0070,0074,0077,0086,0087,0091,0098,0100,0101}
git diff --name-status afd878efade12a0e13714c08a0ed628b9dd2a0ef HEAD -- research/astra/sources workers/local_ocr docs/research/WP-{0066,0067,0070,0074,0077,0086,0087,0091,0098,0100,0101}/'*.py'
git diff --exit-code afd878efade12a0e13714c08a0ed628b9dd2a0ef HEAD -- research/astra/sources workers/local_ocr docs/research/WP-{0066,0067,0070,0074,0077,0086,0087,0091,0098,0100,0101}/'*.py' ':(exclude)docs/research/WP-0101/recount.py'
```

Initial whole-tree comparisons reported differences. Relative to the WP-0101 results revision the selected directories added only the printable brief PDF and Typst source. Relative to the reviewed source the Python comparison added only the offline recount. Excluding that new reader, the inspected runtime sources were identical.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
import json, re
m = Path("workers/local_ocr/manifests/model-files.json").read_bytes()
assert sha256(m).hexdigest()=="0df07bc60abf6937c917040bced32afabd7e4d11bafc0bd99902abca610a81be"
manifest = json.loads(m)
assert manifest["revision"]=="0480966938291445591f69f08a13b041c073a96a"
for name in ("config.json","modeling_unlimitedocr.py","modeling_deepseekv2.py","_sparse_base_impl.py","dash_attention.py"):
    row, = [r for r in manifest["files"] if r["path"]==name]
    p = Path("research/astra/sources/hf-"+name+".txt")
    assert p.stat().st_size==row["size"]
    assert check_output(["git","hash-object",p],text=True).strip()==row["git_blob_sha1"]
    print(name,row["git_blob_sha1"])
p = Path.home()/"eLedgerCare-Speed/WP-0066/venv/lib/python3.12/site-packages/transformers/cache_utils.py"
assert sha256(p.read_bytes()).hexdigest()=="948b63ada8229fa46cc0d6eb28bf9a4f2e0a4721c1eb1b1d19b967019d96e4ac"
cfg=json.loads(Path("research/astra/sources/hf-config.json.txt").read_bytes())
s=cfg["sparse_attention_config"]
assert s["sparse_main_rope_mode"]==s["sparse_rope_mode"]=="page2d"
assert cfg["hidden_size"]//cfg["num_attention_heads"]==s["sparse_index_dim"]==128
sites=[0]+[1+2*i+j for i in range(cfg["num_hidden_layers"]) for j in (0,1)]
assert sites==list(range(25))
for slot in (2,6):
    p=Path(f"docs/research/WP-0101/evidence/trial-{slot}.json")
    trial=json.loads(p.read_bytes())
    guessed=[t for t,_,_,d in trial["rounds"] if d is not None]
    assert len(set(guessed))==len(guessed)
    print(slot,len(guessed),len(guessed)*len(sites),trial["verdicts"][-1])
PY
```

All five tracked copies matched the worker manifest by Git blob identity and size. The manifest uses Git blob IDs here, so my initial exploratory lookup for a per-file SHA-256 field was inapplicable. The installed Transformers cache source matched the digest recorded above. I inspected DynamicCache.update and get_seq_length at lines 503–560. I did not import it or verify the whole installed environment.

| Prior one-follower audit | Guesses | Required samples at 25 sites | Last verdict |
| --- | ---: | ---: | --- |
| w09 slot 2 | 73 | 1,825 | single |
| w02 slot 6 | 1,326 | 33,150 | first-stop |

These are expected sample counts for unchanged proposals, computed from prior [short](../../../research/WP-0101/evidence/trial-2.json) and [dense](../../../research/WP-0101/evidence/trial-6.json) records. No new device samples were collected.

## Review map

[Exact diff](https://github.com/jackgumpe/eledgercare/compare/31166390c8d11e692fce9ab15e15d5a4c8bc472c...07f2c06b1687ccb122ebc6a4b70ddc37fc58c54f) · [Source walk](../../../research/WP-0103/position.md) · [Selected path bindings](../../../research/WP-0086/components.py) · [Physical visit accounting](../../../research/WP-0101/judgment.py#L18-L24). The source walk links each consumer to the pinned tree.

## Risks, disagreements, and unfinished work

No runtime test or inspection of the future implementation occurred here. Unaccounted hooks, fallback dispatch, cross-stream writes, overwritten copies or a missed fault invalidate this recommendation. A temporary change entirely between sample sites remains outside either pointwise check. The audit makes no timing claim.

## Handoff

`eld-owner-probe` should inspect the exact integrated candidate and verify binding, disposal, coverage, ordering and deliberate corruption before any release decision. If safety fails, retain the original checks and reopen the wider design comparison. Both commits return to the chair for unchanged publication and remote verification.
