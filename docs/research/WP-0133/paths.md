# Can two complete line readings recover a missed field?

Keep two partitions available, then resolve their returns once per source line. [WP-0132](../WP-0132/findings.md) found complementary word boundaries on familiar material and shared failures when word gaps narrowed. This motivates two controls. A simple height-relative rule tests whether the extra geometry is necessary. A contact rule tests what can be recovered inside a contiguous run using original pixels. None of the proposal rules sees text. A whole-line reader trained on varied geometry might bypass the boundary problem.

## Four partitions of the same ink

The input to [`proposals(image)`](paths133.py) is an upright, single, left-to-right, ink-tight Pillow L line. Width $W$ and height $H$ are positive pixel counts. Let $R_x=\{y:I(x,y)<128\}$ for column $0\le x<W$. Occupied columns have nonempty $R_x$. The first and last rows and columns must contain ink. A run is a maximal contiguous sequence of occupied columns. Its box uses minimum and one past maximum ink coordinates on each axis. Let $n$ be the number of runs. Index them from zero. Gap $g_i$ before run $i$ counts the empty columns between runs $i-1$ and $i$.

1. **Local.** Call [the revised WP-0132 rule](../WP-0132/local132.py) unchanged. For adjacent run heights $a,b$, set $u_i=2(a+b)+\min(2H,3\max(a,b))$. Cut if $15g_i\ge u_i$. In the ambiguous range $12g_i<u_i<18g_i$ first replace the right side by the mean of $u_i$ and those immediate neighbor scales $u_j$ with $12g_j<u_j$. The implementation cross-multiplies integers.
2. **Primary.** Call [the global partition](../WP-0132/lattice132.py) unchanged, retaining one path. A span $[i,j)$ has enclosing width $w_{ij}$ and cost $2\max(0,H-2w_{ij})+s_j$ with $s_n=0$ and $s_j=\max(-3H,\min(3H,3H-12g_j))$ otherwise. Starting from cost zero, minimize accumulated cost over earlier predecessors, breaking ties by smaller predecessor index. Every path ends with one such span. Induction on the endpoint proves optimality. No additional lattice edges go to the reader.
3. **Relative.** Use the [WP-0132 integer test](../WP-0132/compare132.py) $10g_i\ge3H$, including equality.
4. **Contact.** Preserve every local boundary. Additionally cut before column $x>0$ if $R_{x-1}$ and $R_x$ are both nonempty and disjoint. Multiplying adjacent columns of the binary ink mask gives a positive value precisely on shared rows. A blank column alone never triggers this refinement. Recompute tight vertical bounds on each fragment.

Each geometry rule partitions the run sequence or refines a partition within occupied columns. The ordered half-open x intervals are disjoint, with only empty columns omitted. Tightening to the minimum and maximum ink rows within each interval retains every dark pixel. Hence each path assigns every dark pixel exactly once. Neither accurate semantic grouping nor successful recognition follows. Every returned box is a plain integer tuple in source line coordinates.

For two solid width-eight runs of height ten with a three-column gap, local and contact join them because $45<60$. Relative cuts exactly at equality. Primary also cuts since the cut costs $30-36=-6$ and neither fragment incurs a penalty. At gap two all join. If the gap is a true word separator, neither transcript path receives two isolated crops in the latter case.

A second example has adjacent occupied columns with row sets $\{0,2\}$ and $\{1\}$. Their vertical ranges intersect but the actual ink has no horizontal overlap. Only contact cuts. Adding a dark pixel at row 1 of the first column suppresses that cut. The same disjoint sets could represent a single diagonal glyph. Contact can therefore create false splits and still miss a true boundary bridged by one row.

## Literal grammar and abstention

Build a transcript independently for each complete path. The caller obtains and orders crop reads. This module invokes no reader. `parse(text, grammar)` splits on exactly one ASCII space, retaining empty tokens. A match at index $i$ requires token $i$ to be exactly `Order` and the next token to contain exactly three ASCII digits. Preserve leading zeros. With `initial`, test index zero only. With `any`, test all consecutive pairs. Return `None` for zero matches, the string for one and `?` for two or more positions, even if equal. Tabs, punctuation, case, Unicode digits and doubled spaces are never repaired.

`dual(local_text, primary_text, grammar)` parses each string separately. If either is ambiguous, abstain with `?`. Otherwise remove absent values. Zero distinct values return `None`, one returns that value and two return `?`. This is symmetric, never mixes tokens across paths and returns at most one ID per input line. The same ID on different lines remains separate. In particular two paths returning `007` agree, whereas two matching positions within a single `any` transcript are ambiguous.

This rule does not dominate a single read. Local `Order 007` and primary `Order 008` lose a correct local return to abstention. A negative line `Reference Order 007` with an absent rival creates a false positive under `any`. Conversely an intact primary can recover a local absence. A matching grammar is evidence of syntax only.

## Cost and decision test

Masking, contact and four disjoint sets of crop scans take $O(HW)$ pixel work. Global optimization adds $O(n^2)$ work. Peak auxiliary space is $O(HW+n)$, including masks, with no GPU allocation. Each original path has at most $n$ boxes and contact at most $W$. Separately parsed transcripts cost linear time and token storage in their respective string lengths. Count distinct crop calls and normalized frames as well as localization and reader time. A tight thin fragment can cost more frames than a broader, taller crop. The geometry bound cannot establish fit or speed on a 16 GB card.

On identical fresh lines compare local, primary, relative, contact and dual at fixed reader weights and grammar. Score exact boxes and committed field values separately. Compare dual to each individual path on all true ID appearances, with paired gains and losses, false positives on all negatives, abstentions and exact pages. Charge every omitted, rejected, wrong or ambiguous positive as a failure. Ambiguous negatives also defeat exact pages. Test adjacent and separated print separately. If dual fails to improve correct IDs over the stronger single arm, or adds false positives or loses exact pages, the extra path lacks support under this criterion. Compare against direct line reads under matched geometry training before attributing gains to localization.

Sources and [assignment](../../coordination/WP-0133/assignment.md) at `d22fd37a561c78d859f28120102eba9b3a4d30f3`. The script pins both WP-0132 modules, checks constructed lines and enumerates tight four-column, three-row binary masks. From the repository root run

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0133/paths133.py
```
