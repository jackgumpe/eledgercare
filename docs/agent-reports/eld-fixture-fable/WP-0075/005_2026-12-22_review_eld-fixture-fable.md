# WP-0075 / 005 The new evidence supports the chair's order

- **Path** `docs/agent-reports/eld-fixture-fable/WP-0075/005_2026-12-22_review_eld-fixture-fable.md`
- **Category** review · **Author** eld-fixture-fable · **UTC** 2026-12-22T04:47:39Z
- **Route** Claude Code, claude-fable-5-2. Effort high requested, not exposed. Session 841e4a17-14db-4c40-9fbe-b89add5099cf as dispatched. Usage not exposed.
- **Branch and base** jackgumpe/eledgercare research/wp-0075-interactions at `0e3d10ca68818f61cb97e3810126e877e57f62e2`, clean.
- **Independence** I wrote opening 001. I do not accept my own launch-cost estimate here. Neon or Opus should judge it.
- **Status** ready-for-review · **Next owner** eld-coordinator

## Decision

**AGREE** with the exact order in proposal.md. Nothing blocks that order. This is a bounded endorsement of a research ranking and of no execution.

## Do the three new facts reverse it?

No. Each one argues against going straight to a bundled edit.

- **Sign flips.** S−P is negative in three of six profiles and every gap sits inside its own shift. The premise that selection leads is now weaker, which is a poor reason to edit the selector first.
- **55 against 54.** Nearly equal launch counts beside nearly equal host spans fit a launch-count reading. Dividing the WP-0074 spans by these counts gives about 12.4–13.5 µs per launch for selection and 12.8–13.4 µs for preparation. That arithmetic mixes a stock trace on another input with later cached runs, so it is illustrative only.
- **Carbon's bundle.** If that reading holds, dropping the sort, maximum and rank vector removes about 3 of 55 launches. That is roughly 7 ms per 797 ms sample, near 0.9%. Carbon's own stop rule sits at 1%, and adjacent controls differed by −2.04 to +79.27 ms. The likeliest result is a miss that cannot say which edit failed or whether queueing hid a real saving. Carbon is right that equal spans can hide unequal savings. The isolated contrast in step 2 answers that, because a 40 µs effect can be repeated there until it is visible.

**What would change my view.** An isolated contrast showing the bundle saves several times the launch-model figure. The autograd wrapper is host work that no launch count prices.

## For the later protocol, not blocking

1. State beforehand that the launch-count reading predicts no separation in step 1. A tie then supports that reading and leads to the isolated contrast named in step 3.
2. Step 2 is gated on both S−P and W−Q separating. The value of removing one sort does not depend on W exceeding Q. Let the tie branch reach the one-sort contrast explicitly.
3. The hurdle D takes a maximum over all blocks, so one drift excursion like the 79 ms case withholds every ranking. Report which block set D.

## Checks

- **Supplied** Routing, assignment, brief, proposal, four openings, both scripts, offline notes, transcripts and pinned excerpts.
- **Performed myself**
  - `python3 -I -B docs/research/WP-0075/check.py` completed without error. It printed the six replay rows and the 2.47182556 against 2.42442999 contrast, identical to cpu.txt apart from that file's torch line.
  - `python3 -I -B docs/research/WP-0075/trace.py` completed without error and matched trace.txt exactly. It reported 26,816 matched launches, 55 and 54 per visit, 11 and 19 past their region and 0 past the next count entry.
  - `git rev-parse HEAD`, `git status --short --branch` and `date -u`.
- **Not done** The `--torch-cpu` run was outside my permitted commands, so the 499-row byte equality remains the chair's observation. I did not check that the WP-0069 region labels match S and P as the proposal defines them. No GPU, model, write or delegation.
- **Denials** None.