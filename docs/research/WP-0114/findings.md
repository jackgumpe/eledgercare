# Why Stock inserted a comma and two fragments into box headers

**At all three damaged headers, Stock preferred a space. Its own repetition guard removed that choice.** At a fourth, valid header the guard excluded the previous row's coordinate and left the winner alone. This establishes the local effect in a matched replay. It leaves the question of complete page recovery open.

The [192-page test](../WP-0113/findings.md) stopped at page 67. Its separate raw diagnostic subsequently found three rejected pages, costing 66 of 444 order occurrences under strict page scoring. All 444 were still present in the field text. That study recorded exclusions and emissions. Without the original score vectors, it could not tell whether the model would have picked the excluded IDs.

## The model's choice before and after the rule

We replayed all four affected three-page windows with the unchanged native Stock model on Linux. All four full serialized window records matched Stock's archived outputs, including the same 11,562 emitted IDs and all three damaged headers. A passive monitor captured 129,280 float32 logits per vector at three points in each selected step. All twelve vectors are in the [archive](evidence/). A logit is the score used to rank a candidate. The values below are measured differences in score units, without calibration as probabilities.

| Page | Repeated order | Excluded candidate | Its score | Emitted candidate | Its score | Excluded minus emitted |
| ---: | ---: | --- | ---: | --- | ---: | ---: |
| 4 | 306 | `230` | 22.875 | `271` | 40 | −17.125 |
| 67 | 432 | space | 51.5 | comma | 15.1875 | +36.3125 |
| 124 | 553 | space | 49.5 | `poly` | 14.5625 | +34.9375 |
| 184 | 677 | space | 44.25 | `poly` | 19.375 | +24.875 |

All four unguarded maxima were unique. Retaining the page-count rule alone gave those same four winners. At each failure, the second-ranked ID before masking became the actual winner. There were no ties at the top before or after either rule. The winning margin after both rules was 0.8125 on page 67, 0.25 on page 124 and 6.375 on page 184. On page 4, the winning margin stayed at 0.75. The blocked `230` was far below that page's runner-up. See [exact scores and hashes](../../coordination/WP-0114/summary.json).

### What one changed token did

On page 67 the native output immediately following a legitimate second copy of order 432 began `<BLOCK>text[56,`. At position 447 the guard barred space ID 223. This left comma ID 14 on top and produced `[56,, 475, 616, 507]` before order 433. On pages 124 and 184, ID 59799 decoded to `poly` at the same grammatical position. The resulting fragments were `text[56,polyclas.` and `text[56,polygon`, each followed by another block. All three prefixes became malformed at the decision under study. A reader accepting those headers would be ignoring genuine structural damage.

### Why this isolates the local effect

Definitions and release criteria are frozen in the [protocol](../../coordination/WP-0114/plan.md). At a fixed history let $s_t$ be the pre-mask score for ID $t$, $b$ the only excluded repetition ID, $e=1$ the end-of-sequence ID, and $y$ the observed ID. Exactly one of the three required page markers had appeared and the page was below its limit. The observed page rule suppressed only $e$. Both masks were checked byte for byte across every score, including nonwinning IDs.

For greedy selection among eligible IDs, ties go to the lower index. Write $a$ for the winner with only the page rule. With both rules active $y$ maximizes $s_t$ over $t\notin\{b,e\}$. The only additional eligible candidate for $a$ is $b$. Consequently

$$
a=\begin{cases}
b & s_b>s_y\text{ or }(s_b=s_y\text{ and }b<y),\\
y & \text{otherwise}.
\end{cases}
$$

On page 67 the gap is $51.5-15.1875=36.3125$. No assumption about calibration or about what the model intended is needed. Page 4 demonstrates that merely excluding an ID does not force a change. The samples use the checkpoint's native precision with logit widening to float32. The masks are exact on these measured vectors. Stock was replayed once per window. Prior WP-0113 logits were unsaved, and Eleven was not instrumented here. Identical archived emissions alone do not imply identical historical logits.

## Why it happened on three pages out of four

The separate [boundary analysis](boundary.md) reconstructs all 24,565 emitted decisions in the earlier register. The first 34-ID match after each of four genuine repeats stretches from a closing bracket and a field separator, through the repeated payload, into the next header. The differing previous bottom coordinates anchor the left edges. With 26 payload IDs on page 4, $34-2-26=6$ header IDs fit. The match includes the space, so the next candidate under scrutiny is the old coordinate. With 27 payload IDs on each other page, only five header IDs fit. The match stops at the comma. The next candidate is the space every correctly formed header here used. The repetition rule treats field text and box syntax as one stream.

The shift is enough to change what is excluded. The score observations are what establish that the exclusion mattered. There were three forced changes in three preselected failed headers and zero in one valid example. This is a complete count of the four identified sites in one synthetic register, with no estimate of the rate on other documents.

### Why an apparently clean length sweep can mislead

On the archived streams the current 35-token rule has four matches. A 34-token rule would already exclude an actual emission one step earlier in each case. A 36-token rule has zero matches on the archived emissions. Those streams already include the substitutions observed under the 35-token rule.

There is a precise conditional counterexample to interpreting zero as no future interference. Write $x_{u:v}$ for generated positions $u$ through $v-1$. At each failure the earlier follower is a space, $x_i=223$, and $x_{i-34:i}=x_{j-34:j}$. **If** the preferred space were emitted at $j$, the equal histories would extend to 35 IDs. At $j+1$ a 36-token rule would then exclude at least $x_{i+1}$, the earlier vertical coordinate. The earlier 35 IDs remain within the 1,024-ID limit. The [independent arithmetic check](../../coordination/WP-0114/crosscheck.txt) identifies those coordinates as 434, 638 and 842 respectively. This consequence follows from the recorded earlier spans alone. No alternative suffix was generated. Whether excluding the old coordinate would help, hurt or have no effect remains unknown.

## Smallest next test

Use a separate synthetic experiment to allow the preferred space only at the three recorded failures, then restore the normal rule immediately. Leave page 4 untouched as a control. Follow all four three-page windows through the original strict reader. Check the affected boxes, repeated orders in source order, text, completion, any new malformed blocks and any repetition loops. Compare every page to the original and the synthetic source, retaining failures. A space that leads to another malformed header would refute a one-step remedy for that site. Even perfect recovery in these selected examples would still require a separate generalization test. No treatment was run here.

## Reproduction and scope

All input references, native source, observer settings and reporting roles are pinned by the packet. Use Python 3.12 from the repository root. The arithmetic readers require only the standard library. The [second implementation](../../coordination/WP-0114/crosscheck.py) reconstructs the masks, makes its own first-maximum calculations, and compares each replay with the corresponding window on all four archived passes. [29 altered records](../../coordination/WP-0114/negative.txt) were rejected in memory.

```bash
set -eo pipefail
rd=docs/research/WP-0114
co=docs/coordination/WP-0114
sha256sum --check --quiet "$co/offline-inputs.sha256"
python3 -I -B "$rd/check114.py"
python3 -I -B "$rd/boundary114_test.py"
python3 -I -B "$rd/boundary114.py" | cmp - "$co/boundary.json"
python3 -I -B "$rd/recount114.py" | cmp - "$co/summary.json"
python3 -I -B "$co/crosscheck.py" | cmp - "$co/crosscheck.txt"
python3 -I -B "$co/negative.py" | cmp - "$co/negative.txt"
```

Frozen source da83b84b9e2345c6ca5c41f90d5042dced4cc8f6. Live release dcc1d94ce7363059b63bc1a7f89a0d0ac46759e3. Archive 02f48b65352ddc80e4a24f54c405b73083dc03ce. Readers 202fb202262c6d36dac9dbde122909c7178e5b75. Derived evidence b323f202c14dc9391c23ca2b748c2973fe0b0de2. Device copies add synchronization, so no timing conclusion follows. No model, guard or parser was modified.
