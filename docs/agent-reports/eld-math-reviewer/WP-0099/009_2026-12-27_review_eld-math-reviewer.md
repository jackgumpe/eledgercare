# WP-0099 / 009: Recheck of lineage budget and paired scoring

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0099/009_2026-12-27_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0099/009
- Category: review
- Author: eld-math-reviewer
- Actual route: Requested `gemini-4-neon-xhigh` at xhigh via Antigravity CLI. Settings select Gemini Neon at xhigh effort, with backend identity and enforced effort unverified.
- Session: `1249fc3f-76fe-4b4a-af0a-50e6e1bb6bd0` (Antigravity CLI)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-27T16:51:07Z
- Branch: `jackgumpe/eledgercare`, `review/wp-0099-math`, `w099-gemini`
- Inspected base: `20d1b9e911e165b21ee62edfe0ca27c3420acc83`
- Related: WP-0099/006
- Status: accepted
- Next owner: eld-coordinator

## Disposition

Independent recheck of the /006 budget blocker and amended paired scoring. Both fixes reconstruct cleanly and authorized checks pass. Disposition is **accepted** for this advisory rehearsal, with no blockers or code corrections needed.

## Reconstruction

**Lineage budget.** In `lla.py`, parent cost `s₀+r₀` charges waiting, timed-out, and returned panel seats. New child authors add `a=|W(new)\W(old)|` over case-folded `(principal,session)` pairs. Combining `s₁≥s₀+r₀+a` with `s₁+r₁≤6` yields `s₀+r₀+a+r₁≤committed≤6` and `committed+unreserved_turns=6`. The /006 disproof (`s₀=4,r₀=2,r₁=2`) now fails. One-step linkage and rejecting `parent` in `check` block deeper chains.

**Paired counts.** In `policy.py`, `rows⊆planned` enforces `planned=observed+|missing|`. `None` failures and `"abstain"` score non-matching and list separately per arm. Observed rows satisfy `baseline_correct=proposed_correct−|gains|+|losses|`. In `exact`, unstable controls win first, then mismatches, then missing, failed, or abstained cases force `incomplete`. In `redesign`, missing cases force `incomplete`, blocking omitted losses, while a baseline hit turning failed or abstained becomes a loss and parks the candidate.

## Optional limits

No blockers remain. Because this checker is stateless, the host must prevent sibling forks from one parent and charge relaunches on reused sessions. In `redesign`, a proposed failure or abstention where baseline also missed is not a loss, though `proposed_failures` and `proposed_abstentions` surface it.

## Verification

- **Supplied readings.** Routing files, assignment, WP-0099/006, and `research/workspace-lla` (`lla.py`, `core.py`, `policy.py`, `test_lla.py`, `MODULE.md`, `examples/link.py`, `examples/redesign.json`).
- **Executed in `w099-gemini`.** `date -u` (2026-12-27T16:51:07Z), `git status --short --branch` and `git rev-parse HEAD` (clean `review/wp-0099-math` at base SHA), `python3 -I -B research/workspace-lla/test_lla.py` (18/18 OK in 0.600s), and `python3 -I -B research/workspace-lla/lla.py demo` (exit 0, outputs match).
- **Not run.** Standalone `lla.py probe` and `examples/link.py` (outside allowed commands or redundant). No edits made. Next owner is `eld-coordinator`.
