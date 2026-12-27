# Can one cached DASH call make two exact OCR decisions?

Test one proposed token against the [retained Linux worker](../../WP-0092/README.md) before investing in a longer draft. A correct proposal would let the second row decide one more ID or stop. **Passing two IDs to the existing forward breaks the cache contract even with a perfect proposal.** The first useful experiment isolates this verifier from proposal quality. The separate timing comparison for moving the host history scan can proceed independently.

## Why a two-ID forward changes the problem

The source labels below point to [U, generation](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt), [D, DASH](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt) and [B, base layers](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt). The batch stays at one. Width means consecutive query positions within that request.

* U 667–693 asks for fresh page coordinates when width exceeds one. A text-only pair lacks image tokens and triggers the fallback in B 2540–2543. U 499–513 also rebuilds the prompt page table from that pair. For two text IDs the apparent prompt image page count becomes zero.
* D 232–241 dispatches width two to prefill, even with a populated cache. D 185–201 appends main keys and values, but D 436–445 computes block count from query length and assigns only the new router keys. If reached with 895 old positions, this would leave 897 main keys, two router keys and one scoring block. Singleton decode at D 509–529 would have 897 of each key and 29 blocks after both inputs. An earlier failure would also disqualify direct reuse.
* Changing this branch alone misses the Linux interventions. [Summary reuse](../../WP-0074/reuse.py#L21) enforces singleton shapes and layer order. Its [scorer](../../WP-0070/bench.py#L59) slices only query zero. [Graph replay](../../WP-0091/replay.py#L130) requires BF16 shapes (1,1,1280) and (1,1,128) for hidden and rotary inputs. [The observer](../../WP-0067/paired_observer.py#L106) classifies longer queries as prefill. U 1167 projects then selects only the final logit row.

## A conditional implementation

Write x for the t emitted IDs, indexed from zero. The prompt has S IDs. After prefill chooses the first ID and while generation continues, the last emitted ID u = x[t−1] is pending as input. At entry, the main and router histories contain p = S+t−1 positions, through x[t−2] when t ≥ 2. Let C include these histories and all continuation state. One serial forward F(C,u) produces raw vocabulary logits z and updated state C₁. Let G(x,z) apply the native guards to a private row and take the first maximizing ID. The serial decisions are

    (z,C₁) = F(C,u)         a = G(x,z)
    (w,C₂) = F(C₁,a)        b = G(x followed by a,w)     if generation continues

For a tentative nonterminal ID d, implement a **separate cached decode** returning both rows and both state boundaries from inputs [u,d]. Require row zero and C₁ to agree with the serial first step independently of d. Require row one and C₂ to agree with F(C₁,d) when d = a and the second decision is legal. If a differs, retain C₁ only, publish a and resume with a pending. If a matches, accept the second target decision even if it differs from a second prediction. C₂ contains d, with b still pending if nonterminal. This follows by direct substitution into the two equations. A parallel update using a stale guess for a has no right to publish b. Even a later matching ID cannot repair its conditioning prefix.

**Keep the two position systems distinct.** For absolute position j in {p,p+1}, use width 1+floor(j/32) in blocks, eligible remote block indices 0 through floor(j/32)−4 intersected with the row's image mask, with the native empty-intersection fallback. Every such block ends at or before 32 floor(j/32)−97 < j, so the second key cannot enter row zero via a remote summary. Local attention uses keys in (j−128,j] with zero bias and overrides overlapping remote bias. Retain the full top-16 Entmax window before selecting 12, including native ties and invalid slots (D 346–362, 391–417, 465–481). Avoid even padded changes of width in the first parity test.

Advance the image mask once per **consumed** ID (U 517–528). Its page index is cumulative markers minus one minus prompt image markers. Per-layer rotary state reserves page zero. A marker increments the page with clamping and resets its token coordinate to that page's prompt count. Other IDs increment the token coordinate (B 1479–1489, 2558–2568). Preserve main and router rotary transforms. Stage independent per-layer KV, router keys, lengths, page state, module attributes and summary refreshes. Save C₁ before speculative updates and commit only its matching branch. A KV crop cannot undo a page advance. Keep cloned graph outputs safe from buffer reuse and count all physical work, including rejected rows.

**Guards and callbacks follow decisions.** U 583–623, 1140–1205 first masks repeated 35-grams in the last 1,024 generated IDs, then advances the page guard over newly emitted IDs only. With three expected pages, too many markers retain only EOS. Otherwise reaching 20,000 tokens since a marker retains only the next marker or, on the last page, EOS. Otherwise fewer than three markers suppress EOS. Retention copies the already masked score. Never restore a banned ID. Apply this order and native argmax separately at each valid prefix. Stage scanned count, marker count and page length with that prefix. A discarded row cannot advance them.

EOS (1) records a choice and stops without append, streaming or forward. Each committed non-EOS gets one append and streamer put before testing S + emitted count ≥ 131072. The 24,000-choice loop can consume its final non-EOS input if that context check permits, then exit with finish reason `length`. Keep singleton behavior near either limit. Restore settings and end the stream once, including cleanup on failure. Track logical choices separately from physical forwards and tentative rows. The [choice clock](../../WP-0086/chronology.py#L16) observes U 1177 even for EOS. Preserve safety hooks. A new observer needs independent validation.

## The smallest test that could reverse the recommendation

Use the [saved w09 output](../../WP-0092/evidence/output-25.json) and [choice trace](../../WP-0092/evidence/trace-25.json) as a script for a future test. The offline check finds 209 overlapping starts with two decisions remaining, seven width changes and two page changes. It reconstructs states from IDs, without access to cached tensors or logits.

| t | Inputs with correct first draft | Serial choices | Discriminator |
| --- | --- | --- | --- |
| 69 | 40673, 201 | 201, PAGE | Positions 895 and 896 cross from 28 to 29 blocks |
| 70 | 201, PAGE | PAGE, 128828 | Eligible image blocks change from 0–8 to 8–17 |
| 141 | 201, PAGE | PAGE, 128828 | Third marker lifts EOS suppression for row one |
| 209 | 11120, 64839 | 64839, EOS | Two choices, one appended ID |
| 210 | 64839, arbitrary text | EOS only | No observable second decision |

Start at t=69. Reconstruct identical prefixes independently for a serial control, a repeated control and two trials. Teacher-force 201 in one trial and PAGE (128827) in the other. In the wrong trial consume only 40673, emit 201, then resume serially. If the draft survives, at position 896 its page and token coordinates are (2,274) instead of (1,343), despite equal length. The real marker at position 897 would then advance the page twice. Check both continuations through that marker and the next choice. Expand to the other rows only after this passes.

A causal mask proves no numerical parity. BF16 projections, expert grouping (B 751–824), router ties and FP32 softmax reductions may change with shape. An earlier [Windows batch contrast](../../../coordination/WP-0023/decision.json#L84) changed 516 to 518 at step 84. That is a warning about exact IDs in a different experiment. Start by retaining singleton attention slices, router replay and head projections inside each layer or output stage while trying paired pointwise work. Compare the first divergence in per-layer states, routes, logits before and after masks, IDs and callbacks. An unstable control withholds inference. Require byte parity for live continuation tensors and scores as a conservative diagnostic. Any divergence blocks this implementation pending explanation, even if the text matches. Matching these cases cannot certify every prefix.

The strongest objection is cost. Maintaining separate row shapes, exact rollback and duplicate graph submissions could consume the saving. Only after parity should a causal proposer face matched whole requests against retained singleton replay. Include proposal misses, abstentions, rollback, setup and cleanup. A fall in forward count alone cannot establish a latency gain. No timing or deployment claim here.

## Offline reproduction

From the repository root run `python3 -I -B docs/research/WP-0097/verifier/check.py`. The [script](check.py) pins source and trace bytes at dispatch `5dec99d95364d5d0088a40a1328444ec5d5c1d07`. The [Linux reference](../../../coordination/WP-0092/plan.md) uses Unlimited-OCR-2 revision `0480966938291445591f69f08a13b041c073a96a`. No model code runs in this check.
