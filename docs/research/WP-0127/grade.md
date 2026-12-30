# Can immediate spacing recover the register without losing repeated orders?

WP-0113 lost pages 67, 124 and 184 in strict parsing. A syntax change could
restore them while dropping an order elsewhere. Test the four dense windows
first, then require coverage on all 64 windows. Each window contains three
consecutive pages. Both checks use the unchanged WP-0113 truth and complete
raster mapping at base `a2541c6052074c649d51a3cf9d0286cc1013af78`.

## Dense recovery

`dense` takes raw JSON bytes keyed by w02, w23, w42 and w62. Apply
[WP-0115](../WP-0115/recovery115.py) `summarize` with the original witnesses
and strict reader. Require normal stop, exactly one return and EOS, no bail
or tripwire, bounded boxes with increasing tops, literal page text, and exact
ordered lines and numbers on each page. All 12 pages must pass. With 22
two-line orders plus heading and closing per page, this gives 264 occurrences
and 12 × 46 = 552 lines. Count each two-line order by consuming one matching
adjacent pair on its page. Each of the eight duplicated codes must retain
both occurrences. Code 432 therefore needs two copies on page 67.

Reject excess repeated payload lines and three consecutive copies of any
token sequence of length 1 through 64, even if parsed text looks correct.
Keep w02 byte-identical to the original `raw-evidence/output-0-1.json`.
Adding one space to that JSON keeps every line but fails the control.

## Whole register

[Strict parsing](../WP-0113/raw113.py) records a rejection as empty text and
keeps the page in every denominator. [Accuracy](../WP-0113/quality113.py)
compares lowercase ASCII alphanumeric runs. For each source page p from
1 to 192, let Eₚ and Aₚ be the expected and actual sequences of digit-only
runs, preserving leading zeros. Write eₚ(c), aₚ(c) for multiplicities of
code c. Each match consumes one of each, so the maximum page-bound count is

    M = Σₚ Σ꜀ min(eₚ(c), aₚ(c)).
    Missing = 444 − M. Extra = Σₚ |Aₚ| − M.

Require zero rejects, exact source order, the page's own label twice with no
foreign label, and Aₚ = Eₚ for every p. Thus M = 264 + 180 = 444 with zero
missing or extra, including all 30 occurrences of repeated codes. Moving a
407 from page 49 to 48 preserves global counts but costs one page-bound
match and creates one extra. Swapping 303 and 304 within page 4 preserves M
but fails sequence equality.

Report whitespace-folded literal discrepancies and word error separately.
Word error percent is 100 times summed per-page minimum word edits divided
by total truth words, with unit insert, delete and substitute costs. Replacing
“napkins” with “linen” on page 1 can retain coverage and still cost one edit.
Coverage alone cannot establish correct field associations or perfect prose.

## Discriminating check

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0127/grade127_test.py -v`.
The real archive should fail both checks. In-memory syntax controls from
[WP-0115](../WP-0115/recovery115_test.py) should pass. These controls test
the decision rules only. A failed dense or full check on the chair's actual
immediate-spacing returns would falsify complete recovery on this fixture.
The chair separately verifies native identity, bindings, lengths, loops and
timing. No inference or generalization to other registers follows here.
