# WP-0062 / 001: Runtime review of recorder loss-counter durability across a normal and an interrupted WPR export

- Report path: `docs/agent-reports/eld-owner-probe/WP-0062/001_2026-12-11_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0062 entry (reservation commit `9e091af8a58554e5f386d275cf5c59a757611791`), eld-owner-probe /001
- Category: review
- Author / agent ID: eld-owner-probe (actual non-author reviewer)
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`); requested effort high; exposed effort not shown to the session
- Execution environment: Claude Code CLI on the subscription route (no API billing, no agent delegation), Windows 11, worktree `w062-claude`
- Published by: eld-coordinator (pending); author has not committed
- Timestamp: 2026-12-11T00:35:07Z
- Repository / branch: eLedgerCare, `review/wp-0062-runtime`
- Base revision: `6f28b71ac071a51737c973cffefe7d2fe1f83ef8` (packet base); worktree HEAD at review `7de9d4273a1f33a6c91cf69a980af60ad95c7cea`
- Deliverable revision: final source `be3f38d7de156936687956fd7c36f544bc4359bd`; release `8c97f5a0c0efc6f9e947745cf034224c99a77906`
- Previous report: none by this author in WP-0062. My initial source finding is preserved unchanged at `7de9d4273a1f33a6c91cf69a980af60ad95c7cea:docs/research/WP-0062/claude/source.md` (sha256 `f3055e81…dc51`, equal to the release's `opus_source_sha256`).
- Related or reviewed reports: WP-0062/002 (eld-math-reviewer, independent recovery); WP-0062/003 (eld-coordinator verification)
- Status: ready-for-review (QUALIFIED ACCEPT of runtime and acquisition evidence; see Risks)
- Next owner: eld-coordinator

## Summary

This is an independent, non-author runtime review. I did not write any of the acquisition source.

**Question.** After a WPR export client is interrupted, can a second investigator recover the live ETW loss counters of the recorder from durable pre-export records? How far does that knowledge extend in time?

**Answer from the actual bytes.** Yes, for both tested outcomes.
- Each arm has two persistent recorders, so there are four recorder identities in total. All four were stable from the start record through the durable pre-export journal.
- All four counters were 0 in every snapshot: EventsLost, BuffersWritten, LogBuffersLost and RealTimeBuffersLost. They were also 0 in every later monitor observation of the persistent recorders.
- Each journal file was written, flushed, fsynced, closed and re-hashed before the exporter was spawned. The hashes reproduce.
- The timeout arm hit a real `TimeoutExpired`. The exporter was still running and was terminated. The persistent recorders survived the death of the export client with their identity unchanged. The exact-name `wpr -cancel` (rc 0) then returned them.
- Both arms end with zero owned recorders and no cleanup, monitor or link errors.

**What the deadline trigger supports.** In both arms, the first post-spawn trigger was **visibility of the merged pathname**. Both persistent recorders were still enumerated in the same query, and no expected recorder had yet disappeared. The timeout therefore interrupted the export after `capture.etl` became visible and *before* the persistent recorders stopped. It does not identify a merge stage, and it says nothing about ETL byte content.

**What is not shown.**
- Byte or event completeness of any ETL. I did not decode any ETL, and the persistent recorders' BuffersWritten stayed 0 even though the system-collector component file reached 72–82 MB.
- Counts inside each recorder's final unknown tail, which lasted about 29–32 ms.
- The scheduled-task census. The chair is checking it.

## Objective and acceptance criteria

The objective comes from protocol `be3f38d7:docs/coordination/WP-0062/protocol.md`, which is byte-identical to the supplied private copy (sha256 `834ad23c…860c`). The acceptance conditions are:
- Both tested outcomes occurred.
- Both CRC workers qualified.
- All four recorder identities and all three loss counters recover with certified ticks and defensible tail bounds.
- Owned resources are returned.
- Retained incomplete or unavailable observations count against the denominator.
- No timing comparison, further recording or promotion.

My role is to review the real source and runtime assumptions. The independent all-field numerical replay belongs to eld-math-reviewer (Neon).

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Added (uncommitted) | `docs/agent-reports/eld-owner-probe/WP-0062/001_2026-12-11_review_eld-owner-probe.md` | This report | n/a |
| Added (uncommitted) | `docs/research/WP-0062/claude/lifecycle_check.py` (sha256 `6c60a79b…5f80`) | Small stdlib-only check over sanitized JSON. Hashes, order chain, identity, decoded counters, presence transitions, tail bounds | `load`, `dec` |
| Unchanged | `docs/research/WP-0062/claude/source.md` | Initial finding. Immutable, already published at `7de9d427` | n/a |

I made no external changes. I ran no WPR, ETW, worker, scheduled task or model, and I did not touch the ledger.

## Decisions and rationale

### 1. Source binding and the delta reviewed

The private `source/` files match the release pins (sha256) exactly:

| file | sha256 |
| --- | --- |
| acquire.py | `86cbf4ac…c6c6` |
| inventory.py | `4568b2ea…5e22` |
| telemetry.py | `63068837…74b0` |
| worker.py | `b43ae1cf…c63d` |
| limited.ps1 | `2da9d859…fdb47` |
| profiles/on.wprp | `059cc88b…c431` (LF git-blob bytes) |

- worker.py and the profile are unchanged from WP-0060.
- limited.ps1 differs only in the `eld062-` task-name regex.
- From `acdb55c7` to `be3f38d7`, only `acquire.py` and the protocol changed.

The `be3f38d7` change resolves the cleanup defect in my source finding:
- Each cleanup inventory is wrapped in `inspect`, so a failed census returns `None`.
- `None`, any present row, or an owned arm that did not complete with `stop_rc == 0` forces exact-name cancel.
- Termination of the export client is guarded.
- `halt.set()` sits in an inner `finally`.
- The watcher is a daemon thread with a 5 s join deadline.
- The presence file and the artifact readback are guarded separately, and failures go to `cleanup_errors`.
- The return value is nonzero on any cleanup error or unknown return.
- `pre_manifest_receipt` now binds the readback tick of the manifest.

None of these failure branches ran in either arm. Their correctness is established only from source.

### 2. Windows ABI and decoding

- EVENT_TRACE_PROPERTIES on x64 has a 48-byte WNODE_HEADER followed by 14 ULONGs, so EventsLost, BuffersWritten, LogBuffersLost and RealTimeBuffersLost sit at offsets 88, 92, 96 and 100. LoggerThreadId (a HANDLE) is at 104, the two string offsets are at 112 and 116, and the structure is 120 bytes. The runtime guard in `inventory.py` asserts 88–100.
- `dwords_le_hex` holds exactly those 16 bytes and decodes as `<4I` (four little-endian ULONGs).
- The only nonzero value in either arm decodes as BuffersWritten on the transient Rundown collector: 12 in the normal arm and 13 in the timeout arm. It appears only while that collector was visible, which is consistent with the field order.

### 3. Session identity

- **Normal arm.** WPR System Collector has session 36, GUID `aed94dc3-…`. ELD060Markers has session 40, GUID `aed94dc4-…`.
- **Timeout arm.** WPR System Collector has session 36, GUID `aed94df6-…`. ELD060Markers has session 40, GUID `aed94df7-…`.

Within each arm, identity is the same in the start record, both anchors, every monitor sample and, in the timeout arm, the post-termination inventories. Across arms, the logger IDs are reused while the GUIDs differ. **So the session ID alone is not a unique identity.** The name+GUID pairing is necessary, and it is sufficient here. Every census before start shows zero owned rows and `foreign_wpr` 0. All samples also show `foreign_wpr` 0.

### 4. Disk journal and stop boundary

Ticks are raw QPC ticks at 10 MHz. The worker reports the same frequency.

In both arms, the following order chain is **strictly increasing**, and I checked it from the files:
1. `before.hi`
2. `start_before`
3. `started.lo`/`hi`
4. first worker marker
5. last worker marker end
6. `before_anchor.lo`/`hi`
7. `before_anchor` readback
8. `anchor`
9. `after_anchor.lo`/`hi`
10. `after_anchor` readback
11. `pre_manifest` readback
12. `export_before_spawn`
13. `export_after_spawn`
14. `wait_begin`

The pre-export manifest readback precedes `export_before_spawn` by 2.782 ms in the normal arm and 2.570 ms in the timeout arm.

All recorded receipts reproduce:
- the sha256 of `before_anchor.json`, `after_anchor.json`, `pre-export.json`, `presence.json` and `worker.json` equals the receipt in the lifecycle;
- `pre-export.json` contains the same two snapshot receipts.

The exporter writes only `capture.etl` and its scratch/temporary components, so killing it cannot reach the journal. Readback reads the OS cache, not the physical medium. Survival of host or storage power loss is outside the test, as the protocol states.

### 5. Workload (CRC contract)

The check covers results, not durations; durations were not compared. Both `worker.json` files report:
- warm values of 8 × `0x1F97D299` (530043545);
- phase sums [`0x97D29900`, 0, `0x97D29900`, 0], i.e. 2547161344 = 256 × CRC mod 2³²;
- calls [256, 0, 256, 0];
- frequency 10 MHz, medium integrity, priority class 32.

Both workers qualified.

### 6. Counter knowledge: exact counts and bounds

| Arm / recorder | All four counters at started, before_anchor, after_anchor | Monitor values | Last present sample `lo` | First successful absence (end) | Unknown tail |
| --- | --- | --- | --- | --- | --- |
| normal / System Collector | 0,0,0,0 | 0 only | 1475704245733 | monitor 1475704561453 | 31.572 ms |
| normal / ELD060Markers | 0,0,0,0 | 0 only | 1475704245733 | monitor 1475704561453 | 31.572 ms |
| timeout / System Collector | 0,0,0,0 | 0 only | 1475768354289 | `returned` inventory hi 1475768646146 (monitor: 1475768667970) | **29.186 ms** (31.368 ms if only monitor samples count) |
| timeout / ELD060Markers | same | 0 only | 1475768354289 | same | same |

- **Pre-export certificate, all four persistent recorders.** Equal zeros in `before_anchor` and `after_anchor` bracket `anchor` (1475670409703 normal, 1475761245283 timeout). Zero therefore certifies all four counters as 0 at the anchor and up to the query entry of `after_anchor`.
- **Later observations.** Zero is certified up to the last present sample's `lo`. The tail after that is unknown. No recorder reappeared after it disappeared, and no monitor error occurred.
- **Transient collectors.** These contribute only during their visible lifetime:
  - Rundown (normal: session 43, 4 contiguous samples) had losses 0,0,0 and BuffersWritten 12. The last present `lo` was at +364.0 ms after spawn, and the next absence ended at +487.3 ms, an unknown tail of 123.3 ms.
  - Rundown (timeout: 4 samples) had losses 0,0,0 and BuffersWritten 13, with an unknown tail of 106.4 ms.
  - The `WPRC_Internal_Collector` left a component file but **was never enumerated**. No counter observation exists for it.
- **Monitor sampling.** The interval between samples was 29.2–142.9 ms (normal) and 31.0–110.2 ms (timeout). This is above the nominal 20 ms because of the query, link and file work, as the protocol anticipates. A single absence query took about 92 ms.

### 7. Timeout realism and cleanup resolution

Times below are relative to `export_after_spawn`.

**Timeout arm**
- The trigger query began at +560.03 ms and observed the merged path at +561.14 ms.
- `wait_begin` was at +561.22 ms. `TimeoutExpired` was observed at +574.50 ms, an observed wait of 13.28 ms for a 1 ms request, which reflects timer granularity.
- `poll_before_termination` returned `null` (still running), so terminate was called and `exporter_exit` was 1.
- `timeout.json` reproduces the corresponding lifecycle fields exactly.
- `after_exporter` (+587.7 ms) and `before_cleanup` (+589.4 ms) both show the two persistent recorders still present, with unchanged identity and zero counters. The export client therefore died before the recorders stopped.
- The exact-name cancel returned rc 0. The recorders were last seen at +686.3 ms and were absent by `returned` (+715.2–715.5 ms). They did not reappear.
- The arm is a valid manipulation, not an unexpected normal exit.

**Normal arm**
- `stop_rc` was 0 and `wait_outcome` was `completed`.
- The recorders disappeared between +3358.7 ms and +3390.3 ms, before `after_exporter` (+3397.4 ms).
- No cancel was needed or run. `returned` shows zero rows.

**Both arms.** `cleanup_errors`, `monitor_errors` and `link_errors` are all empty. The watcher halted within its deadline, with no `watcher` entry. The arms were serial: the normal arm's `returned` (QPC 1475704666265) precedes the timeout arm's census before start (1475707993561).

### 8. Artifact stage (sizes and hashes only; no ETL was opened)

| Artifact | Normal | Timeout |
| --- | --- | --- |
| `capture.etl` | 92,798,976 B | 262,144 B |
| Markers component | 262,144 B (retained link only) | 196,608 B |
| System Collector component | 82,313,216 B (retained link only) | 72,089,600 B |
| Rundown component | 4,456,448 B (retained link only) | 4,194,304 B |
| WPRC internal component | 262,144 B (retained link only) | 262,144 B |

- In the normal arm, WPR removed its original component names after the merge. Only the second directory entries preserve those bytes.
- In the timeout arm, the originals remain in the scratch directory and are hash-identical, pair by pair, with the retained links.
- The 256 KiB timeout `capture.etl` is consistent with an interrupted merge, but its content is unverified.

### 9. What the merged-path trigger supports

In the normal arm, `capture.etl` became visible between the end of the preceding check (after sample `hi` +648.0 ms) and +680.3 ms. The persistent recorders then remained enumerated for about 2.7 s more. The merged pathname is therefore an **early** export-stage signal. It does not mark when recording stopped.

In the timeout arm, the deadline fired in the corresponding early window, between +529.2 ms and +561.1 ms. The recorders had not stopped by then. The protocol's alternative branch, an expected recorder disappearing, was never the first trigger. The evidence supports two statements:
- "The interruption occurred after the merged output path was visible and while both persistent recorders were active."
- "Interrupting the client at this point leaves the recorders alive until exact-name cancel."

It does not support any statement about internal merge progress or ETL completeness.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `git diff acdb55c7 be3f38d7 -- acquire.py protocol.md`; read the final source | worktree, Git objects | Fix as described in §1 | `be3f38d7` |
| `git show 8c97f5a0:docs/coordination/WP-0062/release.json` | Git | Candidate `be3f38d7`; source pins listed | `8c97f5a0` |
| sha256 of the private final source (7 files) | Git Bash | All six release pins match; protocol `834ad23c…` | private `source/` |
| sha256 of the 13 sanitized evidence files | Git Bash | Every receipt matches (§4) | private `evidence/normal`, `evidence/timeout` |
| `python -I -B docs/research/WP-0062/claude/lifecycle_check.py <evidence-root>` | Python 3, stdlib | All checks True in both arms (hashes, receipts, worker contract, strict order, identity) | this report §4–§7 |
| Inline stdlib Python over `presence.json` and `lifecycle.json`: row-set transitions, trigger-preceding sample, Rundown lifetime | same | §6, §7, §9 figures | same |
| Read `lifecycle.json`, `timeout.json`, anchors, `pre-export.json`, `worker.json` | Read tool | As reported | same |

**Not run.**
- Any ETL open or decode.
- The OS scheduled-task census (the chair is doing it).
- Any WPR, ETW, worker or tracing call.
- Any duration comparison.
- The independent all-field numerical replay (Neon).
- My earlier `offline_check.py` (approval unavailable). The ABI conclusion rests on the derivation and on decoded live values that are consistent with it.

## Review map

- Final source: `be3f38d7:docs/research/WP-0062/{acquire.py,inventory.py,telemetry.py,worker.py,limited.ps1,profiles/on.wprp}`; protocol at `be3f38d7:docs/coordination/WP-0062/protocol.md`; release at `8c97f5a0:docs/coordination/WP-0062/release.json`.
- Key symbols: `acquire.run` (monitor trigger, `durable`, the cleanup `inspect`/finally), `inventory.inventory` (offset guard, prefix filter).
- Evidence: sanitized per-arm journal, lifecycle, presence, worker and (timeout only) `timeout.json` in the private WP-0062 evidence store. Raw ETLs stay private and were not read.

## Risks, disagreements, and unfinished work

1. **Possible disagreement on the timeout-arm tail bound.** The protocol bounds the tail at "the first subsequent successful observation of absence". The `returned` inventory is such an observation, and it precedes the next monitor sample. That makes the tail 29.186 ms, not the 31.368 ms you get from monitor samples alone. I recommend counting every successful owned query. If Neon uses monitor samples only, the difference is definitional, not a data error.
2. **Byte and event completeness of the ETLs is unproven.** Persistent-recorder BuffersWritten stayed 0 while the component files held tens of MB. These counters do not account for WPR's dump of components, so zero losses do not certify that any ETL is complete.
3. **Counts in each unknown tail are unknown.** These are about 29–32 ms for the persistent recorders and about 106–123 ms for the Rundown collectors. The internal WPRC collector has no counter observation at all, so it must count as unavailable.
4. **The failure-path code is unexercised.** This applies to the census returning `None`, the cancel exception, the watcher join deadline and the presence/artifact write failures. They are reviewed in source only.
5. **`timeout.json` has no receipt in the lifecycle.** It has no recorded hash or readback tick. That it was durable before termination rests on program order. Its content matches the lifecycle.
6. **The external census is pending.** The scheduled-task and process census belongs to the chair. Returning owned recorders is shown here only for ETW enumeration.

## Handoff

- Next owner: eld-coordinator. Publish this report and `lifecycle_check.py` from branch `review/wp-0062-runtime`. The author has not committed or pushed.
- Reviewed revision: `be3f38d7de156936687956fd7c36f544bc4359bd` (release `8c97f5a0c0efc6f9e947745cf034224c99a77906`).
- Outstanding acceptance checks: Neon /002 independent recovery and tail rule (see Risk 1); the chair's scheduled-task census; coordinator /003.
- Publication receipt: remote confirmation pending.
