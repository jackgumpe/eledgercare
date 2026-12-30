# A restart alert can come too late

Can B preserve the successful double space without accepting another abandoned box? **Test horizontal spacing at the original conflict first.** Keep A as comparator. A retained 6/6 orders per [wider window](../WP-0119/findings.md). Unchanged B retained 4/6. Retain all B checks but restrict leading whitespace to ASCII spaces and tabs, allowing spacing alone. The strongest rival requires a decimal immediately after optional reader whitespace. That removes one way to stall, with a risk to the earlier success.

## Scope and invariant

Carry forward [B's guard sets, tie rule, whole-fragment test and budget](../WP-0118/policy.md). Arm only when B actually changes a decision at a verified first text-box comma and its stable, nonempty append consists entirely of reader whitespace. Bind to this request, page, block and actual prefix. At the very next decision apply both native guards first. Preserve **every winner** except a verified literal structural ID 128828, `<BLOCK>`, in this still-open header. The exception requires a distinct release. B today keeps that winner and the [recorder](../WP-0118/probe118.py) requires displacement by a repeat for an edit. A new recorder would have to admit and log this second reason separately.

Why allow this exception? The [grammar](../WP-0015/astra/formats.py#L66) after the comma permits whitespace then requires a decimal. A literal `<` irreversibly prevents a match starting at the first marker. The [strict reader](../WP-0086/headings.py#L27-L40) requires as many complete headers as literal block markers. Each match starts at a distinct marker, so one lost start defeats equality for every suffix. This proof depends on stable contextual bytes, a real text opener and that reader. A later block after completed markup and payload can be entirely valid.

On that single alert, inspect remaining **guard survivors** by descending score, lower ID first. Require top progress, so even a certified whitespace-only alternative is ineligible. Reject proved impossibilities only otherwise. Use [closed-boundary bytes](../WP-0119/bytes.md), the entire append and B’s verified spelling through the fork with payload and termination reserves. Take the first certified candidate. An unresolved higher piece, unsupported special, other control (including ID 0, PAGE, EOS or FORK), uncertain payload crossing, missing certificate or insufficient budget ends the search with the original winner. Never skip these to reach a lower digit. Corrupt scores or empty native support still invalidate the record.

Expire after this decision, including abstention. Drop on stale state, forced transition, termination, cancellation or uncertainty. Respect stops immediately. No retry, witness injection or rollback. At most one extra edit per armed box. Nothing prevents another malformed choice later.

## Three observed transitions

[Offline checks](watch120.py) bind both events to generated prefixes and recompute exclusions. Positions count from zero. The only ban at each first decision was space 223. All three next exclusion sets were empty.

| Saved B path | Actual choice | Next native winner | Watch |
| --- | --- | --- | --- |
| [Dense](../WP-0118/evidence/scores-2.json) | 864 · two spaces | 865 · 883 | Keep |
| [Aligned](../WP-0119/evidence/scores-3.json) | 196 · newline | 197 · block | Alert |
| [Moved](../WP-0119/evidence/scores-5.json) | 196 · newline | 197 · block | Alert |

Thus two alerts, zero demonstrated repairs. The dense path retained 66/66 orders. Requiring a digit at 864 would discard its successful spelling if a replacement were certified. Conversely, an unknown higher alternative at 197 could defeat the watch even if a digit were certified at 196. Neither branch inherits the other's later scores.

## The next barrier changes my preference

I initially favored the one-step watch. The chair’s **preliminary** [rank replay](https://github.com/jackgumpe/eledgercare/blob/5fc9b445cde9f4fa02e12cf271dbdb1ef1f76d0d/docs/research/WP-0120/rank120.py) reports PAGE at rank three after the winning block in **both** 197 vectors. That is a permitted page transition, even if the unfinished page would fail. The watch must abstain twice. Extra time cannot remove this barrier. Even ignoring controls, the first decimals at ranks 22 and 15 respectively start with 1. Allowed tops then lie in {1}, 10–19 or 100–199, missing [moved 314–326](../WP-0119/layout.md). This is a diagnostic, never a selection input.

At 196 the chair reports two spaces, ID 262, at ranks 44 and 12. That spelling preserves the dense rank-two choice and leaves both top bands reachable. These ranks await independent review. There is no saved 197 vector following 262 on either wider layout. The watch remains useful for logging. A restart after two spaces would refute the proposed protection immediately.

## When longer tracking helps

Compare four decisions as a stress case. Track only whitespace then an unfinished top of 0–998. Retire on its comma, any crossing, unsupported append or expiry. After digits, progress may also fix the value with a comma. For example, newline, space, block defeats one step and alerts on step two under four. Newline, `1`, comma, block defeats both. Tracking through the fork needs separate right and bottom bounds and close-marker state. Any finite horizon can expire during whitespace. Neither saved restart needs a second step.

For horizon `H` the watch inspects at most `H` existing decisions, with constant incremental field state (the toy reparses buffered pieces). One alert may transfer and sort `V=129280` scores, costing `O(V log V)` comparisons and `O(V)` storage plus contextual certification. No extra model call is required at selection. Total continuation length and latency can change. Rolling back to the comma after `H` speculative calls could waste all `H`, requiring an exact cache and routing snapshot or prefix replay, guard and page counters, stop state and deferred streaming callbacks. An externally delivered token cannot be withdrawn.

Verify both 196 certificates and dense and A controls first. Count abstentions as misses. Favor immediate digits if only they cover both layouts and retain the controls. If released later, require fresh complete runs against A and B, both wider windows and dense. Loss of any registered order, added copy, failed stop or incomplete page defeats success. Measure scan depth, elapsed time and generated length per request. No placement follows from a legal digit.

Reproduce at the [closed inputs](https://github.com/jackgumpe/eledgercare/tree/411725508bacac3a407bc06f890e4edad21159fe) with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0120/watch120.py` from the root. Ranked alternatives in the executable are constructed only.
