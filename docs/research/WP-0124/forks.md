# Which continuation should we inspect first?

**Keep I as the comparator.** Can waiting for the next decision preserve a useful newline without replaying the prompt? The [paired run](../../coordination/WP-0124/claims.txt) found no such newline. All five eligible line feeds (ID 201) led to a block restart. Two spaces (262) continued normally. This supports testing horizontal first with a fallback if horizontal itself restarts. A second proposal preserves G's preference for a successful first continuation by isolating one step. Neither was run on the model.

| Fixed sample | G and I, each | A | G discarded prompts / token forwards |
| --- | --- | --- | --- |
| Four challenges | 24/24 orders, 12/12 pages, 4/4 windows | 20/24, 10/12, 2/4 | 4 / 788 |
| Offset control | 6/6, 3/3, 1/1 | 6/6, 3/3, 1/1 | 0 / 0 |
| Historical moved control | 6/6, 3/3, 1/1 | 6/6, 3/3, 1/1 | 1 / 197 |

G and I returned identical IDs and text per window. A lost Maple on both near challenges. I and A discarded nothing. Offset had no opportunity. Shared pages limit inference. The [records](evidence/) give both next decisions at each fork, but the cancelled LF paths have no completed grades.

## Two conditional choices

Keep the [eligibility and certificates](../../coordination/WP-0124/plan.md) fixed. At the first eligible zero-based index $j$, let $f$ be the first whitespace choice and $b$ the distinct certified horizontal alternative on the same history and scores. Consume the opportunity even if $b$ is unavailable, in which case keep $f$. I takes $b$ whenever available. For either candidate $c$, let $a_c=1$ only if its own next decision is unforced, has no repeat bans and selects block 128828 before and after the guards. Otherwise $a_c=0$. Page and stop controls stand.

For default $d$ and other candidate $e$, try $d$ privately. Only on its alarm try $e$. Keep $e$ exactly when $a_d(1-a_e)=1$, else keep $d$. Disable further retries.

* **Isolated first choice** uses $d=f$. Save the fork state, advance one token and retain that child through its next score. On alarm, evaluate $b$ from the original state. On two alarms resume the saved $f$ child, including its restart. This is G's decision with a different state management requirement.
* **Horizontal first** uses $d=b$. On alarm allow $f$ a chance, restoring $b$ on two alarms. This can use verified fresh replay on exceptional paths, avoiding a cache requirement on ordinary paths. It changes I only when horizontal alarms and the first choice does not. Two silent continuations always leave it with I.

With deterministic exact state, each child equals a fresh prefix followed by its own token. Taking the selected child's next decision therefore agrees with the corresponding fresh policy. Equal transitions on every subsequent step preserve that equality by induction. Two alarms still leave a broken header. No search for a third token follows.

## What one extra decision costs

Use the [WP-0121 accounting](../WP-0121/state.md). Through the next score, $L=j+2$ calls comprise one prompt and $j+1$ token forwards. For available alternatives let $r=a_d(1+a_e)$ count rejected fresh attempts. Fresh replay costs $(1+r)L$ calls, wasting $r$ prompts and $r(j+1)$ token forwards. Isolating both children costs $(L-1)+1+a_d$ calls because the fork score is computed once. Only one child is discarded when two are inspected.

| At $j=196$ | Fresh | Isolated, first child retained |
| --- | ---: | ---: |
| First silent | 198 | 198 |
| Alarm then silent | 396 | 199 |
| Two alarms | 594 | 199 |

Discarding the first child but saving the fork costs 200 on two alarms. On each observed fork $a_f=1,a_b=0$. Both proposals would choose 262 under exact equivalence. Horizontal first would spend I's 198 calls. Isolation would discard one forward per challenge and one on the historical control. These are conditional counts through the next score. Memory, copying, verification, subsequent generation and elapsed time require measurement.

**Open obligation.** Snapshot after scoring $j$ before appending any choice. Isolate every writable attention and indexer cache, lengths, hidden state, positions, rotary and routing metadata, DASH page map including `_uocr_pg.mcum`, IDs, raw and masked scores, repeat history, page counters, budgets, stop state, selector flags and private streamer. The [native loop](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1126-L1206) provides no demonstrated branch isolation. Shared globals require serialized save and restore. Test both branch orders against fresh calls on identical images, prompt and configuration. Demand unchanged parent state and exact per-branch histories, scores, masks, guards and final bytes. Keep resource limits and audit totals cumulative across attempts. Abort on drift, invalid state or exhausted limits. Clean up every exit. Publish only the completed selected path once.

## The smallest separation

Construct far Maple with all other text and edges correct. A combined order at baseline 516 targets top 502.4 and bottom 539.4 points. A grid integer $q$ projects to $1224q/999$ rounded to 0.001 pt. Top 410 and bottom 440 give 502.342 and 539.099, within eight points. Bottom 499 gives 611.387, failing silently **after the same next token 410**.

* LF followed by 410 then a valid box, versus a horizontal restart, saves a page under either proposal that I loses. Reverse the paths and all three pass.
* Give both paths 410. A bad bottom only on LF defeats isolation's preservation claim. A bad bottom only on horizontal defeats both I and horizontal first. No one-step alarm can distinguish these two worlds from those follow decisions.

First test the horizontal fallback on one new matched window with a horizontal restart and valid LF, plus the reversed control. A real passing LF lost by I *without* a horizontal alarm would instead motivate isolation. Compare whole windows, exact registered page occurrences and discarded calls against I and A. Keep every abstention and failure, score failed pages zero and require all three pages and normal stop without loops. Any lost passing page defeats preservation. No matched gain leaves extra work unjustified on the sample. No runtime change is released.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/forks124.py`. The check uses [offline pairing](claims124.py), observed scores and constructed tapes. Evidence and predecessor sources are pinned at `7e93eb7c6e84410457a6d91350b2dcea79089526`. Pass digits are I, isolated first choice, horizontal first.
