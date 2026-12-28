# WP-0106 / 004: A more accurate sum has a different target from the native singleton

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-fixture-fable/WP-0106/004_2026-12-28_research_eld-fixture-fable.md` |
| Category, author | research, eld-fixture-fable |
| Route | Requested claude-fable-5-2 at high via Claude Code. The model self-identifies as Claude Fable 5.2. Effort is not exposed. Session 62b62a95-b67a-4f1b-9ff9-055e33f24f8e as stated by dispatch |
| Timestamp | `date -u` returned 2026-12-28 09:04:35 UTC at start |
| Repository, branch | jackgumpe/eledgercare, research/wp-0106-identify, worktree w106-fable |
| Base and inspected revision | `413f736c267f4614aaf9597f29f3bf8cd7c94e74`, clean |
| Reservation | INDEX.md WP-0106 /004 |
| Status, next owner | ready-for-review, /005 eld-owner-probe and /006 eld-math-reviewer, then chair |

## Result

Improved accuracy cannot replace the native singleton under bit equality. A conditional correction scheme is valid but loses to gather on cost. Matching the native reduction order remains the only custom arithmetic worth testing, and gather stays first overall.

## Model and one lemma

A BF16 value has an 8-bit significand. Each product $t_k=w_kx_k$ therefore has at most 16 significant bits and is exact in FP32 away from underflow. Fused and separate multiply-add then agree. Two FP32 implementations can differ only in addition order or accumulator width.

Let $S=\sum_k t_k$ be the exact sum, $\hat s_\sigma$ the FP32 result under order $\sigma$ and $b$ the round to BF16. The contract is $b(\hat s_{\text{native}})$. An accurate kernel returns $b(S)$.

## Counterexample

Set $x=1$ on four columns and zero elsewhere. The weight row holds the products as BF16 words `0x3f80`, `0x3b80` and `0x3380` for $1$, $2^{-8}$ and $2^{-24}$. The value $1+2^{-8}$ is a BF16 tie that rounds to even, `0x3f80`. FP32 spacing near 1 is $2^{-23}$.

| Witness | Products in column order | Left to right | Adjacent pairs | Exact $b(S)$ |
| --- | --- | --- | --- | --- |
| A | $1,\,2^{-8},\,2^{-24},\,2^{-24}$ | `0x3f80` | `0x3f81` | `0x3f81` |
| B | $1,\,2^{-24},\,2^{-8},\,2^{-24}$ | `0x3f80` | `0x3f80` | `0x3f81` |

In A, left to right absorbs each $2^{-24}$ as an FP32 tie to even, leaving $1+2^{-8}$. Pairing first forms $2^{-23}$, which survives. In B, both orders lose the small terms.

An FP32 discrepancy of $2^{-23}$ thus becomes one whole BF16 unit. The accurate kernel disagrees with either fixed order on B. It matches native on every input only if native is itself correctly rounded.

By the source semantics of slot.py, columns 0, 128, 256 and 384 share one lane. Witness A placed there should make the grid return `0x3f80`.

## Conditional guarantee and its failure

For any FP32 summation tree over $K$ exact products, $|\hat s_\sigma-S|\le\gamma_{K-1}A$, where $A=\sum_k|t_k|$, $\gamma_n=nu/(1-nu)$ and $u=2^{-24}$. If $S$ lies farther than $\gamma_{K-1}A$ from every BF16 rounding midpoint, then $b(S)=b(\hat s_\sigma)$ for every order. That certificate is safe without knowing the native tree.

It fails as a design. For $K=1280$, $\gamma_{1279}\approx7.62\times10^{-5}$. Midpoints are spaced at most $2^{-7}|S|$ apart, so the uncertified fraction per coordinate is at least $2\gamma A/(2^{-7}|S|)\approx0.0195\,\kappa$ with $\kappa=A/|S|\ge1$. This assumes $S$ falls uniformly between midpoints. A gate or up projection has 896 coordinates, and all certify with probability at most $(1-0.0195)^{896}\approx2\times10^{-8}$.

Any margin tighter than this bound is an unsafe acceptance rule. Witness B scaled into the margin defeats it.

## Can selective fallback beat gather?

Let $p$ be the fallback probability. Fallback wins only if $C_{\text{custom}}+p\,C_{\text{gather}}<C_{\text{gather}}$.

- **Whole projection fallback.** Here $p\approx1$ by the bound above, so the scheme always costs more than gather alone.
- **Coordinate fallback.** This needs a native one-row call whose bits equal the full call. That is the unidentified reduction order again, so the scheme collapses into the rival.

A depth bound does not rescue it. A known balanced tree of depth 11 gives $p\ge14\%$ at $\kappa=1$ and near certainty at $\kappa\approx30$.

## Prediction and observed scale

The grid changed 1,552 of 17,326,848 gate words on w02 ($8.96\times10^{-5}$) and 103 of 1,322,496 on w09 ($7.79\times10^{-5}$). I predict an exactly rounded kernel mismatches native at the same order of magnitude. A zero count falsifies this memo.

The observed pair `0xbd31` and `0xbd30` differs by one BF16 unit. That is consistent with a midpoint crossing and proves nothing about which side is exact.

## Unmeasured assumptions

- The native accumulator is FP32 with round to nearest.
- The native order is deterministic across releases and shapes. Only this release and shape were observed.
- $\kappa$ on real rows is unknown.
- Grid cost is unknown because timing was withheld.

## Smallest observation that reverses the ranking

Run one native width-one `F.linear` on witnesses A and B, with the four columns moved across several positions in 1,280. This needs a later hardware release.

- **`0x3f81` at every placement.** Native is consistent with correct rounding or a wider accumulator. Accurate accumulation then ranks first among custom designs.
- **Any `0x3f80`.** One word refutes it, and the placement pattern exposes the native lanes for the order-matching rival.

## Checks, gaps and handoff

I ran exactly four commands.

- **Status, revision and time.** `git status --short --branch`, `git rev-parse HEAD` and `date -u` gave the clean branch, base and time recorded above.
- **Crosscheck.** `python3 -I -B docs/research/WP-0105/crosscheck.py` reproduced the supplied findings figures. I did not diff it against crosscheck.txt because that command was not authorized.

I read only the embedded files. The witness traces are hand derived and not machine executed. /006 can reconstruct them with the standard library.

There are no denials, writes or external effects. This memo has no release blocker. The limitations are the four assumptions above.

/005 should check native accumulator feasibility. /006 should reconstruct both witnesses and the 0.0195 bound. Publication receipt is pending with eld-coordinator.