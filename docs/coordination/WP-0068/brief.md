# Two lists for one native Linux research queue

Jack wants a common starting order with the team's own ideas. Look for work the two lists describe twice, changes that should be separated, dependencies, hidden risks and missing options. Explain what you would do first and what observation would change your mind. Treat historical recommendations as open to challenge. The aim is faster correct source-linked output from a resident batch-one worker. No new measurements requested.

## Linux starting points

- Find the work that actually delays a decode step and the complete monitored, durable return. Separate first-page, prefill, decode, observation and publication costs where possible.
- Eliminate repeated shape, rank and position setup. Which pieces can be shared without advancing live positions, rotary state, masks or the cache twice?
- Prepare independent work ahead using available CPU capacity. Six physical cores and twelve logical threads do not imply scheduling slack. Which operand is already known early enough?
- Reuse completed router block summaries while keeping live selection, masks and numerical behavior. Where can reuse actually pay?

## Windows clues

- Reuse the resident-worker idea. Separate prefill from decode. Reconsider batching the already chosen experts during decode (S1b) independently of grouped prefill (S1a) and fused gate/up projections (S1c).
- Split the sparse-attention bundle (S2). Consider fixed block indices such as `_blk_arange`, preallocated main keys and values, separate FP32 index keys, FP32 cast storage, completed block summaries and gathered sparse attention independently.
- Consider silent streaming (S0), eight-token GPU bursts (S3), the fitted checkpoint and additional decode passes. Identify what should stay parked, why, and the evidence that could reopen it. Quality and extraction may warrant separate decisions.

## Shared evidence at 37d010a1e26eafb162f93d679a892e3668958b52

Use only this checkout. The following are pointers, not votes. Read the evidence most relevant to your case.

- [WP-0067 disposition](../../agent-reports/eld-coordinator/WP-0067/003_2026-12-21_verification_eld-coordinator.md) and [measured timings](../WP-0067/summary.json). Stock Linux RTX 5070 Ti BF16, one excluded warm-up and six monitored identical readings of one dense page. Median 17.709 s including rendering, guards and durable publication. The span screen concerned repeatability. These readings do not locate the critical path or establish correctness. Compare [saved reading](../../research/WP-0067/evidence/output-1.json) with [truth](../../evaluation/WP-0015/dev/dense/truth.json) for the high-pressure seal. Keep parity and truth separate.
- [WP-0065 Linux reasoning](../../research/WP-0065/README.md) and [frozen source](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt), especially lines 339–417 and 484–531. Check first consumers, block boundaries, numerical equivalence and live state. [WP-0064 challenge](../../agent-reports/eld-coordinator/WP-0064/004_2026-12-17_verification_eld-coordinator.md) concerns earlier Windows scheduling.
- [WP-0016 whole Windows result](../../agent-reports/eld-coordinator/WP-0016/004_2026-11-18_verification_eld-coordinator.md), [WP-0017 switch table and ID regressions](../WP-0017/a1-initial-findings.md) and [switch source](../../research/WP-0017/engine/switches.py). Saving 12.44 s for S1b alone over two three-page windows came with an incorrect inspection ID. Sparse gathering and preallocation were bundled. Pages 21 and 37 matter even if a dense page looks identical.
- [WP-0054 historical alternatives](../../research/WP-0054/Singleton-speed.typ), especially lines 42–76. Logical writes are a source-level accounting example only. No Windows speed ratio, byte count or host scheduling assumption transfers automatically.
- [WP-0049 fit](../WP-0049/disposition.json), [WP-0050 extra pass](../../reviews/WP-0050/primary-scoring-summary.md), [WP-0051 field audit](../WP-0051/field-audit.md). Keep a wrong raw glyph distinct from a correct raw field later lost in extraction.

No new performance claim, formal architecture or empirical acceptance is being sought. Propose a small falsifier in plain language and leave technical details for a later decision.
