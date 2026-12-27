# Can a previous row supply the next ID?

A blank repeat-suppression mask rules out certain long repetitions. It says little about shorter runs. [WP-0096](../../WP-0096/history.py) found 6,121 empty masks with 35-ID suppression. Here we ask whether shorter suffixes predict enough first IDs to justify testing a two-position verifier. The serial Linux comparator chooses one ID per position. A second control guesses the last ID twice.

Run `python3 -I -B docs/research/WP-0097/proposals/probe.py` from the repository root with CPython 3.12. The standard library suffices. The [probe](probe.py) checks the joined document digest, all 16 linked output digests, trace choices and page order. Any missing input, invalid endpoint, failed check or incomplete window stops the experiment. No retries or omitted failures.

## A fixed causal predictor

Use [WP-0092](../../WP-0092/README.md) document 1, slots 17–32, once. Each three-page window starts empty. Let x be its generated ID sequence followed by one EOS (ID 1). The zero-based decision t sees only the last 1,024 IDs of x before t. Denote this tuple by p and its length by n. No prompt, other request, answer key, lookahead or remaining length enters either rule. Retain history across pages **within** the request.

For suffix lookup take the lexicographically greatest pair (k,e) satisfying

```text
2 ≤ k ≤ 8,    k ≤ e ≤ n − 2,    p[e−k:e] = p[n−k:n].
```

Slices exclude the upper index. Copy p[e:e+2], or abstain if the set is empty. This prefers longer keys, breaking ties by recency. Two IDs give the smallest multi-ID key and eight bounds the search. The 1,024-ID history matches the suppression window. These choices are fixed before scoring. One committed ID suffices for repeat-last. Neither rule drafts EOS.

Even overlapping copies are causal because the final copied index e+1 is below n. The generator queries an immutable tuple **before** reading the next choice. Induction from the empty tuple, appending only the current target and cropping at 1,024, gives identical proposals for identical prefixes. Tests vary the future including immediate EOS and probe both sides of the history boundary.

## What would a correct verifier buy?

**All starts.** N includes prefill and EOS. D excludes one prefill choice per window. The last of D decode decisions selects EOS. Across all D starts, A counts proposals, M counts first matches and P counts exact two-ID matches. Coverage is A/D. First and pair yields are M/D and P/D, counting abstentions as zero. EOS at either position defeats a pair. These starts can overlap.

**Disjoint rounds.** Start at t=1. S abstentions take a serial step. B attempts give a hypothetical verifier the last committed ID and just the first tentative ID. Compare its first guarded decision with that tentative ID. X misses keep only the target correction or stop. H hits allow the second target decision, including correction or EOS. F counts exact pairs there and Z counts second-position stops. The second guess is diagnostic only. With a hit indicator h, advance t by 1+h. The saved windows have headroom for two positions. A live implementation must check its limits first.

A miss invalidates the speculative continuation. A hit gives the exact prefix for row two **if** both rows reproduce serial computation, guards, cache state and stopping, with invalid work isolated and discarded. Under these assumptions each round consumes exactly 1+h reference decisions, partitioning the stream through EOS. Thus

```text
R = S + B,    B = X + H,    D = R + H.
```

D/R measures reference decisions per simulated round. H/B is the first-hit fraction among attempted rounds, undefined at B=0. Pool by adding counts before division. Show each window, all windows, and all except dense w02 to expose concentration. Compare w02 (pages 4–6) directly with w09 (25–27). This is one exposed synthetic register.

**Worked check.** After 2 3 4 5 2 3 the rule drafts 4 5. If 4 then EOS follow, the pair fails but a correct verifier can stop on row two. Five earlier serial decode steps and this round consume seven decode decisions. If 9 follows instead, row two is unusable. For 9 9 9 EOS, repeat-last matches at two overlapping starts but saves only one round.

## Decision and falsifier

Advance suffix lookup to a correctness test only if R beats serial D and repeat-last R both overall and without w02. A tie fails. Even success leaves time unresolved. Assume uniform serial cost d and attempted two-row cost b, in milliseconds, plus incremental total overhead L including lookup, repair and handoff. With common costs fixed, predicted saving is

```text
Dd − (Sd + Bb + L) = Hd − B(b − d) − L.
```

With B positive, b/d must be below 1 + H/B − L/(Bd) for d positive. At b=2d even perfect hits cannot win for nonnegative L. Real costs vary by position. No live verification, latency, OCR quality or generalization follows from this count.

First test one hit and one forced miss at the same saved prefix against the [native loop](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1130). Compare decisions, stop and the next resumed state against serial, including rollback. Any difference rejects that verifier. A passing check still needs paired complete requests against retained Linux replay, charging every failure and fallback. Keep the proposed history scheduling comparison separate.

Inputs are pinned at `b10a5e8260051c52ff26689c140989e2970e6884`. Assignment and source snapshot are at `5dec99d95364d5d0088a40a1328444ec5d5c1d07`. This offline proposal carries no runtime release.
