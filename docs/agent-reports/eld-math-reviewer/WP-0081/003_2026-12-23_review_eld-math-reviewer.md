# WP-0081 / 003 Independent evidence reconstruction (three-page six-ID replication)

- Report: `docs/agent-reports/eld-math-reviewer/WP-0081/003_2026-12-23_review_eld-math-reviewer.md` · [INDEX.md WP-0081/003](../../../../INDEX.md#wp-0081--linux-three-page-expert-dispatch-replication) · review
- Author: `eld-math-reviewer` (independent) · `2026-12-23T05:26:46Z` · Gemini 4 Neon, Antigravity CLI, xhigh requested only (effort unexposed), session `b230997a-6772-41bd-84ba-b70137bd6862` (chair records)
- Revisions: `jackgumpe/eledgercare` `review/wp-0081-replay` (`w081-gemini`), base `c0289c565632998b6f4640795da7619a4cc2258d`, inspected `760141349deb0543f5edf9f5a170736265cf9d88`, source `3812f2c9543437f7e8ebbc9b384cec51482e3312`, review `dfe9c330aeaf465a66084e5d713e61b49bbc68b9`, release `516702b588356f8d73a19ac2ee5095543ebb095c`
- Related: WP-0081 /001, /002, WP-0080 /003, WP-0079 · Status accepted (unresolved, plan only) · Next `eld-coordinator`

## Disposition

I **accept** WP-0081 evidence and replay at `760141349deb0543f5edf9f5a170736265cf9d88`. Timing is **unresolved** (`advance`, `slowdown`, `supported` false), retaining native dispatch on three pages without promoting six-ID beyond WP-0080. No blockers or corrections apply. `scale-checkpoint.md` is accepted as a plan only, with **no** scale run approved.

## Supplied readings and checks

Supplied readings covered the routing/reporting guides, WP-0081 assignment, plan, README, `/001`, `release.json`, `series.py`, `scale-checkpoint.md`, `report.py`, `page_worker.py`, and WP-0080 `dispatch.py` and `probe.py`. I ran only the five standalone commands (`date -u` `Wed Dec 23 05:26:46 UTC 2026`, `git status --short --branch` clean `review/wp-0081-replay`, `git rev-parse HEAD` matched, `python3 -I -B docs/research/WP-0081/check.py` `PASS`, `python3 -I -B docs/research/WP-0081/report.py` exited zero matching `summary.json` and 134 `checks.json` hashes) and read `check.py`, `page_lease.py`, `/002`, `source-review.json`, `rasters.json`, `protocol.py`, prior WP-0074/0077/0079/0080 files, and raw evidence (lifecycle, observations, fixtures, cutoff, `output-1`, `raw-1`, `time-5..20`, `trace-1,2,12..14,20`). Zero denials, no `--torch-cpu`, Torch, GPU, model, writes, or delegation.

## Reconstruction of timing, parity, and return

Raw `time-5..20.json` and traces match `summary.json` exactly. B wins 7/8 pairs, 3/4 AB (`+247.829`, `-1,952.817`, `+654.630`, `+146.539` ms, median `+197.184`) and 4/4 BA (`+31.857`, `+206.257`, `+238.996`, `+97.579` ms, median `+151.918`). Totals are `82,794.065` (A) vs `83,123.195` ms (B) (`-329.131` ms), pair median `+176.398` ms (`+1.735%`).

Block means `q` (`+139.843`, `-873.280`, `+446.813`, `+122.059` ms) fail all-positive blocks. Median `m` (`+130.951` ms) misses hurdle `2*max(V,O)` (`324.754` ms from `V=162.377`, `O=157.902` ms, `r` `+107.986`, `-1,079.537`, `+207.817`, `+24.480` ms) by `193.803` ms, and slowdown fails every screen. Phase savings sum exactly (`-12.027 - 312.800 - 4.304 = -329.131` ms), pre-choice 5/8 (`+2.000` ms block median), tail 1/8 (`-0.514` ms), decode 7/8 (`+129.512` ms, `decode_positive` true), leaving `supported` false.

On 827 prompt tokens with `<PAGE>` markers at `0, 71, 209` (blank page 3), live masks allow blocks `0..8`, `8..17`, `17..25` (shared `8, 17`), switching at `898, 1,036` between eight refreshes (`827..1,024`, 202 hits/layer). Diagnostics `G, H` confirm parity across 2,520 attention visits (zero permutations), 11 prefills, and 2,310 MoE schedules (13,860 routed, 2,310 shared, zero scalar reads), cutting logical schedule reads from `1,182,720` to `110,880` B (`512` to `48` B/visit). Warm-up `W` matches WP-0067, fixtures/cutoff pass, and all 20 boundary calls match WP-0074 `output-5.json` byte-for-byte (`triton`, ordered Entmax, WP-0071 reuse, unchanged weights). All 21 slots ran `245.43` s within the 2,400 s suite and 3,600 s lease (`7,418` MiB GPU, `6.97` GiB Torch, `16.11` GiB min disk, `1.98` MiB run dir, `21,812` B log), with inactive unit, absent processes, zero compute, and returned lock.

## Supported claim, alternatives, and limitations

Only exact parity and valid execution hold while three-page timing is **unresolved**, leaving a real decode saving hidden by disturbance indistinguishable from a smaller or unstable saving at `P=827` under sorting, packing, waits, content, or the 1,024-token window.

No limitation blocks acceptance. Slot 12 (`B`, `12,183.946` ms) stalled over steps `120..147` (peak `233` ms) during `261` MiB non-compute VRAM movement, `14.6` MiB disk shift, and `27.955` ms system CPU, while slots 13–14 slowed too. Omitting block 2 descriptively leaves `m=139.843` below `2*O=215.972` ms, so order shifts also blocked a pass. Read checks run only in `H` without pricing waits, and min disk cleared 16 GiB by 108 MiB.

## Future scale checkpoint (plan only)

`scale-checkpoint.md` states valid counts (`P=5+274L`, `NP+N(N+1)/2` visible visits, `11N` schedules). Repeated 3-page calls for 12 or 48 pages measure document elapsed time across resets, not continuous context, since resets restart `P` and clear history. Retaining speedup requires clearing the eight-pair whole-document rule with stock parity on every required cell without survivor filtering, reporting percentage dilution from fixed render/prefill work, and freezing `F_{-i}` dependencies first. Under `protocol.py` (`crop_mode` false, `base_size` 1024, 6,000 px cap, 3 pages, 16 MiB raw cap), larger pages keep 273 image tokens/page and mainly shift render, preprocessing, legibility, or output length, not context. Larger matrices also exceed current suite, lease, and disk budgets, needing a separate assignment, protocol, review, and lease.

## Handoff

No files modified. Return verbatim to `eld-coordinator` for `review/wp-0081-replay` (remote receipt pending). No corrections needed.
