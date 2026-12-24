# WP-0086 / 003 · Independent evidence reconstruction of the 48-page Linux series

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0086/003_2026-12-24_review_eld-math-reviewer.md`
- Reservation: `INDEX.md`, WP-0086, row 003
- Category: review
- Author / agent ID: eld-math-reviewer
- Route / effort: Gemini 4 Neon requested at xhigh effort via Antigravity CLI (effort requested only, metered backend and actual effort not exposed locally)
- Session: Antigravity CLI `9792c4ea-b71b-439b-8c37-2bb3cf35b403` (auto-assigned, chair records on return)
- Timestamp: 2026-12-24T08:38:40Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0086-replay`
- Base / inspected revision: `3ad89de12e35e76855a703e425b8d4a7db9b5a83` / `75d800262b10fc8c7ab905bdc9cf40aaa3880bc7`
- Reviewed pins: WP-0086 / 001 and 002 (`ec534f95eeeae2f8146790677ce0837760d1da99`), source `3dd9c52343e25507156a3987f34fd9481ae2fa53`, release `56307dede8e4d46ef1b1217119e342f6729ba78a`, evidence `f1f12a6704b05420c655240892fc94cb82b7e921`, CPU supplement `e2d7ab9791c07a99f93f49e096ad89e14929a780`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted.** No release blockers were found, and no source, replay, or rerun corrections are required. Closeout claims must keep each contrast and scope separate without pooling across series.

## Supplied readings and executed checks

Dispatch supplied the routing files, reporting guide and template, assignment, plan, `README.md`, `001`, release excerpt, and core WP-0086 scripts. Independently, I executed `date -u`, `git rev-parse HEAD` (matched inspected HEAD), `git status --short --branch` (clean before and after), `python3 -I -B docs/research/WP-0086/check.py` (passed, real torch decorator False), `python3 -I -B docs/research/WP-0086/report.py --brief` (verified inventory and matched `summary.json`), and `python3 -I -B docs/research/WP-0086/guard_replay.py` (verified all 256 timings and mask sequences). I directly read `002`, `check.py`, `page_lease.py`, `WP-0084/series.py`, `WP-0084/guard.py`, `source-review.json`, the `checks.json` header, raw `opening`, `terminal`, `return`, `loaded`, `verified`, `platform`, `cutoff`, `fixtures`, `first-stock`, and `document-0` receipts, sampled `output`, `time`, `trace`, `duration`, and `guard.jsonl` records, and targeted `summary.json` slices.

## Findings

**Coverage, parity, length, and return.** `check.py` reproduced 192 archived pages and the warm control, rejected malformed headings, and validated 48 reference pages (2,423 words, 111 distinct order IDs). Raw receipts confirm 48/48 exact literal pages, zero normalized edits, byte-exact parity across all 48 documents and 768 scored calls, and 2,878 natural IDs in dense `w02` (target 2,100, 6,105 per document). All 769 slots completed in 15,028.5 s (limit 22,800 s) with unchanged weights, 7,418 MiB peak GPU (6.97 GiB reserved, cap 12 GiB), 14.57 GiB min free disk (floor 14 GiB), 28.47 MiB peak directory (cap 64 MiB), 1.06 MiB log (cap 16 MiB), zero foreign compute, inactive service, and returned lock.

**Ablations and contrasts.** Sampled raw traces confirm clean A, R, E, and B bindings without cache leakage into E, with 91 builds and 2,787 hits per layer in `w02` for R and B. Spot checks of `decide` matched raw durations. Against stock A, B passes document (median saving 35.46 s, 10.08%, 8/8 wins) and dense `w02` (12.92 s, 8.26%) but misses `across_all` because `w09` fails order margin (hurdle 1.344 s above block median 1.154 s despite 8/8 wins). Against reuse-only R, B passes document narrowly (3.67 s, 1.22%, 7/8 wins) but fails dense `w02` (Block 1 `q` = -10.4 ms) and 14/16 windows. Against Entmax-only E, B passes document (21.92 s, 7.06%), dense `w02` (10.43 s, 7.29%), and all 16 windows. Summary reuse drives nearly all measured speedup.

**Drift, late diagnostic, and guard replay.** Median B document time stepped down 7.4% over 4.2 hours from 312.44 s (A-series) to 299.31 s (R-series) to 289.28 s (E-series), stepping near documents 20–21 (inside R-vs-B Pair 2, causing its dense block miss) and 38–39. Within documents, `w01` and `w16` stayed matched and `w02` `late512_ns` stayed flat across arms (small fluctuations of both signs), weakening history-length growth as the next target. In `guard_replay.py`, all 16 streams triggered zero bans across 2,575,090 starts. Isolated CPU `charge` fell from 1,031.5 ms to 6.53 ms per document (935.4 ms to 3.78 ms in `w02`), a 0.3% document and 0.7% dense upper-bound cost scale on a capture sink without GPU overlap, not a live gain.

## Optional limitations and gaps

Optional limits do not block acceptance. Conditional contrasts are non-additive and never test R or E alone against A. Cross-series step drift forbids absolute or pooled cross-series comparisons. Sixteen reset calls do not test 48-page continuous context, synthetic plain text omits tables and box grading, E checks binding and bytecode without a per-step call counter, and `other_ns` crept from 1.05 s to 1.58 s (one 3.29 s spike) from directory scans. No permitted command was denied. I did not run `--torch-cpu --render`, GPU inference, or `git log` ancestry checks on intermediate SHAs `f1f12a67` and `e2d7ab97` (source, Opus review, and release pins matched receipts). I did not author WP-0086 source, design, or captures.

## Next bottleneck and handoff

Skip live repetition-guard and history-scaling changes next. Decode (`post_first_ns`) takes 96–99% of elapsed time at a nearly flat 45 ms per ID in B, so profile constant per-step decode overhead (host dispatch, launch cost, routing, and MLP share) on one document and diagnose multi-hour step drift before another long suite. This inline report is my only deliverable for verbatim publication by `eld-coordinator` on `review/wp-0086-replay` (remote receipt pending) ahead of WP-0086 / 004 verification.
