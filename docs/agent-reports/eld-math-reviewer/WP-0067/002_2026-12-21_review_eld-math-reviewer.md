# WP-0067 / 002: Independent outcome review of the completed native Linux stock series

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0067/002_2026-12-21_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0067 row 2
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini Neon via Antigravity CLI (requested route `gemini-4-neon-xhigh`, effort `xhigh` requested only, actual applied effort not exposed)
- Execution environment: Antigravity CLI, read-only shell, provider session auto-assigned and recorded by chair on return
- Published by: eld-coordinator (unchanged bytes)
- Timestamp: 2026-12-21T21:45:18Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0067-replay`, `/home/eledgercare/dev/eledgercare-worktrees/w067-gemini`
- Base revision: `747da670226ffe599dede61e985a02cd2d043db1`
- Deliverable revision: `26e03cd2f0df7f694ea1238c04199653119c491f` (clean HEAD, covering source `cc3c1bed4fd7b0869b0cfd509edfd1f2ac34df15` and release `1c9589c226bf98b15fa81a81a95f0bca6f30f996`)
- Previous report: WP-0066 / 002 (eld-math-reviewer)
- Related or reviewed reports: WP-0067 / 001 (`015e795e8401bfa78a3a99c6b957101ed9931d09`), WP-0067 / 004 (`a466ea5a6649b93652e8b0965a0af6c4b55452ee`), WP-0066 / 002 (`3b27f477fa46b3004d5813735b1fd3d919f634c9`), WP-0066 / 003 (`8ed61ec33e3208fefa8db65dc6d87c0c6cc5d988`)
- Status: accepted (verified native Linux stock reference only)
- Next owner: eld-coordinator

## Summary

This is an independent non-author outcome review. I authored no WP-0067 source, release, or evidence. I **accept `26e03cd2f0df7f694ea1238c04199653119c491f` as a verified native Linux stock reference only** for one synthetic dense page under this monitored Ubuntu configuration. All six scored dense reads produced byte-identical canonical outputs, guard witnesses, and Triton prefill paths, with a reconstructed median of `17.708815` s and relative span of `3.0419%` (below the `5%` instability screen). No accuracy, cross-platform parity, uninstrumented latency, generalization, or optimization gain claim follows.

## Objective and acceptance criteria

Reconstruct hashes, release bindings, combined chronology and denominators, output and witness equality, monotonic clock statistics, resource bounds, limitations, and supervisor return from the committed WP-0067 record against `docs/research/WP-0065/README.md`, `docs/research/WP-0066/README.md`, and `docs/coordination/WP-0067/{assignment,plan}.md`.

## Change inventory

| Action | Path or resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| None | None | Read-only review. No repository or external edits. | None |

## Decisions and rationale

**Bindings and digest verification.** Independent `sha256sum` checks matched every pinned file byte for byte. `docs/coordination/WP-0067/release.json` hashed to `5cf1bfb228fcf8c75c0341bfc9c3e2530812a0f033ce649271731ab2f64c0e5f`, matching `opening.json` `release_sha256` and closing the audit gap noted in /001. `docs/coordination/WP-0066/preflight.json` (`6d8fb3866f782f34295714164c18850cdab2952942dc2e67522aca77a33ff06d`) matched `release.json` `preflight`, and `pylock.toml` (`7d0aac3961b269f0118a04e7c37650fcd463a4e520474750e94806a3272cccb0`), `dense/source.pdf` (`a2fd2c3d...2e159d64`), and `A.pdf` (`25c14530...30aa0858`) matched `preflight.json` and slot rasters. `platform.json` matched `preflight.json` and `release.json` on Linux x86_64, CPython `3.12.10`, Torch `2.13.0+cu130`, CUDA `13.0`, BF16, and RTX 5070 Ti (`sm_120`, UUID hash `ccab1000...269d098f`, driver `580.196.07`).

**Chronology and combined denominators.** The separately preserved WP-0066 series (`6f91740c`, UTC `1797888662.10` to `1797888691.23`) loaded once, failed during excluded warm-up slot 0 in `observe.py`, left slots 1 through 6 unstarted, and returned its lease. After source repair (`cc3c1bed`) and reviews /001 and /004, WP-0067 ran under fresh lease `1c9589c2` (window `1797889334` to `1797892934`, UTC `1797889336.86` to `1797889470.90`, fresh series path, zero pooling). Across both attempts, combined denominators stay within the two-load, two-warm-up, six-scored envelope: 2 of 2 model loads, 1 valid of 2 attempted warm-ups (`0/1` in WP-0066, `1/1` in WP-0067), and 6 valid of 6 attempted dense reads (`0/0` attempted in WP-0066, `6/6` valid in WP-0067, zero retries).

**Output, guard, and path equality.** Excluded warm-up slot 0 (`A.pdf`, `5.648151` s) returned 57 tokens, native `stop`, 58 forwards and guards, 684 checked decode positions, and `triton` prefill (`12/12`). All six dense slots (`output-1.json` through `output-6.json`) are byte-identical with canonical SHA-256 `c2a38943d9b0086eca17cc0d55464a7fe785301d22ddf17d8da3306999b1d178` and `raw_sha256` `cd80b3927c29983321bdc2dacb7f1a5fc892ff32faa88324ebed3999b19e5a96`. Every scored read matched its `raw` record, `363` non-EOS tokens, `stop`, one source-linked page, `364` forwards, `ngram`, `page`, and `layout` guards, `363` decode and attend calls per layer, `4,356` verified decode positions (`12 * 363`), zero tripwires or bailouts, `head_cls` router settings across all 12 layers, and `triton` prefill (`12/12`).

**Clock math reconstruction.** Direct subtraction `phase_ns[4] - phase_ns[0]` from `time-1.json` through `time-6.json` reproduces every recorded `elapsed_ns` exactly: `17532041919`, `17811787855`, `17473337642`, `17627030684`, `18012022274`, and `17790599614` ns. Sorting yields `17473337642`, `17532041919`, `17627030684`, `17790599614`, `17811787855`, and `18012022274` ns. The reconstructed median is `(17627030684 + 17790599614) / 2 = 17708815149` ns (`17.708815` s). The range is `17473337642` to `18012022274` ns (spread `538684632` ns), giving relative span `538684632 / 17708815149 = 0.03041901038932122` (`3.0419%`, below `5%`, `unstable: false`), matching `audit.py`.

**Resource bounds and supervisor return.** Monotonic timestamps increase strictly across `opening`, `loaded`, all seven `start`/`phase`/`valid` sequences, `verified`, and `terminal`. Startup took `16.408139` s (`load_ms: 8562`, within 600 s), every slot finished well below 360 s, and total `terminal.mono - opening.mono` was `134092142309` ns (`134.092142` s, matching `return.json`, within 2,400 s and lease expiry). Torch peak reserved stayed `7,480,541,184` bytes (`6.97` GiB, within 12 GiB). All 66 `observations.json` rows stayed in `compute` 0 or 1, peaked at `7,418` MiB owned, kept writable size at most `1,237,573` bytes (within 8 GiB), and kept free disk at least `22,888,005,632` bytes (above 20 GiB). `loaded.json` and `verified.json` matched on `modules: 10`, `parameters: 2818`, `state_entries: 2819`, and all 60 router weight hashes. `terminal.json` records `status: "complete"`, `returncode: 0`, `released: true`, `compute: 0`, and `free_mib: 14685` (matching `opening.json`), and `return.json` records service exit, absent PIDs, and lock release at `2026-12-21T21:44:35.871342+00:00`.

## Verification

| Check / exact command | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `git status --short --branch` | Worktree `26e03cd2` | Exit 0, clean `review/wp-0067-replay` | Worktree |
| `git rev-parse HEAD` | Worktree | Exit 0, `26e03cd2f0df7f694ea1238c04199653119c491f` | Worktree |
| `tail -n 15 INDEX.md` | Worktree | Exit 0, confirmed WP-0067 /002 row | `INDEX.md` |
| `date -u` | Host shell | Exit 0, `Mon Dec 21 21:45:18 UTC 2026` | Session |
| `python3 -I -B docs/research/WP-0067/check.py` | Host Python 3 `-I -B` | Exit 0, `bad_records: 22`, `original_failures: 2`, `accepted_paths: 3`, `rejected_faults: 14`, `actual_no_grad: false` | `docs/research/WP-0067/check.py` |
| `python3 -I -B docs/research/WP-0066/audit.py docs/research/WP-0067/evidence` | Host Python 3 `-I -B` | Exit 0, `complete: true`, `repeatable: true`, `unstable: false`, `prefill: "triton"`, `median_ns: 17708815149.0`, `relative_span: 0.03041901038932122` | `docs/research/WP-0067/evidence/` |
| `sha256sum` on release, preflight, lock, and both PDFs | Host shell | Exit 0, all 5 digests match committed receipts | `docs/coordination/WP-0067/release.json`, `docs/coordination/WP-0066/preflight.json` |
| Native file reads | Worktree `26e03cd2` | Inspected all 35 WP-0067 evidence JSONs, WP-0067 sources, WP-0066 receipts, and reviews /001 and /004 | Listed in Review map |

Not run: live model execution, GPU/hardware queries, private CPython `3.12.10` venv, `--torch-cpu` witness, and private host checks (prohibited under read-only review).

## Review map

- `docs/research/WP-0067/{README.md,paired_observer.py,stock.py,control_lease.py,check.py}`
- `docs/research/WP-0067/evidence/{opening,platform,loaded,verified,observations,terminal,return}.json` and `{start,raw,output,time,valid}-{0..6}.json`
- `docs/coordination/WP-0067/{assignment.md,plan.md,release.json}` and `docs/coordination/WP-0066/{admission.md,plan.md,preflight.json,release.json}`
- `docs/research/WP-0066/{README.md,prepare.py,audit.py}` and `docs/research/WP-0066/evidence/{opening,terminal,return}.json`

## Risks, disagreements, and unfinished work

- **Reference scope only.** This qualifies repeatability on one synthetic dense page under this monitored Ubuntu stack (`cudnn_tf32: true`, `deterministic: false`, observer and fsync overhead inside elapsed clocks). It establishes neither field accuracy (errors can repeat identically), Windows parity, uninstrumented speed, nor any optimization gain.
- **Observer and weight limits.** Guard and position counts do not certify intermediate logits or KV caches, and tensor hashing covers only the 60 router parameters, relying on checkpoint integrity and cooperative local custody for the rest.
- **Private host evidence uninspected.** The private series directory, raw `log`, `eledgercare-gpu.lock`, `eld-wp0067-native-01.service`, sleep inhibitor, read-only venv status, and chair `--torch-cpu` witness lie outside the worktree and rest on committed chair records (`return.json` and `INDEX.md`).
- **Teardown polling note.** `observations[65]` polled `0.402` s after `verified.json` while the exiting worker still held `7,418` MiB before `terminal.json` observed `compute: 0` `1.060` s later, and post-exit free disk appears in `return.json` rather than `terminal.json`.

## Handoff

Decision: **accept as verified native Linux stock reference only**, with WP-0066 preserved separately and no accuracy, parity, or performance-gain claim. Next owner is `eld-coordinator` for WP-0067 / 003 disposition and ledger closeout.

- Branch: `review/wp-0067-replay`
- Report path: `docs/agent-reports/eld-math-reviewer/WP-0067/002_2026-12-21_review_eld-math-reviewer.md`
- Deliverable revision: `26e03cd2f0df7f694ea1238c04199653119c491f`
- Publication receipt: inline return only, unchanged-byte publication and remote confirmation pending by `eld-coordinator`
