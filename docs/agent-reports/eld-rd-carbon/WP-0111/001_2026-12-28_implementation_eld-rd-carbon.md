# WP-0111 / 001 · Keep eleven expert banks alive through their final replay

- Report path `docs/agent-reports/eld-rd-carbon/WP-0111/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/47ea1cb6c4e6d14bb435fa328260aac2dd839118/INDEX.md#L2730) · [Assignment](../../../coordination/WP-0111/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. No separate provider model or applied effort attestation was exposed.
- Local Bash · WP-0066 CPython 3.12.10 · Torch 2.13.0+cu130 on CPU · Triton 3.7.1 · `2026-12-28T19:47:02Z`
- `jackgumpe/eledgercare` · branch `research/wp-0111-resident` · `/home/eledgercare/dev/eledgercare-worktrees/w111-team`
- Base `47ea1cb6c4e6d14bb435fa328260aac2dd839118` over common parent `9e4c9b8fe0a2d14eb04a5846a6f4838333f37f08`
- Deliverable `75d9411807c9dd7a055d87c82b2e87b842aa2997`
- Previous [WP-0110 /001](../WP-0110/001_2026-12-28_implementation_eld-rd-carbon.md) at `ad3c3beca56cb039c7f5efa7f916065f06b0f60b`. Related [WP-0110 /006](../../eld-coordinator/WP-0110/006_2026-12-28_verification_eld-coordinator.md) at `b9b26fbfbc9c0af66c486aae659fa0057e2ab41e`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

Six CPU tests passed for repeated bindings, guarded replay, byte checks and cleanup, including partial construction. This is author verification. I previously wrote the gather, transport, gate, up and down components used in these studies. All-layer device residence and numerical equality remain untested here.

## Objective and acceptance criteria

Keep one packed bank per routed layer and one guarded graph per layer and width. Validate the original bytes, use the existing complete projection and preserve native prefill. Bind only the eleven instances for each window. Count completed calls, restore original methods and release graphs before their banks. Keep JSON-ready measurements after exit.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0111/banks111.py` | `resident_set`, bank checks, graph lifetimes, `bind`, `counts`, memory snapshots |
| Added | `docs/research/WP-0111/banks111_test.py` | CPU graph substitutes, recovery, references and counters |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0111/001_2026-12-28_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0111/team` | Private temporary and cache directories |

## Decisions and rationale

The 33 stacked tensors hold 11 × 3 × 64 = 2,112 BF16 matrices, or 4,844,421,120 bytes at 896 × 1,280 words per matrix. All comparisons use signed 16-bit views of one expert at a time. Changing negative zero to positive zero fails this check even though numerical equality would pass.

The capture stream waits for the caller. It builds all stacks, then all graphs using distinct in-range seed IDs within each row. Creating ordinary tensors under no-grad permits later writes to the graph inputs in either no-grad or inference mode. The caller waits for the capture stream before consumption. Widths (1, 2) give 22 graphs for qualification. Width (1,) gives eleven per document. Keep all data on the serial caller stream during use.

Each window installs eleven instance attributes. Restoration removes the added attributes or restores the exact earlier instance override. A binding token prevents a borrowed callable from reaching another window's graph. A native 827-token prompt passes through. Only one-row BF16 inputs with signed int64 IDs and FP32 weights can reach decode. The existing replay checks device and argument metadata, executes the original route guards, then returns a clone. A failure contributes no successful call. Two windows with one prefill and three successful decodes per layer per window yield eleven 2s for prompt and eleven 6s for decode.

On exit the set invalidates bindings, fences device work, resets graph handles, drops their static tensors, clears the bank dictionaries and releases references to the model layers. The nested cleanup stacks also run after partial setup or consumer errors. The caller must drop separately retained tensor aliases. Borrowed replay handles expire at exit.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial status, branch and reservation | Base checkout | Clean and matched assignment | Header |
| Frozen diff and environment | Deliverable | Two added files. No whitespace errors. CUDA uninitialized. | Commands below |
| Six lifecycle tests | Same, CPU | Passed. Both widths, 22 graphs, mode transitions, retained outputs, repeated binding, original override restoration and counts matched. Rejected aliases of layer instances, invalid routes, wrong metadata, stale calls, foreign streams and signed-zero corruption. | `BankTests` |
| Cleanup and repeated suite | Same, CPU | Capture failure after seven graphs, failed and unfinished windows all cleaned up. Weak references cleared. All six tests also passed without explicit garbage collection. | Commands below |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0111/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TRITON_HOME="$private/triton" TRITON_CACHE_DIR="$private/triton/cache" TORCHINDUCTOR_CACHE_DIR="$private/inductor" CUDA_CACHE_PATH="$private/cuda" TORCH_HOME="$private/torch" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$TORCH_HOME"
git rev-parse HEAD
git diff --check 47ea1cb6c4e6d14bb435fa328260aac2dd839118 HEAD
git diff --name-status 47ea1cb6c4e6d14bb435fa328260aac2dd839118 HEAD
"$py" -I -B -c 'import sys, torch, triton; print(sys.version, torch.__version__, triton.__version__, torch.cuda.is_initialized())'
"$py" -I -B docs/research/WP-0111/banks111_test.py
"$py" -I -B - <<'PY'
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path("docs/research/WP-0111").resolve()))
import banks111_test as t
suite = unittest.defaultTestLoader.loadTestsFromTestCase(t.BankTests)
with patch.object(t.gc, "collect", new=lambda: 0):
    result = unittest.TextTestRunner(verbosity=1).run(suite)
assert result.wasSuccessful() and result.testsRun == 6
PY
```

The CPU harness uses miniature 2 × 3 matrices, synthetic stream and memory operations, and the unchanged `Replay.run` on substitute graph objects. The test confirms that graph reset precedes bank release. It cannot establish physical allocation or synchronization on CUDA.

## Review map

Read the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/47ea1cb6c4e6d14bb435fa328260aac2dd839118...75d9411807c9dd7a055d87c82b2e87b842aa2997), [owner](../../../research/WP-0111/banks111.py) and [tests](../../../research/WP-0111/banks111_test.py). Verify [original unpack and stack](../../../research/WP-0107/experiment107.py), [guarded Replay](../../../research/WP-0105/challenge105.py), [complete](../../../research/WP-0110/experiment110.py) and [the instance call site](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L751).

## Risks, disagreements, and unfinished work

No GPU, model access, generation, timing, installation or push. The simultaneous allocation may exceed device headroom. The set records synchronized snapshots at before, packed, ready, last and after with allocated, reserved, peak_allocated, peak_reserved, free and total bytes. Peak counters inherit the caller's reset policy. Cached reservation can remain after live tensors are released. Pack and capture nanoseconds include their completion snapshots.

## Handoff

Review /004 should inspect the integrated caller, stream ordering, context scopes and counters. The chair retains unchanged publication, remote verification, device release and the qualification decision before any custom result enters generation.
