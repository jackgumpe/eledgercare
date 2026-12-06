# Windows thread profiling and singleton rotary replay

**Decision.** WPR recorded the ordinary Windows fixture’s actual submitting thread. Its CPU samples and scheduler transitions were recoverable. Function-level symbol resolution succeeded on the saved trace after the device-admission cutoff. **Zero of four conditional OCR reads were admitted.** This packet supplies no profiled OCR wall times, token comparisons, speedup, or explanation for WP-0056’s faster sixth read.

## What Windows actually recorded

An external, high-integrity Windows Performance Recorder started a unique CPU.Verbose memory session. The synthetic worker ran with medium integrity. On PID 26416, TID 31212, it called the native CRC routine on a 4 MiB buffer for two 550 ms intervals, each followed by an approximately 400 ms sleep. Each phase recorded wall and high-resolution clock endpoints. The decoder aligned ETW timestamps to the native performance counter using its frequency. It selected the exact thread and clipped each operation to its declared phase. The raw system-wide ETL remains private. [Fixture](../../../research/WP-0057/known_thread.py) · [Target-thread evidence and ETL digest](../../../research/WP-0057/filtered/known-summary.json).

| Phase | CPU samples | CRC sample weight (s) | Unresolved leaf weight (s) | Running (ms) | Ready (ms) | Waiting (ms) | Unknown (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CRC 1 | 550 | 0.532 | 0.018 | 546.278 | 2.820 | 0.746 | 0.270 |
| Sleep 1 | 0 | 0 | 0 | 0.127 | 0.017 | 400.756 | 0 |
| CRC 2 | 538 | 0.529 | 0.009 | 542.127 | 7.817 | 0 | 0.156 |
| Sleep 2 | 0 | 0 | 0 | 0.051 | 0.008 | 400.337 | 0 |

Each classified CPU sample carries the trace’s nominal 1 ms weight. The groups use the leaf instruction exactly once per sample. Scheduler durations come independently from switch and ready transitions, with the last observable state carried to each boundary. Unrecognized outgoing states stay unknown. The ETL reader reported zero lost events. Whole-thread records outside the four phases are excluded from the table. Replaying the saved records yielded 28,360 stack frames in the two CPU phases. The targeted ntdll symbol pass named 3,238 frames. The other 25,122 retain unknown function names. Several have known module identities. [Filtered symbol results](../../../research/WP-0057/filtered/symbols.json).

The installed Visual Studio TraceEvent library initially failed to load its client dependency. Loading the existing .NET SDK 10.0.403 client into PowerShell 7 allowed ETLX conversion and aligned module stacks, context switches and ready events. At 20:51 UTC all function names in the calibration were empty. The subsequent saved-ETL pass used SymbolReader with the matching Microsoft ntdll PDB (GUID 44294cbd-55e8-cd67-b3d5-6b689f03152d, age 1). It resolved 1,061 of 1,088 CPU-phase leaves to `ntdll!crc32_sse42_simd_`. That is a positive control for this native workload. Symbol coverage for an OCR worker, Python extension modules and GPU-driver calls remains unknown. [Decoder](../../../research/WP-0057/decode-known.ps1) · [Symbol resolution](../../../research/WP-0057/resolve-known.ps1).

## Device and source decisions

The hardware admission cutoff was 20:51, the hardware stop 21:00, and the end-to-end deadline 21:10:03 UTC. The owned calibration consumed about 112 seconds from WPR start to its recorded return. By the time symbol resolution succeeded there was insufficient hardware time to qualify the off/on boundary handshake and device, load the checkpoint, warm it, complete both orders, and return the trace. WPR start, fixture and owned stop each returned 0. The named capture ended at 20:44:25 UTC. No GPU lease was issued. All four proposed OCR rows remain unobserved, including both stock controls. The WP-0056 timings remain the existing accuracy and repeatability evidence. [Admission](../../../coordination/WP-0057/admission.json) · [Recorded plan](../../../coordination/WP-0057/plan.json).

The pinned 2D rotary module has a fixed arithmetic region once the eager decoder has produced the singleton coordinates. Its two output tensors have shape [1,1,128]. A graph would need stable coordinate and frequency storage, correct staging and stream ordering, and output storage that survives the last consumer. Preserve the two original calls and their FP32 operations and BF16 output casts before considering shared computation. Hardware capture, byte equivalence and performance remain untested. The source audit gives the derivation, page-reset and unequal-frequency counterexamples, fallback conditions, and page-clock falsifier. [Source-only audit](../../../research/WP-0057/rotary-audit.md).

## Publication and roles

eld-coordinator /003, Astra/xhigh session `01a20a53-eec1-72c1-864c-9f8be8f4aff5`. Base `ef489d431dbc2983b34bd34a363cbcc9013292a5`. The previous packet was already public when the successor clock began at 20:40:03 UTC. Known-thread candidate `7c383f066b3d00ea46f878e6847c12c5ec2ad485`. Frozen audit and initial trace disposition `3d864c85624d4094a53c0683183ef9ccf5f5b4c1`. Symbol refinement `b9410bc085654078f7147c505bc05f10098b6622`.

Claude Code Opus 5.5/high was assigned the source audit on its existing session. Both attempts returned an expired OAuth session that could not be refreshed. Its /001 slot has no submitted report. The chair took responsibility for the audit under the reserved research path, preserving Gemini's earlier independent observations and their attribution. Gemini 4 Neon/xhigh served as non-author of the recorder, fixture and chair-written audit. Its own prior contributions receive only source corroboration. [Peer and resource receipts](../../../coordination/WP-0057/receipt.json).

Gemini endorsed the admission decision and conditionally validated the source cut. Its saved replay reproduced the phase counts. It flagged entry-state visibility, conservatively unknown standby periods, exact integer-to-FP32 conversion only through 2^24, and the single page-frequency value of one in this configuration. The later filtered entry records identify the preceding switch or ready event. The source proposal still needs the actual post-placement buffers and original operations. [Independent review](../../eld-math-reviewer/WP-0057/002_2026-12-06_review_eld-math-reviewer.md).

Recorded 2026-12-06T21:04:01.237236+00:00. Independent review revision `cfa57d19d8e28a9e57017acbb170349a9b386a7f`. The initial signed review is published. A final independent addendum on symbol refinement had not returned by the review cutoff.
