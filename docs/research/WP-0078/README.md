# Does the Entmax saving repeat on the two single-page inputs?

[WP-0077](../WP-0077/findings.md) saw a 1.075% median paired request saving on three pages, with 16 scores in every weighting call. A shorter sequence exposes changes in row width and in the number of retained blocks. Test each page separately against the original sort with WP-0071 full refresh in both arms.

The complete [variable-width design](../../agent-reports/eld-rd-carbon/WP-0078/001_2026-12-22_research_eld-rd-carbon.md) at `02b8594f5b00a13b869203ab4abdea77d8981d17`, [WP-0077 proof and timing rule](../../agent-reports/eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md) at `4af1ab79904c6b6c77abb8bef23a8c806c5edffb` and [WP-0075 selection and weighting equations](../WP-0075/proposal.md#selection-and-weighting) at `0e3d10ca68818f61cb97e3810126e877e57f62e2` are part of this protocol. Only the width schedule, inputs, per-page decisions and supporting checks change from the [WP-0077 comparison](../WP-0077/README.md). The prior three-page timing is excluded.

## Preserve the natural operands

For step $j$ starting at zero after a 279-token prompt, layer $l$ from 0 to 11, replay row $12j+l$ contains $M=\min(16,1+\lfloor(279+j)/32\rfloor)$ values. Keep even the finite sentinel slots. The first top-k remains in place. For its finite descending values $v$, shifting by their maximum and halving gives a descending row $z$. A sorts $z$ for its prefix moments. B feeds $z$ directly to those operations. The real-valued moments, threshold and support agree because every prefix has the same ordered values. Only after weighting do we keep the first $\min(12,M)$ indices. This substitution is unsafe on arbitrary inputs, including the attached unsorted example. Check the floating-point results including signed zero.

[Live probes](comparison.py) cover both diagnostic requests per page. They require the same shapes, histories, scores, inputs, first indices, masks, thresholds, integer supports, priors, validity, bias and attention. The diagnostic control captures resident rows. [Replay](isolate.py) checks the row sequence and compares concatenated FP32 bytes against both diagnostic receipts. Width checks fix each boundary, including the transition from row 107 to 108. Rows remain unpadded and in original order through the complete weighting function. Only validation concatenates them, outside timing. Every sequence includes a final device drain. Bytewise equality is required.

## Two separate decisions

One excluded warm request and the constructed fixtures precede the short prose (slots 1–18), then the materials order (19–36). Each page has two excluded diagnostics, an excluded AB weighting warm-up, then 12 paired replays. Only a passing replay admits the next 16 slots for that page. The eight request pairs have no internal diagnostic probes. The request timer spans rendering, setup, inference, restoration, parsing, output publication and device completion. Model load and later verification stay outside.

The [frozen computation](series.py) uses AB, BA, BA, AB repeated three times locally and twice for requests. Pair saving is A minus B, divided by A for percentages. For the two savings $x,y$ in opposite orders, use block mean $q=(x+y)/2$ and half-difference $r=(x-y)/2$. Require at least 10/12 or 7/8 wins, at most one nonwin in either order, positive block means and a median block saving strictly greater than twice both its median absolute deviation and the median absolute half-difference. Mirror for slowdown. Otherwise report unresolved. There are six or four blocks per decision. Never pool the pages. Valid missed local screens hold only their own requests. Any failed correctness or safety check stops the entire suite. No retries.

## Offline verification

Run `python3 -I -B docs/research/WP-0078/check.py` in the root under CPython 3.12. After publication run `python3 -I -B docs/research/WP-0078/report.py` to validate the complete file inventory, active and held slots, record linkage and timing results. The transient rows are discarded. See the [assignment](../../coordination/WP-0078/assignment.md) and [limits](../../coordination/WP-0078/plan.md).
