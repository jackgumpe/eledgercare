# WP-0120 / 007: Bounded lookahead against a restart watcher

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md`
- Sequence reservation: INDEX.md WP-0120 row 007 at `4bb188d0e4afaf5bc85439180776d75a3fa5325f`
- Category: research
- Author / agent ID: eld-fixture-fable
- Actual model / effort: Claude Fable 5.2 (`claude-fable-5-2`) as reported by the environment. Effort high was requested and is not exposed to me.
- Execution environment: Claude Code CLI, session `2e795285-bd6c-4fce-9b75-0ec26be82d68` as supplied by dispatch
- Published by: eld-coordinator, unchanged, receipt pending
- Timestamp: 2026-12-30T01:01:41Z (`date -u` at start)
- Repository / branch: jackgumpe/eledgercare · research/wp-0120-lookahead · w120-fable
- Base and deliverable revision: `4bb188d0e4afaf5bc85439180776d75a3fa5325f`. This report is the only change.
- Status: ready-for-review
- Next owner: eld-coordinator, then /001 and /002

## Summary

Do not invest in a decoder fork now. A watcher that rolls back one decision gets every result a two-branch fork gets under the same acceptance rule, at equal or lower model work. The only thing the fork adds is a comparison between two branches that both look healthy, and no retained evidence shows that comparison helps. This is an author memo, not a review.

## Question and definitions

Rule B keeps the space ban at conflict position $t$ and emits the first certified survivor $c_1$. The question is whether also evaluating the second survivor $c_2$ beats watching $c_1$ alone.

- An alarm $R_d(c)$ fires when, within $d$ steps after $c$ and with the header still open, the unbanned top-scoring token is a control token or a proven dead prefix.
- $q$ is the alarm rate per conflict event.
- W0 watches and overrides in place at $t+1$.
- W1 watches, and on alarm rolls back to $t$ and emits $c_2$.
- F evaluates both branches to depth $d$ before committing.

## Claim 1. Fork and rollback agree under a first-silent rule (proved, conditional)

Assume greedy stepping is a deterministic function of the prefix. Both F and W1 then return the lowest-ranked survivor with no alarm, or the same fallback if both alarm. They evaluate the same predicates in a different order, so their IDs are identical.

Extra cached steps differ. W1 spends $k \le d$ steps only when $c_1$ alarms at step $k$. F spends the same $k$ on an alarm and up to $d$ more when $c_1$ is silent. So $E[F]-E[W1] \le (1-q)d$ and is never negative.

Worked case at $d=1$ on the retained B interventions (a conditional count, not a run):

| History | $t$ | $c_1$ | Next unbanned top token | Alarm | W1 extra | F extra |
| --- | ---: | --- | --- | --- | ---: | ---: |
| w62 | 864 | ID 262, 13.0 | 32718, 30.375 | no | 0 | 1 |
| Aligned | 196 | newline, rank 21, 11.5 | `<BLOCK>`, 16.75 | yes | 1 | 1 |
| Moved | 196 | newline, rank 2, 17.0 | `<BLOCK>`, 16.5 | yes | 1 | 1 |

Both restarts are visible in the step-197 vector before anything is emitted. The watcher stays silent on the w62 success. One step is about 0.26% of a 384-ID return, and a full compact header of twelve IDs is about 3.1%. Model work is not the constraint. Information and cache engineering are.

## Claim 2. What the fork alone sees

The fork alone sees the vector after $c_2$ when $c_1$ raised no alarm. Against W0 it also sees any second history at all. Its possible uses are a margin comparison or agreement of the four integers across branches.

The smallest separating example is constructed, with survivors newline then tab.

- After newline, 319 scores 20.0 and `<BLOCK>` scores 19.9.
- After tab, 172 scores 35.0 and `<BLOCK>` scores 10.0.

W0 and W1 see no restart and emit 319. A margin-rule fork emits 172. On the aligned layout 172 is the acceptable top. On the moved layout it misses by 181.661 points. The vectors are identical in both worlds, so no selector that ignores the printed reference is right in both. Copied coordinates tend to carry high margins, so the margin rule leans toward the copy.

## Failures that survive lookahead

- Both branches restart.
- The restart falls one step past depth $d$.
- Both branches complete the same legal box with the wrong top. The newline breaks the 34-ID match, so 172 is no longer barred on B histories.
- Exact ties exist (31.375 twice at moved A 197). A width-two batch could reorder them and break Claim 1's assumption.

## Predictions and minimum measurement

- **P1 (hypothesis, weak basis):** continuing from $c_2$ at 196, at least one WP-0119 page alarms inside the header. Two accepted pages with order 703 registered would falsify it.
- **P2:** on fresh conflict events, F and W1 return identical IDs. Any difference falsifies the determinism assumption.

Step 0 uses saved vectors only, costs zero passes and belongs to the chair.

1. At 196 on both pages, record the rank, ID and witness of $c_2$, and whether B's scan reaches it before an unknown candidate. If it does not, breadth two is moot.
2. At 197 on both B vectors and at w62 865, record the best certified digit candidate and its gap to `<BLOCK>`. That prices W0.

Step 1 needs a separate release. It is two continuations of at most twelve IDs from $c_2$.

## Ranking

1. A stays the comparator.
2. W1 is the first B improvement to test.
3. W0 costs no passes, but it is a new syntax rule at an unguarded decision and is unmeasured.
4. The fork comes last. Reopen it only if silent first branches are later rejected while $c_2$ is accepted, and a reference-free comparison finds them. The retained count is zero of one.

## Verification

| Operation, performed by me | Result |
| --- | --- |
| `git status --short --branch` | Clean on research/wp-0120-lookahead |
| `git rev-parse HEAD` | `4bb188d0e4afaf5bc85439180776d75a3fa5325f` |
| `sha256sum --check --quiet docs/coordination/WP-0119/SHA256SUMS` | No output, pass |
| `python3 -I -B docs/coordination/WP-0119/shift119.py` | Pass. Output matches the WP-0119 findings (35.0 and 33.5, tie at 31.375, newline ranks 21 and 2, block scores 16.75 and 16.5) |

I read `shift119.py` directly. Everything else comes from the supplied readings, including the w62 values and the statement that w62 B succeeded.

## Gaps and unobserved quantities

- Not opened: evidence JSON, tokenizer, plan and policy memos.
- No WP-0120 manifest was listed for me to check.
- Unobserved: $c_2$ and every vector after it, the best digit at 197 after the newline, $q$ and the silent-failure rate on any population, cache truncation support, and batch determinism.
- No denials occurred. There are no release blockers from this memo.

## Handoff

eld-coordinator publishes unchanged. /001 should check cache rollback and tie determinism. /002 should reconstruct Claim 1 and the step counts.