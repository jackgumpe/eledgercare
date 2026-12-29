# Where the repeated orders reach the guard

Why does Order 306 reach a coordinate while the other three reach a space? The same two fixed opening IDs and a one-ID difference in copied text leave room for six or five IDs of the next block header. All four order pairs really do repeat in the synthetic register. A repeated line alone does not identify which continuation is appropriate.

## Count the earlier followers

Take the first archived [Stock comparison](../WP-0113/raw-evidence/) pass for all 64 windows. These records come from the raw comparison after the initial strict run stopped. Each window starts a fresh sequence of generated IDs. Count decisions with recorded emissions only, excluding the prompt and terminal stop. Use zero-based indices and half-open slices.

In the [public rule](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623), n-gram length 35 means a suffix of length \(k=34\) and one following ID. The history window is \(W=1024\) generated IDs with no whitelist. At decision \(j\) in stream \(x\), the repeat guard excludes every earlier follower \(x_i\) satisfying

\[
\max(0,j-W)\le i-k,\qquad i<j,\qquad x[i-k:i]=x[j-k:j].
\]

The first possible decision is \(k+1\). For distance \(d=j-i\), the window bound becomes \(d\le W-k=990\) with \(i\ge k\). For each positive eligible distance, start the run at zero. At index \(t\ge d\), increment on equal IDs \(x_t=x_{t-d}\), otherwise reset to zero. By induction this counts precisely the consecutive equal pairs ending at \(t\). A count of at least \(k\) at \(t=j-1\) certifies the matching slices, including overlapping ones. The scan retains every follower, regardless of the recorded next ID.

Across 24,565 emissions these were the only pairs. Each is therefore the first in its window. The scan reproduced every field of the [saved conflicts](../../coordination/WP-0113/mechanism.json) after deriving them independently.

| Window / page / order | Earlier slice | Current slice | Distance | IDs just before both slices, decoded | Excluded at j | Emitted at j |
|---|---|---|---:|---|---|---|
| 02 / 4 / 306 | [161,195) | [202,236) | 41 | 221 / 262 | 11342 `230` | 17508 `271` |
| 23 / 67 / 432 | [371,405) | [413,447) | 42 | 425 / 466 | 223 space | 14 comma |
| 42 / 124 / 553 | [580,614) | [622,656) | 42 | 630 / 671 | 223 space | 59799 `poly` |
| 62 / 184 / 677 | [788,822) | [830,864) | 42 | 833 / 874 | 223 space | 59799 `poly` |

## Why the match ends there

The different preceding bottom coordinates fix the left edge in each pair. Each shared slice opens with `]` and `<FORK>`. The two printed lines of each repeated order become one payload with a space between sentences. Both copies match adjacent pairs of [truth lines](../WP-0113/truth.json). Count the final period and newline together as one payload ID.

* Order 306 takes 26 payload IDs. That leaves \(34-2-26=6\) IDs for `<BLOCK>`, `text`, `[`, `56`, comma and space.
* Orders 432, 553 and 677 each take 27. The splits ` v` + `ests` and ` nap` + `kins`, or four IDs for “by the side door” in place of three for “near the counter”, account for the extra ID. Five header IDs reach the comma.

Page 4 is a counterexample to equating exclusion with damage. The earlier coordinate 230 belongs to the second copy of Order 306. The next header for Order 307 has 271, a distinct row. Copying 230 there would reuse the previous top coordinate. Page 67 instead shows a doubled comma, and pages 124 and 184 have unfinished headers. The exclusions establish no preferred token before masking.

## Fixed prefixes only

With 35 matched IDs (length 36), no archived decision matches. With 33 (length 34), the same pairs still match at \(j\), **and** the first matches shift to \((i-1,j-1)\). At decisions 235, 446, 655 and 863 the shorter suffix would exclude the very space or comma in the archive. The later prefix would already conflict with that rule. These are set comparisons on fixed histories. They cannot establish alternative continuations, accuracy or an appropriate length. Testing whether each actual exclusion changed the greedy decision needs separate evidence at the same prefix with the page rule accounted for.

## Reproduce offline

At base `820e055ddd995d921778cc3d40912f262eb16fd4`, the raw evidence comes from `3495b5570ac222ff018197e2f721fafad8f6b993`, trace and fragments from `b30c59a8c3fbe762b4e49112f642a0c9ef596ec3` and truth from `72fb2a3df7353f880e2584dae1a3d3db5ebb3394`. The reader pins input bytes and verifies every full fragment join. Run from the repository root with the added reader and tests.

```sh
export CUDA_VISIBLE_DEVICES=''
python3 -I -B docs/research/WP-0114/boundary114.py
python3 -I -B docs/research/WP-0114/boundary114_test.py
```
