# WP-0107 / 001 · Two ways to move expert weights into native singleton projections

- Report path `docs/agent-reports/eld-rd-carbon/WP-0107/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/9f267ff1a7008d49f8c89f40394423a0d47ba5ae/INDEX.md#L2676) · [Assignment](../../../coordination/WP-0107/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. No separate attestation of the actual provider model or applied effort was exposed.
- Local Bash · WP-0066 CPython 3.12.10 · Torch 2.13.0+cu130 on CPU · Triton 3.7.1 · `2026-12-28T09:53:24Z`
- `jackgumpe/eledgercare` · branch `research/wp-0107-transport` · `/home/eledgercare/dev/eledgercare-worktrees/w107-team`
- Base `9f267ff1a7008d49f8c89f40394423a0d47ba5ae` over common parent `c04e5797ffba76e8633a3ebe2a02d1bcef973315`
- Deliverable `dc5f50d632786f4fd178837756ee178dc868efec`
- Previous [WP-0106 /001](../WP-0106/001_2026-12-28_research_eld-rd-carbon.md) at `88a4d39d6203f39dd2b3d92e2e133f608f1e5f11`. Related [WP-0106 /007](../../eld-coordinator/WP-0106/007_2026-12-28_verification_eld-coordinator.md) at `617c1901484b2c7e398723e308aeeebe012e8b41`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

Packed and direct copies feed the same native singleton projections. Both passed CPU interpreter word checks across all 64 expert IDs and all five returned stages at both widths. Six offline specializations assembled for sm_120. This is author verification. I proposed the transport comparison and wrote the WP-0105 gather and host reference.

## Objective and acceptance criteria

Move each selected BF16 matrix into its original slot with fixed launches and no host route read. Offer copy-only controls using the same kernels. Bound signed IDs defensively, preserve the five native projection stages and test word identity offline. The chair owns route rejection, two final stages, capture, guards and measurement.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0107/transport107.py` | `copy_packed`, `copy_direct`, `packed`, `direct` |
| Added | `docs/research/WP-0107/transport107_test.py` | CPU interpreter, negative checks, offline assembly |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0107/001_2026-12-28_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0107/team` | Private temporary and cache directories, compiled artifacts retained |

## Decisions and rationale

For R rows and zero-based slot j in row r, flat destination q = 6r + j. Each matrix has 896 × 1,280 = 1,146,880 words in either orientation. Each of 140 programs per slot covers 8,192 consecutive words. Packed addresses stay within 64 matrices and fit signed int32. Direct group floor(e/8) selects argument e mod 8 for clamped ID e, so e = 63 reaches group 7 argument 7. Duplicate IDs can only write disjoint destinations. These properties require stable IDs and live immutable inputs throughout all launches. Reject invalid original values even if clamped output looks correct.

| Schedule per R-row forward | Copy launches | Programs | Programs copying weights | Singleton linear calls |
| --- | ---: | ---: | ---: | ---: |
| Packed | 3 | 2,520R | 2,520R | 18R |
| Direct | 24 | 20,160R | 2,520R | 18R |

Direct trades the 420 MiB bank for extra launches and ID loads. Both write 41,287,680R payload bytes over three projections. The selected tensor for one projection is 13.125R MiB. Each allocation is fresh and consumed on the same stream. Actual peak memory, traffic and speed remain unmeasured. Direct tensor arguments are integer views of the original BF16 matrices. Metadata checks reject noncontiguous storage, lazy negative views and staging overlap without reading device data.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial status, HEAD, branch and reservation | Base checkout | Clean and matched dispatch | Header |
| Frozen diff and environment below | Deliverable | Two added source files, no whitespace errors, CUDA uninitialized | Inventory |
| Interpreter subprocess | Deliverable, CPU, inference mode | Passed in 63.864 s. Every word matched after complement poisoning on six valid two-row routes and a hostile route, with the same ID and output buffers. Guard words remained intact. Both public projections matched the host reference on singleton and reversed shared-expert pair. | `check_copies`, `check_projections` |
| Offline compilation | Deliverable, explicit sm_120 target | Six cubins emitted without loading a module. Both top-level tests passed in 67.281 s. | `test_offline_compile` and PTX inspection below |

The raw test includes all 65,536 int16 patterns, mixed alignment, repeated IDs, both signed int64 limits and values that would alias valid IDs after premature narrowing. Invalid shapes, strides, dtype, negative views and weight overlap were rejected. Tests cover contiguous CPU storage and synthetic data only.

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0107/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TRITON_HOME="$private/triton" TRITON_CACHE_DIR="$private/triton/cache" TORCHINDUCTOR_CACHE_DIR="$private/inductor" CUDA_CACHE_PATH="$private/cuda" TORCH_HOME="$private/torch" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$TORCH_HOME"
git rev-parse HEAD
git diff --check 9f267ff1a7008d49f8c89f40394423a0d47ba5ae HEAD
git diff --name-status 9f267ff1a7008d49f8c89f40394423a0d47ba5ae HEAD
"$py" -I -B -c 'import sys, torch, triton; print(sys.version, torch.__version__, triton.__version__,torch.cuda.is_initialized())'
"$py" -I -B docs/research/WP-0107/transport107_test.py
```

I also inspected the generated direct-copy PTX in the same private environment.

```bash
for p in "$TRITON_CACHE_DIR"/*/_direct_copy.ptx; do
    grep -E 'ld.global|bra|selp|st.global' "$p" | head -17
done
```

Triton IR contained two load sites and one store site for each specialization. In the three direct PTX listings the 64-bit ID load preceded a branch and seven 64-bit pointer selects before the first payload load. Static global load/store instruction counts for no alignment, all pointers 16-byte aligned and alternating alignment attributes were 33/32, 5/4, 5/4 for packed and 33/32, 5/4, 33/32 for direct. The aligned direct case emitted four vector payload loads per thread. Even one differently aligned original may change code generation. These are PTX observations, with no claim about final instruction scheduling or traffic.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/9f267ff1a7008d49f8c89f40394423a0d47ba5ae...dc5f50d632786f4fd178837756ee178dc868efec), especially [kernel ownership and staging](../../../research/WP-0107/transport107.py), [poison and alignment checks](../../../research/WP-0107/transport107_test.py), [original arithmetic](../../../research/WP-0105/resident.py) and [seven-stage contract](../../../coordination/WP-0105/plan.md).

## Risks, disagreements, and unfinished work

No CUDA initialization, model access, GPU execution, timing or graph capture. Tests compare CPU projections on synthetic weights. Live numerical equality, allocator reuse, hidden copies and launch costs require independent checks. Measure direct peak without a retained reference bank. Keep source matrices, IDs and caller-owned outputs alive through replay and fence before acceptance. Rebuild graphs on any storage replacement.

## Handoff

Review /004 should rerun the CPU checks on the integrated revision and inspect stream ordering, original route validation, poison refills and all seven stage comparisons before any live release. Only the chair can publish these local commits unchanged, verify remote objects and bind a subsequent experiment.
