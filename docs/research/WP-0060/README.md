# Windows stack collection on a fixed CRC workload

The experiment compares one Windows Performance Recorder configuration with three kernel stack requests enabled or disabled. Each fresh worker computes the same CRC 512 times and takes two deliberate sleeps. The two prespecified questions concern the worker’s blocked time during the compute phases and its elapsed time across the entire workload. One chronological pair is the unit of inference.

[Protocol and equations](../../coordination/WP-0060/protocol.md) · [Frozen schedule](../../coordination/WP-0060/schedule.json) · [Qualification revision](../../coordination/WP-0060/qualification-revision.md) · [Scored release](../../coordination/WP-0060/scored-release.json)

## Reproduce from published evidence

From the repository root, use ordinary CPython 3.12 and the standard library. The following commands read saved records.

```text
python -I -B docs/research/WP-0060/score.py
python -B docs/research/WP-0060/summarize.py
python -B docs/research/WP-0060/coverage.py
python -I -B docs/research/WP-0060/gemini/self_test.py
```

The first command checks six deterministic accounting and assignment examples. The second and third return the paired contrasts, arm distributions and recorder diagnostics. [Endpoint results](evidence/results.json) · [Coverage](evidence/coverage.json) · [Run manifest](evidence/run-manifest.json).

The input archive is a gzip-compressed UTF-8 JSON array. Each available scheduler projection includes four bracketed worker markers, four timestamped ETW markers, raw integer phase edges, switch and ready events, target PID/TID lifetime, the counter frequency, real sampling-interval records and eligible/attached counts by event type. An explicitly missing scheduler projection retains worker observations that survived. The endpoint archive holds the chair’s per-window classifications. Durations in these two archives use native QPC ticks. Divide by the row’s frequency to obtain seconds. Source traces with system-wide activity remain in private custody. [Filtered observations](evidence/observations.json.gz) · [Per-phase endpoints](evidence/endpoints.json.gz).

The recorder, worker, profiles and offline decoder are supplied for source inspection. The original qualification freeze, two startup failures, corrected worker check and the decoder refinement are preserved at their separately linked revisions. The scored schedule closed after its sixteen assignments. [Original qualification](../../coordination/WP-0060/qualification-r1.json) · [Revised qualification](../../coordination/WP-0060/qualification-r2.json) · [Final decoder and input bindings](../../coordination/WP-0060/scoring-freeze.json).
