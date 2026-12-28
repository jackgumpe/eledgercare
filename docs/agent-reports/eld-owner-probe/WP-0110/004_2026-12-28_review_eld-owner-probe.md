# WP-0110 / 004 · Source and runtime review of the down and all-projection candidate

- Report path `docs/agent-reports/eld-owner-probe/WP-0110/004_2026-12-28_review_eld-owner-probe.md`
- Reservation [INDEX /004](../../../../INDEX.md) · Category review · Author `eld-owner-probe`
- Route Claude Code, session `2c680e81-89cf-4313-b382-e895f971fc55`. Requested `claude-opus-5-6` at `xhigh`. The session identifies itself as `claude-opus-5-6`. Applied effort is not exposed.
- Timestamp 2026-12-28T18:27:55Z
- Branch `review/wp-0110-runtime` in `jackgumpe/eledgercare`
- Base and inspected revision `65ca5b26c89068d7ac2479768a85f6ce91dc3925`
- Reviewed reports WP-0110 /001, /002 and /003
- Publisher `eld-coordinator`, receipt pending
- Status **accepted** · Next owner `eld-coordinator`

## Disposition

**Accepted for one finite monitored shadow series at this exact revision. I found no release blockers.** Device equality, speed and memory remain unmeasured. This session authored none of the reviewed files.

## Findings

- **Slot addressing.** The frozen PTX multiplies the flat slot by 896 for the product and by 1,280 for the output. The expert ID is clamped as a signed 64-bit value before narrowing.
- **Arithmetic.** I followed the listed registers through 28 ordered products, 27 stripe additions, five descending merges, one BF16 conversion and one lane-zero store. Each merge feeds the next.
- **BF16 boundaries.** `down` and `all` keep one-row SiLU and product operations, then join products in slot order. Stage order matches the native reference.
- **Diagnostics.** Probes give each slot its own scale and run native one-row controls. Stores separate slots that share an expert. Any failed diagnostic excludes all three custom schedules. Guard damage stops the worker.
- **Eligibility.** Any stage, marker, recovery or witness mismatch removes its schedule. Timing requires all five.
- **Graph ownership.** Each graph keeps its inputs and outputs. Validity is read before results are accepted. Timing clears graphs before the bank.
- **Supervisor.** The code enforces the proposed lock, time, disk and allocator limits, plus device identity and source pins.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git rev-parse HEAD` and `git status --short --branch` | Expected revision, clean before and after |
| `python3 -I -B docs/research/WP-0110/precheck110.py` | Passed. 395 store batches, 38,534 launches, 416 historical targets, balanced positions and neighbors |
| Read supervisor, worker, inherited WP-0105 to WP-0109 methods, author tests and reports | No blocking defect |
| Searched `compiled.json` for address, load, arithmetic and store instructions | Matches the source and trace |

The dispatch supplied the assignment, plan and main candidate sources. I did not run the author tests, `cpu.py` or a fresh offline compile because they were outside the authorized commands. No command was denied.

## Confirm before release

The frozen binary digest begins `cb4d36bf`, while /001 recorded `4e3ac8a3` for the same normalized PTX. Debug paths are the likely cause, but I did not verify that. Confirm that `compiled.json` was built from the release checkout. A mismatch would fail safely, exclude every custom schedule and spend the series without timing.

## Optional limitations

- `volume()` in [page_lease.py](../../../research/WP-0110/page_lease.py) tolerates vanished files only for pending receipts. A compiler temporary file that disappears during a scan could end the series. This is inherited and fails safely.
- The precheck trusts the stored inspection verdict. The live emission check repeats the trace.
- A failed emission check does not stop later probe launches, although their schedules stay excluded.
- Gate and up receive emission and full stage checks here, without repeated gate probes or store sweeps.
- Device time for the new probes and stores is unknown. The 420-second slot limit bounds it.

## Handoff

The chair may bind this revision after publishing this report unchanged and confirming the digest origin. Any change to pinned source needs another review. This acceptance covers no retry, production use or generation path.