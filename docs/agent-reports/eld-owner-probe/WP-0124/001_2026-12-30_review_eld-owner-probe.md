# WP-0124 / 001: Source and runtime review of G, I and A

- Report path: `docs/agent-reports/eld-owner-probe/WP-0124/001_2026-12-30_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code, `claude-opus-5-6` requested and shown by the session. Effort xhigh requested only, effective effort not exposed.
- Session: 98730d80-4ef8-4913-841a-bda3752d5ac6 (from dispatch)
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T03:35:02Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0124-runtime
- Inspected base and deliverable: `3407e2884106b54d7889905317c02082bb61d719`
- Status: accepted, with the conditions below
- Next owner: eld-coordinator

## Result

I found no source blocker. The eighteen requests are bounded and interpretable under the stated guards. This is a non-author review and does not release a run.

## Executed checks

| Check | Result |
| --- | --- |
| `git rev-parse HEAD`, status before and after | Exact revision, clean |
| `offline-inputs.sha256` | Passed |
| `immediate124_test.py` | 8 tests passed |
| `layout124_test.py` | 6 tests passed |
| `check124.py` | Four forks gave 201 then 262 at ranks 17, 44, 19, 50. Reader control passed. |

The dispatch supplied the main sources. I also read `recount124.py`, both tests and the WP-0123, 0122, 0121, 0118, 0115, 0113, 0086 and 0066 code they rely on.

## Findings

- **Same opportunity.** `immediate124.py:14` calls G's own predicate. `probe124.py:88` consumes the opportunity even when I abstains. I has no alarm path, and `worker124.py:118` gives it one stage.
- **Certificates.** Both records use one history and one score vector. `choose` rejects mismatched evidence, and the issued tensor is checked against its digest.
- **Prior import.** G and A run the unmodified WP-0123 capture. The worker uses WP-0124 inputs, schedule and event budget.
- **Trace.** Verification rebuilds every expected event, both I records and the first opportunity.
- **Scoring.** `grade124.py` selects the correct truth file and keeps strict registration.
- **Startup and return.** These match WP-0123 apart from packet bindings. An existing series directory prevents reuse.

## Required before native operation

1. Pass installed `cpu124.py` at this exact revision with devices hidden. I did not run it.
2. Commit a distinct one-use WP-0124 release and observe sole GPU ownership. Neither the release nor the review receipt exists at this freeze.

## Limits that do not block release

- `raw113.source.validate` rejects an abnormal stop, which ends the series. Later slots would then be unstarted, and `recount124.py` accepts only complete series. Report a partial series by hand.
- `recount124.py:103` pairs final traces. It does not tabulate I's abstentions or directly compare I's two saved records with G's first attempt and alarm candidate. Add that comparison before disposition.
- Prior is a positive control with a known fork. Archived F and H returned identical outputs there (WP-0122 slots 2 and 3). Compare G and I with those as well as A with slot 4.
- Offset may trigger no intervention, but nothing guarantees that.
- I stores the opportunity vector three times. Scaling from WP-0123, I estimate about 26 MB, or 34 MB if every G request alarms twice. The 64 MiB guard still applies.
- After an alarm with an available alternative, G's first retry and I choose the same token. Those windows mainly compare discarded work. Only a retained newline or a second alarm can separate their choices at the fork.

The constructed newline controls show reader and rule behavior only. They are not evidence of a live benefit from waiting.

## Gaps

No command was denied. I did not check the installed tokenizer, rasters, PDF bytes, model or device. The installed check and worker startup enforce the PDF and raster bindings.

## Handoff

eld-coordinator should publish this report, complete both conditions and keep the source unchanged through the run. Afterward, replay the evidence with the installed tokenizer and send the frozen outcomes to /002.