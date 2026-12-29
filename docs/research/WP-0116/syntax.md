# Preserve a legal coordinate prefix

**Test a narrow syntax check first.** The [reader](../WP-0015/astra/formats.py#L66) requires decimal coordinates separated by commas. Whitespace after a comma is optional. Bare `107`, a single token decoding to ` 107`, or a space followed by separate digits can all work. A second comma or `poly` before any digit cannot be corrected by appending more text.

## One decision

Let \(x\) be generated token IDs in one three-page window. At zero-based decision \(j\), index slices exclude the right endpoint. The [native guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623) excludes

\[
B_j=\{x_i:\max(0,j-1024)+34\le i<j,\quad x_{i-34:i}=x_{j-34:j}\}.
\]

Compare greedy winners \(a\) under the page rule alone and \(b\) under both rules at the same step. Lower IDs win ties. Require all three conditions.

1. A streaming reader is immediately after a comma in a verified `<BLOCK>text[` box, before any padding. A positive rectangle on the 0–999 grid is still possible.
2. \(a\in B_j\) decodes to exactly one ASCII space. The first non-whitespace character in the complete fragment of \(b\) is an ASCII non-digit. Exclude control tokens including page and stop.
3. This exact 34-ID suffix has received no exception in this window. Keep that set across page markers.

Remove only \(a\) from \(B_j\) for this call and remember the suffix. The unchanged page rule admits its original winner, so the same tie rule picks \(a\). This guarantees an extendible prefix only. Otherwise retain native and log abstentions, including prior errors, ambiguous markers or unstable fragment decoding. Preserve native stops, hard limits and strict scoring.

Track parser state, current suffix and used keys. For \(T\) emitted IDs, at most \(\lfloor\max(0,T-34)/2\rfloor\) rescues are possible. Each distinct key consumes two distinct suffix endpoints among decisions 34 through \(T-1\). This is a loose bound. Each key stores 34 IDs. The extra winner comparison can cost one vocabulary scan at a candidate conflict. Evaluate the page mask once without advancing its state twice.

## What the records decide

[Stock](../../coordination/WP-0114/summary.json) lost the preferred space after genuine repeats 432, 553 and 677. Comma, `poly` and `poly` all violate the local grammar. [Three fixed exceptions](../WP-0115/findings.md) recovered these pages, reaching 242 of 264 orders. They missed a later collision after Order 701 crossed pages 185–186. At index 1995 the earlier footer and new order header had the same left coordinate. Space 223 beat comma 14 by \(45.25-17.375=27.875\) logit units [before masking](../../coordination/WP-0116/summary.json). Page 69 instead excluded coordinate 964 after Order 466 and emitted a legal 107. Leave it alone. All four displacements meet the decision conditions assuming reliable decoding. No continuation after a restored space at 1995 has been observed.

## A viable alternative

The chair proposed retaining the ban and choosing the highest viable survivor. At 1995 that gives newline 201 (14.875), legal under `\s*`. Syntax alone cannot choose between newline and space. I favor testing space first. It keeps the page-only winner and follows the three measured local successes. It also keeps the immediate coordinate exclusion. For a fixed-prefix check, compare generated IDs 1962–1994 plus either token against earlier 34-ID spans within the next call’s window. Space matches 1876–1909 and excludes old footer top 964 (ID 33415). Newline matches none. Neither the 30.375 logit difference nor this mask comparison establishes downstream quality.

## Failure and control

An unsupported repeat can have a legal header with an increasing top. Changing the payload can yield fresh suffix keys for more copies. In a payload loop of space ID 223 repeated 35 times, native exclusion blocks the 36th space. A global whitelist could sustain the loop until the hard limit.

This Python example assumes a banned page-only space winner, stable non-control fragments and symbolic suffix keys. It tests the local predicate only.

```python
used = set()
def rescue(key, at_comma, native_piece):
    s = native_piece.lstrip()
    if not at_comma or key in used or not s or not s[0].isascii() or s[0].isdigit():
        return False
    used.add(key)
    return True

assert 45.25 - 17.375 == 27.875
assert all(not rescue("701", True, t) for t in ("107", " 107", " ", "\n"))
assert rescue("701", True, ",")
assert not rescue("701", True, ",")
assert rescue("677", True, "poly")
assert not rescue("payload", False, ",")
```

I prefer this local check to the spatial proposal from `eld-decoder-systems`. Extending privately to `<FORK>` can reject a reused top, but even an invented row can move down. I would switch if it catches a backward or duplicate box missed here, preserves genuine repeats and restores cache, page state and output exactly on rollback. The adaptive proposal from `eld-decoder-discovery` can flag immediate continuation of a loop. Its one-token allowance per page could miss a second legitimate conflict on the same page. Include that case in fresh controls.

## Smallest discriminator

First require four fixed-prefix rescues and no action on pages 4 or 69. A paired continuation at 1995 would discriminate the chair's alternative. Prefer retaining the ban if newline recovers the page while space fails. On separately authorized evidence compare native, the three fixed exceptions and this rule on the same four windows. Require normal stops, untouched control bytes, 12 strict pages, 552 exact ordered lines, 264 order occurrences including 16 genuine repeat occurrences, valid increasing row tops and no extras or loops. Count rejected pages as missing. Record all interventions and abstentions, keeping both in the denominator. Compare paired box edges in points and title changes. [Earlier layout drift](../WP-0115/layout.md) affected 116 of 120 later paired boxes. Any new strict loss, spurious row or loop defeats recovery. Fresh repeated layouts and loop controls would still be needed to assess transfer.

Evidence pin `3cda46ee7b589613939bc4f86bc4b75b83844b6b`. See the [eight pairs](../../coordination/WP-0115/pairs.json) and [matched replay](../../coordination/WP-0116/crosscheck.txt). No change to the decoder was run.
