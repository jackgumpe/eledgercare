# WP-0108 / 001 · A one-warp gate with a checked FP32 addition order

- Report path `docs/agent-reports/eld-rd-carbon/WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/d51c70ee175d655f7e16c2907d323e2e17914294/INDEX.md#L2690) · [Assignment](../../../coordination/WP-0108/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. No separate provider model or applied effort attestation was exposed.
- Local Bash · WP-0066 CPython 3.12.10 · Torch 2.13.0+cu130 on CPU · Triton 3.7.1 · `2026-12-28T16:12:01Z`
- `jackgumpe/eledgercare` · branch `research/wp-0108-gate` · `/home/eledgercare/dev/eledgercare-worktrees/w108-team`
- Base `d51c70ee175d655f7e16c2907d323e2e17914294` over common parent `1d5a0b9a58347c2b53f503a7ea9aa21271d30a09`
- Deliverable `7c5614f29ba83339e3bb7bae7a249fb058ef7f63`
- Previous [WP-0107 /001](../WP-0107/001_2026-12-28_implementation_eld-rd-carbon.md) at `7b732f26186bc1571837a21b807e6cfd20062c6c`. Related [WP-0107 /006](../../eld-coordinator/WP-0107/006_2026-12-28_verification_eld-coordinator.md) at `54d3e1ea924a3cb18a81adb8bbe5a52bbc18a6a1`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

The offline sm_120 assembly implements the requested order. All four CPU checks passed. The trace checker rejected eleven changes to the assembly. Native equality on device remains open. This is author verification. I also authored the earlier WP-0105 reference and gather, WP-0106 transport design and WP-0107 transfer controls.

## Objective and acceptance criteria

Replace the packed gate alone. Use the same specialization for one and two physical rows with explicit FP32 products, stripe folds, descending half merges and one BF16 conversion. Preserve alignment, bounds, original slot ownership and graph-compatible launches. Inspect the actual emitted PTX offline. The chair retains device tests, original route rejection, stage comparisons and clocks.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0108/gate108.py` | `gate`, `launch`, `compile_offline`, `inspect_ptx` |
| Added | `docs/research/WP-0108/gate108_test.py` | Buffer, address, numerical and assembly checks |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0108/team` | Private caches, exploratory lowering and offline PTX and cubins, about 1 MiB retained |

## Decisions and rationale

The [previous study](../../../research/WP-0107/findings.md) predicts an increasing left fold in each of 32 stripes. For row r, slot j and output n, warp (n, q) owns q = 6r + j. Clamp the original signed 64-bit ID to 0…63 before narrowing to expert e. Lane s loads columns k = s + 32t for t from 0 through 39. Division by 32 recovers both indices uniquely. The packed index (896e + n)1280 + k stays below 73,400,320. The two launch grids have 5,376 and 10,752 warps.

Each lane multiplies in FP32 with round-to-nearest and adds each later term to the running FP32 value in order. At each distance d = 16, 8, 4, 2, 1, a lane below d adds its partner at s XOR d = s + d. Thus the first d lanes hold the next half-sized vector. Lane zero alone stores the final BF16 conversion. With terms +2²⁶, −2²⁶ and 1 at columns 0, 16 and 1, respectively, the large pair meets first and the result is one. Merging distance one first loses the unit.

Keep all four buffers 16-byte aligned, contiguous and nonoverlapping. A 32-word guard before an output view preserves alignment. Stable capture addresses and same-stream ordering remain caller obligations. Repeated or invalid IDs still write distinct slots. Reject the original route before consuming such a result.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial branch, HEAD and reservation | Base checkout | Clean and matched dispatch | Header |
| Frozen diff and environment | Deliverable | Two source additions, no whitespace errors, CUDA uninitialized | Commands below |
| Buffer, address and fold tests | Same, CPU | Guarded views passed. Misalignment, aliasing and malformed buffers rejected. Signed bounds, row quotient, slot coverage, two cancellations, four signed halfway cases and thirteen seeded rows passed. | `test_buffers`, `test_address_limits`, `test_cpu_fold` |
| Offline compile and arithmetic inspection | Same, explicit sm_120 | Cubin assembled without loading a module. PTX passed. All eleven mutations failed inspection, including changed register inputs and a repeated offset with preserved operation counts. | `test_offline_arithmetic`, `_check_trace` |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0108/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TRITON_HOME="$private/triton" TRITON_CACHE_DIR="$private/triton/cache" TORCHINDUCTOR_CACHE_DIR="$private/inductor" CUDA_CACHE_PATH="$private/cuda" TORCH_HOME="$private/torch" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$TORCH_HOME"
git rev-parse HEAD
git diff --check d51c70ee175d655f7e16c2907d323e2e17914294 HEAD
git diff --name-status d51c70ee175d655f7e16c2907d323e2e17914294 HEAD
"$py" -I -B -c 'import sys, torch, triton; print(sys.version, torch.__version__, triton.__version__,torch.cuda.is_initialized())'
"$py" -I -B docs/research/WP-0108/gate108_test.py
p=$(find "$TRITON_CACHE_DIR" -name _gate.ptx -print -quit)
sed '/^}/q' "$p" | grep -E 'reqntid|global.b64|\.s64 |cvt.u32.u64|\.f32|shfl|st.global' | sed -n '1,13p;199,$p'
grep -E 'shfl|cvt.rn|st.global' "$p"
sha256sum "$p" "${p%.ptx}.cubin"
```

The compiled trace uses signed max and min before narrowing. Loads advance by 64 bytes per stripe step. Per lane the checker followed 40 products, 39 fold additions, five full-mask shuffles each followed by one addition, one nearest-even BF16 conversion and the lane-zero store predicate. Observed PTX SHA256 `54c1352ac3a230cd4f554703c40fe23578affca0c8937842e5db8a421ecd87d0` and cubin SHA256 `4909e756e7d1c5f9ecf42462e6b966c458d114f475c721a964dc015556bccb77`. Embedded debug paths may affect digests across checkouts.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/d51c70ee175d655f7e16c2907d323e2e17914294...7c5614f29ba83339e3bb7bae7a249fb058ef7f63), [kernel and strict trace](../../../research/WP-0108/gate108.py), [negative checks](../../../research/WP-0108/gate108_test.py) and [prior controls](../../../research/WP-0107/transport107.py).

## Risks, disagreements, and unfinished work

Triton's CPU interpreter lacks inline assembly. The CPU fold models the checked PTX independently. The checker deliberately rejects unexpected compiler lowerings even if potentially equivalent. Device machine instructions, exceptional values, native projection behavior, capture and speed remain unverified. No CUDA context, GPU, model, timing, installation or push.

## Handoff

Reviewer /004 should run the same checks against the integrated source. For each live width the chair should pass the returned kernel's `asm["ptx"]` into `inspect_ptx` outside capture. Hold any unexplained failure before timing. Remote publication and verification remain with the chair.
