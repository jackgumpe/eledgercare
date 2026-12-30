# WP-0128 / 001: Systems and training feasibility review

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0128/001_2026-12-30_review_eld-owner-probe.md` |
| Category and author | review, eld-owner-probe |
| Route | Claude Code, claude-opus-5-6. Effort xhigh requested, actual effort not exposed |
| Session | 438f8f40-5d9a-4776-be5b-e6cf5bdd0726, as supplied by dispatch |
| Timestamp | 2026-12-30T18:09:47Z |
| Branch | review/wp-0128-systems, clean before and after |
| Base and inspected revision | `396cdb63ae7a8fdc6e0edbd60b96dc4bd8a1db9e` |
| Publisher | eld-coordinator, receipt pending |
| Status | accepted for this research decision, with one text correction |

## Result

The recommendation is sound. Test a small line reader on reference strips, then predicted strips, then predicted order. Keep I as the incumbent and a liquid cell as a later question. This session authored none of the reviewed material.

## Checks I performed

| Check | Result |
| --- | --- |
| `state128.py`, `spatial128.py`, `budget128.py` with `python3 -I -B` | All completed. Outputs match the studies. |
| WP-0113 and WP-0126 findings | Support 378/444 strict, 444/444 in fields, three rejected pages, and I retaining 24/24. |
| Pinned configuration | Twelve layers with one leading dense layer confirm eleven expert layers. Ten heads, 273 image tokens and weight file lengths agree. |
| Derivations | Stability bound, interval composition, CTC minimum, crossing bound and tensor sums hold under their stated assumptions. |
| `brief.typ`, `explore.html` | Figures agree with the scripts. Calculator logic was read, not run. |

The model identity table correctly separates execution, decoding policy, derived weights and new architecture. Outside-field slots are correctly presented as counts, not removable time.

## Correction requested

**State which engine sets the 464 MiB margin.** It belongs to Eleven, which holds 4,620 MiB of expert copies. The same WP-0113 summary records a Stock peak reserve of 7,120 MiB, leaving 5,168 MiB under the 12 GiB cap. A small detector beside Stock may therefore be possible, although Stock averaged 1,226.6 seconds against 864.1. Add this to the README memory table and label the brief's two memory figures as Eleven. The first experiment does not change, so this needs no second review if these numbers are used.

## Optional improvements

- `state.md` leaves 14,441 MiB against a nominal 16 GB. Under the project cap the same subtotal leaves about 11,471 MiB. A README note would suffice.
- The brief links to revision `4fd2409a`, before the brief was added. I could not check those targets with the permitted commands.

## Conditions for later training or inference

These do not block the study.

1. WP-0127 must qualify I on the full register. If it does, the case for a new reader rests mainly on speed and unfamiliar layouts.
2. Permitted training data with polygon, order and transcript labels must exist. None is identified here.
3. Train the reader with realistic crop variation, or report that it was not. Otherwise a predicted-strip loss mixes missed content with unfamiliar crop margins.
4. Measure training and inference peaks. Sixteen bytes per parameter is a floor before activations. No fit on the card has been shown.
5. Credit the upstream checkpoint if weights or teacher outputs are reused. The pinned model card lists an MIT license.

## Gaps

No command was denied. I did not open the external papers, so their quoted scores and task descriptions remain unverified by me. I did not inspect the rendered PDF or run the calculator in a browser. Raw window files were checked only through the script's digest and counts. No model, tokenizer or device was used.

## Disposition

**Accepted as a research design decision only**, with the engine label correction above. This accepts no performance, memory fit or novelty claim and releases no training or inference. The next owner is eld-coordinator, to apply the correction and publish.