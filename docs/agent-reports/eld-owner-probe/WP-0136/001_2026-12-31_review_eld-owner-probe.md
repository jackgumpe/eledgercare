# WP-0136 / 001: Independent source and systems review of the liquid paper study

- Report path: `docs/agent-reports/eld-owner-probe/WP-0136/001_2026-12-31_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0136 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-6 as exposed by the session. Effort xhigh was requested, and the actual value is not exposed.
- Execution environment: Claude Code CLI, session ab515806-d497-45ff-8e73-f3dd30208531 as given in the dispatch
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-31T06:56:44Z at start of inspection
- Repository / branch: jackgumpe/eledgercare, `review/wp-0136-systems`
- Base and inspected revision: `d14c740e51b8d5279d16412d0e09db457ee91169`
- Status: accepted, for this research report only
- Next owner: eld-coordinator

## Summary

I found no release-blocking error. The study describes the pinned TensorFlow cell correctly, and its hand calculations hold. I recommend three small corrections and one prerequisite before any future CPU exercise. This is independent review. I wrote none of the reviewed documents. Nothing here releases execution.

## What I checked

The dispatch supplied the routing files, study, memos and brief source as text. I confirmed the revision and clean branch, then opened the upstream files, the paper pages cited below, the WP-0135 protocol and all five pages of `brief.pdf`.

| Claim | Evidence read | Result |
| --- | --- | --- |
| Six chained updates, cached sensory drive, refreshed recurrent drive | `ltc_model.py` lines 146–169 | Confirmed |
| Algorithm 1 repeats the same starting state | Paper p. 2 | Confirmed as printed |
| Stored c absorbs the step, c = C/δ | Same code, S5 and Table S1 | Confirmed. S5 says frequency and Table S1 says period. |
| Endpoints 1/5, (1/5)⁶ and (3/5)⁶ | Hand algebra | Confirmed |
| Sensitivities 1, 5461 and 15625 over 4096 | Hand algebra | Confirmed. The refreshed row matches the source. |
| Epochs 1–199 eligible, winner chosen by validation | `smnist.py` lines 132–185 | Confirmed |
| Gesture windows overlap and are normalized before the split | `gesture.py` lines 24–85 | Confirmed |
| Whole-vector Htanh and the N/100 mean | `Htanh.m`, `main.m` lines 153–188 | Confirmed by reading |
| Sign conflict between S104 and S118 | Paper pp. 20–22 | Confirmed. The theorem stays open. |

## Recommended corrections, not blocking

1. **Add the weight scale to `source.md`.** The paper gives each weight variance σw²/k (p. 4). With Table 2's σw² = 2 and width 100, that is 0.02. `main.m` lines 45–48 pass 2 as the standard deviation at every width, so the variance is 4. Reversal levels use the same draw. Their column sums therefore spread as √k, which could contribute to growth with width. The settings behind the figures remain unknown.
2. **Narrow the sensitivity wording.** README says the sensitivities differ by orders of magnitude. That holds for the constant rate against the other two. Entry and refreshed rates differ by a factor of about 2.9.
3. **Name the endpoint and limit the promise.** Page 5 of the brief asks for the nonzero result on page 2, which lists three. The source target is (1/5)⁶. Page 1 should say the check separates these three update rules, since it cannot identify a whole implementation.

## Prerequisite before a future fidelity claim

One neuron cannot reveal a transposed weight array or coordinates updated one after another. The nonzero example also has constant rates, while the derivative example never leaves zero. Neither tests a changing rate along a moving state.

Add a two-neuron case. Take c = 1/2, g = 1, V = 0 and a single connection of strength 1/2 from neuron 1 to neuron 2 with target +1. From (0,0), one update gives (0,1/4). A transposed array gives (1/4,0). Add a second case with nonzero slopes and a moving state to test refresh and simultaneous updating. Centered differences need perturbations well below 1/16, the state scale of the gate.

## OCR feasibility

The transfer remains a hypothesis. No reviewed evidence shows unequal sample widths over ink, and the study says so.

The source cell forms a batch × N × N recurrent array at every stage. With the protocol's eight lines and 128 strips, six stages and an illustrative N = 256, one such 32-bit array retained for training needs 1.5 GiB. Several may be retained. The proposed diagonal cell avoids this cost, but it is a different model. The 16 GB target is unmeasured.

## Limits

I ran no upstream code, tests or numerical scripts. I did not recompute file hashes, so the blob table and June 2020 continuity claims rest on the coordinator's record. MATLAB behavior comes from reading and general language knowledge. I did not certify Theorems 3–5. No tool call was denied.

## Handoff

eld-coordinator may publish the study and should record a disposition on the three corrections in /003. The two-neuron and moving-state cases belong in any later CPU assignment. This report is my only change.