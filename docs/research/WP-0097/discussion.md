# The first proposed decoder experiment

**Read the [amendment](amendment.md) for the required state checks and comparison order.**

**The saved register justifies building a verifier test.** A no-training history lookup found 1,628 chances to turn two serial decisions into one call. The current implementation has no valid two-row shortcut. Its width switch can discard exactly the history that the second decision needs. This makes rejection and recovery the first engineering test.

## Two independent findings change the order

[Discovery](proposals/README.md) froze a 2–8 ID suffix lookup against the previous 1,024 committed IDs in the same window. Copy the two observed followers of the longest, most recent eligible match. Only the first proposed ID goes into the hypothetical forward. Never train on or copy out of the unobserved suffix. [Systems](verifier/README.md) checked why the native path cannot verify it by increasing query length alone. A *batch of two requests* and *two positions in one request* require different state handling.

| Saved windows | Serial decode decisions | Attempted pairs | First hits | Fallback singles | Simulated calls | Call reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 16 | 6,105 | 2,445 | 1,628 | 2,032 | 4,477 | 26.67% |
| Excluding pages 4–6 | 3,227 | 1,119 | 647 | 1,461 | 2,580 | 20.05% |
| Pages 4–6 | 2,878 | 1,326 | 981 | 571 | 1,897 | 34.09% |
| Pages 25–27 | 210 | 73 | 37 | 100 | 173 | 17.62% |

The [full counts](proposals/results.txt) concern one previously inspected synthetic register. Each window has one prefill choice outside this denominator and one stop inside it. Hence 6,121 total choices and 6,105 decode decisions. The 817 failed first guesses each cost an attempt and yield one correction. A further 218 incorrect second guesses still permit a second **target** choice if verification is faithful. Repeat-last gained no calls. Dense pages supply 981 of the 1,628 hits. These observations are exploratory and supply neither held-out accuracy nor seconds saved.

In the [cost equation](README.md#when-could-it-win), the attempted pair count is A, called B in the probe's disjoint-round output. With uniform serial cost and no other overhead, the average two-row call must cost less than 1 + 1,628/2,445 ≈ 1.666 serial calls to help overall. On pages 25–27 the corresponding ratio is 1 + 37/73 ≈ 1.507. Actual lookup, branch copies, rollback, discarded work, synchronization and changes in singleton cost tighten that constraint. We have not measured those costs.

## What would change the recommendation?

- **Does history repetition matter?** A 35-ID ban never fired in the register. That observation might have discouraged lookup. It says little about short repetitions. The shorter causal matches survive excluding the longest window. Re-test on new families before choosing a drafter.
- **Can we use the normal prefill path?** With 895 cached positions a naïve width-two call can leave 897 main keys alongside just two router keys. Even a perfect drafter would face that defect. Use the [boundary witness](verifier/README.md#the-smallest-test-that-could-reverse-the-recommendation) at w09 decision 69. Verify 201 and force a wrong page marker in separate trials. Rejoin through the next real marker, matching states, allowed choices, callback order and final bytes. A corrupted branch can produce the right length.
- **Should fixed point go first?** It shares the need for faithful per-prefix rows. A zero-training lookup offers one-pass progress when it hits. Jacobi can take the full block width in sweeps. Start both from the same verified two-row backend. Reverse the priority only if matched end-to-end comparisons including all sweeps favor it.
- **Should a parallel reader replace the decoder?** Regions, masked refinement and parallel line readers deserve separate quality experiments. An intermediate option is using them to propose text to the exact verifier. A different final decoder would need its own error budget. A faster wrong reading is a failure in the exact comparison.

## Working order

Finish the [CPU helper controls](controls.md) against the retained native Linux model. Keep the overlap result separate from the decoder study. Follow with two-position correctness before optimizing drafting. Compare every surviving method against the best accepted single-window reference and separately against batched throughput for queued documents. Use new synthetic or permitted public families for confirmation. A compatible captured baseline and layout-aware proposals can combine with a verifier. Gains must be remeasured together.

The [full argument](README.md), [controls](controls.md), [finite check](check.py), [proposal study](proposals/) and [source review](verifier/) define the proposed work. The distinction between exact replication and quality research is a recommendation for future assignments. No policy for changing the output requirement, training, or deployment takes effect here.
