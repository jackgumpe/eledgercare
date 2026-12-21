# Can a decorated score call still prove that key lengths match?

The [first warm-up](../WP-0066/evidence/failure.txt) failed while the observer read a caller's local variables. PyTorch inserts a context wrapper around both [score and attention](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L380-L531). In the unwrapped example the caller owns the layer and S. In the real trace the next frame owns a wrapper. Moving to a different fixed depth would fail under a different wrapper count. The old test exercised only the direct call. No model defect follows from the failed observation.

The [complete protocol, symbols and proofs](../WP-0065/README.md) at `b47897bc74c2949b613920b83778f19ddd9276b9` and [runtime criteria](../WP-0066/README.md) at `e09a891b3e2f7df9033d24a5dffef6966b20659b` apply unchanged except for how the observer obtains the key-length proof. The first run has no candidate to compare. Retain its failure separately and admit only the first valid scored result from this series as the comparator. The time statistic, input matrix and all failure and non-generalization rules carry forward.

## Observe arguments at function entry

Assume the frozen single-threaded decode calls are sequential and monitoring misses no entry or return. Let i be the layer ID in 0…11, L the router key count, q the position tensor, and S the attention key count. Outside decode the observer has no active layer and no pending score. The only permitted sequence for a complete layer is as follows.

1. Enter decode on layer i. Reject nested entry.
2. Enter a single-query score on the same router i with no pending score. Save (i,L,q) without reading tensor contents.
3. On attention entry require the same layer, S=L from k_all, and object identity of q. Append the triple to the retained list and clear the pending score.
4. At layer return require no pending score and equality of the cumulative counts of entries and paired attentions for i. Clear the active layer.

By induction on completed layers, each accepted return added exactly one pair. At entry the two counts were equal, only one entry was added, and each attention consumes a distinct pending score. No score can survive its layer. The equality check excludes both omission and multiple pairs. With P prompt tokens and j the zero-based decode step, the existing post-call check still requires q=P+j=L−1 at every i in order. Thus q=S−1. The proof covers input observations only. It depends on the unmodified generator allocating a fresh immutable position per step and does not cover concurrent streams of requests.

For example, at P=32 and j=0 a length-33 router, a length-33 attention cache and the same q carrying 32 pass. A length of 34, a copied position, an unmatched score or a different router all fail. The offline regression uses shape objects and tests direct, singly wrapped and doubly wrapped calls. The chair separately exercises the installed torch.no_grad decorator with devices hidden. Neither check qualifies a real model run.

## Reproduction and limits

Run `python3 -I -B docs/research/WP-0067/check.py` with Python 3.12. It also runs the original negative suite. After a recorded run, replay with `python3 -I -B docs/research/WP-0066/audit.py docs/research/WP-0067/evidence`. The stock and lease entry points retain the old behavior with new paths, read-only VENV and separate release. They import the pinned WP-0066 prepare and audit functions. The observer is a separate copy with the pairing change above. No production, decoder, timing or evaluator changes. The smallest deciding experiment is the fresh excluded warm-up. Only if it passes all prior guards can the six assigned stock reads proceed. [Authority](../../coordination/WP-0067/assignment.md) · [Controls](../../coordination/WP-0067/plan.md).

The first offline test at `0f8f1b5dbeb4b3fcbf42c757933b0dba6d93de9f` caught the old audit module prepending its own directory to sys.path. The new runner imports uniquely named paired_observer and control_lease. The regression now imports the actual worker entry point without running it and verifies observer, release, preflight and attempt identities before exercising callbacks.
