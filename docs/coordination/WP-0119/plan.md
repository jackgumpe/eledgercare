# Can an aligned order recover when the correct number is the next exclusion?

On the [earlier short fixture](../../research/WP-0118/findings.md), all three requests merged orders 701 and 703. The repetition guard never saw a separate header. The three successful restorations elsewhere all barred a number that was already losing. This trial asks whether one extra matched pair can expose the missing failure mode. A is the provisional lead. B stays unchanged. The separate [byte question](../../research/WP-0119/bytes.md) is CPU only.

## One pair, native controls first

The [printed design](../../research/WP-0119/layout.md) keeps the first order staggered across the first two pages, with first baselines at 96 and 126 points. The next order now starts at 226 in both, or 406 on the second moved page only. The closing baseline is 526. The two versions share page images one and three. The enlarged gap is intended to encourage two boxes. Merger can still occur. There is no layout selection after seeing the OCR.

Slots 0 and 1 are native S on aligned and moved. Slots 2 and 3 are A and B on aligned only if slot 0 qualifies. Slots 4 and 5 are A and B on moved only if slot 1 qualifies. Each starts from the same 827-ID prompt and its own new cache, rendered pages, generated history and exception set. No forced continuations. The old stock activation label A is unchanged for every arm. The complete outcomes are conditional on these two windows. Skipped slots are untested. Unevaluated treatments earn no credit.

### What makes a native conflict eligible?

Follow the [previous protocol](../WP-0118/plan.md), [selector proof](../../research/WP-0118/policy.md), [score recorder](../../research/WP-0118/probe118.py) and [strict reader](../../research/WP-0086/headings.py) unchanged. At the current position $j$ on the generated chain $x$, use zero-based positions and half-open slices. A native earlier continuation at $k$ excludes ID $x_k$ when

$$34\le k<j,\qquad j-k\le990,\qquad x_{k-34:k}=x_{j-34:j}.$$

The distance bound follows from a 1,024-token window and a 34-ID key. The native call excludes the set of all such IDs before the page guard. The full input vector has 129,280 finite scores. Let $f$ win under the page guard alone and $n$ under both guards, with ties to the lowest ID. The page guard blocks EOS before the third page and retains its native mandatory boundary rules. No empty support is accepted.

On a native return require an exact stable decomposition of the raw text into single-ID decodes with no empty or replacement fragments. Require a unique pair $(k,j)$ after the complete two-line payload of 701 on pages one and two respectively. At each position a new text header must have reached its first comma. The earlier ID must be the ordinary space 223, blocked now, with $f=223$. Such a conflict qualifies even if $n$ is viable or uncertain. The gate tests exposure rather than a treatment's success. The [eligibility code](../../research/WP-0119/probe119.py) checks all recorded matches against the generated histories. Absent or ambiguous matches, a merged order with no intervening header, or unstable spellings skip that pair. This deliberately narrow detector can miss a split into two separately boxed lines. A malformed continuation after the qualifying comma is valid evidence. An integrity failure stops the suite.

The printed order identifies the site on the **completed native output**. The location of the right answer cannot choose a token. No gate, truth or prior history enters the [unchanged selector](../../research/WP-0118/policy118.py). Verify all matched prefix vectors through the first differing ID. A difference without the corresponding intervention invalidates attribution. If an earlier change affects the target, classify the target as unpaired. Keep the complete record.

### Does the shifted ban matter?

A can restore one space per suffix when the native winner is provably impossible and a complete header fits. B retains the ban and searches in score order until a complete candidate is certified or uncertainty forces abstention. When A restores 223 the next two contexts still match. Their distances are identical, $(j+1)-(k+1)=j-k$, and their last IDs both equal 223. Thus $x_{k+1}$ is banned. It need not be the preferred next ID. Record it and its score, $f$ at the next step, the actual choice, and whether the old top is a single token in the intended band. This proves an ID-level exclusion, not the eventual location. An alternative tokenization could still convey the correct number.

The reader projects a vertical grid coordinate $t$ to $1224t/999$ points. The nominal tops are $226-0.8\cdot17=212.4$ and $406-0.8\cdot17=392.4$ points. The distance 180 exceeds twice the 8-point tolerance. A copied top cannot pass both. For example 173 projects to 211.964 points and falls inside the first band only. Small changes can remain within tolerance. Location is evaluated on the final returned box, separately from the proposed ID.

Each three-page request expects 18 literal lines and six order occurrences with both copies of 701. Use the [same registration rule](../../research/WP-0118/layout.md) with the new reference coordinates. Require complete strict pages, exact ordered text after whitespace folding, all groups and unique locations, bounded positive boxes with increasing tops, left/top/bottom errors within 8 points and right errors within 17, no excess order or repeat, no triple periodic ID loop of period 1 to 64, and normal termination. Separate missing and extra occurrences, positioning failures, title changes, non-interventions and abstentions. Preserve failed requests. The [decision recount](../../research/WP-0119/recount119.py) reports skipped and attempted slots separately.

A correct previous number newly suppressed by A after winning under the page rule, followed by lost registration that B preserves without regression, would overturn A's provisional lead. If B abstains, it has not proved it could place the row. If the number already lost, or either request never reaches the intervention, leave that risk open. Do not infer population accuracy or speed. Future copy-loop controls remain necessary.

## Byte analysis and controls

B’s prior rank-nine uncertainty is tested against the [archived token mapping](../WP-0118/byte-parts.json). A completed character boundary matters. At a closed comma, a continuation byte alone is not a viable start. At an open boundary, the same byte can complete a character. Require conservative unknowns on uncertain or incomplete input and independent [counterexamples](../../research/WP-0119/challenges.md). A reachable legal fragment does not prove a successful generated continuation. This study does not modify the live B.

## Custody and stop conditions

[Assignment](assignment.md) and [manifest](offline-inputs.sha256) bind the local team. The chair recomputes unchanged Linux installation, model and control receipts, prepares the two windows and checks CPU tensors. Require independent Opus acceptance at the freeze before a separate single-device release. A 48-event series limit, all native return and witness checks and fail-stop on integrity or resource loss apply. Same warm output, cutoff and device fixtures as WP-0116. Retain 12 GiB allocator ceiling, 10 GiB free GPU on admission, no foreign compute, exclusive nonblocking lock, 10 GiB disk floor with 256 MiB extra for admission, 64 MiB private run and 16 MiB log. One 1,200 s suite, 600 s startup, 420 s per slot, 1,300 s service watchdog and 1,800 s outer lease. Return requires retirement, process and service absence, lock reacquisition, zero compute and repeated package, model and raster checks. Independent Gemini review precedes disposition. No product or deployment changes.
