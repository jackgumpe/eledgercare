# What does a redundant sort cost in native Linux OCR?

The prior [component timings](../WP-0076/findings.md) did not separate the router stages reliably. A top-k operation already supplies descending values to the weighting step. Does removing the next sort in that one caller save time on the weighting function, then on the entire request?

## One line in one private dependency

Both arms use [full refresh](../WP-0074/reuse.py) with the same keys, same page logic and fresh per-request state. A uses the original threshold code. B substitutes `Xsrt = X` for `Xsrt, _ = torch.sort(X, descending=True, dim=dim)` in [a private function](isolate.py). Keep prefill, first top-k, maximum, shift, halving, rank creation, prefixes, support clamp, 16-to-12 truncation, validity, bias and attention. Both branches construct the same kind of autograd function and selector. The only modified module binding is the temporary decode entry in an isolated process. Restore it on exit.

Carry forward [selection, weighting, narrow identity and counterexample](../WP-0075/proposal.md#selection-and-weighting) at `0e3d10ca68818f61cb97e3810126e877e57f62e2` and the entire [independent design](../../agent-reports/eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md) at `4af1ab79904c6b6c77abb8bef23a8c806c5edffb`. Those attachments define the equations, proof, performance hypotheses, rejection boundaries and arithmetic examples.

For descending finite scores, subtraction of a common maximum and division by two preserve order. Each prefix of the resulting row already has its sorted values, so its moments, threshold candidates and support count agree in real arithmetic. The prior uses the same threshold at every original index. With scores (6, 0), both paths use (0, −3), support one and priors (1, 0). With an unsorted row (0, 6), omitting the sort would change the second prior from 1 to 2.25. This shortcut belongs only at the ordered caller. A floating-point sort can reorder opposite signs of zero, so test both signs, record internal permutations and require exact shifted input, threshold, integer support, prior and downstream bytes. Empirical equality covers the tested tensors and environment.

## What gets measured

One warm request and GPU fixtures precede two excluded diagnostics on the synthetic three-page [boundary input](../../evaluation/WP-0015/dev/boundary/source.pdf). G is A with capture, H is B with comparison. Compare queries, append-only key histories, completed summaries, scores, masks, the full first selection, shifted rows, threshold, support, weights, decisions, bias and attention through 210 steps across 12 layers. Require marker indices 0, 71 and 209 and the archived stock bytes. Bind the captured input and prior hashes to both diagnostics.

Replay all 2,520 resident rows in order, with one excluded AB warm-up, then 12 pairs. Each elapsed sequence includes a Python loop, whole weighting calls and final device synchronization. Allocation of the output list is inside. Comparisons, output release and receipts are outside. A sequence can overlap launches on the device. Its time divided by 2,520 is an average contribution under replay conditions. It cannot identify kernel time or predict a request saving.

Only a local pass enables eight whole-request pairs. Each includes rendering, setup, inference, restoration, closing images, parsing, observer verification, raw and output publication and final synchronization. Exclude model load, admission checks and post-clock validation. Keep token choice timestamps in both arms and omit inner probes. A through B never reuse request state.

Pair savings in nanoseconds are A minus B. In each block average the AB and BA savings to cancel linear drift. Follow the attached strict rule in [series.py](series.py) separately for each phase. Require 10 of 12 or 7 of 8 wins, at most one nonwin per order, all block averages positive and the median block saving greater than twice both typical variation and typical order sensitivity. Reverse signs to identify a slowdown. Otherwise the contrast is unresolved. A mismatch or resource failure ends the run without a timing claim. No retries, extrapolation or promotion.

## Offline reconstruction

From the repository root with CPython 3.12, run `python3 -I -B docs/research/WP-0077/check.py`. After evidence publication, run `python3 -I -B docs/research/WP-0077/report.py` to check inventory, linkage, clocks and summary. Hashes witness live equality. The transient device rows are discarded. These commands cannot recreate a live comparison. See the [assignment](../../coordination/WP-0077/assignment.md) and [execution limits](../../coordination/WP-0077/plan.md).
