# WP-0112 / 004 Row identity in a parallel page reader must come from ink, never from text

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-fixture-fable/WP-0112/004_2026-12-29_research_eld-fixture-fable.md` |
| Sequence, category, author | 004 · research · eld-fixture-fable |
| Model and effort | Environment reports `claude-fable-5-2`. Requested effort high, applied effort not exposed |
| Session and environment | `c9d0d6eb-838c-410f-9337-99d0daefc1e5` as given in the dispatch, not otherwise exposed. Claude Code CLI |
| Timestamp | 2026-12-29T05:05:39Z at start of work |
| Repository and branch | jackgumpe/eledgercare · research/wp-0112-parallel · worktree w112-fable |
| Base and inspected revision | `d1ce7cf62696238dbef58d4bce972023ac32baba` |
| Deliverable | This memo only. No other file changed. Publication receipt pending |
| Status and next owner | ready-for-review · eld-owner-probe (/005) and eld-math-reviewer (/006), then chair |

## Finding

**A parallel reader can keep one occurrence per real line only when identity is assigned by disjoint visual evidence. Any rule that reconciles proposals by their text fails on a constructed pair.** Where two rows share visual units, the certificate below cannot be trusted and the count rests on an unverified learned reader. The bounded alternative uses the certificate to assemble drafts for the exact serial verifier, so a lost row costs time and never changes output. A standalone parallel reader changes output and needs a new quality evaluation.

## Obstruction

A page has real lines $j=1..n$ with texts $x_j$. A parallel reader emits proposals $i=1..m$ with texts $t_i$. Let $R$ be any rule that keeps or drops proposals using only the multiset of texts, with or without scores that depend on text alone.

- **Page A** holds two real lines that both read $s$. The proposer fires once on each.
- **Page B** holds one real line reading $s$. The proposer fires twice on it.

$R$ receives $\{s,s\}$ both times. Keeping two is wrong on B. Keeping one is wrong on A. No text-only $R$ is correct on both. Deduplication by string, by edit distance and by content-keyed slots all fall under this pair.

## Mechanism, a claim ledger

- **Observed at inference.** $U$ is the set of cells of the encoder patch grid. Ink $w(u)\ge 0$ is the dark pixel count of cell $u$, and $I=\{u : w(u)>0\}$.
- **Supplied.** A graph $G$ on $I$ joins ink cells in the same row band within a horizontal gap of $g$ cells, and vertically touching ink cells.
- **Learned.** Each proposal has a hard claim $a_i(u)\in\{0,1\}$ and a text $t_i$. Its support is $S_i=\{u\in I : a_i(u)=1\}$. The ledger is $c(u)=\sum_i a_i(u)$.

Accept the page when all three rules hold. Otherwise abstain.

1. $c(u)=1$ for every $u\in I$.
2. For every edge $(u,v)$ of $G$, one proposal claims both ends.
3. Every $S_i$ is nonempty and connected in $G$.

All three are counts over cells plus one connected-component pass. No token order is used.

**Claim.** Assume separability S, meaning the real lines are exactly the connected components of $G$. Then an accepted page has exactly one proposal per real line.

**Argument.** Rule 1 gives each ink cell one claimant and leaves no component unclaimed. Rule 2 makes the claimant constant on each component, so every support is a union of components. Rule 3 reduces that union to one component. Proposals and components correspond one to one, and S identifies components with lines.

Under S the ledger amounts to agreement with a connected-component line segmentation, which is a familiar technique. The decision-relevant part is that multiplicity is settled by observed ink and text never enters. The ledger does not certify the text.

## Worked example

Six row bands $u_1..u_6$ are each treated as one cell. Ink is $w=(40,0,40,0,31,0)$, in illustrative units. Bands $u_1$ and $u_3$ both read $s$ = "OIL FILTER 1 12.50" and $u_5$ reads $r$ = "LABOR 2 90.00".

| Case | Claims | $c$ on ink | Result |
| --- | --- | --- | --- |
| A read correctly | $p_1\to u_1$, $p_2\to u_3$, $p_3\to u_5$ | 1, 1, 1 | Accept and emit $s,s,r$ |
| A with $u_3$ missed and $u_1$ read twice | $p_1,p_2\to u_1$, $p_3\to u_5$ | 2, 0, 1 | Abstain by rule 1 |
| A merged | $p_1\to\{u_1,u_3\}$, $p_2\to u_5$ | 1, 1, 1 | Abstain by rule 3 since $u_2$ is blank |
| B, one real $s$, proposer fires twice | $p_1,p_2\to u_1$, $p_3\to u_5$ | 2, 1 | Abstain by rule 1 |

The second row emits $\{s,s,r\}$, the correct multiset. Proposal count and total text ink ($40+40+31=111$) both pass a global check. Only the per-cell ledger catches the compensating error.

## Where it becomes impossible

S is a property of layout and grid size, and it is not observable at inference. It fails in two ways.

- **Two rows in one component.** This happens when row pitch falls below one cell or a ruling line joins rows. One proposal claiming both rows and emitting $s$ once passes all three rules. The correct two-proposal reading violates rule 2. The ledger then accepts the collapse and rejects the truth.
- **One row in two components.** A wrapped row forces two outputs.

A guard on component height against the page mode is a plausible heuristic. It is unproved.

## Comparators, fallback and reversal

**Rival.** Regional proposals feed the stock serial decoder, which accepts the longest draft prefix equal to its own choices. I assumed this verifier form and did not inspect its source. Output is exact. A lost row shows up as a rejection, and positional comparison then discards every later line of the draft.

**Hybrid.** Ledger-accepted components set the draft count and order, and the verifier is unchanged. Abstention sends the page to plain serial. Output stays exact.

**Time.** For the hybrid, $T=T_p+T_v+qT_s$.

- $T_p$ is proposal and ledger seconds.
- $T_v$ is verification seconds.
- $q$ is the fraction of pages abstained or rejected.
- $T_s$ is serial seconds for those pages.

All four are unmeasured. The comparator is Eleven on the same documents in whole-document seconds, with failures included. WP-0103 found the verified one-follower predictor slower than serial in eight of eight comparisons, with a dense median of −8.83%. So $T_v$ alone may erase the gain. This interacts directly with the /003 decoding family.

**Quality, standalone reader only.** The unit is one true line occurrence on synthetic pages. The metric is missed plus spurious plus merged occurrences over true lines, with exact text match on matched lines. Abstained pages are reported separately and charged $T_s$.

**Reversal.** If the serial target itself drops or repeats an identical row, exact verification preserves that error and the ledger becomes the better occurrence reference. If $q$ is large, plain Eleven wins.

## Falsifier and minimum deciding observation

The deciding check runs on CPU with no model. On rendered synthetic pages with known rows, count the components of $G$ at the encoder grid size. One repeated-row page where components differ from true rows falsifies S for that layout. If most repeated-row pages fail, neither the reader nor the hybrid merits investment.

**Signal to retain in the scale test.** After the run, outside the clocks, compute from saved outputs and known truth for each window:

- the number of line strings with multiplicity above one
- whether the copies are adjacent
- whether the serial multiplicity equals truth

## Checks, gaps and state

**Supplied readings.** The dispatch text, routing files, the WP-0112 assignment and the WP-0111 findings.

**Checks I performed.**

| Check | Result |
| --- | --- |
| `date -u` | Tue Dec 29 05:05:39 AM UTC 2026 |
| `git status --short --branch` | `## research/wp-0112-parallel`, no changes |
| `git rev-parse HEAD` | `d1ce7cf62696238dbef58d4bce972023ac32baba` |
| Read `docs/research/WP-0103/findings.md` in the worktree | Source of the eight-of-eight and −8.83% figures |

**Gaps.**

- The worked example was computed by hand. Nothing was executed, including the standard library check assigned to reviewers.
- The encoder grid size, the gap $g$, S on any real or synthetic layout, text accuracy and every time term remain open.
- No priority in the literature is claimed.

**State changes.** None. No files were written, and there was no network, hardware or model use.

**Handoff.** /005 should challenge the verifier assumption and the runtime premises. /006 should reconstruct the obstruction pair, the claim and the four table rows.