# Can B keep its generated history and expose a usable second reading?

**First choice for offline investigation is a separate reading of a precisely duplicated opening.** Keep A as the comparator. My strongest rival is a one-step restart monitor. Prefer the monitor for any test that requires a better *generated* sequence. This alternative deliberately gives up that claim. Keep every original byte, ID, score and strict failure visible. No change enters inference or the official reader.

## The repeated opening

On both [aligned](../WP-0119/evidence/output-3.json) and [moved](../WP-0119/evidence/output-5.json) B returns, position 196 is a newline and position 197 begins an unforced new block. In grid units the moved fragment is

```text
<BLOCK>text[55,
<BLOCK>text[55, 318, 605, 353]<FORK>Order 703 ...
```

The [strict reader](../WP-0086/headings.py) sees two openings and only one fork here. It withholds the whole page. But the entire return exists. The recorded 318 comes from the restarted header. There is no evidence that it would have won immediately after the first comma or after the newline.

Use the unchanged [B definition and limits](../WP-0118/policy.md). The proposed extra output is a reversible view after normal stop. Require one traced B substitution of newline for an impossible native winner at a blocked space, followed immediately by an unblocked native block marker. Both pre-choice ID hashes must match. Require exact, nonempty archived fragments without replacement characters and exact reconstruction of the original string. Missing or uncertain evidence gives no view.

Let \(x\) be generated IDs indexed from zero. Find two adjacent identical ID strings \(H\) spelling `<BLOCK>text[` followed by one to three ASCII digits below 999 and a comma, separated only by the recorded newline \(L\). Require actual block markers. With \(P\) and \(Q\) denoting the untouched prefix and suffix, map

\[
x=P\,H\,L\,H\,Q\quad\longmapsto\quad y=P\,H\,L\,Q.
\]

Read by concatenating archived fragments, without retokenizing. Record the deleted range and original IDs. Reinserting them recovers \(x\) exactly. The identical first left coordinate stays. The remaining coordinates and every payload byte survive unchanged. Require a malformed original page, a strict parse of every resulting page, unchanged other pages and no repetition or loop violations. Use **no reference** to create the view. Score it separately afterward. This conservative opening pattern can miss equivalent spellings. It cannot fix an abstention or a different left edge.

## A deletion can recreate a ban

A repeated 35-ID sequence ending at \(i<j\) violates the native guard when \(j-i\le990\), since \(i-34\ge j-1024\). Compare exact tuples at every end including emitted ID \(x_j\). The most recent earlier end suffices because every older match has greater distance. Repeat on the full view. Removing IDs can form a new sequence across the join or bring two distant existing matches within range. The [executable controls](alternatives120.py) construct both failures, including a gap shrinking from 995 to 990. A local check of only the next 34 IDs misses the distant case.

Here both openings are IDs `128828 2067 61 2315 14`. Drop only the second, indices 197 through 201 inclusive. Keep newline 201 at position 196 and space 223 from position 202. Deleting the first opening **and** its newline instead reattaches the repeated key to the blocked space. Deleting only the first opening moves the newline into the preceding payload. Neither variant is proposed. Even a clean ID audit cannot establish how the model would score a changed prefix. The view has no generated logits, stop receipt or tokenization guarantee of its own.

## Observations on the retained windows

The original 384-ID B outputs both return `malformed token` on Maple. The reader retains Cedar 701 and 702, no Maple orders, and Pine 704 and 705. The separate 379-ID views retain the same outer pages and both Maple orders. The two source occurrences of 701 are thereby present on their own pages. All six orders per view meet the old occurrence and registration checks. **Raw B remains at four of six per window.** Both views were proposed after inspecting these failures. They provide no independent estimate of recovery.

| Layout | Auxiliary 703 box in PDF points, left through bottom | Target top | Top error |
| --- | --- | ---: | ---: |
| Aligned | 43.604, 210.739, 480.432, 252.396 | 212.4 | −1.661 |
| Moved | 43.604, 389.622, 479.640, 432.505 | 392.4 | −2.778 |

The raw and proposed sequences have zero 35-ID violations. Removing only the first five IDs of the duplicate pair also yields zero, at the payload cost above. Deleting the first opener *with* the newline instead leaves 378 IDs. On aligned, later ends 196–199 repeat the sequences ending at 70–73, with emitted IDs 223, 10925, 14 and 223 (space, 172, comma, space). On moved only end 196 repeats, with ID 223. The audit covers all positions 34 through the last ID of each sequence, including the moved top ID 19083, which spells 318.

## Why the defaults can fail

1. **Immediate digit.** Requiring numeric progress would discard the actual two-space choice on [WP-0118 B](../WP-0118/evidence/output-2.json) at 864, before 883 at 865. The earlier 66 retained orders become uncertain on a different path. The separate reading and a monitor that leaves viable next choices alone preserve that output. A legal immediate top 172 can also be wrong on moved Maple. It projects to \(1224\times172/999=210.739\) points against 392.4, far outside the 8-point tolerance.
2. **Wait one step.** At 197 B has no active ban. Overriding the fresh block to emit a digit is a new restriction. A later restart after that digit still fails. A continued header can still place the row incorrectly. Those alternatives have identical evidence at the decision until future tokens are supplied. A longer monitor incurs more checks and may still copy a payload.
3. **Separate reading.** A duplicate opening can lead to a well-formed stale box or copied order 701 replacing 703. Strict syntax admits both. The constructed examples fail placement or expected occurrence counts. A real consumer lacks those reference checks. Missing a second opening, an unknown fragment, a changed left edge or a failed audit leaves the raw failure in place.

## What to measure

For \(n\) IDs and \(m\) decoded characters, exact 35-tuples and strict page checks in the fixture cost expected linear work in \(n+m\) with a fixed tuple width, plus the existing bounded loop test. The example keeps linear storage. No additional model calls are needed. No latency estimate follows.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0120/alternatives120.py` after checking the WP-0119 offline and packet manifests. Report raw and auxiliary outcomes separately for both full windows, each occurrence of 701 and the placement of 703. Include all abstentions, unchanged failures and regressions. On fresh examples with deliberately wrong restarts, a single accepted stale placement or copied payload refutes automatic trust. Require the earlier dense B control to remain unchanged. If the goal is generation alone, compare the monitor against A on fresh histories and keep this view diagnostic. No combination of stored vectors establishes that outcome.
