# WP-0072 / 001: Source and runtime review of incremental block summaries

- Report path: `docs/agent-reports/eld-owner-probe/WP-0072/001_2026-12-22_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0072, row eld-owner-probe
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`) on Claude Code. High effort was requested. The effort level actually applied is not exposed to me.
- Session: cb7aa571-0cfa-47e6-91c3-f11e125d8f10
- Published by: eld-coordinator on my behalf. Publication receipt is pending.
- Timestamp: 2026-12-22T01:15:24Z (from `date -u` at the start of the review)
- Repository / branch: jackgumpe/eledgercare, review/wp-0072-runtime, worktree eledgercare-worktrees/w072-claude
- Base and inspected revision: `cb688915a805e26007b0abb760ec836e793fe108`
- Status: accepted for release, with no source corrections required
- Next owner: eld-coordinator

## Summary

This is an independent source review. I did not author any of the reviewed code and took no part in WP-0072 design. I found no defect that blocks release. Whether the incremental reduction produces byte-identical results on CUDA is still unknown. That is settled only by the live gate, and the gate stops the series if the bytes differ.

## Supplied versus performed

The chair supplied the embedded files and the report of passing hidden-device CPU fixtures. I did not rerun those fixtures, because `--torch-cpu` was not in my authorized command list. I personally ran the operations below and inspected the source with read and search tools.

| Command | Result |
| --- | --- |
| `git status --short --branch` | `## review/wp-0072-runtime`, clean |
| `git rev-parse HEAD` | `cb688915a805e26007b0abb760ec836e793fe108` |
| `python3 -I -B docs/research/WP-0072/check.py` | Exit 0. The WP-0071 subprocess passed its anchor, capture, partition, clock and decision tests. The WP-0072 pairing, guard, cutoff, lifecycle, gate and decision tests passed. The "Page pairing" line appears twice because WP-0071/check.py:92 prints the same text as WP-0072/check.py:101. The parent's buffered output appears after the subprocess output. |

## Findings

**Call site and binding.** Native `_dash_decode_forward` (hf-modeling_deepseekv2.py.txt:516–520) builds a new `idx_k` with `torch.cat` at every step. So the history tensors kept by `Parity.hist` cannot be changed in place, and the append check really tests the history. Prefill calls `_block_scores_infer` through module globals at line 445. The private copy of the globals affects only the decode function, so prefill stays native as intended.

**Recurrence and lifetime.** `Append.build` reduces the key slice `[32d, 32(n−1))` with no padding, writes columns `[d, n−1)` and exposes `means[:n]` with the last column zero. Capacity is `1 << (n−1).bit_length()`, which gives 16 at n=9 and 32 at n=17. One copy of 15 columns occurs. These match `ADDED`, `[16,32]` and `[15]` in series.py. The guard that rejects a non-consecutive update matches the transitions at 279, 288 and so on. `Engine.score` rebuilds only when the width changes, so `builds=13` per layer holds for both methods. The masked active column is always below `b−4` eligibility, and `chunk_valid` is all true in native too.

**Injection and restoration.** `install` restores `_dash_decode_forward` in `finally`, clears the engines and removes the observer target. `read_page` then rechecks all four native functions. The unwind fixture covers an exception path.

**Timer scope.** Timed slots carry only the line clock at line 1177, with no PY_RETURN targets and `gate is None`. Both timed arms pass through the same substitution, so the bookkeeping overhead is the same for both. The replay times engine creation and updates between synchronizations and excludes transfers and checks.

**Parity.** Gates compare query, last key, completed means, presence, score, decisions and pre-cast attention byte for byte. They also compare shape, dtype and device, with 32-byte receipts per layer. Prefill events are filtered out by the query width.

## Release blockers

None in the source.

## Optional limitations (do not block release)

1. The segment reduction uses tensors shaped `(1, b−d, 32, 128)` where native uses `(1, n, 32, 128)`. CUDA reduction kernels can choose a different configuration when the number of outputs changes, and no offline check can rule that out. A mismatch would stop the series before timing. If that happens, record it as a numerical result, not a defect.
2. The authorized ordinary check never imports torch, so it does not exercise `incremental.py`. Only the chair's `--torch-cpu` run covers it.
3. In timed slots, `Request.score` does not check the `q_pos` value. That property rests on the gate passes and on the WP-0067 output identity.
4. If `request.clear()` raised, `install` would leave the observer target registered. This is harmless because the worker would stop anyway.

## Obligations remaining with the chair

- Bind `release.json` with the integrated, review and source SHAs, the preflight hash, schedule, update order, GPU identity and lease window.
- Write `return.json` with exactly the fields that report.py `audit` reads.
- Confirm the admitted interpreter and the hidden-device CPU fixtures on the frozen source.

## Handoff

The disposition is accepted, with no corrections. The next owner is eld-coordinator, for the remaining release binding and the live gate. This report is my only change. Publication on review/wp-0072-runtime is pending with the chair.