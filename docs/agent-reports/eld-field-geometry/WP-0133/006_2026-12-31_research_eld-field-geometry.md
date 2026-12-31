# WP-0133 / 006 · Paired CPU word boundaries

- Report path `docs/agent-reports/eld-field-geometry/WP-0133/006_2026-12-31_research_eld-field-geometry.md`
- [INDEX reservation /006](https://github.com/jackgumpe/eledgercare/blob/d22fd37a561c78d859f28120102eba9b3a4d30f3/INDEX.md#wp-0133--matched-geometry-experiment) · [Assignment](../../../coordination/WP-0133/assignment.md)
- Research by eld-field-geometry, continuing OpenAI Codex GPT-6 family session `01a2ca4c-8deb-7be0-b3f9-d0ce7c0f65e2`. Requested gpt-6.3-astra xhigh. Exact serving variant and effort unexposed.
- Ubuntu CLI, CPython 3.12.10, PyTorch 2.13.0+cu130 on CPU, NumPy 2.2.6 and Pillow 13.0.0. One compute thread and CUDA hidden.
- 2026-12-31T04:57:08Z · ready-for-review · author verification
- jackgumpe/eledgercare · `research/wp-0133-boundary` · `/home/eledgercare/dev/eledgercare-worktrees/w133-boundary`
- Base `d22fd37a561c78d859f28120102eba9b3a4d30f3`
- Deliverable `a66bc75e8f8da6bbf4270a06330b9b19ac7257f8`
- Previous report [WP-0132 /006](https://github.com/jackgumpe/eledgercare/blob/0dafb475b429c134fefd7142adb079086c7d3db5/docs/agent-reports/eld-field-geometry/WP-0132/006_2026-12-31_research_eld-field-geometry.md) · related [WP-0132 /003](https://github.com/jackgumpe/eledgercare/blob/179a45bfde2fd86160014153a212b40b5600baf7/docs/agent-reports/eld-coordinator/WP-0132/003_2026-12-31_design_eld-coordinator.md)
- Next owner and designated publisher eld-coordinator /003. Local commits only. Remote receipt pending.

## Summary

The paired classifier and geometry API passed their toy checks at the deliverable pin. The contact bit distinguishes two pairs that vertical averaging makes identical. One diagonal counterexample remains. The tests establish representability and a gradient, with no trained performance result or independent acceptance.

## Objective and acceptance criteria

Implement the assigned CPU features, matched initialization, seven dilated layers, optional direct contact term, ownership labels and ordered decoding. Require correct fractional area pooling, a strict ink threshold, equal initial trainable states, zero contact gradient in the disabled arm, a correct finite gradient in the active arm and no weight changes. Exercise malformed inputs, blank support, touching columns and exact box recovery from known cut decisions.

## Change inventory and review map

[Base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/d22fd37a561c78d859f28120102eba9b3a4d30f3...a66bc75e8f8da6bbf4270a06330b9b19ac7257f8)

| Added path | Review focus |
| --- | --- |
| [docs/research/WP-0133/boundary133.py](https://github.com/jackgumpe/eledgercare/blob/a66bc75e8f8da6bbf4270a06330b9b19ac7257f8/docs/research/WP-0133/boundary133.py) | features, Boundary.forward, targets, decode, geometry and network checks and rejection cases |
| [docs/research/WP-0133/boundary.md](https://github.com/jackgumpe/eledgercare/blob/a66bc75e8f8da6bbf4270a06330b9b19ac7257f8/docs/research/WP-0133/boundary.md) | Overlap integral, supervision, derivative, contact collisions, costs and falsifier |

This report alone is committed afterward. No external changes, model files, dependencies, other author paths or ledger edits.

## Decisions and rationale

Use equal-width batches to avoid convolution bias propagating from artificial padding. Supervise only cols[1:] in each row. Both flags start with the same scalar β = 0 and the same seeded convolutions. The disabled flag multiplies the contact contribution by zero. The constructor flag stays outside state_dict and must accompany checkpoint identity. The caller enforces the reader crop cap, keeping decoded partitions available for separate geometry accounting. The ordered label check enforces disjoint x ownership. Vertical provenance remains with the generator.

## Verification

At the deliverable above, `git diff --check d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD` passed and `git diff --name-status d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD` showed the two additions. The worktree was clean before and after the following checks.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0133/boundary133.py
```

| Check | Observed at the pin |
| --- | --- |
| Fractional pooling and ink threshold | Passed seven heights from 1 to 512, including 127 as ink and 128 as background |
| Label and box round trips | All 122 five-column support and cut cases, including empty support |
| Contact ablation | Both WP-0132 collisions distinguished by the added feature. The diagonal ambiguity remained |
| CPU gradients | Matched 21,762 parameters, analytic β derivatives and finite gradients. State dictionaries unchanged after backward and functional head substitution |
| Rejection controls | Invalid geometry, images, network input and logits rejected |

Separate import and worked example under the same environment passed. The exact command follows.

```sh
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B - <<'PY'
from importlib.util import module_from_spec, spec_from_file_location
from PIL import Image
import torch
spec = spec_from_file_location('wp133_boundary','docs/research/WP-0133/boundary133.py')
module = module_from_spec(spec)
before = torch.get_rng_state().clone()
spec.loader.exec_module(module)
assert torch.equal(before,torch.get_rng_state())
image = Image.new('L',(5,3),255)
for point in [(0,0),(1,1),(4,2)]:
    image.putpixel(point,0)
x, cols = module.features(image)
assert cols == [0,1,4]
boxes = [(0,0,2,2),(4,2,5,3)]
assert module.targets(cols, boxes) == [0,1]
assert module.decode(image,cols,torch.tensor([5.,0.,5.,5.,1.])) == boxes
print('isolated import, unchanged RNG, documented example passed')
PY
```

## Risks, disagreements and unfinished work

The model cannot represent interleaved owners in one column. A pooled diagonal and separated strokes can produce identical full features. One fixed seed and rare positive boundaries limit statistical conclusions. Actual training, checkpoint replay, synthetic study inputs, timing and downstream OCR were outside this author's assignment. No GPU or product work.

## Handoff

The chair can integrate the exact source and bind the paired experiment. Keep word localization, ID recognition and page scores distinct. Independent reviewers /001 and /002 should inspect the integrated source, contact flag restoration, masks, schedules, disjoint splits, controls and conclusions. Publication and final disposition remain with the chair.
