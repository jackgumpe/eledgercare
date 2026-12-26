# WP-0096 / 002: Preflight review of the joint scheduling candidate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0096/002_2026-12-26_review_eld-owner-probe.md`
- Reservation: INDEX.md, WP-0096 row 002
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code CLI, requested claude-opus-5-6 at xhigh. Session reports claude-opus-5-6. Effort not exposed.
- Session: 46489f65-0b83-48f8-89cb-ef23bf96f77c
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-26T17:47:41Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0096-runtime
- Inspected revision: `f31396513a517c24209ebc9e85550ce99e170c80`
- Status: accepted for the CPU-only prediction step
- Next owner: eld-coordinator

## Disposition

**Release the single scored prediction.** I found no blockers and require no source corrections. This is an independent review. I authored none of the candidate.

## Checks performed

The checkout was clean at the inspected revision. `python3 -I -B docs/research/WP-0096/check.py` passed. It matched 128 grids, 44 of them feasible, and replayed 6,121 saved decisions plus 3,398 constructed steps.

I read the native source, WP-0092 worker and schedule, WP-0067 observer, WP-0086 renderer, WP-0095 ranking section and `seal.json`. The candidate files, contract and assignment were supplied readings.

## Findings

**Linux dependency.** Lines 1166–1195 confirm the claim. After the stop and length checks, the next scan needs only committed tokens, and the next model call does not use the ban list. Lines 608–623 write scores only at line 622. The mask must still follow score production and precede the page guard. The timing formula and both examples are correct under their stated assumptions.

**Solver.** The earliest-start argument holds. Every start order and placement is covered, unread buffers stay live, and load can only fall between starts. Device order and worker-specific delays match the contract.

**Witness checks and controls.** The judge separately rebuilds occupancy, delays, issue order and memory. The rank rule matches WP-0095. Abstentions cannot count as strict wins.

**Blind procedure.** Prediction reads only cases, removes IDs and saves output before scoring. Custody remains procedural on a shared machine.

## Optional notes

1. All 6,121 recorded masks were empty. A helper that always returned nothing would pass that portion. Evidence for nonempty masks comes only from constructed cases, and /004 should say so.
2. `numeric_gate` omits the reversal and stream-control checks. Reports /003 and /004 must verify them separately. A reversal needs a strict loss for the opposite choice, since a different witness may only be a tie.
3. The search has no state reuse. Seven unconstrained CPU tasks allow up to 11,022,480 ordered placements, while the largest public graph has five tasks. A timeout is possible and must stand as a failure.
4. `predict` records the case digest without comparing it to the seal. Compare the staged file with `seal.json` before running.
5. The random grids contain at most one GPU task and only host buffers. Two-operation ordering and device memory rest on hand-written examples and the proof.
6. A failed control stops scoring before any table is produced. Report the saved failure and full denominator manually.
7. When the token budget expires, native code submits one last model step with no later scan. A live helper must discard that pending plan. All replayed windows ended with a normal stop.

## Limits and gaps

The replay establishes identical ban sets from saved history. It does not show concurrent execution, live output identity or a speed gain. A pass on the sealed cases would support only these finite known-cost graphs and these specific controls.

I did not access sealed material, open the WP-0095 PDF or compare historical Git objects. The Python version was not recorded. No commands were denied. No model, GPU or network research was used.

## Handoff

The coordinator should stage only the cases, run one prediction, commit its digest, then reveal references for /003. Any candidate change before opening requires another review.