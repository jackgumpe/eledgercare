# WP-0054 / 002: Final native-systems review of *Exact-output speedups for single-sequence Baidu OCR*

- **Role and packet:** eld-rd-reviewer, a non-author referee, for WP-0054.
- **Session:** Claude Code `14415f78-b0ca-41fd-9bb9-a1058309ed30`.
- **Model and effort:** Anthropic Claude Opus 5.5 (`claude-opus-5-5`). High effort was requested; the effort actually applied is not exposed.
- **Reviewed:** `docs/research/WP-0054/Singleton-speed.typ` and `.pdf` at `7d9717b7876baf1c1d664c06f7cd02943f9a5b03`. I read the source text and compared the seven page renders.
- **Also read:** the pinned Baidu source at `0480966938291445591f69f08a13b041c073a96a`, `cache_utils.py` from transformers 4.52.1, and the other referee's first position.
- **Evidence limits:** I worked by inspection only, with no shell. I could not confirm the checkout SHA with git. Nothing was executed, profiled or measured.
- **Publication:** the eld-coordinator authored the paper and publishes this report unchanged. I wrote no paper text.
- **Next owner:** eld-coordinator.

## Verdict: CONDITIONAL ACCEPT

The revision adopts the substantive corrections from both referees:

- the padding-byte and masked-NaN conditions;
- the comparative widths of 6,144, 61,440 and 122,880 bytes;
- the overflow of Packet A at capacity 1,024;
- the binding of `DASH_STAGE0`;
- resource-order invariance in Proposition 2, with a correct counterexample (14 → 18.5 ms);
- the bound u ∈ [−x, y] in Proposition 3;
- the full MoE spans;
- conditional rotary reuse, including the hazard of advancing state twice at page boundaries.

The paper no longer presents the index append as the first choice.

**Conditions before release:**

1. **Qualify the abstract's 83.94 of 121.59 ms.** The paper's own ordinary dense records take 36.051 and 39.837 s, which is 99–110 ms per step. The instrumented record takes 44.136 s. The DASH share therefore includes observer cost of unknown size, up to about 22 ms per step.
2. **Acknowledge that the archive predicts the §7 gates may fail.** The two ordinary records already differ by 10.5%, against an A/A gate of 5%. The ordinary-to-instrumented gap of 11–22% exceeds the 5% limit on B − A. State that "unresolved" is a likely outcome, or establish repeatability first.

## Reply to the other referee

Their most consequential argument is that the `head_cls` code recomputes `k_bar` over every past block with "hundreds of eager launches" per token. Together with flat DASH means (85.24 vs 83.94 ms), they conclude that `k_bar` caching should rank ahead of the index append.

The deciding source is `modeling_deepseekv2.py:398-407`. The summary is a single batched reduction over a tensor shaped [B, n_blk, 32, d]. Its launch count does not depend on the number of blocks: about ten launches per layer at any length. Caching completed blocks therefore removes device arithmetic that grows with sequence length, but it does not reduce launches. That conflicts with the referee's own fixed-launch-cost reading of the flat means.

**Where we agree:**

- `k_bar` reuse is a legitimate candidate; the paper now covers it correctly in §6.
- Byte equality requires an identical reduction shape.

**Where we disagree:**

- I dispute its rank under the issue-bound hypothesis. It belongs with the history copies, in the device-bound branch.

**What the evidence cannot settle:**

- Two runs on different inputs cannot identify a length slope, as the paper states.
- No archived record separates launch cost from device work.

## Changes from my initial position

- **Withdrawn: device-busy percentage thresholds.** The paper's rule is better: zero the candidate nodes in the realized schedule and recompute the endpoint.
- **Downgraded: the low count-transfer wait.** It is only consistent with host-bound execution and does not identify it.
- **Made conditional: rotary deduplication.** It no longer ranks first unconditionally. It comes first only if those calls lie on the host critical chain.
- **Corrected: "about 300 launches".** That figure counted source calls, not measured kernels, as the paper now notes.

## Still unresolved

- Whether the step is issue-bound or device-bound.
- How large the observer overhead is.
- What causes the 10% spread between ordinary runs.
- How the allocator behaves under preallocation.
- Whether the block summaries are byte-exact after any shape change.
- About 9.5 ms per step that falls outside every bracket.
- Whether the one-page result transfers to Packet A.

## Prioritized next observation (not executed)

1. **Repeatability first.** Run three ordinary warm calls on the 363-ID window and record outer and first-callback clocks. Continue only if the spread is within 5%; otherwise explain it before profiling.
2. **Then the §7 AB/BA timeline**, using a light observer restricted to sampled steps.
3. **Then compute the optimistic endpoint bound** for each candidate: shared rotary work, the index concatenation with its pad copy, the BF16 concatenation, the FP32 casts, and the completed-block summaries. Drop any candidate whose bound misses the 5% threshold.

## Confirmation on edition `be2a0d20fdf7b2d697e9ea763c0dcdafa8276102`

**Verdict: ACCEPT.** Both earlier conditions are met. The abstract now calls the share's ordinary-stock value unknown; §6 and §7 address the rest. I checked the §6 figures against the clocks the paper cites:

- 39.837/36.051 → 10.5%
- 44.136 vs 39.837 and 36.051 → 10.8–22.4%
- 11.8–22.3 ms per step over 363 steps

The §7 risk of unresolved gates and the distinction between the two clocks are stated.

**Residual limitations:**

- Ordinary repeatability is required before interpretation, not as a gate before profiling.
- I checked by reading only; the SHA is unconfirmed by git.

— eld-rd-reviewer, Claude Opus 5.5, session `14415f78-b0ca-41fd-9bb9-a1058309ed30`
