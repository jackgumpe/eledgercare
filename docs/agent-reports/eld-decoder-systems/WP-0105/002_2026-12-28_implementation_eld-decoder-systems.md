# WP-0105 / 002 · Six or twelve device-selected expert slots

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0105/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Sequence** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/6f88915c7f76997014fe562efaa991ce95303530/INDEX.md#L2649) and [assignment](../../../coordination/WP-0105/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Chair requested `gpt-6.3-astra` at `xhigh`. Codex and the session ID were exposed. Actual backend and applied effort were not independently exposed.
- **Environment** Linux shell, WP-0066 Python 3.12.10, PyTorch 2.13.0+cu130 and Triton 3.7.1
- **Publisher** Local commits by author. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T07:22:30Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0105-slot` in `/home/eledgercare/dev/eledgercare-worktrees/w105-systems`
- **Base** `6f88915c7f76997014fe562efaa991ce95303530`
- **Deliverable** `e9acb0e17fc594c70431a7eb26fd310b0556b083`
- **Previous report** None by this author in WP-0105
- **Related** [WP-0104 /002](https://github.com/jackgumpe/eledgercare/blob/76f0c5c0dd9f0c3776eb2fd1771da785951f8682/docs/agent-reports/eld-decoder-systems/WP-0104/002_2026-12-28_research_eld-decoder-systems.md), my design
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The fixed-slot kernel compiled offline for both projection shapes. Synthetic CPU checks exercised the same grid and kernel. This is author verification. GPU exactness, graph replay and performance remain open.

## Objective and acceptance criteria

Select weights on the device for each projection, retain original slot order and separate BF16 boundaries, bound indexing for all int64 IDs and fail explicitly outside the supported path. Test both row counts offline without initializing CUDA.

## Change inventory

| Action | Exact path | Change |
| --- | --- | --- |
| Added | [slot.py](../../../research/WP-0105/slot.py) | `project`, metadata guards, `_linear` and `_matvec` |
| Added | [slot_test.py](../../../research/WP-0105/slot_test.py) | `SlotTests` for offline compilation, metadata and interpreted grids |
| Created locally | `~/eLedgerCare-Speed/WP-0105/systems` | Private temporary and compiler cache directories, retained locally |

The later report commit adds only the report path above.

## Decisions and rationale

For zero-based row `r` and original position `j` in 0..5, slot `s = 6r + j` owns one output vector. Gate and up read input row `s // 6`. Down reads product vector `s`. Two rows sharing an expert still use separate accumulators. For example, slot 6 reads row 1 for gate and product 6 for down, even if its expert also occurs in slot 5.

Each program writes 16 different outputs for one slot. With output width `N` and input width `K`, the grid spans `N / 16` blocks by six or twelve slots. Each output accumulates products in 128 FP32 lanes by input index modulo 128, then reduces the lanes once. Both 896 and 1280 divide evenly by 128 and 16. For expert `e` clamped to 0..63 before narrowing, output `n` and input `k`, bank offset `(e N + n) K + k` lies in 0..73,400,319 elements. Even invalid routes stay inside the bank. The chair must still reject invalid and duplicate routes before use.

Gate and up round to BF16 separately. Native SiLU and multiplication each produce a BF16 tensor before down. A different reduction order can change bytes. No fallback or host route copy is provided.

## Verification

First candidate `1a59348368552300753ef479356030710e401738` compiled and passed metadata checks. Its interpreter test failed at `tl.zeros` because JIT helpers had loaded before the interpreter switch. The deliverable changed only the test to set `TRITON_INTERPRET=1` in an isolated child before imports. I reran the following checks on the clean frozen deliverable.

```bash
set -euo pipefail
private="$HOME/eLedgerCare-Speed/WP-0105/systems"
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$private"/{tmp,triton,torch,xdg,cuda}
export CUDA_VISIBLE_DEVICES='' TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/xdg" TRITON_CACHE_DIR="$private/triton" TRITON_HOME="$private" TORCH_HOME="$private/torch" TORCHINDUCTOR_CACHE_DIR="$private/torch/inductor" CUDA_CACHE_PATH="$private/cuda" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$venv/bin/python" -I -B docs/research/WP-0105/slot_test.py
git diff --check 6f88915c7f76997014fe562efaa991ce95303530 e9acb0e17fc594c70431a7eb26fd310b0556b083
git status --short --branch
find "$private/triton" -name '*.ptx' -exec grep -hE 'target sm_|ld.global.*(u64|b64)|max.s64|min.s64' {} +
```

All three tests passed in 73.261 s. The child passed its one interpreter check in 68.881 s. CUDA initialization flags stayed false. Whitespace and status checks were clean.

- Both shapes produced offline binaries with and without assumed pointer alignment. All four cached PTX files targeted `sm_120a` and showed `ld.global.b64`, `max.s64` with zero and `min.s64` with 63. No kernel module was loaded.
- Twelve interpreted grids covered one and two rows, both input layouts and three contents per ID buffer. They used unsorted IDs, reversed sharing, a rotated order, repeated IDs, signed 64-bit extremes, −1, 64 and 2³². All 117,504 BF16 elements matched the bytes of ordinary CPU-indexed dot products after clamping. Synthetic weights marked the first, 129th and final input positions. Integral sums made the address comparison exact.
- Metadata tests exercised both row counts and rejected malformed shapes, types, devices and strides, plus attempted projection on a non-CUDA device.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/6f88915c7f76997014fe562efaa991ce95303530...e9acb0e17fc594c70431a7eb26fd310b0556b083), especially the ID load and signed clamp in `_matvec`, the two input layouts in `_linear` and `check_grid`, and the boundaries in `project`.

## Risks, disagreements, and unfinished work

No checkpoint access, model execution, GPU launch, graph capture or timing study. The CPU interpreter checked projection indexing only. It cannot establish native activation equivalence, device numerics or fresh routing under replay. No disagreement arose.

## Handoff

`eld-owner-probe` /004 should inspect the integrated source, reproduce the offline checks and verify the chair’s route rejection and comparison guards. Only after separate release can the chair compare all five tensors against the singleton reference on changing device routes. A single byte mismatch defeats exactness for that case. Keep failures visible and separate from speed results.
