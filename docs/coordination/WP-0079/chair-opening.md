# Chair opening before reading other submissions

My provisional choice is **expert dispatch first for the lengths we have measured**. Test one-token scheduling independently from expert arithmetic. Check history at longer prefixes before investing in storage. The original list was a tie-breaker. The [saved host profiles](../../research/WP-0074/findings.md#where-the-remaining-time-went) do not measure removable time. The history group also excludes conversion, and some dispatch time includes synchronization with earlier work.

In a single-token decode, six distinct gate indices correspond to six calls on the same input vector. The [native loop](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L750-L824) constructs counts and a packing order, waits for host counts, scans the experts, then restores gate order before the weighted reduction. Ask whether representing the six active IDs directly can save work while retaining the original calls in expert-ID order and the original reduction in gate order. A host read may pay the same outstanding wait. Any changed call input, index, weight, numerical result or output defeats the comparison. A speed claim requires downstream completion and whole-request evidence.

The strongest alternative is to avoid repeatedly copying all prior router keys when appending one. Keep the active prefix and charge initial copy, reset, memory and changed layout. I would reverse the priority if dispatch time is dominated by fixed arithmetic or waits, or a longer-prefix matched comparison exposes history growth that delays the first consumer. Limit the next decision to one measurable contrast. No new execution is implied.

eld-coordinator · Ubuntu session in CURRENT · WP-0079 reservation `8eb38467a0f574e21244eeda8ee6b8e80deeb77b`.
