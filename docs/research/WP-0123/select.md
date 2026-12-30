# Can we certify a retry after a native newline?

At position 196 in each [near layout](../WP-0122/findings.md#a-shared-blind-spot), the repeat guard removed space. The highest remaining token was already a line feed (LF). Its grammar was viable, so the original watch never armed. An unfilled field followed by another block cost two order occurrences on each middle page. Can a retry use a different certified separator while keeping the original first decision?

## A narrow extension

[select(mode, ids, scores, piece, raw)](select123.py) uses the WP-0122 signature and result keys. All first decisions, all previously edited conflicts and every ineligible case use the [previous selector](../WP-0122/byte122.py). The [masks and completion proof](../WP-0118/policy.md#decision), [projection and fallback](../WP-0121/options.md#one-decision-on-one-history) and [ordinary byte exclusion](../WP-0122/byte.md#one-extra-exclusion) at `f80bd79f4bdfcc39252c4a83d3f987641d4b94bf` apply. Only the eligibility of a native LF for an alternative changes.

For a generated prefix of $j$ IDs, block a continuation seen after the final 34 IDs at any earlier index from $\max(0,j-1024)+34$ through $j-1$ inclusive. Let $U$ contain IDs surviving this rule and the native page guard. Rank $U$ from one in descending raw score order, smaller ID first on ties. The same prefix, scores and stable piece and byte callbacks must be used for every alternative.

Require the prior decision to be `viable_native`. This establishes a nonforced displacement in an open first-comma field of a text box. Additionally the page-only winner must be blocked ID 223 spelling exactly one ASCII space. The native and chosen ID must both be 201 at rank one spelling exactly one LF. A tab, two LFs, another ID with the same spelling or an undisplaced LF cannot open this search.

## Why the first witness matters

Viability established a possible **text** continuation. It never certified a token spelling. Before passing rank one, require a witness through the fork for LF itself. For example, the suffix IDs `19 14 8834 14 8834 63 128829` can spell `1,999,999]<FORK>`. Counting LF costs eight IDs, so the page needs at least nine slots including payload. On page two the total needs at least 24 including reserves. If the remaining page has eight slots, even a later compact choice cannot authorize passing the uncertified LF. A projected ban on ID 19 has the same effect. This witness never prescribes a generated digit.

Check each later candidate in order. Skip only a proved dead whole fragment or an irreparable ordinary byte sequence after an exact ordinary comma. A control or unresolved addition stops the search. For each viable candidate require the same spelling, length and projected repeat checks. Second mode takes the next certified ID. Horizontal mode passes certified leading whitespace containing anything outside space and tab. It admits an otherwise viable number without padding. Each returned alternative is distinct because rank one is excluded and $U$ has no duplicate ID. Every higher rank has been checked, establishing priority. On failure return the original rank-one dictionary, including null witness. Only `second_survivor` or `horizontal_survivor` indicates a new choice here.

## Four retained decisions

[The CPU check](select123_test.py) uses the frozen WP-0122 scores and prefixes at zero-based position 196. Each cell gives the ID and its one-based rank. The near alternatives are conditional. Far includes the first cancelled choice and the retained alternatives from the original trials.

| Layout | First | Second | Horizontal |
| --- | --- | --- | --- |
| Near | 201 at 1 | 271 at 10 | 262 at 17 |
| Inset near | 201 at 1 | 271 at 9 | 262 at 19 |
| Far | 201 at 10 | 271 at 24 | 262 at 44 |
| Inset far | 201 at 8 | 271 at 23 | 262 at 50 |

ID 271 spells two LFs. A distinct ID need not change the kind of separator. ID 262 spells two spaces. The [WP-0122 receipt](../../coordination/WP-0122/parts.json) lacks rank 15 on each near horizontal path. The [WP-0120 receipt](../../coordination/WP-0120/pieces.json) under the same tokenizer supplies ordinary ID 291, space then `b`. That addition cannot start a coordinate. Without this evidence the test requires abstention.

## Smallest discriminating comparison

Keep the original history until the caller observes the prescribed alarm. At equal near prefixes compare F with T to isolate the watch and T with G to isolate the alternative. At equal far prefixes compare F with R. Keep A as reference. A first-decision mismatch, changed far ranking or replay drift invalidates the comparison. Compare retained ordered occurrences, strict registration, loops and stops on both windows per distance. Count every rejected middle page as missing its two orders. An accepted double LF paired with a failed horizontal choice would defeat a preference for horizontal spacing there. No future score or successful continuation follows from a rank.

For $V$ scores the native retry adds one sort costing $O(V\log V)$ comparisons and $O(V)$ ranked storage, plus fragment and witness checks. Cache restoration, deferred output, alarms and any discarded model work belong to the caller. Reproduce with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0123/select123_test.py`.
