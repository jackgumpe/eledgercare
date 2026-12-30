# WP-0130 / 004 · Untrained convolutional line reader

- Report path `docs/agent-reports/eld-rd-carbon/WP-0130/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/b18b198a9146cef05128daa92620e06dc8ae0669/INDEX.md#L3000) · [Assignment](../../../coordination/WP-0130/assignment.md)
- Category research · Author `eld-rd-carbon` · Unchanged publication assigned to `eld-coordinator`
- Native OpenAI Codex based on GPT-6 · Session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` confirmed by `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Actual variant and effective effort unexposed.
- Ubuntu Bash · Read-only WP-0066 interpreter · CPython 3.12.10, PyTorch 2.13.0+cu130 CPU, Pillow 13.0.0 · `2026-12-30T20:33:50Z`
- `jackgumpe/eledgercare` · `research/wp-0130-reader` · `/home/eledgercare/dev/eledgercare-worktrees/w130-reader`
- Base `b18b198a9146cef05128daa92620e06dc8ae0669`
- Deliverable `245db34089ffb63e618f4a10c16e403a9cfbb00f`
- Previous [WP-0128 /004](https://github.com/jackgumpe/eledgercare/blob/3c3ed40c6176dcdf8a64bba847747b804cd3ba3b/docs/agent-reports/eld-rd-carbon/WP-0128/004_2026-12-30_research_eld-rd-carbon.md) · Related [WP-0128 /003](https://github.com/jackgumpe/eledgercare/blob/0306dda2534b03839411252dbc5a0fb622b315a2/docs/agent-reports/eld-coordinator/WP-0128/003_2026-12-30_design_eld-coordinator.md) and [WP-0129 /001](https://github.com/jackgumpe/eledgercare/blob/5b30e6bad4c89722775e2d1c1db9e0b9fbe34b76/docs/agent-reports/eld-coordinator/WP-0129/001_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · Next owners `eld-coordinator` /003 for integration, `eld-owner-probe` /001 for source review and `eld-math-reviewer` /002 for reconstruction

## Summary

The 87,088-parameter CPU reader passed eight synthetic tests. Exact CTC checks, finite gradients and unchanged model state support exercising the interface. I authored this implementation and the earlier CTC capacity analysis. These are author checks. No fitting or recognition result.

## Objective and acceptance criteria

Use only crop geometry for resize, enforce width at most 4,096, emit one 96-class frame per four columns and preserve printable spaces and repeated symbols. Reject unsupported inputs and impossible alignments. Demonstrate real batch loss and derivatives without optimizer steps.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0130/reader130.py` | `LineReader`, `prepare`, `encode`, `minimum`, `decode` and `loss` |
| Added | `docs/research/WP-0130/reader130_test.py` | Eight synthetic CPU tests |
| Added | `docs/research/WP-0130/reader.md` | Frame and path counts, exact examples, resources and failure cases |

Only this reserved report follows in the metadata commit. No persistent external effects.

## Decisions and rationale

Height scaling rounds real width upward before adding at most three white columns. Ink is float32, black 1 and white 0. Four visual convolutions preserve a time axis. Two residual blocks have finite context. Normalization starts in evaluation mode. Printable characters map to IDs 1 through 95, with blank 0. The loss takes per-strip frame counts, applies log-softmax and computes the mean target-normalized CTC cost. Unsupported and nonfinite cases raise errors. Decoder collapse removes blanks only after merging adjacent repeats.

## Verification

At the deliverable above, `git rev-parse HEAD` confirmed the pin, `git status --short --branch` was clean before and after checks, `git diff --check b18b198a9146cef05128daa92620e06dc8ae0669 HEAD` passed, and `git diff --name-status b18b198a9146cef05128daa92620e06dc8ae0669 HEAD` matched the three additions.

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0130/reader130_test.py
```

All eight tests passed. Widths 4 through 4,096 at tested boundaries produced the expected logits. Impossible AA in two frames was rejected. The positive AA and A batch matched the analytically enumerated objective and its excluded tail had zero gradient. Gradients were finite throughout, with nonzero first and last derivatives. Every parameter and normalization buffer retained its original value.

An additional check enumerated the seven paths for AAB in five frames. Absolute loss difference was `1.7763568394002505e-15`. On a solid black test strip, appending 64 white columns changed the original logits by up to `0.01843581534922123` even after discarding the additional output frames.

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B - <<'PY'
import runpy, torch
from itertools import product
from math import log
r=runpy.run_path("docs/research/WP-0130/reader130.py")
torch.default_generator.manual_seed(130)
net=r["LineReader"]()
with torch.no_grad():
    x=torch.ones(1,1,32,64)
    original=net(x)
    padded=net(torch.nn.functional.pad(x,(0,64)))[:16]
    print("same 16 valid frames, right padding, maximum absolute logit delta", (original-padded).abs().max().item())
    z=torch.randn(5,1,96,dtype=torch.float64)
    p=z.softmax(2)[:,0]
    paths=[a for a in product((0,34,35),repeat=5) if r["decode"](a)=="AAB"]
    exact=-log(sum(float(p[range(5),a].prod()) for a in paths))/3
    actual=float(r["loss"](z,["AAB"],[5]))
    print("AAB paths",len(paths),"absolute loss difference",abs(exact-actual))
    assert len(paths)==7 and abs(exact-actual)<1e-12
PY
```

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/b18b198a9146cef05128daa92620e06dc8ae0669...245db34089ffb63e618f4a10c16e403a9cfbb00f), [module](../../../research/WP-0130/reader130.py), [tests](../../../research/WP-0130/reader130_test.py) and [derivations](../../../research/WP-0130/reader.md). In particular verify real crop dimensions, exact-width grouping and denominator treatment of rejected lines.

## Risks, disagreements, and unfinished work

Use exact-width groups when comparing readers. Input lengths mask CTC tail logits but leave the effects of padding inside the convolutions. The finite support cannot resolve arbitrary dependencies. No GPU, pretrained weights, training, optimizer, installation or external data was used. Whole-register rendering, geometry controls and integration belong to the chair. Accuracy and speed remain unmeasured.

## Handoff

Chair to integrate the pinned files unchanged and route the combined freeze to the independent reviewers. Remote publication confirmation pending. No fitting is released by these findings.
