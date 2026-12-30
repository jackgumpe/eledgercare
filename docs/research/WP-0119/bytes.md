# Can the moved order pass ID 227?

**At the first comma in this saved header, yes.** B could have ruled out one more survivor with certified bytes. B actually abstained and kept ID 343. The next candidate admits a legal header. We have no evidence of a recovery following that candidate.

## The observation

At generated position 196 (zero based) of WP-0118 slot 8, the final 34 IDs matched the 34 before position 70. The repeat guard removed space, ID 223, which led at 40.75. Page two forbade EOS, ID 1. Reapplying those two exclusions in sequence to the 129,280 archived float32 scores reproduces both guard digests and the issued vector. Rank the remaining finite scores from highest to lowest, smaller ID first on a tie.

| Rank | IDs in order | Decoded pieces | Scores |
| --- | --- | --- | --- |
| 1–4 | 343, 16, 14, 285 | ` (`, `.`, `,`, ` f` | 14.625, 13.9375, 13.625, 13.625 |
| 5–8 | 260, 710, 288, 565 | ` a`, ` all`, `ing`, ` -` | 12.9375, 12.9375, 12.8125, 12.1875 |
| 9 | 227 | uncertified | 11.75 |
| 10 | 201 | newline | 11.4375 |

After `<BLOCK>text[55,`, the reader needs optional whitespace and a decimal digit. Each of the first eight pieces already fixes a different first nonspace character. B then saw an unknown fragment and stopped. The logged decision rank 1 describes its fallback. ID 201 was absent from its lookup table.

## What the receipt adds

The [post-run extractor](../../coordination/WP-0118/boundary118.py) checked the tokenizer SHA-256, ByteLevel decoder and absence of ID 227 from added tokens. The [receipt](../../coordination/WP-0118/byte-parts.json) records raw one-symbol pieces U+00C2 and U+0124 for IDs 129 and 227. ByteLevel leaves bytes 33–126, 161–172 and 174–255 unchanged. It maps the other bytes in increasing order to code points starting at 256. Thus U+0124 at offset 36 maps to byte 130, hex `82`. As a cross-check, U+0082 encodes to those two IDs and decodes back. Its canonical bytes are `C2 82`.

The last token is a complete ASCII comma, confirmed by both the archived pieces and contextual decode. Byte `82` can only continue an open scalar. At this boundary any suffix leaves the invalid first byte in place. Replacement decoding emits U+FFFD here, which also fails this field. This inference depends on exact pieces, mapping and boundary. Both isolated IDs display the same replacement glyph, yet `C2 A0` completes a legal space. The byte `82` after `C2` also succeeds as UTF-8. A display glyph or unverified structural token supplies no byte certificate.

## General byte check

[Classify](bytes119.py) takes one entire nonempty bytes value at a verified closed boundary. Unsupported input, including a missing mapping, returns `unknown`. Starting with zero pending bytes, ASCII consumes one complete scalar. Leaders `C2–DF`, `E0–EF`, `F0–F4` require one, two or three continuations respectively. Each must be `80–BF`. The first continuation has a narrower range after four leaders.

| Leader | Required next byte | Excludes |
| --- | --- | --- |
| E0 | A0–BF | overlong form |
| ED | 80–9F | surrogates |
| F0 | 90–BF | overlong form |
| F4 | 80–8F | above U+10FFFF |

Every accepted prefix consists of complete scalars and at most one open scalar. The leader fixes the width, so the first illegal byte cannot be reinterpreted by appending anything. Return `impossible` then, even for `ED A0` before a third byte arrives. Otherwise every pending range is nonempty. Appending its minimum and any remaining `80` bytes closes the scalar. That case stays `unknown`, including `D9` before `A6` (digit ٦). Zero pending means `complete` for encoding only. Even a literal U+FFFD encoded as `EF BF BD` qualifies. Syntax, token identity and structural permissions remain separate.

## Conditional witness

ID 201 and the unchanged spelling helper's suffix `19 14 8834 14 8834 63 128829` append `\n1,999,999]<FORK>` in the receipt. The unchanged reader accepts the whole header. Left 55 is below right 999 and top 1 below bottom 999. None of the eight IDs would repeat a barred 35-gram along this constructed path. With 69 tokens on the active page, the spelling plus one payload ID costs 9 of 19,931 remaining. Reserving current payload, final EOS and 14 IDs for page three costs 16 extra, so 24 fits the remaining 23,804 total. This demonstrates feasibility through the fork only. No suffix scores, payload or placement follow from it.

The smallest further check is an independent attempt to complete a rejected prefix or invalidate this contextual append. Either would defeat the corresponding proof. Actual recovery after newline would require separate inference. This study changes no selector.

## Reproduction

Run from the repository root with CUDA hidden.

```sh
sha256sum --check --quiet docs/coordination/WP-0118/offline-inputs.sha256
python3 -I -B docs/research/WP-0119/bytes119.py
python3 -I -B docs/research/WP-0119/bytes119_test.py
```

The [tests](bytes119_test.py) enumerate every scalar and its nonempty proper prefixes, every one- and two-byte string and targeted longer sequences. The first byte alone partitions into 128 ASCII completions, 51 repairable leaders and 77 impossible starts.

| Input | Git revision |
| --- | --- |
| WP-0118 scores and output 8 | `574dfb9468c9ddef02a1acb8d3c65d204452cdfa` |
| Extractor and receipt, respectively | `2b95a31dd991150964fa457cca578228b1bb4ee5`, `d36df0bc6a594a9efed2f44aa3ed4cd4967a4148` |
| Probe and policy | `98ae703a802ffc5e1753043e1791c78ff346ba06`, `e0992c71c69f808e65256ccb592d93e42f348d23` |
| Reader | `6f14c8733da33fa144f3924f9929c9c748b21586` |
