# WP-0062 source finding (eld-owner-probe)

The author is eld-owner-probe, an actual non-author reviewer. The session ran Claude Code on the subscription route. The model was `claude-opus-5-5`, and the requested effort was high. This finding covers source only. No recording, worker, WPR, ETW query, Python or model was run. The finding is uncommitted, and nothing was delegated.

## Pin: the supplied source is not cb12dd25

| file | cb12dd25 (worktree checkout) | supplied `source/` |
|---|---|---|
| acquire.py | d675a0fd… | **39805e2d…** = blob in `acdb55c7` |
| protocol.md | (blob 3a3b5a9f) | **42143381…** = `acdb55c7:docs/coordination/WP-0062/protocol.md` |
| profiles/on.wprp | f915b0ed… (CRLF) | 059cc88b… (LF = git blob) |
| inventory, telemetry, worker, limited.ps1 | identical | identical |

`acdb55c7` ("Require a post-spawn recorder or output transition for the timeout trigger") is a child of cb12dd25 on coordination/bootstrap. It changes only the timeout trigger. In cb12dd25, the trigger was the first hard-linked component ETL or `capture.etl`, with a 1 s fallback. In acdb55c7, it is a query that began after `export_after_spawn` and found an expected collector absent or `capture.etl` present, with a 2 s fallback. The protocol changes to match. Each commit is consistent with its own protocol. **The gate must bind acdb55c7 and the exact executed bytes.** `*.wprp` falls under `text=auto`, so a Windows worktree checkout of the profile is CRLF (f915b0ed…), while the blob and the supplied copy are LF (059cc88b…). If an LF pin runs against a CRLF checkout, the gate fails safely. Do not re-pin silently. The rest of this finding reviews acdb55c7.

worker.py and on.wprp (CRLF checkout) are byte-identical to WP-0060. limited.ps1 differs only in the `eld060-`→`eld062-` task-name regex. The two observed logger names in the WP-0060 run-manifest match `expected`: `…_WPR System Collector` and `…_ELD060Markers`.

## Checks

- **ABI (derived; the offline execution check needed approval and was not run).** WNODE_HEADER is 48 bytes: two ULONGs, a ULONG64 HistoricalContext at offset 8, an 8-byte union at 16, a GUID at 24, then ULONG ClientContext and Flags. That leaves 14 ULONGs at offsets 48 to 100, which puts EventsLost at 88, BuffersWritten at 92, LogBuffersLost at 96 and RealTimeBuffersLost at 100. The HANDLE LoggerThreadId sits at 104, which is 8-aligned. The two string offsets are at 112 and 116, and the struct size is 120. A runtime guard asserts offsets 88 to 100. The name region at 120 and the file region at 4216 each have 4096 bytes inside BufferSize 8312. With the same `Props`, the WP-0060 reads returned buffer_kb, min and max values of 256/512/512 and 64/32/32, which match the profile. That is empirical evidence of the field alignment. A capacity of 256 is above the documented 64-logger figure, but any nonzero rc fails the pre-start `before` inventory, so this fails safe.
- **Session identity.** Each row is checked as an exact name plus (HistoricalContext, Wnode.Guid) at start and at both anchors. Monitor samples record identity but do not enforce it. If the GUID is zero, identity reduces to the logger id, which can be reused. That case relies on the protocol's no-restart assumption and the recovery-side reappearance check.
- **Journal vs stop boundary: holds for client interruption.** `before_anchor.json`, `after_anchor.json` and `pre-export.json` are each created exclusively (`xb`), written, flushed, fsynced, closed and hashed on reopen before the watcher starts and before `Popen`. The exporter writes only `capture.etl` and the scratch/%TEMP% components. These are separate paths, so killing wpr.exe cannot truncate the journal. The readback hash reads the cache, not the medium, which is consistent with the power-loss exclusion. *Minor:* the return value and readback tick of `pre-export.json` are discarded. Ordering before `export_before_spawn` is therefore shown by program order and the recorded after_anchor receipt tick, not by a tick of its own.
- **CRC contract.** The warm values are `0x1f97d299`×8. Each compute phase is 256 × CRC mod 2³² = `0x97d29900` (2547161344). This matches the observed WP-0060 qv2-on sums and my independent WP-0060 check-output `per_block`. The phase pattern [256,0,256,0] gives 512 calls, as the protocol requires.
- **Timeout (acdb55c7): correct as specified.** Setting the event after `export_after_spawn` orders the read. Components can no longer trigger the deadline. `wait(0.001)` waits 1 ms. On TimeoutExpired, `timeout.json` is durable before `terminate()`, and only the launched PID is terminated. Exact-name `-cancel` runs when rows are present or when the arm is owned and not completed. Artifacts are hashed after cleanup. *Notes:* `merged_path_present` is evaluated after the query bracket, and the existence of `capture.etl` does not mean the merge is complete. If the timeout arm exits normally, it returns 0 with no error. The reviewer must classify it as a failed manipulation from `wait_outcome`.

## Material: cleanup can hang and skip cancel (recommend fixing before gate)

Two steps in `finally` run before `halt.set()` and can raise: `proc.wait(timeout=10)`, which can raise TimeoutExpired, and `inventory(name)`, which can raise OSError. If either raises, the following happens:
- `wpr -cancel` is skipped.
- `presence.json` and `lifecycle.json` are never written.
- The non-daemon watcher keeps looping, so the process never exits.

The same applies to an exception from `durable(presence.json)` once the watcher has halted, because lifecycle is then lost. This is low probability, but it defeats the acceptance criterion "owned resources are returned." gate.json does not exist yet, so the fix is cheap. Put `halt.set()` and the exact-name cancel in their own inner `try/finally` blocks, guard each `inventory`/`wait`, and make the watcher a daemon. Otherwise, root must bind a supervised fallback: a hang triggers a manual `wpr -cancel -instancename <name>`, and the step is recorded.

## Minor

- If acquire's 65 s `command` timeout kills pwsh before limited.ps1 reaches its `finally`, the scheduled task `eld062-<hex>` is left registered, and acquire's cleanup does not check for it. This is bounded by the 45 s task limit and the 48 s loop. After each arm, check `Get-ScheduledTask eld062-*`.
- Hard-link creation opens each component briefly, once per file. If WPR demands an exclusive open in that window, the normal arm could be perturbed. Inspect `link_errors` and `stop.log`.
