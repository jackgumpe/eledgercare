# WP-0105 / 001 · Device-indexed expert weights at the original input width

- Report path `docs/agent-reports/eld-rd-carbon/WP-0105/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/6f88915c7f76997014fe562efaa991ce95303530/INDEX.md#L2648) · [Assignment](../../../coordination/WP-0105/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. No separate provider model or applied effort attestation was exposed.
- Local Bash · Git 2.43.0 · isolated CPython 3.12.10 · CPU tensors in Torch 2.13.0+cu130 · `2026-12-28T07:21:16Z`
- `jackgumpe/eledgercare` · branch `research/wp-0105-resident` · `/home/eledgercare/dev/eledgercare-worktrees/w105-team`
- Base `6f88915c7f76997014fe562efaa991ce95303530` over common parent `c6d8ef247b412d50704d35e0c134404a88adccd1`
- Deliverable `5a75f686266f9af72d49221892c97c3aae9d7496`
- Previous [WP-0104 /001](../WP-0104/001_2026-12-28_research_eld-rd-carbon.md) at `f23fc9ef4c1c51fda4bcaed417321363cb342721`. Related [WP-0104 /002](../../eld-decoder-systems/WP-0104/002_2026-12-28_research_eld-decoder-systems.md) at base.
- Status ready-for-review · Next owner `eld-owner-probe` · Publisher `eld-coordinator` for unchanged commits, remote confirmation pending

## Summary

The fixed schedule gathers weights using device indices while all linear calls keep one input row. Five CPU tests passed. Two different routes of each size produced identical sequences of observed CPU tensor operations and matched the host-selected reference at all five BF16 stages. GPU dispatch, capture and performance remain untested. This is author verification.

## Objective and acceptance criteria

Implement the assigned projection tuple for one or two rows, six distinct slots each. The schedule must have no route-dependent host loop or host tensor-value read. Supply a separate host-selected reference, validate metadata and challenge dynamic changes, reversed sharing, bounds and byte identity on synthetic CPU tensors.

## Change inventory

| Action | Path or resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0105/resident.py` | Metadata checks, selected weights, projections, host reference |
| Added in deliverable | `docs/research/WP-0105/resident_test.py` | Five synthetic CPU tests |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0105/001_2026-12-28_implementation_eld-rd-carbon.md` | Verification and limits |
| Created private directories | `~/eLedgerCare-Speed/WP-0105/team/{tmp,cache,torch,triton,inductor,pycache,cuda}` | Per-process cache and temporary paths retained in assigned scratch |

Local commits only. No installation, model or checkpoint access, CUDA initialization, graph capture, network operation, shared edit or push.

## Decisions and rationale

For R rows let r be the zero-based row, s the slot from 0 to 5 and i = 6r + s. Flattening the contiguous IDs places expert e = ids[r,s] at i. For each projection, index_select places matrix e at i. The input tuple repeats x[r] six times. Slot i therefore evaluates expert e on the intended input. Separate SiLU and multiplication use that same slot, as does the down projection. Concatenating in increasing i and reshaping gives the original slot order. This proof requires valid IDs, the same expert bank throughout the call and ordinary deterministic rowwise arithmetic. It establishes addressing. Numerical equality on the actual target needs a device test.

For example expert 61 at (0,0) and (1,5) occupies flat indices 0 and 11. A signed unit input pair in the fixture produces down values 1.4609375 and 0.5390625 at those slots. Reusing the first result for both would fail. The reference reads IDs once on the host, visits each row's experts by increasing ID and restores its slots. Keep it outside capture.

Each dense BF16 gather selects 6R × 896 × 1280 × 2 bytes. That is 13.125 MiB at R = 1 or 26.25 MiB at R = 2. The three projections together materialize 39.375 or 78.75 MiB per call. The helper returns only the projected outputs, allowing the previous matrix storage to be reused in stream order under no-grad execution. Actual device peak, allocator pools, bandwidth and graph retention remain unknown. Measure reservations separately because one selection cannot bound the allocator pool.

## Verification

Inspected the [native projections](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L503-L519), [expert order and reduction](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L824) and [previous scheduling comparison](../../../research/WP-0104/device.md). The following commands ran at the deliverable in the assigned worktree. A reviewer should use their own private scratch.

```bash
export CUDA_VISIBLE_DEVICES=''
set -eo pipefail
private="$HOME/eLedgerCare-Speed/WP-0105/team"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TORCH_HOME="$private/torch" TRITON_CACHE_DIR="$private/triton" TORCHINDUCTOR_CACHE_DIR="$private/inductor" PYTHONPYCACHEPREFIX="$private/pycache" CUDA_CACHE_PATH="$private/cuda"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TORCH_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$PYTHONPYCACHEPREFIX" "$CUDA_CACHE_PATH"
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
git rev-parse HEAD
"$venv/bin/python" -I -B -c 'import os, sys, torch; print(sys.version, torch.__version__, repr(os.environ["CUDA_VISIBLE_DEVICES"]), torch.cuda.is_initialized())'
"$venv/bin/python" -I -B docs/research/WP-0105/resident_test.py
```

Only the two implementation files were added. The diff check passed. The interpreter printed 3.12.10, Torch 2.13.0+cu130, empty device visibility and false initialization. All five tests passed in 1.706 s. This duration includes CPU test work and has no bearing on decoder speed.

| Test | Result |
| --- | --- |
| Dynamic routes | All 64 experts, changed input and reused ID storage matched at all five stages. Earlier returned bytes remained intact. |
| Reversed full sharing | Both rows matched the reference and explicit expected values for expert 61. Removing row two preserved row one's bytes. |
| Static dispatch | Three gathers and 36 width-one matrix calls for two rows. Common Python host extraction methods were blocked. |
| Metadata | Both entry points rejected all 13 malformed shape, layout, dtype, device and bank examples. |
| Invalid routes | The host reference rejected both int64 extremes and a duplicate. The device schedule bounded accesses. The outer controller must reject these records. |

As an additional check I ran the following eager CPU observer under the same exports. It compares operation names and top-level tensor argument shapes and dtypes. It also checks for scalar extraction and verifies the returned bytes.

```bash
"$venv/bin/python" -I -B - <<'PY'
import sys
sys.path.insert(0, "docs/research/WP-0105")
from resident_test import ResidentTest, resident, torch
from torch.utils._python_dispatch import TorchDispatchMode
from collections import Counter

class Observe(TorchDispatchMode):
    def __init__(self):
        super().__init__()
        self.steps = []

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        metadata = tuple((a.shape, a.dtype) for a in args if torch.is_tensor(a))
        self.steps.append((str(func), metadata))
        assert func != torch.ops.aten._local_scalar_dense.default
        return func(*args, **(kwargs or {}))

ResidentTest.setUpClass()
try:
    for rows in (1, 2):
        initial = torch.arange(12).view(2, 6)[:rows]
        changed = torch.tensor([[63, 5, 50, 40, 3, 8], [8, 3, 40, 50, 5, 63]])[:rows]
        histories = []
        for ids in (initial, changed):
            with Observe() as observer:
                result = resident.project(ResidentTest.bank, ResidentTest.x[:rows], ids)
            expected = resident.reference(ResidentTest.bank, ResidentTest.x[:rows], ids)
            ResidentTest().check_stages(result, expected, rows)
            histories.append(observer.steps)
        assert histories[0] == histories[1]
        counts = Counter(name for name, _ in histories[0])
        print(rows, len(histories[0]), counts)
        assert counts["aten.index_select.default"] == 3
        assert counts["aten.mm.default"] == 18*rows
        assert counts["aten.silu.default"] == counts["aten.mul.Tensor"] == 6*rows
finally:
    ResidentTest.tearDownClass()
PY
```

For one row both routes yielded 88 observed operations, three index selections, 18 matrix multiplies, six SiLUs and six multiplies. For two rows both yielded 160 operations, three index selections, 36 matrix multiplies, twelve SiLUs and twelve multiplies. No local scalar extraction was observed. CPU operation counts cannot establish GPU kernel counts or rule out backend synchronization.

## Review map

[Exact diff](https://github.com/jackgumpe/eledgercare/compare/6f88915c7f76997014fe562efaa991ce95303530...5a75f686266f9af72d49221892c97c3aae9d7496) · [Gather and projection](../../../research/WP-0105/resident.py#L36-L64) · [Host diagnostic](../../../research/WP-0105/resident.py#L67-L89) · [CPU test suite](../../../research/WP-0105/resident_test.py).

## Risks, disagreements, and unfinished work

The device clamp bounds addresses and leaves the original IDs unchanged. The clamped copy alone cannot distinguish out-of-range inputs. The caller must validate the original IDs for both range and uniqueness and fence before consuming any results. Checks against already clamped IDs would be unsafe. Per-row uniqueness is unnecessary for memory safety but required by the gate contract. Keep source weights and input buffers alive on the assigned stream, exclude autocast, and validate changing routes and all stage bytes on the integrated path. A stale replay or changed byte blocks an exact claim. No performance or whole-model claim follows from these CPU results.

## Handoff

`eld-owner-probe` should review the exact integrated candidate, the distinction between host reference and captured schedule, and the caller's validity fence. The chair receives both commits for unchanged publication and remote verification. No live work is released by this report.
