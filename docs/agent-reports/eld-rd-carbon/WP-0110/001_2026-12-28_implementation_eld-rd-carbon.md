# WP-0110 / 001 · A checked down projection with a separate product per slot

- Report path `docs/agent-reports/eld-rd-carbon/WP-0110/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/b9ff093ece8f9535a89f081b002c1fc7584578db/INDEX.md#L2716) · [Assignment](../../../coordination/WP-0110/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. No separate backend model or applied effort attestation was exposed.
- Local Bash · WP-0066 CPython 3.12.10 · Torch 2.13.0+cu130 on CPU · Triton 3.7.1 · `2026-12-28T18:24:49Z`
- `jackgumpe/eledgercare` · branch `research/wp-0110-down` · `/home/eledgercare/dev/eledgercare-worktrees/w110-team`
- Base `b9ff093ece8f9535a89f081b002c1fc7584578db` over common parent `c0b2c048be3c3b73b7d9ecdd0cba7ea287753c24`
- Deliverable `bebc2881ffbc708925eadc359a98c7a9a9efdda2`
- Previous [WP-0109 /001](../WP-0109/001_2026-12-28_implementation_eld-rd-carbon.md) at `99eb2d42ffda42f493f04ed794547e2925ac3cbe`. Related [WP-0109 /006](../../eld-coordinator/WP-0109/006_2026-12-28_verification_eld-coordinator.md) at `8c852111339e9ba5349627a31258fd00b47cf2c6`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

One warp computes a down coordinate using the selected slot's own 896-word BF16 product. Five offline tests passed. Both original and normalized PTX passed the register trace. Seventeen altered programs failed inspection. Device equality and speed remain open. This is author verification. My prior work includes the host reference, gather, hybrid copies, gate kernel and up schedules.

## Objective and acceptance criteria

Implement `down(W,x,ids)` and `launch(W,x,ids,out)` for one or two physical rows, with a single specialization. Compile explicitly for sm_120 and verify the actual emitted address calculations, arithmetic order and final store. Keep the gate unchanged.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0110/down110.py` | Down kernel, metadata and launch checks, `compile_offline` and `inspect_ptx` |
| Added | `docs/research/WP-0110/down110_test.py` | Address and alias checks, repeated expert, CPU folds, offline compilation and mutations |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0110/001_2026-12-28_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0110/team` | Private caches, three-step compiler probe and offline artifacts, about 468 KiB retained |

## Decisions and rationale

The [gate](../../../research/WP-0108/gate108.py) shares one input across six slots. Down consumes a distinct product for every slot. For physical row r and original slot s let q = 6r + s. Warp (n,q) owns output offset 1,280q + n for n from 0 through 1,279. Its weight and product offsets at column k are (1,280e + n)896 + k and 896q + k respectively, with e clamped in signed int64 before narrowing. The weight offset stays below 73,400,320. Repeated IDs leave distinct products and outputs. In the CPU example expert 4 has coefficient 5 at column 895. Slots q = 2 and 9 supply 3 and −10, yielding 15 and −50. The old row-only addressing rule fails this example.

Lane j reads columns j + 32t for t from 0 through 27. Quotient and remainder assign every column once. Each lane folds 28 nearest-even FP32 products in increasing order with 27 FP32 additions. At distances d = 16, 8, 4, 2, 1, lower lanes j < d add their partner j XOR d = j + d. Induction leaves the successive half merges in lane zero. Only that lane stores, after one BF16 round. With terms +2²⁶, −2²⁶ and 1 at columns 863, 895 and 894, the large pair cancels in lane 31 before meeting the unit in lane 30. Merging the latter two terms first would lose the unit.

The launch checks metadata, 16-byte alignment and disjoint spans without reading device values. Both widths use the same four pointer types and one launch, with 7,680 or 15,360 warps. The caller owns stable addresses, stream ordering, original signed route validation, duplicate rejection and the validity fence.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Branch, status, HEAD, reservation | Base checkout | Clean and matched assignment | Header |
| Frozen diff and environment | Deliverable | Two files added. No whitespace errors. CUDA uninitialized. | Commands below |
| CPU tests | Same | Guarded aligned views passed. Misalignment, aliasing and malformed buffers rejected. Address limits, slot counterexample, cancellation, signed midpoint and seeded comparisons passed. | `test_buffers`, `test_address_limits`, `test_shared_expert_different_products`, `test_cpu_fold` |
| Offline compiler and instruction checks | Same, explicit sm_120 | Cubin assembled without loading a module. Both PTX forms passed. All 17 mutations rejected, including slot substitution, stride, arithmetic operand and store faults. | `test_offline_arithmetic`, repeated inspection below |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0110/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TRITON_HOME="$private/triton" TRITON_CACHE_DIR="$private/triton/cache" TORCHINDUCTOR_CACHE_DIR="$private/inductor" CUDA_CACHE_PATH="$private/cuda" TORCH_HOME="$private/torch" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$TORCH_HOME"
git rev-parse HEAD
git diff --check b9ff093ece8f9535a89f081b002c1fc7584578db HEAD
git diff --name-status b9ff093ece8f9535a89f081b002c1fc7584578db HEAD
"$py" -I -B -c 'import sys, torch, triton; print(sys.version, torch.__version__, triton.__version__,torch.cuda.is_initialized())'
"$py" -I -B docs/research/WP-0110/down110_test.py
"$py" -I -B - <<'PY'
from pathlib import Path
from hashlib import sha256
import sys
sys.path[:0] = [str(Path('docs/research', p).resolve()) for p in ('WP-0110', 'WP-0108')]
import torch, down110, emission108
code = down110.compile_offline()
ptx = emission108.instructions(code.asm['ptx'])
print(down110.inspect_ptx(ptx))
assert down110.inspect_ptx(ptx)['passed'] and not torch.cuda.is_initialized()
print('normalized', sha256(ptx.encode()).hexdigest())
print('cubin', sha256(code.asm['cubin']).hexdigest(), 'shared', code.metadata.shared)
for line in ptx.splitlines():
    if line.startswith(('mad.lo.', 'mul.lo.', 'min.s64', 'max.s64', 'shfl.', 'cvt.rn.bf16', '@%p')):
        print(line)
PY
```

The trace followed all load displacements and register dependencies, including multiplication of the same q by 896 for the input and 1,280 for the output. Each lane had 28 products, 32 additions including the five merges and one final conversion. Reported shared memory was zero. Normalized PTX SHA256 `0839608fd4d9756136fe20d89e828ed570428ffcfd1b929b1e9563faf61e48eb`. Local cubin SHA256 `4e3ac8a3b5645a366af21a45661ad80efd12a1f5cb56b43b3799b784e2fc5d20`. Debug paths may change raw artifact digests.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/b9ff093ece8f9535a89f081b002c1fc7584578db...bebc2881ffbc708925eadc359a98c7a9a9efdda2), [down and its trace](../../../research/WP-0110/down110.py), [tests](../../../research/WP-0110/down110_test.py) and [previous schedule](../../../research/WP-0109/projections109.py).

## Risks, disagreements, and unfinished work

Triton's CPU interpreter cannot execute inline PTX. The CPU checks model the inspected order independently. The strict trace rejects changed compiler lowerings even if potentially equivalent. No CUDA context, GPU, model, timing, installation or push. Device arithmetic, native agreement, graph replay and end-to-end performance remain untested by this author.

## Handoff

Reviewer /004 should inspect the integrated source and rerun these checks. The chair should inspect both live launch objects outside capture and compare the normalized PTX to the reviewed artifact before timing. Remote publication and verification remain with the chair.
