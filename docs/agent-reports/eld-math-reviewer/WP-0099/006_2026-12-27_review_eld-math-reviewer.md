# WP-0099 / 006: Mathematical review of Workspace 2.0 LLA

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0099/006_2026-12-27_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0099/006
- Category: review
- Author: eld-math-reviewer
- Actual route: Requested `gemini-4-neon-xhigh` at xhigh via Antigravity CLI. Settings select Gemini Neon at xhigh effort, with backend identity and enforced effort unverified.
- Session: `4d79fe6d-d7ea-4340-a453-7090729c8a99` (Antigravity CLI)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-27T16:39:43Z
- Branch: `jackgumpe/eledgercare`, `review/wp-0099-math`, `w099-gemini`
- Inspected base revision: `3b6c712fc12d03547746784172ec0447d9f57cfb`
- Sources: `research/workspace-lla/*`, `docs/research/WP-0099/discovery.md`, WP-0099/004
- Status: changes-requested
- Next owner: eld-coordinator

## Summary and disposition

Independent mathematical review of the frozen advisory prototype. Counting, binding, dissent holds, two-bank rollback and page-trace equations reconstruct cleanly, while `lla.py` `lineage` breaks the six-turn ceiling. Disposition is **changes-requested** with one minimal fix.

## Reconstruction and challenges

**Counting.** In `policy.py`, D=S+B+H (S≥0, 0≤H≤B) gives calls D−H and rows D+B−H. WP-0097 (6105, 2445, 1628) yields 4477 calls and 6922 rows (+13.38%), assuming hits commit two nonterminal decisions. Readiness sums WP-0098 slots 3 and 8 (210+2878=3088, 0 failed) with speed unresolved. On `w02` in `summary.json`, issuer time drops 369.028 ms (566.737−197.709) while whole-request time rises 358.516 ms (1201.269−842.753), confirming WP-0099/004.

**Budget disproof.** With one serialized writer, s+r≤6 holds when optional starts check s+r+1≤6 and reserved starts convert r to s. Yet `lla.py` `lineage` sets `used=old["spent"]+len(old["panel"])-len(first["awaiting"])`. Linking unreviewed `exact` (`spent=4`, 2 awaiting) to `redesign` (`spent=4`, 2 reserved) passes with 8 committed turns, or 9 with a new child author.

**Evidence and target change.** Digests, case-insensitive independence, conflict rejection, dissent holds and `exact` precedence hold. In `discovery.md`, `??` refutes unseparated rollback (`01` versus `00`), and separate tentative state restores equivalence by one-bit induction only. On identical `TT?` bytes with opposite labels, any deterministic reader scores at most 1/2 (`gain=1, loss=1`), parking the merger.

**Page trace and Fable.** `witness.py` matches `check.py` on all seven cases (p=827+t−1+i, w=⌊p/32⌋+1, stop at page 3). Five nominal rows catch 3/5 seeded defects, `71` catches `last-only`, and `69-miss` catches `leaked-draft`. Seeded coverage proves table insufficiency only, never reviewer hit rates, model ranking or cost. Fable's `V_last` and algebra (0.10 versus 0.0504 at s=0.2, q=0.3, h=0.5, q²(1−q)≤4/27) check out, yet assume general reviewers never invent outside witnesses (p_out=0). WP-0097 refutes this because Opus /004 caught `t=71`. Correlation, false alarms and cost remain unmeasured.

## Blockers, limits and feature request

- **Blocker.** In `lla.py` `lineage`, charge uncancelled awaiting `original` seats and new child author sessions against the six-turn cap, updating `examples/link.py` and `test_lla.py`.
- **Optional limits.** `redesign` lacks `failed` and `abstained` fields to audit omissions. `plan` hardcodes r=2, open conjectures report `unreserved_turns=5` without reserving reviews, and `witness.py` omits continuation state, block masks and cache lengths.
- **Feature request and turn trade-off.** Add `redesign` failure/abstention fields and a shared `(started, reserved)` pair across `plan` and `lineage`. Drop standing third general reviews and spend that turn on a targeted witness-builder only when neither primary reviewer supplies an out-of-table boundary case.

## Verification and handoff

- **Supplied readings.** Routing files, `research/workspace-lla/*`, `discovery.md`, WP-0099/004.
- **Supporting reads.** `WP-0097` (`amendment.md`, `check.py`, `results.txt`), `WP-0098/summary.json`, `WP-0099` (`team.md`, `boundaries.md`).
- **Executed in `w099-gemini`.** `date -u` (2026-12-27T16:39:43Z), `git status --short --branch` and `git rev-parse HEAD` (clean on `review/wp-0099-math` at base SHA), `python3 -I -B research/workspace-lla/test_lla.py` (14/14 OK in 0.541s, covers `probe` denials), `python3 -I -B research/workspace-lla/lla.py demo` (exit 0, outputs match).
- **Not run.** Standalone `lla.py probe`, `examples/link.py`, `check.py`, `discovery.md` snippet (unauthorized or redundant).

No edits made. Next owner is `eld-coordinator` for verbatim publication and the minimal `lineage` fix.
