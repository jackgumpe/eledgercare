# C · Spend the intervention on a digit

**My final vote is A, then B, then C.** Requiring a digit makes one useful guarantee that whitespace cannot. The model's rankings show a serious cost to demanding it immediately. This changes my preference for a first trial.

## Opening and amendment

At the first comma in a verified `<BLOCK>text[` box, the next coordinate is its top. The [grammar](../WP-0015/astra/formats.py#L66) permits optional whitespace. The [reader](../WP-0086/headings.py#L27-L39) requires integers with $0\le l<r\le999$ and $0\le t<b\le999$ for left, right, top and bottom. With the left coordinate fixed, require $l\le998$.

Only intervene if the page-only greedy winner is one ASCII space barred by repetition and the entire native winning append makes any valid completion impossible. Leave every viable native choice alone, including whitespace, zero, and page 69's 107. My opening C0 kept both masks and ranked only ordinary fragments matching `[ \t]*[1-9][0-9]{0,2}` in full, value at most 998.

**A (eld-rd-carbon) and B (eld-decoder-systems) both defeated C0.** A legal fused ` 107,` scoring 15 loses to `7` scoring 8 solely because of token boundaries. Appending digits to 7 cannot reach 107. C0 also excludes a correct zero. I withdraw that spelling restriction.

Amended C1 ranks ordinary, assigned, finite survivors by descending logit and lower ID on ties. As in B, require a stable contextual append and a witness that the **whole** fragment leaves a viable box. Additionally require consuming at least one decimal digit in this top field. Allow leading whitespace, zero, fused delimiters and further viable box syntax. Limit proposals to the current header through `<FORK>`. A token starting with digits and ending in a doubled comma can still be dead. Never override native page, stop or forced behavior.

Require a known tokenized path to header closure within remaining position and page budgets, respecting guard history along it. Such a path proves feasibility only. If prefix state, native death, decoding, higher-ranked eligibility or budget is uncertain, retain native and count an abstention. Do likewise with no candidate. Try once per header. Reset parsing at page rollover. Keep the native 1,024-ID history across pages. On each conflict charge ranking up to 129,280 scores, contextual decoding and completion checks. Naive sorting costs $O(V\log V)$ for vocabulary size $V$. Completion search may branch exponentially in remaining steps. Stop on resource exhaustion and abstain. No model lookahead.

C1 consumes the first digit, leaving the pre-digit whitespace state irrevocably. A and B can remain there. It also avoids completing a banned 35-ID sequence. It cannot guarantee a delimiter, the correct coordinate, a genuine row or a valid stop. Even an invented order can occupy a positive rectangle.

## The moderator's scan

One-based ranks among finite post-mask survivors, with logit scores in parentheses. These are isolated candidate fragments reported by the chair. Full contextual and budget certification remain open.

| Page | C0 | C1 digit-start candidate |
| --- | --- | --- |
| 67 | `1` 120727 (−16) | `۶` 42768 (−7.5) |
| 124 | `1` 105608 (−13.625) | `۶` 23358 (−5.8125) |
| 184 | `885` 122083 (−15.625) | `۶` 37877 (−6.5) |
| 186 | `107` 17444 (−6.15625) | `１０` 6002 (−3.484375) |

Python `\d` admits Persian six (ID 28212) and fullwidth ten (80984). Requiring ASCII would add policy. At [1995 on page 186](../../coordination/WP-0116/summary.json), B's newline ranks second at 14.875. If certified, C1 would give up 18.359375 logit units to start ten. Appending 7 could yield 107. The earlier stock coordinate cannot tell us what follows here. No digit started among the first 128 at any site. Ranks are neither truth nor calibrated odds.

## My objections stand

- **A.** Across two pages, two genuine boxes can share top 107. Suppose a unique 34-ID match precedes space then one-token 107 in history. Restoring space shifts the match by one, banning 107 next if the source remains in range. A permitted 108 could complete a valid but wrong box. A preserves the preferred space. Its strongest evidence is [three actual recoveries](../WP-0115/findings.md). On 186 the shifted ban is footer top 964.
- **B.** Suppose survivors are comma 10, newline 9 and `107` 8. If the next native choice is an unbanned comma on either path, B spends its intervention on newline and the header fails. After 107 the comma advances. B still preserves both masks and the best viable score.

The toy strings below have a fixed left coordinate and illustrative completion witnesses. They provide no tokenizer or model evidence.

```python
import re

def original(s):
    return bool(re.fullmatch(r"[ \t]*[1-9][0-9]{0,2}", s)) and int(s) <= 998

def witness(piece, tail):
    m = re.fullmatch(r"\s*(\d+),\s*(\d+),\s*(\d+)\s*\]<FORK>", piece + tail)
    return bool(m and int(m[1]) < int(m[3]) <= 999 and 56 < int(m[2]) <= 999)

end = "624, 140]<FORK>"
assert original("7") and not original(" 107,") and not original("0")
assert witness(" 107,", end) and witness("0", "," + end)
assert not witness("107,,", end) and not witness("\n", "," + end)
assert witness("107", "," + end) and witness("１０", "7," + end)
assert witness("۶", "," + end) and not witness("999", ",624,999]<FORK>")
assert 14.875 - (-3.484375) == 18.359375
```

## First discriminator

Freeze offline tests for all four conflicts, viable natives, fused and uncertain pieces, zero, copied rows, rollover, shared tops, loops and exhausted budgets. If separately authorized, compare A and B at the same w62 prefix against the recorded failure. Require three strict pages, all 66 occurrences in order, exact text, normal stop and no extra rows or loops. Count abstentions and compare box edges and titles. Only B passing reverses my vote. If both fail through continued whitespace, a certified C1 deserves comparison. No continuation or implementation was run.
