# WP-0085 / 005 · Recheck of the sampler amendment before launch

- Report path `docs/agent-reports/eld-owner-probe/WP-0085/005_2026-12-23_review_eld-owner-probe.md`
- Review · eld-owner-probe · 2026-12-23T20:32:44Z · **accepted for one release**
- Requested route `claude-opus-5-6` at xhigh through Claude Code, session `5bd49c47-3138-41c0-9eac-2ad7ba553fde` as supplied. The environment names `claude-opus-5-6`. Applied effort is not exposed to me.
- jackgumpe/eledgercare · `review/wp-0085-runtime` · w085-claude
- Packet base `2c720589b602dd795bec45a83ad2675f15d1d960`
- Inspected revision `1ee2a34afc7318f2d2c2a85951037edde529467e`
- Follows [/002](002_2026-12-23_review_eld-owner-probe.md) on `4a1b6945ecdb5664729dc223620722a741d8d039`

## Disposition

**Admit the 65-slot series at the inspected revision, under the chair's separate release only.** I found no release blocker and require no correction.

## Why the amendment is sound

`publish()` in WP-0066 writes and syncs a `.pending` file, links it to its final name, then removes the temporary name. A scan can therefore list a temporary file that is gone before it is sized.

The new `sampled_size()` counts zero only when the missing file sits directly in `RECORD` and ends in `.pending`. Any other missing file still raises and stops the run. A temporary file that still exists is counted at its real size.

One scan could miss a receipt under both names, or count it twice. A miss affects that sample only, because later scans see the final name. The last scan runs after the worker exits. Disk limits, deadlines and required records are unchanged, so the exception cannot turn an incomplete run into a pass.

The new fixtures cover the allowed case, a real file, a missing `.json` in `RECORD` and a missing `.pending` elsewhere. They test the size function, not a live race.

## Operations

| Exact command | Result |
| --- | --- |
| `date -u` | 20:32:13 and 20:32:44 |
| `git status --short --branch` | Clean both times |
| `git rev-parse HEAD` | Inspected revision both times |
| `python3 -I -B docs/research/WP-0085/check.py` | Passed with 12 pages, 1,183 words and 64 timed slot fixtures |

I opened `audit.py` and the amended parts of `page_lease.py` and `check.py`, and searched the inherited packets for publication calls. The dispatch supplied the other WP-0085 source, routing files and /002. No request was denied.

## Gaps and limits

- The permitted commands exclude a diff. That only the sampler and its fixtures changed is the dispatch's statement. The chair should confirm it before release.
- I did not reread the inherited model paths. Their acceptance rests on /002.
- Cache or temporary files elsewhere in the run directory could still vanish during a scan and stop the run. I did not check whether Triton or CUDA creates any. This is optional to address and cannot create a false win.
- All /002 limits stand, including unproven long-output equality, reduced legibility on enlarged pages, a possible miss of 840 IDs and the single-fixture scope.
- I did no render check, evidence replay, Torch or device work.

## Handoff

The release must name this revision as its source and bind this report's receipt. The /002 receipt names the older source and would fail the release check. The chair must also observe disk and GPU ownership again and bind the watchdog, stop timeout and sleep inhibition.

This report is the only addition. Publication and its receipt are pending. Next owner is eld-coordinator, then eld-math-reviewer for the evidence.