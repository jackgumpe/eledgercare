# WP-0126 / 001: Source and runtime review of the line feed rescue study

- Report path: `docs/agent-reports/eld-owner-probe/WP-0126/001_2026-12-30_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Requested route: Claude Opus 5.6, xhigh, Claude Code CLI
- Actual model / effort: session reports `claude-opus-5-6`, effective effort not exposed
- Session: 8f9e8554-e0b5-4a6f-8636-1d71ff2da97d
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T16:22:10Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0126-runtime`
- Base and inspected revision: `43e07b92f60cc736f6c1ba34e9c4592679a3b58f`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted** for one bounded 18-slot run of this exact source, conditional on the chair's installed CPU checks, a valid one-use release and sole GPU admission. I found no execution blocker and require no corrections.

I authored none of this source. My stable ID proposed the ln 2 bound in WP-0125 /001, so /002 should check that bound independently.

## Checks I executed

All ten authorized commands succeeded, with no denials. The worktree stayed clean.

| Check | Result |
| --- | --- |
| Pinned input digests | pass |
| `predict125_test.py` | 5 passed |
| `layout126_test.py` | 10 passed |
| `rescue126_test.py` | 6 passed |
| `rescue126.py WP-0125` | I 24/24, L 22/24, no LF rescue |
| `check126.py` | five archived forks passed |
| `grid126.py endpoints` | 2.9375 and −1.8125 |

## Findings from source

**Decision and pairing.** The routing logic matches `probe125.py`. L and I share one unedited fork vector. Each branch issues its own mask, checked by digest. The route uses original logits for the lead and rebuilt guarded vectors for the next step. The horizontal scan follows the same ranking as the first choice, so the lead cannot be negative on a supported pair. Unpaired evidence stops the run.

**Placements.** The manifest gives five new Maple rasters. Both flanks match the WP-0125 inset hashes. I did not render them.

**Grades.** Challenges and controls stay separate. A pass now also requires a normal stop. An LF rescue requires a supported distinct pair and a page that only L passes.

**Lease.** Limits match the assignment. WP-0125 took about 424 seconds, 18 events and 10.8 MB, against limits of 1,200 seconds, 96 events and 64 MiB. Its lowest free disk was about 10.51 GiB, close to the 10.25 GiB admission floor.

## Limitations, not blockers

- The secant rests on two points and only selects positions. The y404 estimate is 0.0056 below ln 2. At the estimated leads for y404, y424 and y444, S leaves LF only if q_L/q_I is at most about 0.503, 0.646 and 0.829. The y464 estimate favors spaces and may yield no distinct pair. A tie or a smooth trend is not a rescue.
- `recount126.py:175-180` records whether the historical A output matches but does not enforce it. The chair must confirm matching IDs and raw text before any claim for P.
- `cross126.py:73` accepts only LF as a native whitespace winner. Another whitespace winner would stop this post-run check and need separate review. It would not invalidate the captured run.
- When L and I make the same choice or have no fork, their output digests must match. Any nondeterminism there ends the series without a retry.

## Not run

I did not run `cpu126.py`, `prepare126.py` or `parts126.py`, which are chair work. `recount126.py`, `claims126.py` and `cross126.py` need live evidence. I inspected the last four of these six from source, along with the supplied text of the first two. No tokenizer, model, device or environment check was performed.

## Handoff

The chair should bind `43e07b92f60cc736f6c1ba34e9c4592679a3b58f` as the release source, complete the installed checks and recheck disk and GPU ownership at launch. Any later change under `docs/research` voids this acceptance.