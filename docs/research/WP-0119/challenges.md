# When is a byte impossible, and when is a repeated number correct?

The [previous moved run](../WP-0118/findings.md) left two questions open. B abstained at ID 227 because its text was uncertain. A restored a space and blocked the old top 131, but the new top 278 already led. The [CPU adversary](challenge119.py) tests a byte diagnostic separately from the unchanged [selector](../WP-0118/policy118.py) and [scorer](../WP-0118/grade118.py). It supplies no corrected B to generation.

## A byte is interpreted at its starting boundary

At a verified complete boundary a nonempty fragment is complete if it encodes a sequence of Unicode scalar values in strict UTF-8. A proper unfinished prefix with some completing suffix stays unknown. A prefix no suffix can complete is impossible. Unverified boundaries and unsupported inputs stay unknown.

The test constructs the legal language from every scalar, excluding surrogates, and records a finishing suffix for every proper nonempty scalar prefix. A one- or two-byte word can finish either one scalar or two ASCII characters. An unfinished word of this size is either a scalar prefix or ASCII followed by a legal lead. These cases exhaust the possibilities because a scalar occupies at least one byte. Every other such word has already contradicted a required byte. A suffix cannot change an earlier byte. The test also prepends valid text, inserts ASCII where a continuation is required, and attacks overlong encodings, surrogates and out-of-range values. This is finite coverage of short words and selected longer contexts.

Under the [archived ByteLevel mapping](../../coordination/WP-0118/byte-parts.json), IDs 129 and 227 encode U+0082 together as hex `C2 82`. Each fragment alone displayed U+FFFD. The consequences differ.

| Bytes | Expected interpretation |
| --- | --- |
| `C2` | Repairable lead, unknown |
| `82` after the ASCII comma | Impossible start, since its leading bits are `10` |
| `E2 80 82` | U+2002, a space accepted before a digit |
| `E1 AA 82` | U+1A82, decimal two |
| `EF BF BD` | Complete U+FFFD, illegal as this field |

Thus rejecting any fragment displaying U+FFFD or every token ending in `82` loses information. The same last byte can finish a legal number. The receipt supports the case after this comma under its pinned mapping. It does not prove the state of an arbitrary tokenizer or boundary.

## One history, opposite placement outcomes

Take generated IDs before zero-based position 196 of [WP-0118 moved A](../WP-0118/evidence/output-7.json). Both Cedar and Maple legitimately contain order 701. The 34 IDs before 70 and 196 match. The earlier continuation is space then 131. The native 1,024-ID window therefore blocks space. Restoring it shifts both matching slices forward one, keeping their gap 126 within the inclusive limit 990. The next ban now includes 131. Changing the last left coordinate from 55 to 56 breaks this exact repeat.

For a **constructed** score order, let space lead an illegal opening parenthesis fragment and then newline. S takes the illegal fragment. A takes space. B takes newline. After either separator let 131 lead 278. A now takes 278 and B keeps 131. Give those choices the corresponding constructed vertical spans 278–313 and 131–165. Both readings retain both genuine occurrences of 701. The earlier aligned reference accepts the second span, and the earlier moved reference accepts the first. The tops differ by \((278-131)\times1224/999\approx180.1\) PDF points. These are control outcomes on the earlier layouts. The saved B abstained, and the synthetic rankings are independent of its actual scores.

Copying the same 42-ID Maple order block twice or three times instead also preserves the prefix through 195. No causal rule seeing identical history and scores can tell which continuation is intended. A refuses another exception for that key. The scorer must flag both excess copies and withhold a pass even when the token loop alarm stays silent. That alarm requires **three consecutive** copies of a period from 1 to 64 IDs. Counting expected text occurrences per page catches two.

## What a native control must show

Require separately identifiable orders and the actual repeated header context at the following order. Record earlier and current indices, exact matched IDs, page-only and masked winners, space exclusion and illegal native append. A merged block, a one-ID mismatch or a viable survivor leaves the targeted conflict unexercised. On an eligible fresh A path inspect the next page-only winner, exclusions and actual choice. If the old number was already losing, its exclusion cannot explain a changed winner. If it was winning, compare the full field and box to the correct reference, including alternative spellings and tolerances. Keep missing orders, extra copies, loops, abstentions, skips and stop failures visible. No local byte or syntax test proves recovery.

Run from the checkout root after integration. For the separate chair archive append `--policy "$HOME/eLedgerCare-Speed/WP-0119/edge/bytes119.py"` to the second command.

```bash
sha256sum --quiet -c docs/coordination/WP-0118/offline-inputs.sha256
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0119/challenge119.py
```
