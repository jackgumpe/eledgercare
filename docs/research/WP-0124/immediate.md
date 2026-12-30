# What could waiting for a restart save?

On the [four known layouts](../WP-0123/findings.md), a line feed (LF) after a box comma led straight to another block. The horizontal retries recovered the missing coordinates, at a cost of one discarded prompt and 197 discarded token steps each. The rule was G on near and R on far. G admits all four LFs. R admits only the two edited ones. Could one rule choose the same horizontal alternative immediately and still preserve every good page?

## One opportunity on the same history

At zero-based position $j$, let $h$ contain the $j$ generated token IDs and $s$ the 129,280 finite raw scores. Record the events $f$ in `first` mode and, on eligibility, $c$ in `horizontal` mode through [probe123.record](../WP-0123/probe123.py) with the **same** $h$, $s$ and stable token spellings. Let $a(e)$ be the chosen ID of event $e$ and $b(e)$ its native winner under both guards. Rank starts at one, descending by score with lower ID first on ties. The caller verifies contextual token spelling, captures both records before adding guard metadata and checks the actual issued scores. These are assumptions of [the pure decision](immediate124.py).

[Eligibility](../WP-0123/watch.md#eligibility-at-the-first-decision) $W(f)$ is G's exact watch. It admits a `legal_survivor` edit to an entirely whitespace piece or the narrowly certified native LF. The latter requires an open text coordinate, `viable_native`, displaced and blocked space 223, unblocked $a(f)=b(f)=201$ at rank one and exact single-space and single-LF spellings.

Until the first $W(f)$ both G and immediate rule I use the ordinary first decision. Let $u$ be the caller's unused opportunity bit, initially one. Take the opportunity if $t=u\land W(f)$, then update $u'=u\land\neg t$. Once taken, the bit stays zero even if no change is made. This proves at most one horizontal intervention per request. Ordinary first decisions can still make other edits.

For an eligible supplied candidate require equality of the tuple

$$
K(e)=(\mathrm{position},\mathrm{prefix},\mathrm{raw},\mathrm{repeat},\mathrm{page},\mathrm{earlier}).
$$

This compares position, prefix digest, full raw score receipt, both guard digests and the ordered indices of earlier matches. A mismatch invalidates the comparison even for a failed search. The caller must actually reuse the history and vector. Digest agreement alone cannot establish their provenance.

On a matched opportunity define $D$ by the conjunction

$$
c\ne\mathrm{None},\quad
\mathrm{reason}(c)=\text{horizontal\_survivor},\quad
a(c)\ne b(c),\quad a(c)\ne a(f).
$$

I issues $c$ exactly when $t\land D$, and $f$ otherwise. After excluding an absent candidate, I checks the certificate and native change with [success for G](../WP-0123/watch123.py). The last test matters when the initial edit already chose two spaces over a comma. In that case the same horizontal ID can differ from native and still be the first choice. Returning $f$ preserves the original reason and evidence. An unresolved alternative also retains $f$, including an earlier LF edit. No score or piece table is spliced between records. Each output is one complete certified input, so the guard exclusions and the selector's witness requirements still apply.

## How waiting changes the decision

At an opportunity let $B(k)$ indicate an immediate restart after emitting ID $k$. The next call must have no forced transition or repeat exclusion, with page-only, native and chosen winners all block marker 128828. Under exact replay the events retained at the fork are

| Condition | G | I | G cancellations |
| --- | --- | --- | ---: |
| No distinct alternative | $f$ | $f$ | 0 |
| $D$ and no $B(a(f))$ | $f$ | $c$ | 0 |
| $D$, $B(a(f))$ and no $B(a(c))$ | $c$ | $c$ | 1 |
| $D$, $B(a(f))$ and $B(a(c))$ | $f$ | $c$ | 2 |

The table follows by [G's two-stage fallback](../WP-0123/watch.md#alarm-candidate-and-fallback). G first searches on alarm and recomputes any selected alternative during replay. A second alarm restores first mode. I has no cancellations and pays for the alternative search even when the first continuation would have been valid. Each cancellation at $j+1$ discards one prompt and $j+1$ token steps. Equal choices imply equal suffixes only if subsequent decoding and all other state are deterministic and matched. No wall time follows from these counts.

At $j=196$ the [archived checks](immediate124_test.py) reconstruct both records from the initial scores. Slots 2, 5, 9 and 12 respectively chose LF 201 at ranks 1, 10, 1 and 8. Horizontal mode chose two spaces 262 at ranks 17, 44, 19 and 50. For example in slot 5 the native comma 14 lost to the first viable LF, then horizontal selection passed that LF. Both edits differ from native. The recorded restart after LF and the absence of a restart after spaces put this case in row three. These are observed retry histories and conditional I decisions. They supply no fresh I continuations.

**A counterexample to equivalence** uses the synthetic `text[55,` prefix. Space 223 is blocked, LF 201 wins, and two spaces 262 have a certified completion. Give the LF path a next piece `172,606,206]<FORK>`. It completes a positive box and G keeps the LF. Give the spaces path an unforced block marker instead. I loses the coordinate. Both next vectors are consistent with the same scores at the fork because the histories now differ. A valid spelling witness cannot predict the next winner. A forced page transition never opens the opportunity.

## Deciding between G and I

Compare G, I and unchanged reference A on the five fresh windows and report the historical moved control separately. Match G and I through the initial decision using the full prefix and score evidence. Include every abstention and no-trigger case. Report ordered occurrences, strict registration and whole-window success over 30 occurrences, 15 pages and five windows per arm, plus 6, 3 and 1 for the control. A rejected page loses its two occurrences. A failed registration defeats that window even with correct text. Keep missing returns and abnormal stops visible. No valid comparison follows from a mismatched fork.

A single passing G or A page lost by I falsifies preservation on that comparison. A confirmed valid newline retained only by G on a page lost by I would show a benefit of waiting. An absent valid newline leaves that mechanism untested. If complete outputs agree, fewer discarded prompt passes and token steps favor testing I for time. Count searches as well as cancellations. Shared synthetic pages limit generalization. Neither speed nor population accuracy is measured here.

## Offline reconstruction

At WP-0123 close `ad8da933bff1a288edd02d7b6bbe1e4ec690e04f` the [guard and completion proofs](../WP-0118/policy.md#decision), [projected masks](../WP-0121/options.md#one-decision-on-one-history), [ordinary bytes](../WP-0122/byte.md#one-extra-exclusion), [retry certification](../WP-0123/select.md) and [registration tolerances](../WP-0118/layout.md#a-placement-check-after-strict-parsing) apply unchanged. The [manifest](../../coordination/WP-0123/SHA256SUMS) pins the four score archives. From the repository root run the following with CPython 3.12.

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/immediate124_test.py
```
