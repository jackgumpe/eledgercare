# The repetition guard displaced the winning space on page 186

**Space scored 45.25. Comma scored 17.375.** The guard suppressed only space. The winning token changed to comma and produced the invalid header `text[56,, 107, 624, 140]` before order 702. The page rule changed no score. The [data collection replay](../../coordination/WP-0116/plan.md) succeeded, reproducing the rejection exactly. No attempt was made to repair the page.

## A controlled comparison at a single position

[WP-0115](../WP-0115/findings.md) had allowed the decoder's preferred space once on page 184 at generated index 864, preserving the other guards. Pages 184 and 185 parsed successfully. Page 186 failed and lost 22 orders under strict scoring even though their text was present. Space was known to be excluded on page 186. The previous work established that the same observed comma could follow either a higher or lower space score.

We replayed the three-page window under the **same** one-call exception on 184. No extra exception was made. The whole output record matched [the previous output](../WP-0115/evidence/output-w62.json) byte for byte, including 2,888 generated IDs, all three page slices and stop evidence. Both guards ran 2,889 times including the final decision. All six earlier vectors at 864 and 865 matched. The new observation is at 1995, zero-based within this window, before the second comma. It captures all 129,280 float32 logits before and after each rule.

| Stage at 1995 | Highest-scoring ID | Score | Second ID | Score | Winning margin |
| --- | --- | ---: | --- | ---: | ---: |
| Before masking | Space (223) | 45.25 | Comma (14) | 17.375 | 27.875 |
| After repetition prevention | Comma (14) | 17.375 | Newline (201) | 14.875 | 2.5 |
| After the page-count rule | Comma (14) | 17.375 | Newline (201) | 14.875 | 2.5 |

All winners were unique. Differences are logit units, with no probability calibration. See [raw vectors](evidence/scores-w62.json), [score summary](../../coordination/WP-0116/summary.json) and [separate array reconstruction](../../coordination/WP-0116/crosscheck.txt).

## Why a legitimate order triggered the guard

Order 701 appears at the bottom of page 185 and the top of page 186. The two boxes *following* these copies are a footer and order 702. In this trajectory, both start with horizontal coordinate 56. Their 34-ID histories end with the same comma. If $x_{a:b}$ denotes generated IDs starting at $a$ and ending just before $b$, then

$$
x_{1875:1909}=x_{1961:1995},\qquad x_{1909}=223.
$$

The guard looks back 1,024 IDs across page boundaries. At 1995 the retained history starts at 971, so the first sequence qualifies. The prior exception at 864 is already outside the guard's direct history. The earlier exception changed the trajectory and the resulting box metadata. The one-call permission did not persist. The [original collision analysis](../WP-0115/conflicts.md) explains why the otherwise similar repeat on page 69 reached a coordinate instead.

Let $s_i$ be token $i$'s unmasked logit. Three page markers and a current page length of 70 leave the page rule inactive, including for EOS. Comma leads all candidates except space. Its lower token ID wins a tie with space. The repeat exclusion therefore changes the choice exactly when

$$
s_{223}-s_{14}>0.\qquad 45.25-17.375=27.875>0.
$$

This establishes a direct effect on one greedy decision. The next state after a space was never computed. We cannot credit a repaired page, 22 recovered orders, the entire 192-page register or any speed gain.

## A useful distinction for a remedy

The strict [box grammar](../WP-0015/astra/formats.py#L66) allows optional whitespace after a comma. With a fixed example suffix, `[56,107, 624, 140]` and `[56, 107, 624, 140]` both parse. A newline there is legal too. A second comma or the letters `poly` at that point make the header impossible to complete. These [small grammar checks](../../coordination/WP-0116/grammar.txt) use constructed strings. They supply no evidence about what the model would generate after a different token.

The four recorded failures place the native repeat rule in conflict with a valid box prefix. The [earlier three](../WP-0114/findings.md) and this later observation come from different operating histories. They are diagnostic cases. They cannot establish a general policy.

## What could replace the failed choice?

Three contributors proposed rules separately and challenged each other's assumptions through the chair. Each rule keeps the page and stop constraints. The chair added a fourth option after checking the reader. The table describes research proposals. None ran in the decoder.

| Option | What would happen here | What could still go wrong |
| --- | --- | --- |
| [Protect a valid prefix](syntax.md) · eld-rd-carbon | After a verified box comma, restore the leading space only if the guard's replacement makes completion impossible. Once per 34-ID context in a window. | A valid header could introduce an invented order. A global space exemption could enable a loop. |
| [Keep the ban](alternative.md) · eld-coordinator | Keep every native exclusion. Skip the impossible comma and accept the highest-scoring legal survivor, newline. | The model might treat the newline as a break. A legal prefix need never finish. |
| [Check movement](spatial.md) · eld-decoder-systems | Tentatively continue through the box header. Keep the branch only if it advances beyond the previous box on this page. | The new coordinates are unknown here. Discarding a branch requires exact state restoration. A fabricated lower row can pass. |
| [Detect a continuing copy](adaptive.md) · eld-decoder-discovery | Allow a restricted first repeat, then ask whether the next choice under the page rule alone immediately diverges from the old continuation. | Real repeats can extend two tokens. Even a confident loop can diverge for one step and then resume. |

### Where the discussion changed the comparison

**Syntax is the first test.** All three contributors favor testing whether the guard’s replacement destroys the header. The spatial author proposed a further check for row movement as a challenger on single-column pages. The distinction matters. Imagine a box ending at vertical coordinate 466, with its old top at 434. A new top of 435 differs from 434 and is a legal number, yet it still overlaps that row. On layouts with real overlapping boxes, requiring separation would itself lose good content. The box being checked belongs to the next row. It cannot certify that a previous duplicate was printed.

The syntax author also identified a difference between the two legal tokens. To compute the next repetition mask, append just the assumed token to the saved prefix and repeat the 34-ID comparison in the [original rule](../../coordination/WP-0116/plan.md). At 1996, the space matches the earlier context ending just before 1910. That blocks the old footer top 964 (ID 33415). After newline there is no match. A [separate check](../../coordination/WP-0116/next_mask.txt) reproduced both masks without consulting any later logits. This is a conditional property of the history alone. A future winning coordinate is unknown.

I favor testing space against newline. Space preserves the model's preferred formatting, matches the three prior local successes and keeps the next coordinate check. Newline tests whether maintaining every repetition ban can work just as well. Both choices must preserve a valid native digit, including the 107 emitted on page 69. The adaptive signal is useful to log even if it never controls the choice. A spatial check earns its cost if it rejects fabricated rows missed by syntax and keeps all correct ones.

## Smallest discriminating experiment

1. **Offline first.** Challenge the narrow rules on the four saved failures, the clean page 4 control, page 69's valid number, bare and fused numbers, ambiguous tokens, payload loops and repeated contexts. Require the four invalid choices to be identified, valid native choices to stay unchanged and unknown cases to abstain. Record every decision. Do not use page numbers, order numbers or token offsets as policy inputs.
2. **If those checks pass, compare two continuations.** Start both from the verified window history through 1994 with the same earlier exception. Compare restoring space and selecting the best legal survivor against the observed comma. Require a normal stop, three strict pages, all 66 order occurrences in order, matching printed lines and no added rows or loops. Record box changes, heading changes and abstentions. Count failures in each arm. Prefer the ban-preserving option if it alone recovers the window. If both pass, compare on fresh repeats and loop challenges before choosing a default. If both fail, inspect the first divergence and test whether movement or sustained repetition would distinguish the error.
3. **Separate recovery from transfer.** A successful local comparison would still need the previously selected four windows, all 12 strict pages, 552 printed lines, 264 orders and 16 legitimate repeat occurrences, unchanged control and normal stops. The 192-page register is a separate test. Neither these selected cases nor a restored header establishes document reliability.

This packet ends with the replay and discussion. No further inference, treatment, training, production integration or performance release. [Measurement protocol](../../coordination/WP-0116/plan.md) · [Discussion assignment](../../coordination/WP-0116/panel.md) · [Prior recovery results](../WP-0115/findings.md).
