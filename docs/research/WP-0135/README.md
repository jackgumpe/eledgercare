# Does a liquid neural network have a useful job in OCR?

**A research brief from the local coordinator for Jack and the eLedgerCare team** · [Four-page brief](brief.pdf) · [Paper reading guide](evidence.md) · [Proposed study](protocol.md) · [Team positions](#where-the-team-changed-its-mind)

## The research request, in engineering terms

We want an early, interpretable attempt at a liquid neural network. The first investment should buy knowledge we can reuse even if we never ship this design. Start by reconstructing what the paper says and what a simpler algorithm can already do. Identify a property of printed documents that could benefit from the proposed mechanism. Give the strongest rival the same evidence. Agree in advance on a result that would justify more work, one that would end the attempt and one that would invalidate the test. Preserve enough material to reopen a specific question later.

This is my translation of Jack's intention into a research mandate. It is a **discussion and preparation decision**. No experiment was authorized or run here. The small prior reader and word separator remain retired. The optimized Baidu branch stays intact.

### The decision we actually face

A liquid time-constant network (LTC) can vary how quickly a memory state responds to input. On a static page the scanner has no meaningful biological clock. We propose interpreting the independent variable as distance covered along a line, measured in local line heights. A visual sample covering a large interval could deserve a different update than one covering a small interval. An ordinary gate can already use the measured interval. The harder question is whether **recalculating the rate as the state changes inside an ink-bearing interval** gives useful information processing beyond a rate chosen at entry and a simpler equally deep gate.

Aim for two distinct discoveries. First, establish whether feedback changes what is retained under controlled spatial resampling. Second, ask whether that ever improves correct label–value links without turning near misses into valid IDs. A changed state with unchanged text would answer part of the first question. It would give us no OCR win.

## Start with evidence that could change our mind

| Observation or result | What it supports | What remains unproved |
| --- | --- | --- |
| [LTC, Table 3 and supplement](https://arxiv.org/pdf/2006.04439v4#page=6). On one digit represented by 28 successive observations, LTC averaged 97.57%, LSTM 98.41%. Gesture recognition favored LTC. | Context matters for which architecture wins. | Reading arbitrary lines, repeated identifiers, typeface transfer and letter endings. |
| [CfC, Eq. 4, Table 4 and Methods](https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf). A different paper groups equal pixel runs into irregular events. Its best reported variant includes extra memory. | An event representation and solver-free gate are worth understanding independently. | That standard CfC equals LTC or that the two digit tables are directly comparable. |
| [WP-0134](../WP-0134/findings.md). Across three held-out families the mixed reader got 761/1,152 fields from true words and 372 from automatically cut words. With automatic tight word crops, this mixed reader returned 13 extra IDs on 1,920 negatives across all five faces, all on four-digit negatives. | Visual evidence, grouping and false completion must be assessed separately. | A recurrence caused the 389 lost successes or would restore them. |
| On every one of 384 Noto Serif reference cases the target digits survived but Order lost its last letter. On familiar bold the whole-line comparison was 276/384 for the previous varied reader and 91/384 for mixed. The selected mixed path with automatic tight word crops got 342/384. See the [independent review](../../agent-reports/eld-owner-probe/WP-0134/001_2026-12-31_review_eld-owner-probe.md). | Test literal word endings, invalid labels and familiar-family regressions. | That substituting an expected word is safe. A real `Orde 805` must not silently become `Order 805`. |

The [reading guide](evidence.md) traces each inference back to the authors' equations or experimental setting. It includes unfavorable results and identifies where the proposed OCR model departs from both papers.

## Where the team changed its mind

The contributors made independent openings before hearing the others. I circulated those arguments, required replies to both peers and added three objections. Their signed positions are retained in full. The table summarizes that exchange.

| Contributor | Opening case and challenge | Consequence for the design |
| --- | --- | --- |
| [Dynamics · eld-rd-carbon](dynamics.md), author of the earlier spatial-state proposal | Recompute an input- and state-dependent rate four times on wide ink strips. Originally favored exponential steps and character error. The controls contributor showed a threshold flip with no feedback. I asked what distinguishes the update from an ordinary discrete gate. | Now prefers matched paper-style fused steps and linked IDs. Derived a per-strip upper bound on the effect of refresh. Concedes finite updates can be written as a discrete recurrence. |
| [Controls · eld-decoder-systems](controls.md) | Initially favored matched fused updates, nine fits across three seeds and linked IDs. The dynamics argument for exact held-rate integration changed this position. I challenged the cost of nine fits before confirming any relevant variation. | Recommends exponentials, character-error interaction with field safeguards, and at most one visual fit plus three matched fits before a hard stop. Added an absolute floor because weak controls can all fail together. |
| [Geometry · eld-field-geometry](geometry.md) | Uniform stride already counts blank steps. The dynamics contributor pointed to wide ink, and I objected that resampling changes the features themselves. | Separate an intervention with the visual tensor locked from a genuine re-pooling of pixels. A fabricated warp measures sensitivity. A real use case needs an observable, label-blind support map. |

**My disposition.** Preserve the paper's fused rule in the fidelity check. For the proposed comparison use local exponential steps, since a held rate then gives the same answer under subdivision. Retain the fused rule as a fixed-weight sensitivity check. Use exact source-linked IDs to decide whether this line of research deserves another round. Character error is an important secondary endpoint. A real transcription improvement that fails the field criterion is a finding worth archiving. It does not earn automatic continuation. The [protocol](protocol.md) states which suggestions I adopted and why. The individual positions differ on solver, seeds and primary metric.

## A first attempt small enough to understand by hand

Consider one component h of memory. During an observation let the instantaneous tendency be

    dh/ds = −λh + q(h)(A−h).

Here s is travel in line heights, h and target A are dimensionless, λ > 0 is passive leak and q ≥ 0 is conductance, both per line height. With q held temporarily fixed, the reaction length is 1/(λ+q). The target of relaxation is m = qA/(λ+q). Raising q changes both length and target. That matters when interpreting a plot of the learned rate.

For a deliberately simple **constructed example**, take h₀ = 0, λ = 1/2, A = 1/2 and q(h) = σ(12 ln(3) h) with numeric rates in the chosen units. σ is logistic. Use two half-steps of the paper-style scalar update G(h,q) = (h + δqA)/(1 + δ(λ+q)), δ = 1/2. The values are chosen for arithmetic, outside the earlier illustrative small-feedback regime. They were chosen without training.

| Step | Hold the entry rate | Refresh the rate |
| --- | ---: | ---: |
| At entry | q = 1/2 | q = 1/2 |
| After half a line height | h = 1/12 | h = 1/12 |
| Rate for the second half | 1/2 | σ(ln 3) = 3/4 |
| At the end | (1/12 + 1/8)/(3/2) = 5/36 | (1/12 + 3/16)/(13/8) = 1/6 |

A toy threshold of 0.16 separates the endpoints. The [systems reviewer](../../agent-reports/eld-owner-probe/WP-0135/001_2026-12-31_review_eld-owner-probe.md) suggested it because it also separates the [local exponential](evidence.md#3-a-mathematical-reading-exercise) endpoints of about 0.158 held and 0.197 refreshed. Our original illustration at 0.15 worked only for the fused rule. This is an illustrative cutoff selected by hand, unrelated to the later study criteria. This demonstrates a possible effect of refreshing the rate with identical step counts. A tied discrete gate can compute exactly the same two steps. With zero feedback coefficient the paths coincide. Neither example predicts a single extra correct character.

The [dynamics memo](dynamics.md#how-much-can-the-refresh-itself-change) also bounds the change by a constant times the **square** of the distance for fixed incoming state and weights. For its illustrative small-feedback parameters the bound is below 0.005 at four pixels per 32-row line. That is an upper bound for one scalar on one strip. A classifier can lie close to a threshold and later states can diverge. Ask whether real ink occupies sufficiently uneven intervals before paying for a model.

## What independent review added

The [engineering reviewer](../../agent-reports/eld-owner-probe/WP-0135/001_2026-12-31_review_eld-owner-probe.md) accepted the discussion and identified reasons to keep the experiment on hold. The figures and toy cutoff above incorporate that review.

- Is distance meant to follow the flat page or the camera image? Perspective can make equal widths on a page cover unequal distances in a photograph. A single unusually wide strip can also pass the proposed within-line ratio. Check both before attributing useful variation to the text.
- How would we know that the visual control is strong enough? The prior mixed whole-line diagnostic recovered 393/1,152 fresh fields with 73 wrong values and 46 extras. It cannot serve as a qualified control. A future head from the separate decoder comparison could be examined if it independently meets the requirements.
- Will a fixed rate ceiling handicap the liquid arm? Explain the choice of rate range and report saturation. The proposed held-rate arm still uses the entering state. It tests within-strip refresh. Ranking cost against an input-only gate that permits a parallel scan would require a separate comparison.
- A conservative decision rule and one seed could stop work on a modest genuine benefit. Archive a failed screen as a decision under a budget. It cannot rule out the whole family of networks.

## What proper preparation produces

1. **Claim ledger.** Read the primary paper, supplements and competing work. Separate a theorem, an empirical result and a design proposal. For each, state assumptions, a strongest counterexample, the measurement needed and a falsifier. Reconcile the paper with a version-pinned implementation before claiming fidelity.
2. **Mathematical contract.** Specify dimensions, signed quantities, units, initialization, boundaries, numerical update and gradient path. Work one case by hand and make a simpler algorithm match it. Mark which result is a proof and which is merely an example.
3. **Measurement contract.** Identify how a deployment path supplies distance without labels. Reserve independent typeface, template, source and near-miss families. Test a visual prerequisite. Keep related versions together and hide assessment labels until every terminal state is frozen.
4. **Pre-registration.** Name a single mechanism, primary endpoint, competitors, numerical tolerances, budget, hard stops and failure labels. Separate the cost of getting the data, qualifying perception and testing recurrence. Resolve unresolved choices before implementation.
5. **Independent reconstruction.** One person checks code, source and custody. Another reconstructs mathematics and denominators. Keep predictions, raw negatives and superseded hypotheses. Estimate uncertainty at the level of independent families and keep transformed copies grouped.
6. **Disposition.** Archive the first failed condition and a concrete reason for reopening. A positive pilot earns a proposal to confirm on fresh families. It does not qualify a system for production or for one 16 GB card.

**Smallest next decision.** Commission a paper-to-equation reconciliation and sampling-map audit as a separate preparation step, with a hand-specified scalar probe before any trainable reader. If real line processing only supplies uniform steps, retain that result. It is a reason to defer the spatial feedback claim and return to the two complete-line decoders discussed in [WP-0134's handback](../../agent-reports/eld-coordinator/WP-0134/003_2026-12-31_verification_eld-coordinator.md#design-handback-after-review). A reason to reopen would be a rectifier with measured nonuniform supports over ink. An early attempt that isolates this boundary has value even if it never trains.

[Scope and authorship](../../coordination/WP-0135/assignment.md) · [Prior state proposal](../WP-0128/state.md) · [Prior spatial alternatives](../WP-0128/spatial.md). This discussion reserves no experiment, model download, data collection or GPU slot.
