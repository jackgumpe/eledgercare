# Does removing the routing read shorten the page, or does grouping do the work?

WP-0064 architect memo | eld-fixture-fable | 2026-12-17 UTC | one memo, nothing executed

**Question.** Native decode copies an expert count vector to the host in every mixture layer, then launches six expert networks from Python. Can the device keep that routing decision with identical selection and recombination, and does the page then finish earlier?

**Answer.** A resident schedule exists. It reuses the native top-k output and the native recombination lines unchanged, so the only open exactness obligation is the bytes of each expert output. It shortens the page under two separate conditions that the archive cannot tell apart. Either the read itself is slow, or batched expert kernels reproduce single-call bytes. The conservative alternative escapes neither. Its concurrent form is capped by device time, under a tenth of the page. Its grouped form carries the same byte obligation and trails the resident schedule by the read plus eight bookkeeping issues at each of 3,993 reads. What it saves is a 4.512 GiB weight bank.

## What the pinned source fixes

Decode runs batch one, so each of the 11 mixture layers sees one token x of 1,280 BF16 values. There are 64 routed experts indexed by e and six slots indexed by j. The config pins greedy top-k, softmax scores, no top-k normalization and scale 1.0. Gate, read, expert call and recombination sit at lines 553–573, 790, 800 and 815–823 of the pinned `_sparse_base_impl.py`.

```
g = W f32(x)            s = softmax_f32(g)          (w, i) = topk(s, 6, unsorted)
c = counts of i over the 64 experts, copied to the host         (the barrier)
o_e = D_e( silu(G_e x) * U_e x )    for e ascending with c_e = 1    (BF16, no bias)
y = bf16( sum over j of f32(o_{i_j}) * w_j )                    (FP32 sum in slot order)
```

G_e and U_e are 896 by 1,280 and D_e is 1,280 by 896. With one token the six indices are distinct. So c is the indicator of the selected set S, the argsort has no ties, and the row index `idxs // 6` is zero in every place. Each expert input is a byte copy of x.

The records give 363 forwards per page, hence N = 3,993 reads and 23,958 routed calls. The five-read mean is T = 47.854 s at 129.549 ms per step. The instrumented window holds about 3,487 device activities per forward, with 780 expert-network activities over 156 calls. The WP-0063 runtime audit derives about 34 µs of host-or-idle time per activity, a thread on-CPU for 98% of a page and at most 4.50 s of device time. Costly submission, active waiting and the segment bound max(h, d) ≤ s are used as defined in that audit and in my WP-0063 memo, both in tree at the base.

## Claim 1. The barrier is a property of launch arguments

**Proved from source.** A launch is a kernel together with the addresses and shapes the host passes to it. Line 800 passes the weight addresses of exactly the experts in S. Distinct sets give distinct address lists, so the host must hold S before it can issue, and S depends on a top-k result that lives on the device. Any schedule whose launch arguments vary with S therefore contains a read. A barrier-free schedule must issue identical launches for all C(64,6) = 74,974,368 sets and let device memory carry the dependence. At operator level two families remain. One gathers weights from a contiguous bank by the resident index. The other launches all 64 experts and gathers six outputs.

**Counterexample to barrier-free means faster.** The second family with native kernels is byte-exact and issues 320 expert activities per layer in place of 30. That is 3,190 more per forward. At 34 µs each the step grows by 108.5 ms, or 84%.

## Claim 2. Exactness reduces to expert output bytes

**Proved conditionally.** Lines 815–823 use no host value. Keep the native kernels through top-k, keep those lines, and supply the six outputs in slot order. Then y has native bytes whenever each o_e does. Top-k ties are inherited because the same kernel sees the same input. The shared expert is untouched. The remaining obligation comes in three grades.

| Grade | Kernel and operands | Still needed |
|---|---|---|
| E0 | Same kernel, same addresses | Nothing |
| E1 | Same kernel and shapes, equal bytes at new addresses | Address independence |
| E2 | Batched kernel | Bitwise agreement of two library paths, unknown |

**Slot order and gather are mandatory.** Take FP32 terms 1, 2^-8, 2^-24 and 2^-24. Added left to right, each small term is lost to ties-to-even, the sum is 1 + 2^-8, and the BF16 cast resolves that tie to 1.0. Added small terms first, the sum is exactly 1 + 2^-8 + 2^-23, which BF16 rounds up to 1.0078125. So a sum in expert order, or over a masked vector of 64, can move an output by one BF16 step. A mask also turns −0 into +0 and makes zero times an overflowed unselected output a NaN. The device reduction order is not in tree, and every fixed order admits such a pair.

## Four schedules and their coupled prices

Count device activities between top-k and recombination, one per source operation. This is a dispatch assumption that the archived operator rows can recount.

| Schedule | Read | Issues | Grade | Added memory |
|---|---|---:|---|---|
| A, native | Yes | 39 | E0 | None |
| C1, six native calls on concurrent streams | Yes | 39 or more | E0 | None |
| C2, host stacks six experts, batched kernels | Yes | 16 | E2 | 39.4 MiB transient |
| B, resident gather to scratch, six native calls | No | 34 | E1 | Bank and scratch |
| D, resident gather, batched kernels | No | 8 | E2 | Bank and scratch |

The 39 are zero fill, scatter, sum, argsort, divide, row index, count copy, 30 expert kernels, concatenate and index put. B and D replace the first seven and the index put with three gathers, because x is already its own sorted token. C2 keeps the seven.

**Memory.** One expert holds 3 · 896 · 1,280 = 3,440,640 BF16 values, or 6.5625 MiB. The bank is 420 MiB per layer and 4.512 GiB for 11 layers, which is 28.2% of the card. Headroom is unknown. Re-homing the loaded parameters as views of the bank removes the duplicate, needs a transient 420 MiB per layer and puts prefill on grade E1. Scratch for six experts is 39.375 MiB, shared by all layers on one stream. Gather traffic is 433.1 MiB per token and 153.5 GiB per page.

**Time.** Per layer and in µs, let a be the host period of one issue, β the elapsed time of the read beyond one period and p the cost of the 64-pass Python loop. With additive issue cost and a batched issue priced at a,

```
Δ_B = −(5a + β + p)       Δ_C2 = −23a       Δ_D = −(31a + β + p)
Δ_D − Δ_C2 = −(8a + β + p) ≤ 0              Δ_D − (Δ_B + Δ_C2) = −3a
Δ_C1 ≥ −(device time of the six expert kernels)
```

Multiply by N for a page. At a = 34 µs, 5a is 0.679 s (1.4%), 23a is 3.123 s (6.5%) and 31a is 4.209 s (8.8%). Each 100 µs of β + p is 0.399 s (0.83%).

**Claim 3, proved for one submitting thread.** Page time is at least the sum of host issue time. C1 keeps every issue, so it can shorten device time only. Routed experts are 330 of about 3,487 activities on a device that is idle for 90% of the page. The predicted C1 gain is zero.

**Coupling.** The factors do not separate. Memory arrives with resident routing. Byte risk arrives with grouping and is identical with or without the read, so the read buys the conservative alternative no safety. Time is superadditive by 3a because each single-factor arm pays for its own gather.

**Limits.** Without the read the device drains once per token and a step costs max(H, Q), with H the host issue time and Q the device time. Q is about 12.4 ms by the utilization proxy, plus 4.5 ms of gather traffic at an assumed 100 GB/s. Gains stop when H reaches that floor. Prefill has many tokens, ragged counts and real argsort ties, and stays native.

## Worlds the archive cannot rank

Each world gives the native segment 1,326 µs. Entries are µs per layer against A.

| World | a | β + p | Batched issue | B | C2 | D |
|---|---:|---:|---:|---:|---:|---:|
| S, free read | 34 | 0 | a | −170 | −782 | −1,054 |
| R, slow read | 26 | 312 | a | −442 | −598 | −1,118 |
| F, drain-paced | 10 | 936 | a | −986 | −230 | −1,246 |
| G, costly batch | 34 | 0 | 8a | −170 | +408 | +136 |

C2 is best in none. D loses only in G, or when grade E2 fails and vetoes both batched rows.

## Competing predictions and the smallest observations

| Quantity | Costly submission | Drain-paced |
|---|---|---|
| β + p per read | Tens of µs | Hundreds of µs or more |
| B against A | About 1.4% plus 0.83% per 100 µs | Follows N · β |
| C2 against A | 23a per read if a batched issue costs about a | Small |
| D beyond C2 | 8a + β + p per read | Most of D |
| C1 against A | None | None |

Two observations decide, and both belong to a later release. O1 reads a monotonic clock on each side of line 790 for one ordinary page, which gives β + p at all 3,993 sites. O2 compares batched against single-call output bytes for six experts on recorded inputs, with a scratch-address repeat for E1, and needs no page. O2 decides whether the 16 and 8 issue rows exist. O1 prices the read.

**Performance hypothesis.** The comparator is A in the same resident process. The unit is one exact page and the metric is synchronized page time over T. Any divergent expert byte, token or guard decision vetoes the row and is reported. A failed bank build or fallback call counts at native time plus setup.

**My prediction.** Mean β + p is under 120 µs, so the read alone is under 1% of the page. Batched and single kernels disagree, and if they disagree at all I expect thousands of changed values among the 73.6 million expert outputs of a page. B is then the only admissible resident schedule, worth roughly 1.4% to 2.4%, which sits beside the 1.93% range of five stock reads. That outcome supports a hold. A mean above 120 µs, byte equality across a full page of inputs, or a positive C1 gain would each falsify part of this.

## Closing note

Proved are claims 1 and 3 and the schedule inequalities as algebra. Conditional is claim 2. Disproved by example are three inferences, namely that barrier-free means faster, that reordered or masked recombination is exact, and that the archive ranks the schedules. Hypothetical are the uniform 34 µs period, the activity counts, the batched issue cost, the gather rate, the flip estimate and my prediction. Unmeasured are β, p, the period at mixture sites on an ordinary page, both byte grades, headroom and setup. This memo releases nothing.

Reservation `dbff4ff5474c26836fe2ae785ef710738ddb69bc`, evidence base `8af6d7eb753c9826024e785523071c142093790c`, archive `287db652faf967524798ed21b44e5fc6cc62688f`, checkpoint `0480966938291445591f69f08a13b041c073a96a`, runtime torch 2.13.0+cu130 by the worker manifest. Read from the worktree were the assignment and pins, the pinned config and `_sparse_base_impl.py` lines 503–824, the WP-0063 README, runtime audit and my own memo, the WP-0059 findings and the WP-0058 scalar fences. A ledger search displayed the other WP-0064 reservation lines. I opened no other WP-0064 role's material.

The turn allowed file reading and this one file. I ran no shell, Git, Python or hash check, could not open the compressed operator rows, and did all arithmetic by hand for Opus and Neon to recompute. Provider Anthropic, model claude-fable-5-2 through the Claude Agent SDK. Effort, session identifier and usage were not exposed to me.
