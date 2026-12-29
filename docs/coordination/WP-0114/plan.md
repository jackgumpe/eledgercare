# Does the repetition guard actually change the next token?

The [192-page register](../../research/WP-0113/findings.md) showed three damaged headers and one valid header immediately after genuine repeated lines. All four had a forbidden continuation. Exclusion alone cannot tell whether the model wanted that token. We will test a narrower causal claim at each fixed history with Stock, which failed before a timed Eleven run. Only actual Stock generation will run. Inference for the hypothetical alternative stops at a comparison of scores.

## Population frozen before looking at scores

Use the unchanged native WP-0113 model on exactly the four three-page windows below. One replay each in ascending order after the WP-0098 stock warm-up and its two device controls. No prompt changes, injected tokens, logit edits, parser fixes or treatment arms. These four points are all the nonempty exclusions at emitted positions found by the WP-0113 reconstruction. The valid page is a comparison, with no assumption about its preference.

| Window | Page | Order that repeated | Earlier index | Current index | Excluded ID | Stock ID |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 4 | 306 | 195 | 236 | 11342 (230) | 17508 (271) |
| 23 | 67 | 432 | 405 | 447 | 223 (space) | 14 (comma) |
| 42 | 124 | 553 | 614 | 656 | 223 (space) | 59799 (poly) |
| 62 | 184 | 677 | 822 | 864 | 223 (space) | 59799 (poly) |

Positions count generated IDs from zero within each window, excluding the prompt. Source pages count from one. Each replay must reproduce its entire serialized Stock window, including 827 prompt positions, raw markup, all generated IDs, stop, witness and three raster identities. The four original lengths are 2,881, 2,889, 2,897 and 2,895 IDs. Earlier evidence comes from the [diagnostic records](../../research/WP-0113/raw-evidence/) at 15936fdcba20b00dc8e2f185255138a2e3d423a9. There were no saved original scores. The proposed observation concerns this matched replay.

## The intervention is a calculation on the saved score vector

Let $x_{a:b}$ denote the sequence of generated IDs with indices $a$ through $b-1$. For a current position $j$, a preceding continuation $x_i$ is forbidden when

$$
34 \leq i < j, \quad i-34\geq\max(0,j-1024), \quad x_{i-34:i}=x_{j-34:j}.
$$

These are exactly the completed 35-ID histories still in the 1,024-ID window whose first 34 IDs match the current suffix. Appending the earlier continuation repeats that history. Verify the unique matching earlier position and the empty whitelist for each target. Call the single excluded ID $b$. All four prefixes contain one page marker and the current page is under 20,000 IDs. The source's page-count rule therefore bars only end-of-sequence ID $e=1$ until it has seen all three pages. Confirm the live state and full vector differences.

Let $s$ be the length-129,280 vector of finite floating-point logits before either guard, with one entry per vocabulary ID. For a set $A$, let $M_A(s)$ set only those entries to negative infinity. Define $g(v)$ as the smallest index attaining the largest value of vector $v$. Temperature is zero. Independently calculate three selections.

$$
r=g(s),\qquad a=g(M_{\{e\}}(s)),\qquad y=g(M_{\{e,b\}}(s)).
$$

Here $r$ is unguarded preference, $a$ keeps the page rule and omits only the repeat exclusion, and $y$ must equal the actual emitted ID. Comparing $a$ with $y$ isolates the repeat rule even if $r=e$. Previous tokens, logits, all other constraints and the tie convention stay fixed.

Only one eligible score was removed. The best remaining ID must be $y$. Adding $b$ back makes it the winner exactly when $s_b>s_y$, or when the two are equal and $b<y$. Report the signed gap $s_b-s_y$ in logit units, leading IDs, ties and runner-up margin, without converting to a calibrated probability. A strictly positive gap proves a forced local change. A negative gap means the model already preferred the emitted continuation among eligible choices. For zero, distinguish changed and retained ties. For example, if the space, comma and EOS score 9, 4 and 11 respectively, $r$ is EOS, $a$ is the space and $y$ the comma. If the space and comma tie at 4 then the comma wins because 14 is smaller than 223. A missing observation, nonfinite input, unmatched original output, unexpected mask, extra control or a failed gate invalidates a complete four-case claim. Preserve all failures.

Score the three broken headers separately from the one valid case. If a space was uniquely preferred in all three, the local effect holds in three out of three replayed failures. If any was not, do not generalize it to all three. The same logic applies to the numeric comparison. Even a forced substitution cannot establish what the subsequent decoder steps or full document would have been. A different first token changes the state. No further decoding is part of the counterfactual. No timing, broader accuracy or production recommendation follows.

## Capture and operating limits

A second CPython 3.12 local monitor observes the two native guard functions beside the unchanged WP-0067 witness. At the four target calls copy scores on entry to the repetition rule, on return from it and on return from the page rule. Save losslessly compressed little-endian binary32 arrays with SHA-256 digests in JSON, each bound to a digest of the observed prefix as little-endian uint32. Expect 12 vectors. Match every byte against the unmasked scores with just the expected exclusions. Observer synchronization affects timing. No throughput inference.

Before one isolated Linux worker, require accepted source, reviewed SHA and command record, matching pinned WP-0066 environment, model, notices and raster references, no foreign compute, same GPU, 10 GiB free GPU, exclusive lock and the [assignment](assignment.md) limits. Keep the 600 s startup, 420 s per stock window or warm-up, a 1,800 s series, 1,900 s systemd watchdog and 2,400 s outer lease. All slots stop on first failure. Retirement requires observed worker exit, guard and module restoration on success, postflight comparisons, independent lock check and no remaining compute. No release for another series.
