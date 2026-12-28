# What would justify another custom kernel?

**Test the native singleton and the frozen Triton grid on the same diagnostic inputs first.** A second, independent contender uses Triton to copy original weights and leaves the dot products native. Both reviewers chose that contender as the strongest alternative to rebuilding the arithmetic. Keep serial integration on hold while these choices are considered.

[Explore the 13 choices](../../research/WP-0106/map.html) · [Two-page version](../../research/WP-0106/brief.pdf) · [Integrated study and derivations](../../research/WP-0106/README.md) · [Reproduce the checks](verification.md)

## Why the two shapes need separate decisions

The first routed layer has two input widths, 1,280 for gate and up and 896 for down. The stored product of the first projections is the input to down. Among 2,070 natural rounds from two synthetic windows, 471 had identical product bytes. **In 331 of those rounds down still differed**, including 145 singletons. The stricter comparison requires all four preceding stages to agree. It finds 290 failures, of which only 16 remained visible at final output. The other 41 of 331 had a transient upstream discrepancy. These are overlapping counts. Changes in the product alone cannot explain the recorded failure. The archive cannot apportion all other downstream changes between propagation and fresh discrepancies.

Two different mistakes reproduce the first observed pair of BF16 words in a constructed example. A different addition order can lose a term, and reading the zero next to that term can do the same. The native order, actual addresses used by the grid and reason for the recorded failure remain open. This is why the first test has to decide among mechanisms.

## What independent review changed

The runtime and mathematics reviewers accepted the [offline study at the reviewed revision](https://github.com/jackgumpe/eledgercare/blob/f921551d5ee5f71c00b9856482312e300f4aa25a/docs/research/WP-0106/README.md). The controls below refine its proposed experiment. The chair executed the reviewers’ challenges on CPU after review. [Source](controls.py) · [Outputs](controls.txt). These are additional checks by the chair. A device protocol would need its own review.

### 1. Trace every input column

Runtime review /005 supplied a substitution missed by both the tile endpoints and the dense alternating row. Replace weight column 5 with column 7. The endpoints never activate column 5 and both signed values are equal. A one-active-column sweep with the [four address digits](../../research/WP-0106/isolation.md) distinguishes them. The CPU check tested 41,472 address tuples across sampled experts and outputs. For each fixed route, four digit passes for every column require $4K$ inputs per projection at input width $K$, or 5,120 each for gate and up and 3,584 for down. Check every output and preserve the dense tests. A common permutation can still escape a dot-product comparison. Inspect input and weight indices separately on failure.

Compare each down implementation on **both** products with the same routes, slots and weights. Only the diagonal observations survive in the archive. Regenerate the products for the cross comparison. A failure with a common product implicates the down path. A change under native down when switching products demonstrates propagation. Either observation can occur together with the other.

### 2. Separate summation from BF16 conversion

As /005 predicted, the Far32 model returns the same twelve probe words with truncation and nearest-even conversion. For independent controls use exact two-term FP32 sums $1+2^{-8}$ and $(1+2^{-7})+2^{-8}$. The BF16 spacing here is $2^{-7}$. Both lie at midpoints, first above an even low endpoint and then above an odd one. Nearest-even gives `0x3f80`, `0x3f82`. Truncation gives `0x3f80`, `0x3f81`. Negating both terms adds the sign bit. These four CPU cases passed. If pre-store values are unavailable, keep that part of attribution open.

### 3. Recover each output separately

Packing probes into outputs 71 through 82 crosses a 16-output tile boundary. In the CPU example, outputs 71–79 use S16 and outputs 80–82 use Far32. The mixed answer looks exactly like S16, hiding the change. At this split, exhaustive comparison found no pair of listed models mimicking a *third* listed model. That stronger failure is unnecessary.

On turn $t=0,\ldots,11$ give zero-based output $n$ the probe $1+((n+t)\bmod 12)$. Adding a fixed $n$ permutes the twelve residues, so every output sees every probe once. Reassemble each output's signature in probe order. The simulation recovered alternating tile assignments at all 896 and 1,280 positions. Repeat to detect unstable behavior. An input-dependent order may still evade this check.

### 4. Challenge a match beyond column 255

Mathematics review /006 pointed out that all twelve starting probes use the first 256 inputs. At both widths the adjacent tree, 256 stripes with adjacent merge and adjacent 256-term chunks followed by a fold agree there. So do a forward fold and a fold within each half followed by one addition. Zero entries outside those columns leave the relevant partial sums unchanged. These extra models challenge identification outside the eleven-model menu.

Hold out three triples. Define $h=K/2$ and put the terms $(2^{26},1,-2^{26})$ at columns $(0,256,1)$, $(512,0,768)$ and $(h,0,h+1)$ respectively. Fill the rest with zeros. At this magnitude a unit added to either large term rounds away in FP32. If the large terms cancel first, the unit survives. For example, the first probe's adjacent terms cancel, while the 256-stripe scheme puts the unit in the same lane as the positive large term.

| Input width | Adjacent tree | 256 stripes | Chunks of 256 | Forward fold | Two half folds |
| --- | --- | --- | --- | --- | --- |
| 896 | 111 | 001 | 101 | 100 | 111 |
| 1,280 | 111 | 001 | 101 | 100 | 101 |

Each digit is the resulting zero or one on the corresponding new probe. The three tests separate the original ties **in combination with the first twelve**. They do not identify arbitrary compiled code. A single nonmatching word rules out a candidate under the model assumptions. The five-probe minimum within the original twelve rests on the exhaustive subset test in [check.py](../../research/WP-0106/check.py).

## Which candidates advance under each outcome?

| Observation | Next comparison | Stop condition |
| --- | --- | --- |
| A wrong input, weight, slot or output | Repair the failing data path in isolation. Repeat the control on the same route. | Withhold summation attribution until the discrepancy is explained. |
| Verified operands but different sums | Test explicit reductions only for the shapes that survive the probes. Keep native arithmetic for other projections. | Reject a mismatch even when later stages hide it. Verify the emitted order and repeat on full rows. |
| No stable order survives | Retain native dots. Compare packed Triton copy with gather, then direct grouped reads with both. | A bit change, unsafe lifetime or unmatched layout stops that variant. Account for 24 launches and measure peak allocation without a resident reference bank. |
| Exact arithmetic on changing routes | Compare independent slots with shared tiles, weight retention and joint gate/up separately. | Require an exact joint graph and measurable benefit over gather and the simpler parent before combining. |

Direct copy can compete under **any** arithmetic outcome. Expose and poison caller-owned staging buffers. Charge the product join before a custom down kernel. For a shared tile, replace every invalid route with safe distinct IDs before the kernel and reject at the validity fence. Clamping alone allows duplicate writers. Reuse across calls and sharing within a pair are separate opportunities. In layer 1, 2,257 of 16,788 paired visits could reuse a prior weight after permutation, while 540 could share within a pair. The counts can overlap. In the [transport example](../../research/WP-0106/transport.md) charging a hypothetical 15 µs per row instead of per pair turns a 780 µs gain into a 19,110 µs loss across 1,326 dense pairs.

The chair retains /004's accurate-sum counterexample and /008's withdrawal of unconditional fallback predictions. Coordinate dependence is unknown. Neither an assumed rejection rate nor a universal exact-integer premise survives review. The marker's down input includes a rounded activation. Even the depth bound must use the actual shape. Without a proven arithmetic contract, the proposed certificate must abstain. The 13.41% singleton and 2.07% pair budgets in the study apply only to perfect whole-round fallback for the unchanged failed grid at equal gather cost within width.

**Release boundary.** Apply the [seven-stage contract](../WP-0105/plan.md) before any timing, then the study's matched-block comparison. The device cause and custom latency remain unmeasured. No hardware work, serial integration or new release follows from these reviews.

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0106/002_2026-12-28_research_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-fixture-fable](../../agent-reports/eld-fixture-fable/WP-0106/004_2026-12-28_research_eld-fixture-fable.md) · [/005 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0106/005_2026-12-28_review_eld-owner-probe.md) · [/006 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0106/006_2026-12-28_review_eld-math-reviewer.md) · [/008 eld-fixture-fable](../../agent-reports/eld-fixture-fable/WP-0106/008_2026-12-28_research_eld-fixture-fable.md)
