# Does the verifier need to ask the device for the same position 25 times?

**Try the checked host position first.** It removes a demand for immediate answers after each attention row. The next expert dispatch may absorb the entire wait. Keep the serial reference and the original warmed startup.

## Which operations depend on the answers?

After the 827-token prompt and t emitted IDs, the [generator](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1167-L1195) has already converted the guarded greedy choice to a host integer. Stop precedes streaming. A continuing choice goes to the callback before the next forward. On each cached call, even a hit, the [wrapper](../WP-0101/probe.py#L115-L149) reads the device position and input ID and checks them against host history and cache length. Keep both checks.

On a guess, [dual](../WP-0100/transaction.py#L51-L86) reads the base position again at entry, then after each attention call, before submitting the next row or combining outputs. Even for row two the check reads the base tensor. Only the attention input uses the incremented tensor. Removing those reads lets the issuer proceed sooner if a read blocked it. Stream ordering still constrains dependent kernels. The [expert loop](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L790) still needs counts on the host for each routed row, and argmax still determines which branch survives. Audit digests introduce further transfers outside timing.

## Safety condition and a way to break it

Set p = 827 + t − 1 once from the checked wrapper. Keep entry length p and branch identity checks. For layer i from 0 through 11 and row j in {0,1}, require that layer's length equals p + 1 + j after attention. Row zero appends once to length p. Row one starts from that updated layer by fork or reseeding and appends once more. Later layers can still have their original lengths. Never substitute a global length. If the base tensor stays p, each replacement has exactly the original truth value. Keep device position arithmetic, masks and rejection unchanged.

At t = 69, p = 895. Suppose a stray write increments the base just after the first attention while its length is 896. The old check expects 897 and stops. The host check accepts 896. Row one could now receive position 897 instead of 896. Restoring the base later defeats an end-only reread. This constructed fault disproves unconditional equivalence. Inspect every consumer for writes, aliases and stream ownership. Inject this fault in an isolated test and reject any unexplained mutation.

If stronger observation is required, record the base into 25 distinct same-stream device slots at the old read sites. Keep immediate host length checks. Before returning either branch, transfer the vector once and require every sample equal p. This catches the transient above, at the cost of 25 device writes and one blocking transfer per guess. It delays failure and misses a write restored between samples. Require safe intermediate execution and private disposable state, or retain the original checks.

## How much could this explain?

Let D count post-prompt decisions through stop, B guesses and H useful hits. Each hit saves a round. Each discarded guess adds one row. Thus rounds equal D − H and physical rows per layer equal D + B − H. On [dense](../WP-0101/findings.md), 2,878 decisions, 1,326 guesses and 981 hits give 1,897 rounds and 3,223 rows. Removing 33,150 position reads leaves 35,453 routed count reads at eleven routed layers per row. These are source counts. For n matched pairs the saving per removed read needed to close the total gap is sum(predictive seconds − serial seconds) / (25 n B). It was 0.396 ms dense and 0.463 ms short. No individual wait was measured.

## Smallest informative comparison

After the mutation test, compare unmodified prediction with host checking on the dense window in both orders, with matching serial controls. Preserve warm-up, fresh streams, guesses, corrections, first-row stop and callbacks. Audit staged and retained states separately. In a diagnostic pass time the old read sites, next expert read and next choice. A downstream increase with flat request time challenges the saving hypothesis. Use uninstrumented paired render-through-cleanup seconds for the decision. Require faster host checking in both pairs to expand. Count every attempt. A failed control is inconclusive, any candidate discrepancy blocks advancement. If host checking fails this screen, isolate extra physical row work before pursuing further barriers. Two pairs cannot establish general speed.
