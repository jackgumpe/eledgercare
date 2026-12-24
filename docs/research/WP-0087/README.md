# How much of each decode interval do we spend observing it?

The Linux combination of [completed-block reuse](../WP-0074/) and [ordered Entmax](../WP-0077/) was faster on a [48-page register](../WP-0086/findings.md). Its own time fell across the series. Did instrumentation measurably affect those timings, how much do adjacent identical calls differ, and which host work recurs often enough to investigate? Hold the arithmetic and the generated sequence fixed. This is a test of observations made on one machine.

## Historical comparison and its limit

Let a document be 16 successive calls. For each call with n generated IDs write t₀ for the host timestamp just after the first choice and tₙ for the choice of stop. There are n forward steps between those choices. Document decode cost is Σ(tₙ−t₀)/Σn, in ns per emitted ID. This weights each interval equally. Dividing by 16 after averaging within each call would give the 210-ID control the same weight as a 2,878-ID request.

Reconstruct all 24 prior B documents (6,105 IDs each) against the [archive](../../coordination/WP-0086/checks.json). Report medians over the eight B documents paired with stock, the next eight with reuse alone and the last eight with ordering alone. Keep total time, the chosen control window and its thread CPU time visible. Time and comparator moved together. The trend cannot identify a cause.

Use w09, three pages 25–27, because B won eight times there yet missed the order margin. The frozen [stock output](../WP-0086/evidence/output-9.json) has prompt length 827, 210 IDs, markers at offsets 0, 70 and 141, then natural stop. Require the original visible text and exact stock return, including all common witness fields. For any missing arm, path or stop mismatch, loss of guard coverage, parity failure, failed verification or incomplete return, retain the evidence and withhold timing conclusions. No substitution, exclusions by duration or retries.

## Four observation modes

[Worker](page_worker.py) · [Controls](study.py) · [Clock sites](regions.py) · [Endpoint reconstruction](report.py) · [Decisions](measure.py)

All comparisons use B. One excluded unmodified warm control checks against WP-0067 and runs the retained fixtures. Follow this with one excluded w09 call in each mode F, N, L and D. In the remaining 64 calls the unit is a pair of adjacent, separately rendered w09 requests.

| Mode | Active observation | Identifiable difference from F |
| --- | --- | --- |
| F | [Full witness](../WP-0067/paired_observer.py) and [input and choice clocks](../WP-0086/chronology.py) | Identical repeat |
| N | Same full witness without those clocks | Optional clock bundle including callback setup and teardown within the endpoint. No decode estimate for N |
| L | Same clocks, omit optional layer events and their deferred checks | Layer observation bundle including retained tensor references, copying positions after return and output size |
| D | Full witness, input and choice clocks plus detailed host timestamps | Incremental disturbance including recording, event handling and changes to overlap |

L drops events for decode, the two score implementations, attention, index rotation and main coordinates. It projects the frozen witness by dropping layers, router, prefill_ids, prefill_ok, decode_positions_checked and decode_positions_ok. It never asserts that these were observed. In all modes keep native guards, layout, progress, tripwires, prefill path, result monitoring, request cache counts, selector checks, reset and restoration. Keep the model and original worker unchanged.

Time from after the initial synchronization through rendering, monitored inference, teardown, raw publication, parsing, witness completion, canonical output publication and synchronization. Store the raw response before parity. Trace serialization and audit follow the endpoint. Also split into render, inference including setup and teardown, raw through witness completion, and final write with synchronization. F, L and D also split at t₀ and tₙ. A reduction after tₙ alone cannot explain a reduction in the decode interval. Record issuing-thread CPU time over a slightly wider interval including the initial synchronization. Restrict descriptive environmental readings to samples fully inside each call. CPU location and frequency samples, SM clock and temperature are sparse, optional and uncontrolled.

## Can a difference survive the controls?

Adopt [Astra's rotation, repeat floor and conservative rank test](../../agent-reports/eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md). In each row of `FNDL NLFD LDNF DFLN LDNF DFLN FNDL NLFD` a letter X denotes F paired with X. Put the reference F first in rounds 1, 4, 5 and 8, second otherwise, including virtual labels in F/F. This gives every contrast each position once per order and each within-round transition twice. A recurring first-minus-second gap by position of (−6, 6, −6, 6) ms can manufacture eight wins if position and order coincide. Here each fixed position contributes opposite signs, cancelling in the sum. Median decisions can still be affected by nonstationary or cross-round effects.

For elapsed time and separately for decode where available, take d = F−X in ns. Savings are positive. Report median d and median 100d/F in percent. Use the [WP-0086 screen](../WP-0086/README.md#timing-and-falsification) on all eight pairs. In each adjacent two-round block write a and b for d with reference first and second. Let q=(a+b)/2 and r=(a−b)/2. A constant first-slot penalty c contributes +c and −c, cancelling in q while shifting r by c. Require ≥7 wins, ≥3 per order, all four q positive and m = median(q) > 2 max(median |q−m|, median |r|). Mirror the test for a slowdown.

For the same endpoint take U = max over blocks of (|a|+|b|)/2 on F/F. By the triangle inequality this covers every observed block mean even if the signs flip. Gaps 1,−3,2,−4,7,−1,2,3 ms give U=4 ms. Require |m| strictly greater than U. A directional F/F screen vetoes attribution on that endpoint. Otherwise unresolved means the screen did not distinguish a direction. U describes these repeats and gives no statistical bound on future noise.

## What part of the interval recurs?

D records 403 ordered marks per interval at Python line entry. The [site table](regions.py) uses the pinned [attention](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt), [mixture](../../../research/astra/sources/hf-_sparse_base_impl.py.txt) and [generation](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt) bodies. Within each interval check 12 attention visits of 16 marks, 11 mixture visits of 19 marks including six routed expert calls apiece, then head with guards and argmax. Counts give 12×16+11×19+2=403. Capture validates actual names and order before storing the common sequence once. Replay verifies strict boundaries and population.

Assign each gap to its starting mark. Assign the leading gap and unclassified transitions to “other”, including the output projection, residuals, first dense layer and inter-layer work where applicable. For marks at 3 and 6 between choices at 1 and 10 the contributions are 2, 3 and 4 ns. All interior endpoints cancel and the sum must equal tₙ−t₀. These spans include callbacks, Python work, launch and synchronization costs. A wait can pay for earlier asynchronous work. A region called 66 times per ID can dominate in aggregate without having the largest single invocation.

Rank named regions by median summed ns per D call. For each D call subtract its largest other named total from the selected leader. Require the smallest of these eight gaps to exceed both the decode U and the largest absolute matched D versus F decode shift. Any reversal or equality fails. Even a pass selects a question for follow-up only. Offset between regions can hide probe cost. No additional synchronization within the model, GPU-kernel time claims or automatic release of changes.

## Reproduction

Use CPython 3.12 from the repository root. Run `python3 -I -B docs/research/WP-0087/check.py` offline. With the qualified Linux environment and CUDA hidden, add `--render --torch-cpu`. After capture use `python3 -I -B docs/research/WP-0087/report.py --brief` for inventory and reconstruction, or omit the flag for all pairs. Source, resource and return requirements are in the [plan](../../coordination/WP-0087/plan.md) and [assignment](../../coordination/WP-0087/assignment.md). No live run until exact independent review and a separate sole lease.
