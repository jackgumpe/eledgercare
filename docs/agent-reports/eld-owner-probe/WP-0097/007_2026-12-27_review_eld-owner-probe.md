# WP-0097 / 007: Recheck of the amended two-row verifier protocol

- Report path: `docs/agent-reports/eld-owner-probe/WP-0097/007_2026-12-27_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code CLI, requested `claude-opus-5-6` at xhigh. The session reports that model ID. Effort is not exposed.
- Session: `84c61988-2818-496d-b24a-01972f09df4f` (from dispatch)
- Timestamp: 2026-12-27T07:02:16Z (last clock read)
- Repository / branch: jackgumpe/eledgercare, `review/wp-0097-runtime`
- Inspected base: `de79308a2e694e0f898e8bf307422ec8794f589c`, clean
- Previous report: WP-0097 / 004, same role, earlier session
- Status: accepted for discussion and proposed verifier design only
- Publication: by eld-coordinator, receipt pending
- Next owner: eld-coordinator

## Disposition

All three required changes from /004 are resolved. No further correction is needed. This accepts a research protocol and releases no model run.

1. **Prefix and dispatch, resolved.** The amendment prefills only the 827 prompt IDs, decodes 68 singletons and forbids later prefill. It requires equal main and router lengths of 895, then 896 after a miss or 897 after a hit.
2. **Page cases, resolved.** It now requires t=70, 71, 141, 209 and 210, and explains why t=69 alone misses a shared mask. The base-layer source advances pages from the last input ID only, so t=71 is a real test. Constructed repetition and budget cases are included.
3. **Helper comparison, resolved.** The study is now an overlap diagnostic with a rolling control and I, C and H in the same block. It makes no speed ranking.

The chair keeps that diagnostic ahead of the verifier. I accept this ordering because it is no longer a speed test.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean, expected revision |
| `docs/research/WP-0097/check.py` | Passed, 59,049 cases |
| `docs/research/WP-0097/verifier/check.py` | Passed, page changes at 70 and 141 |
| `docs/research/WP-0097/proposals/probe.py` | Passed, counts support 6,922 rows and 13.38% |
| Saved w09 trace | Confirms every valid decision in the table, including 10212 |
| WP-0086 findings | Confirms 935.40 ms and 3.78 ms |

Python checks ran with `python3 -I -B`. I read the amendment and base-layer lines 1455–1499 directly. Other source excerpts and routing files were supplied readings.

## Gaps

No command was denied. The two coordination files that /004 reported absent are present here. `WP-0023/decision.json` confirms the 516 to 518 change at step 84, which closes that gap. No model, GPU or timing run occurred.

**Optional.** `verifier/README.md` and `controls.md` do not link to the amendment. A reader who opens either one directly will see the older test order and the seven-win gate.

## Handoff

The chair may proceed to synthesis. Any live run needs its own release. This report is my only change.