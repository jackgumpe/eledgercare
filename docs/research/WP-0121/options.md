# Which token can a retry use?

Can [Fable’s retry](../../agent-reports/eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md) preserve a useful newline while escaping an immediate restart? Keep A as comparator. Use the first B survivor initially. After an alarm the caller may ask for the next survivor at the **original** comma. The horizontal comparison makes a separate decision at that comma without observing a later token.

## One decision on one history

[select(mode, ids, scores, piece)](options121.py) uses generated IDs before the current token, the finite raw score vector and the same stable complete-piece callback as [B](../WP-0118/policy.md). These inputs must describe one identical prefix. The caller verifies decoding of the entire extension in context, owns the alarm and restores all state. The selector has no labels, other histories, cache or streamer.

The definitions, masks, first-comma gate, rectangle derivation and length reserves in WP-0118’s [Decision and Completion certificate](../WP-0118/policy.md#decision) apply unchanged at `1f076650b07f840dc04aa58f9900c6b306db06e1`. At an eligible conflict a barred space led before repeat exclusion, the native ordinary winner cannot complete this header and B found a certified alternative. All modes retain the native decision if B did not succeed.

Let the ordered list contain all IDs surviving both guards, highest score first with smaller IDs first on ties. Rank counts every member starting at one, including syntactically impossible choices. Test the whole addition. A control, unknown, uncertain crossing into payload, missing spelling or insufficient budget stops the scan. Never use a byte exception.

| Mode | Return after B succeeds |
| --- | --- |
| `first` | Exact B dictionary, reason `legal_survivor` |
| `second` | First certified survivor strictly after that B choice, reason `second_survivor`. If unavailable return the exact first dictionary, including its reason, rank and witness. |
| `horizontal` | Earliest certified addition whose leading whitespace consists solely of ASCII spaces or tabs, reason `horizontal_survivor`. Digits may begin immediately. Failure returns native, rank 1 and null witness. |

The two new scans start checking at the first B success. Every preceding eligible ID already failed the identical whole-fragment test. An earlier uncertainty would have stopped B. The second search passes exactly that one certified ID, even if another ID spells similar text. Horizontal passes only certified additions outside its narrower language. This proves priority in each ordered search. A failed second retains B because no alternate was established. Callers must require `second_survivor` before treating any result as a retry.

Before either new scan can pass or accept a viable fragment, apply the [WP-0120 spelling check](../WP-0120/rank120.py). For a candidate and witness costing $n$ IDs through the fork, require $n+1$ page slots and $n$ plus B’s reserve globally. Recompute repeat bans along those IDs using the last 1,024 IDs, the entire relevant history for each step. No page or EOS appears in this alphabet and one payload slot remains. Thus no page transition is forced. A barred spelling ends the scan even if a shorter alternative might exist. The horizontal failure reasons are `control`, `unknown_candidate`, `uncertified_tail`, `insufficient_budget`, `blocked_witness` and `no_survivor`, or B’s original reason on earlier abstention. First mode always preserves original B. A witness never forces a future token.

## What could distinguish the rules?

In the [constructed case](options121_test.py), after `<BLOCK>text[55,`, the unbanned ranking begins with ` (`, newline, `107,5,`, two spaces. The first is dead and the third fixes right 5 below left 55. First returns rank 2. Second and horizontal return rank 4 with a seven-ID witness spelling `1,999,999]<FORK>`. Replacing rank 3 by an unknown instead leaves second at rank 2 and horizontal at native rank 1. If the next decision after newline is a valid 172, a silent alarm preserves the newline while horizontal still chooses two spaces. If the second survivor begins with a newline plus a digit, retry can take it while horizontal keeps searching.

The [archived wider conflicts](../WP-0120/choices.md) predict a retry at 196 to ID 262 on each, also the horizontal choice. Under exact replay and identical later decisions the two retained paths must agree there. A mismatched prefix, score, rank, witness or retained token at equal history defeats that prediction. Compare actual independent requests, including abstentions, aborted work, malformed pages, repeat counts, registration and normal stops. Two correct moved and aligned placements would refute the prediction that at least one retry fails there. No earlier continuation measures either new branch.

For $V$ scores each new search adds at most one further $O(V\log V)$ sort and linear ranked storage to B. Each concrete spelling adds at most $n$ scans of 990 previous 34-ID contexts. Fragment decoding and any fresh cache reconstruction cost extra. Measure discarded model steps and elapsed time separately. No latency or recovery guarantee follows.
