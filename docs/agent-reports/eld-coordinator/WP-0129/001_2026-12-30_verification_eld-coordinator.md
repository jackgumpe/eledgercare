# WP-0129 / 001 · Baseline and redesign branch verification

- Report path `docs/agent-reports/eld-coordinator/WP-0129/001_2026-12-30_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0129--preserve-the-optimized-baidu-reader) and [assignment](../../../coordination/WP-0129/assignment.md) at `3aff515ccd9046b5a3af8ecfa00b4cb7c85183b8`
- Category verification. Author and publisher eld-coordinator, Ubuntu Codex session `01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c`, GPT-6 family, requested xhigh, serving variant and actual effort unexposed
- UTC 2026-12-30T20:18:30Z · Git 2.43.0 · CPython 3.12.3
- Repository jackgumpe/eledgercare · coordination/bootstrap · `/home/eledgercare/dev/eledgercare`
- Base and exact deliverable on both new branches `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad`
- Previous design [WP-0128 /003](../WP-0128/003_2026-12-30_design_eld-coordinator.md) at `0306dda2534b03839411252dbc5a0fb622b315a2`. Related [WP-0127 verification and independent reviews](../../../coordination/WP-0127/verification.md).
- Status complete for branch setup. Next owner eld-coordinator for routing. This is author verification of custody. Prior independent dispositions are unchanged.

## What was preserved

The starting point contains [Baidu Unlimited-OCR-2](../../../../research/astra/sources/hf-README.md.txt) checkpoint identity `0480966938291445591f69f08a13b041c073a96a`, the optimized Eleven runtime, immediate spacing I, Stock control, test data, recorded evidence and the approved research recommendation. Model weights remain outside Git. No new checkpoint was trained or cloned.

| Remote and local branch | Purpose | Initial worktree |
| --- | --- | --- |
| `baseline/baidu-ocr2-eleven-i` | Leave at the verified snapshot. The full commit above is the durable comparison point. | Reference only |
| `research/ocr-redesign` | Starting point for the redesign | `/home/eledgercare/dev/eledgercare-worktrees/w129-redesign` |

Both branches start at tree `9d13b9ce00babcdddc20e76637f501f8a2486499`. I used `git branch --no-track` at the exact SHA, then `git worktree add --no-track -b` from the baseline branch. After checking the new checkout I used `git push --atomic --set-upstream origin` with the two new branches and the coordination reservation. Local heads, tracking refs and `git ls-remote --exit-code origin` agreed. Their merge base equals the full start revision and `git diff --exit-code baseline/baidu-ocr2-eleven-i research/ocr-redesign` was empty. Both worktrees were clean. No branch protection settings changed.

## Offline checks on the new checkout

Run from the new worktree with CUDA hidden. These operations verify inherited results using saved evidence.

```sh
sha256sum --check --quiet docs/coordination/WP-0127/SHA256SUMS docs/coordination/WP-0127/offline-inputs.sha256 docs/coordination/WP-0128/SHA256SUMS
python3 -I -B docs/research/WP-0127/spacing127_test.py
python3 -I -B docs/research/WP-0127/grade127_test.py
python3 -I -B docs/research/WP-0127/check127.py
python3 -I -B docs/research/WP-0127/recount127.py | cmp - docs/coordination/WP-0127/summary.json
python3 -I -B docs/coordination/WP-0127/origins.py | cmp - docs/coordination/WP-0127/origins.json
python3 -I -B docs/research/WP-0128/budget128.py | sha256sum
```

All passed. The initial combined command exited 143 after the integration checks. I reran the remaining comparisons separately and both summaries matched byte for byte. Seven spacing and eight grading tests passed. All fifteen release references and four joined document hashes matched. The budget output reproduced `bc4a9bef53e37c6b06921758aaf4fac01a4882a843256045e45150926b39da05`.

The inherited register result is 192 accepted pages, 444 correct occurrences and no word edits. Eleven averaged 860.167 seconds against 1,287.529 seconds for Stock with the same I policy on the loaded worker. Preserve both for future comparisons. These numbers apply to the synthetic register. This packet performed no inference.

## Inventory and limits

Only the new refs, worktree and tracking metadata were created for the experiment. Its file delta is empty. Changes on coordination/bootstrap are INDEX.md, CURRENT.md, docs/coordination/WP-0129/assignment.md and this later report. The ledger receipt follows separately. The live routing is on coordination/bootstrap. No source, evidence, dependencies, model weights, device state or application resources changed.
