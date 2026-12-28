# WP-0109 / 001 · Use the frozen gate kernel for up alone and for both projections

- Report path `docs/agent-reports/eld-rd-carbon/WP-0109/001_2026-12-28_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/884cbfb762e964ea3fc8421e624cf98a1e590853/INDEX.md#L2703) · [Assignment](../../../coordination/WP-0109/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Neither the actual backend model nor applied effort was separately exposed.
- Local Bash · WP-0066 CPython 3.12.10 · Torch 2.13.0+cu130 on CPU · Triton 3.7.1 · `2026-12-28T17:21:30Z`
- `jackgumpe/eledgercare` · branch `research/wp-0109-projections` · `/home/eledgercare/dev/eledgercare-worktrees/w109-team`
- Base `884cbfb762e964ea3fc8421e624cf98a1e590853` over common parent `1cbc70f53609c76d4f98c988e8a194c13bdc648a`
- Deliverable `271adbe176de7532745448da1f288ae0980e022f`
- Previous [WP-0108 /001](../WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md) at `b782a4f69bb8f6376ea0b52a4ad1d6282a204076`. Related [WP-0108 /006](../../eld-coordinator/WP-0108/006_2026-12-28_verification_eld-coordinator.md) at `5f77413dcb932c8878492cb78e1685fb31113403`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

Both schedules passed CPU adapter tests on all five returned stages. This checks the weight choices, operation order, slot mapping and output ownership. Numerical transfer to live up weights remains open. This is author verification. My earlier work includes the WP-0105 host reference and gather, WP-0107 transport and WP-0108 kernel.

## Objective and acceptance criteria

Use one call to the frozen kernel on up or two separate calls on gate and up. Preserve the input and expert IDs, native singleton operations, BF16 boundaries, original order, shapes and packed down path. Test both schedules against independent calculations. Inspect capture safety without starting CUDA.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0109/projections109.py` | `up`, `both` and shared schedule |
| Added | `docs/research/WP-0109/projections109_test.py` | Recorded adapter calls and word comparisons |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0109/001_2026-12-28_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0109/team` | Private temporary and cache directories |

## Decisions and rationale

The kernel already accepts a contiguous 64 × 896 × 1,280 bank, which fits both input projections. Keep its [checked order](../WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md) and the [five native boundaries](../../../coordination/WP-0105/plan.md). For R physical rows the up-only schedule calls the kernel once, copies two selected banks and runs 12R singleton linear calls. The combined schedule calls it twice, copies down and runs 6R singleton linear calls. Both compute 6R separate SiLUs and 6R products. A smaller call count alone cannot establish speed.

In both schedules a split of the contiguous custom output yields row q = 6r + j for physical row r and original slot j. The native gate tuple enumerates exactly the same order. Multiplication therefore pairs the same row and slot, even when two rows share experts in reversed order. Each custom output is returned directly. Native stages concatenate after down.

I inspected the scheduling code and the reused launch paths. The only branch selects a fixed arm. Loop bounds use shapes, and no route value is read on the host. Captured storage must stay alive and unchanged on the owner stream, including both packed source banks, down and replay buffers. The caller must validate the original IDs and fence before use. The existing clamp only bounds addresses.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial status, branch, HEAD and reservation | Base checkout | Clean and matched dispatch | Header |
| Frozen diff, source comparisons and environment below | Deliverable | Two added files. No whitespace errors or changes to the invoked gate or transport sources. CUDA uninitialized. | Commands below |
| Dense changes | Same, CPU | Eight calls across both widths and arms matched the sorted host reference byte for byte. Reversed overlap and disjoint routes reused input and ID storage. Prior outputs remained intact. | `test_dense_replacements` |
| Independent two-term oracle | Same, CPU | Both schedules matched a direct calculation using tagged integer terms, distinct row scales and nonuniform output columns. | `test_two_term_oracle` |

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0109/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache" TRITON_HOME="$private/triton" TRITON_CACHE_DIR="$private/triton/cache" TORCHINDUCTOR_CACHE_DIR="$private/inductor" CUDA_CACHE_PATH="$private/cuda" TORCH_HOME="$private/torch" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR" "$CUDA_CACHE_PATH" "$TORCH_HOME"
git rev-parse HEAD
git diff --check 884cbfb762e964ea3fc8421e624cf98a1e590853 HEAD
git diff --name-status 884cbfb762e964ea3fc8421e624cf98a1e590853 HEAD
git diff --exit-code 7c5614f29ba83339e3bb7bae7a249fb058ef7f63 HEAD -- docs/research/WP-0108/gate108.py
git diff --exit-code dc5f50d632786f4fd178837756ee178dc868efec HEAD -- docs/research/WP-0107/transport107.py
"$py" -I -B -c 'import sys, torch, triton; print(sys.version, torch.__version__, triton.__version__,torch.cuda.is_initialized())'
"$py" -I -B docs/research/WP-0109/projections109_test.py
```

Both tests passed. Across ten calls the checks covered 16 physical rows × 6 slots × (4 × 896 + 1,280) = 466,944 stage words. These are repeated synthetic comparisons. The test replaced `gate108.gate` with a host-selected CPU calculation and `transport107.copy_packed` with a CPU index selection. It traced the exact source bank, route identity, native matrix addresses, activation order and singleton shapes. Five distinct contiguous stage buffers were required on each call.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/884cbfb762e964ea3fc8421e624cf98a1e590853...271adbe176de7532745448da1f288ae0980e022f), [new schedules](../../../research/WP-0109/projections109.py) and [test adapters](../../../research/WP-0109/projections109_test.py) against [the gate-only schedule](../../../research/WP-0108/experiment108.py), [native packing](../../../research/WP-0107/transport107.py) and [graph wrapper](../../../research/WP-0105/challenge105.py).

## Risks, disagreements, and unfinished work

No GPU, model, CUDA capture, timing, installation or push. CPU adapters cannot establish equality on live up operands or stability during device replay. A changed intermediate can be hidden by later rounding. Require the full seven-stage and original witness checks before timing.

## Handoff

Reviewer /004 should inspect the integrated schedules and rerun these CPU checks. The chair retains unchanged publication, remote confirmation and any subsequent isolated device release.
