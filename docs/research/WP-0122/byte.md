# Can the search pass a missing fragment at this comma?

On the earlier shifted page all three [WP-0121 searches](../WP-0121/options.md) stopped before trying a separator. The [byte result](../WP-0119/bytes.md) suggests one change. When an ordinary candidate cannot be decoded, keep scanning only if its exact bytes already make a valid UTF-8 continuation impossible. This can expose a candidate for the original rule B, a retry or a horizontal separator. It cannot establish that a box or page will succeed.

## One extra exclusion

Use [select(mode, ids, scores, piece, raw)](byte122.py) at one actual generated prefix. The [original masks, first-comma test, rectangle bounds and reserves](../WP-0118/policy.md#decision) and [WP-0121 ranking, witnesses and fallback rules](../WP-0121/options.md#one-decision-on-one-history) at `d55bb7d31355bbaf30fc84ddf908631a04da29fd` still apply. The sole changed premise is that an unresolved fragment can sometimes be proved impossible by bytes. Never extend the trigger itself.

B must first reach its ordered search. This proves that the repeat guard displaced a preferred space at the first comma of a text box and that the native ordinary replacement is impossible by the **old text test**. In particular an undecoded native winner stays undecided even if its bytes would be invalid. In the ordered search a control stops before any byte query. For a candidate ID $k$ with `piece(k) is None`, require all three conditions.

1. The last generated ID independently spells exactly a comma.
2. Its ordinary ByteLevel bytes are exactly hex `2C`.
3. The whole ordinary byte string `raw(k)` is [irreparable by the UTF-8 test](../WP-0119/bytes.md#general-byte-check).

The caller supplies stable pieces and exact raw bytes from the same tokenizer. Unknown or added IDs have no raw evidence. A fused final piece such as `55,` fails condition 1. Never substitute a string for missing text. The caller records both callbacks, checks contextual decoding and owns any deferred output, alarm or rollback.

## Why exclusion preserves priority

ASCII comma is a complete scalar and cannot be a continuation. Start with zero pending bytes. The [pinned classifier](../WP-0119/bytes119.py) accepts ASCII and legal leaders, checks each required continuation and restricts the second byte after E0, ED, F0 and F4 to rule out overlong forms, surrogates and values above U+10FFFF. A violation fixes an invalid byte at a position whose role is determined by the preceding bytes. Appending any suffix leaves the violation intact. If the only issue is missing continuations, each pending range has a legal minimum and the remaining bytes can be completed. Thus `C2` stays unresolved because `C2 A0` is nonbreaking space. Even `C3` stays unresolved under this encoding-only rule. Valid bytes with unavailable text, replacement glyphs alone and uncertain structure also stop the search. The proof concerns strict UTF-8, without claiming all lossy readers behave alike.

Enumerate the same post-guard scores descending, smaller ID first on ties. Keep every position in the one-based rank. Since each new exclusion is proved impossible, the first remaining certificate retains priority. An earlier unknown still blocks every later choice. Second mode passes the first certified survivor only and falls back to that exact **byte-enabled** first decision if unavailable. Horizontal mode allows only spaces or tabs in leading padding and falls back to native. Both new scans retain the previous projected witness ban checks. A spelling is evidence of feasibility. No subsequent digit is forced.

## A worked prediction and its limit

[The test](byte122_test.py) uses WP-0118 slot 8 at position 196 and the [saved tokenizer receipt](../../coordination/WP-0120/pieces.json). At `<BLOCK>text[55,` the first eight survivors fail the text test. Rank 9, ID 227, is ordinary byte `82` in hex. It cannot start a scalar. In another context it could finish `C2 82`. Original B kept ID 343. Passing rank 9 exposes newline ID 201 at rank 10 and two spaces ID 262 at rank 37. The latter wins a tie with ID 509 by ID order. The receipt verifies both conditional extensions through the fork. No later score was reused.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0122/byte122_test.py`. Beyond B the selector may repeat one vocabulary sort and scan. The byte test adds linear work in queried byte lengths, with cached lookups. Record actual ranks, barriers and discarded model steps.

First compare original B and byte-only B on the same shifted input. Failure to expose newline on an identical prefix and vector falsifies the selection prediction. Count rejected pages as missing every order on them. If newline leads to a restart, compare the retry and horizontal histories independently against A. A useful newline would distinguish waiting from always restricting padding if only the former keeps a registered page. The prospective four layouts may contain no such conflict. Retain nontriggers, failures and normal stops in the comparison.
