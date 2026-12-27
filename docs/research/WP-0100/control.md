# Can a wrong marker survive a correct token stream?

Yes in a constructed decoder. Compare the complete retained state with a rebuilt serial prefix before trusting the next token. The [control](control.py) uses saved w09 choices to hold the text fixed while deliberately leaking a page coordinate. It tests what a verifier must observe. Raw logits, tensor equality, physical execution and speed remain open.

## Two ways to find the retained boundary

Let x be the emitted IDs, indexed from zero without EOS. At decision t there are t emitted IDs. Decision zero uses only the 827 prompt IDs. For t > 0, consume x[t−1] at absolute position p = 827 + t − 1. Both symbolic cache lengths become p + 1. A singleton updates the response marker count m, increments the rotary token coordinate for text, and advances the rotary page and resets its coordinate to 274 on PAGE. The rotary page clamps at three. These counts assume the fixed prompt with one marker and 273 image IDs per page.

Independently reconstruct each boundary from x[:t]. For the three valid response pages the rotary page equals m and its coordinate is 274 plus the number of IDs since the last marker. Each marker establishes this equality and each text ID increments both sides by one. The block width is 1 + floor(p/32). Intersect blocks containing an image on page m with indices through floor(p/32) − 4. The serial reconstruction counts markers directly at prompt image positions. The incremental path reads saved block ranges indexed by m − 1. Every tested row has a nonempty intersection. Record the first refresh at 827 and subsequent multiples of 32.

A trial stages one extra input d after the singleton. Commit it only if the first decision equals d, is nonterminal and leaves room for the second decision. Then the second row has exactly the serial input. Otherwise discard it and leave the first nonterminal decision pending. The two branches preserve serial state by substitution **if** each retained row agrees and staging leaves no side effects. A fresh replay checks all retained boundaries through stop, including guard counts and ordered logical events. Unstable repeated controls block comparison.

At t=69 the pending 40673 brings both lengths from 895 to 896. The correct 201 takes them to 897. A tentative PAGE must disappear. If just its rotary pair leaks, consuming 201 gives (2,275) instead of (1,343) at equal length. The true PAGE at position 897 must yield (2,274). Scripted choices mask the defect. Other starts put PAGE second and first at t=70 and 71, unlock EOS at 141 and stop on row two or one at 209 and 210. EOS is a choice with no append, stream put or consumption.

## Guards and limits

Ban each follower of the final 34 IDs seen in a complete 35-gram wholly inside the last 1,024 emitted IDs. Then apply the page restriction to the remaining scores. Synthetic tests cover overlap, two followers, expiry, reset, a tied score, extra markers and the 20,000-token page limit. For a forced PAGE already banned, all scores become negative infinity and the first maximum is ID 0. That collision uses a reduced limit of 34. At 20,000, any prior PAGE is already outside the repeat window.

Reduced choice caps of 70 and 71 still consume the final nonterminal ID. Context caps of 827 + 70 and 827 + 71 stop after streaming it and before consumption. With one remaining choice use a singleton. A missing script must propagate failure after simulated restoration and one stream end.

## Reproduction and limits

Run `python3 -I -B docs/research/WP-0100/control.py` from the repository root. The script checks SHA-256 pins for the WP-0092 slot 25 output and trace, plus the three source snapshots at base `792e28090e9bd8304260b1b68a33eab81b87cc07`. See [generation](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1140-L1205), [page coordinates](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L1479-L1489), [routing](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L412-L416) and the [amended test](../WP-0097/amendment.md).

The single symbolic cache represents shared dimensions and discrete metadata. Only the saved refresh schedule is checked across all twelve layers. The script never runs model code. The smallest live discriminator is the repeated serial control followed by correct and incorrect drafts at 69. Compare each layer, both scores before and after guards, retained state and continuation through the real marker. Any stable discrepancy defeats the tested implementation.
