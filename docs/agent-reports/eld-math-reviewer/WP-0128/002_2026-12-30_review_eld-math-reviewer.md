# WP-0128 / 002 · Independent quantitative review of OCR redesigns

- Report path `docs/agent-reports/eld-math-reviewer/WP-0128/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation WP-0128 / 002 in [INDEX.md](../../../../INDEX.md) and [assignment.md](../../../coordination/WP-0128/assignment.md)
- Category `review` · Author `eld-math-reviewer` · Published verbatim by `eld-coordinator`, remote receipt pending
- Route requested Antigravity CLI Gemini 4 Neon at xhigh effort (requested only, actual variant and effort unexposed) · Session recorded by chair on return
- UTC `2026-12-30T18:08:09Z` · Repo `jackgumpe/eledgercare` · Branch `review/wp-0128-math`
- Inspected base and deliverable `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e` (clean tree)
- Related WP-0128 / 004 and WP-0128 / 005 · Status `accepted` · Next owner `eld-coordinator`

## Disposition

**Accepted** for this offline investigation only, with zero release blockers and no required corrections. No training, implementation, data collection, or hardware run is released. The proofs, calculations, and scripts hold, and testing separate geometry, batched CTC reading, and relations (1 + 7 + 16) before liquid cells (13) fits the evidence.

## Operations and verification

Supplied readings covered `START_HERE.md`, `AGENTS.md`, `CURRENT.md`, WP-0128 reservation, report templates, `assignment.md`, [README.md](../../../research/WP-0128/README.md), [state.md](../../../research/WP-0128/state.md), and [spatial.md](../../../research/WP-0128/spatial.md). I directly read [budget128.py](../../../research/WP-0128/budget128.py), [state128.py](../../../research/WP-0128/state128.py), [spatial128.py](../../../research/WP-0128/spatial128.py), [brief.typ](../../../research/WP-0128/brief.typ), [explore.html](../../../research/WP-0128/explore.html), reports `/004` and `/005`, and WP-0113 records. Standalone runs of `date -u`, `git status --short --branch`, `git rev-parse HEAD`, and all three scripts via `python3 -I -B` exited 0 at `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e`.

These runs verify offline arithmetic, censuses, and finite counterexamples only. Accuracy, speed, 16 GB fit, and training viability remain unmeasured design claims. No model, tokenizer, raster, network, or device checks ran.

## Quantitative review

- **Alternatives and time model.** All 21 routes align across `README.md` and `brief.typ`, separating architecture changes from decoding or engine policies. Outside-slot shares (53.8% overall, 37.9% dense), the `1 - pfr + h` reversal (0.799 versus 1.049), and the 299-unit independence bound match `budget128.py` and `explore.html`.
- **Spatial reading and order.** CTC capacity `T >= L + r` (29,524 paths, page 5 line 42 needing 65 frames), 216 versus 70 batches, crossing 3-pairing ambiguity (at most 1/3 accuracy), duplicate misses, and unique-source DAG ordering hold.
- **Liquid dynamics and sampling.** Scale-invariant travel, monotone irregular warping (slope 0.5 to 1.5), exact splitting and affine scan for S, continuous and frozen-step contraction under `2J < lambda` (decreasing in `lambda + q`), expanding slope +2, CfC split mismatch (0.0723 versus 0.1192), and BF16 rounding to 1.0 all verify.
- **Memory and tools.** Spatial tensors (593.48 MiB), stride-4 attention (576 GiB), SSM overlap (817.485 MiB), KV examples (480 and 96 MiB), 464 MiB reserve margin versus 250M BF16 weights (476.84 MiB), 16 B/param training floors, and all `brief.typ` and `explore.html` math match.

## Future-study cautions (optional limitations)

1. **Box-shape IoU bias.** Scoring block rectangles and tight line unions against one line-union truth at IoU >= 0.5 can reject a valid block on jagged multi-line orders (area 1200 versus 3000 gives IoU 0.40). Predeclare an envelope conversion or score blocks and lines separately.
2. **Liquid screening rules.** Zero tolerance on aggregate uniform CER is brittle to single-character noise and can mask family regressions. Predeclare a non-inferiority margin and minimum family count, noting that bootstrapping families over three fixed seeds omits full seed variance.
3. **Accounting and assumptions.** `state.md` compares partial bytes against decimal 16 GB (15,258.79 MiB) rather than the 12 GiB allocator cap (12,288 MiB). Future studies should also address visual crowding above `L + r`, unequal step costs, trailing non-marker tokens in `budget128.py` (at most 1 per window), and brittle `>= 0.95` blank thresholds.

## Handoff

No files modified. `eld-coordinator` publishes this report verbatim on `review/wp-0128-math` and records WP-0128 disposition.
