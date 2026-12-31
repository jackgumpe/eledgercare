# WP-0133 / 004 · Geometry paths and literal field decisions

- Report path `docs/agent-reports/eld-rd-carbon/WP-0133/004_2026-12-31_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/d22fd37a561c78d859f28120102eba9b3a4d30f3/INDEX.md#L3041) · [Assignment](../../../coordination/WP-0133/assignment.md)
- Category research · Author `eld-rd-carbon` · Chair `eld-coordinator` assigned unchanged publication
- Native OpenAI Codex based on GPT-6 · Session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` confirmed by `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Exact variant and effective effort unexposed.
- Ubuntu Bash · Read-only WP-0066 interpreter · CPython 3.12.10 and Pillow 13.0.0 · CPU · `2026-12-31T04:56:52Z`
- `jackgumpe/eledgercare` · `research/wp-0133-paths` · `/home/eledgercare/dev/eledgercare-worktrees/w133-paths`
- Base `d22fd37a561c78d859f28120102eba9b3a4d30f3`
- Deliverable `47a050a8edfa66a675508a94b884dbdfd68231a4`
- Previous [WP-0132 /004](https://github.com/jackgumpe/eledgercare/blob/68e0c497029b698774f2d2e03c2e0f816d6b61e6/docs/agent-reports/eld-rd-carbon/WP-0132/004_2026-12-31_research_eld-rd-carbon.md) · Related [WP-0132 /003](https://github.com/jackgumpe/eledgercare/blob/179a45bfde2fd86160014153a212b40b5600baf7/docs/agent-reports/eld-coordinator/WP-0132/003_2026-12-31_design_eld-coordinator.md)
- Status ready-for-review · Next owners `eld-coordinator` /003 for integration, `eld-owner-probe` /001 for source review and `eld-math-reviewer` /002 for reconstruction

## Summary

Four paths produce tight ordered boxes. Dual decisions preserve complete transcripts and abstain on conflicting or ambiguous readings. The pinned toy checks passed. I authored the earlier global partition and the present adapter. This is author verification. Recognition, timing and false-positive rates remain unmeasured here.

## Objective and acceptance criteria

Use only an ink-tight Pillow L line to propose words. Bind the revised local rule and global primary, reproduce the 30% control and isolate additional splits due to missing horizontal contact. Parse literal ASCII tokens with the assigned initial or any-position grammar. Preserve occurrence identity and avoid combining partial transcripts, using retries or performing recognition.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0133/paths133.py` | `proposals`, `parse`, `dual`, source digest checks and synthetic controls |
| Added | `docs/research/WP-0133/paths.md` | Rules, proof of ink ownership, induced errors and decision criteria |

Only this report follows in the metadata commit. No external changes.

## Decisions and rationale

Use the exact prior `local132.propose` and `lattice132.partition` by source path. The relative test reproduces the integer predicate in `compare132.fixed`. Contact refines the local crop only at consecutive occupied columns without any common dark row. It preserves decisions across empty columns. The transcript parser splits only at ASCII spaces. Two matching positions under `any` are ambiguous even when both IDs are equal. The two paths reading an identical single ID agree. Repeating the line repeats the decision.

## Verification

At the deliverable pin, `git status --short --branch` was clean and `git rev-parse HEAD` confirmed the revision. `git diff --check d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD` passed. `git diff --name-status d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD` matched the inventory. `git diff --exit-code eaf2f299de61ddc1de941ad75e06f2fb9cd7acf5 HEAD -- docs/research/WP-0132/{compare,local,lattice}132.py` showed no source drift.

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0133/paths133.py
```

Exit 0. All 2,852 tight four-column, three-row binary lines passed the box tightness, exclusive ink ownership and contact checks. Named cases covered malformed inputs, merged words, overlap of vertical ranges without horizontal contact, spacing thresholds, decoys, leading zeros, duplicates and conflicts. A second command confirmed explicit source import, unchanged search path and symmetry on 50 ordered grammar pairs.

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B - <<'PY'
from importlib.util import spec_from_file_location, module_from_spec
from itertools import product
import sys
original = sys.path.copy()
spec = spec_from_file_location("paths133", "docs/research/WP-0133/paths133.py")
p = module_from_spec(spec)
spec.loader.exec_module(p)
assert original == sys.path
strings = ["", "Order 007", "Order 123", "Order 007 Order 007", "Reference Order 123"]
for grammar in ("initial", "any"):
    for left, right in product(strings, repeat=2):
        a, b = p.parse(left, grammar), p.parse(right, grammar)
        values = {a, b} - {None}
        expected = "?" if len(values)>1 else next(iter(values), None)
        assert p.dual(left, right, grammar) == expected
        assert p.dual(right, left, grammar) == expected
print("Isolated import, unchanged search path and 50 ordered grammar pairs passed")
PY
```

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/d22fd37a561c78d859f28120102eba9b3a4d30f3...47a050a8edfa66a675508a94b884dbdfd68231a4), [module](../../../research/WP-0133/paths133.py), [derivation](../../../research/WP-0133/paths.md) and [prior geometry findings](../../../research/WP-0132/findings.md). Recheck full-resolution contact on diagonal strokes and the assignment of a single ID per source occurrence.

## Risks, disagreements, and unfinished work

A diagonal glyph may fragment. Ink bridging two words may defeat every rule. A syntactically valid decoy can become a false positive and a conflicting second path can lose a correct return. The chair owns matched data and fitting. I used toy pixels and strings only. No real records, fitting, reader calls, devices, installations or external access.

## Handoff

Chair to integrate unchanged, freeze the combined source and route the exact study to the independent reviewers. Remote publication confirmation pending. No product or deployment claim.
