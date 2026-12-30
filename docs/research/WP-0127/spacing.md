# Does moving I to the register change the decision?

The register has 64 three-page windows, including four dense windows with a repeated token suffix. Keep the [WP-0124 decision and proofs](../WP-0124/immediate.md) unchanged at `a2541c6052074c649d51a3cf9d0286cc1013af78`. [spacing127.py](spacing127.py) checks the combined digest of the 15 source files before importing the original probe and restoring the caller's import path. It never calls the old input configurator. Capture returns the original `Immediate` object with arm I and the caller's shared event counter.

## One opportunity per window

For generated history $h$ of length $j$ and 129,280 finite scores, reconstruct the first choice $f$ after native 35-gram and page guards. Let $W(f)$ be the [G watch](../WP-0123/watch123.py) for a certified whitespace edit or displaced native line feed. With $u$ initially true, compare a horizontal candidate $c$ exactly when $t=u\land W(f)$ and set $u'=u\land\neg t$. A comparison consumes the opportunity even if neither choice changes. Issue $c$ only for a certified horizontal survivor differing from both its native winner and $f$. Otherwise issue $f$. Hence there can be at most one comparison, though later ordinary first-mode edits remain possible.

At [w62 position 864](../WP-0118/evidence/scores-2.json), space 223 was blocked and the native winner was 59799. First and horizontal modes both select 262. A rule counting any change from native as a horizontal switch would misclassify this case. I keeps the first record. The next observed ID was 32718. By contrast [WP-0124 slot 1](../WP-0124/evidence/scores-1.json) has distinct first and horizontal IDs 201 and 262 at 196. Its original name remains outside the register.

## What replay establishes

For each case $w_i$, $1\le i\le64$ in two-digit notation, require the output to name exactly that case. Bind [verify](../WP-0124/probe124.py) to a private schedule of those cases paired with I. Its code object and helpers remain identical. The schedule occurs only in the admission test. Append the fixed arm and empty discard list to a copy of the worker's snapshot plus integer peak bytes. The original replay scans all positions including EOS, requiring an event for each suffix match or required follow-up. Identical histories, raw scores, token pieces and opportunity state yield identical decisions by induction over these events. A mismatch in the recomputed record, issued ID, comparison position or event count invalidates replay.

The [tests](spacing127_test.py) use real historical records and constructed snapshot metadata. They make no claim of new inference. Without a tokenizer the replay trusts recorded piece tables. It cannot authenticate ordinary unobserved scores or establish input provenance, memory peaks or timing. The worker must also check the actual tokenizer, raw output, prompt, rasters, resource and generation witnesses. A fabricated empty trace can pass on a history with no matches and a consistent call count.

On the four dense windows require all 12 pages, 264 occurrences, retained repeats, complete lines and the unchanged w02 control. A loss blocks the full comparison. Full recovery requires 192 pages, all 444 owned occurrences including 30 repeats, and no missing or extra IDs. Missing or failed windows cannot be omitted. A single shortfall falsifies recovery. Compare Stock and Eleven times only after matched correctness checks. No speed or accuracy conclusion follows from the adapter.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0127/spacing127_test.py` from the repository root.
