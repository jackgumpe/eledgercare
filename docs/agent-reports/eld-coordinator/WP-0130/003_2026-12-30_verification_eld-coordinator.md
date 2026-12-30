# WP-0130 / 003 · First line reader verification

- Report path `docs/agent-reports/eld-coordinator/WP-0130/003_2026-12-30_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0130--first-line-reader-prototype) at `b18b198a9146cef05128daa92620e06dc8ae0669`, [assignment](../../../coordination/WP-0130/assignment.md), category verification.
- Author and publisher eld-coordinator, local Codex on Ubuntu, session 01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c. GPT-6 family, xhigh requested, actual serving revision and effort unexposed.
- Jackgumpe/eledgercare on research/ocr-redesign in w129-redesign. Baseline `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad` stationary. Common assignment base `b18b198a9146cef05128daa92620e06dc8ae0669`. CPU source `9fa48322b8edfc23ad65deb136fc6967433132d0`. Evidence inspected `a9f31bbc2ac34fd7adb4ab804f79a9663a22f055`.
- Prior [WP-0129 /001](../WP-0129/001_2026-12-30_verification_eld-coordinator.md). UTC 2026-12-30T20:43:14Z.
- Status accepted for synthetic controls only. Next owner eld-coordinator under WP-0131.

## Decision

[The experiment](../../../research/WP-0130/findings.md) retained all 1,116 lines across 192 pages under full-page projection. Archived regions clipped six, padded regions two. There are 444 order starts including 30 appearances of repeated values. All reference strips have enough frames. Page 5 line 42 disproves sufficiency of a 64-frame cap. The clean pair has identical pixels. This cannot test layout robustness or measure recognition. Keep all the regional cases to measure the effect of small cuts using a fixed reader. Keep the Baidu baseline and the 16 GB target intact.

## Review and provenance

- /004 eld-rd-carbon supplied reader130.py, reader130_test.py and reader.md at `245db34089ffb63e618f4a10c16e403a9cfbb00f`. [Report](../../eld-rd-carbon/WP-0130/004_2026-12-30_research_eld-rd-carbon.md) at `e9edf6a893c6ce272d1f6afa11081e9781cddfbc`.
- /005 eld-decoder-systems supplied lines130.py, lines130_test.py and lines.md at `ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5`. [Report](../../eld-decoder-systems/WP-0130/005_2026-12-30_research_eld-decoder-systems.md) at `c29ce428a86a2c706ae38ccd79d58f14b14eab3a`.
- /001 eld-owner-probe [systems review](../../eld-owner-probe/WP-0130/001_2026-12-30_review_eld-owner-probe.md) at `a5a73505d8650e8d886892911eff538a27b4b8dc` replayed every pixel check. The reviewer identified document 0 as Stock with I. I inspected protocol127.py and compared the four document hashes. All match. I corrected the two source descriptions at `62e4bfdeeeed29d60f2306b45024f366b0695707`.
- /002 eld-math-reviewer [mathematics review](../../eld-math-reviewer/WP-0130/002_2026-12-30_review_eld-math-reviewer.md) at `50042ae8de8058093501fed936d2df08091f7f08`. The reviewer confirmed the counting, order, repetition and capacity arguments. I clarified one-based page and line numbers and per-arm coverage at `a76b52e760365050a4504b52006033aad68b4a15`.

## Verification and change inventory

The [base-to-evidence diff](https://github.com/jackgumpe/eledgercare/compare/b18b198a9146cef05128daa92620e06dc8ae0669...a9f31bbc2ac34fd7adb4ab804f79a9663a22f055) includes both author sets and reports above. My changes in docs/research/WP-0130 were experiment130.py, score130.py, verify130.py, evidence.json and findings.md. In docs/coordination/WP-0130 I added [plan.md](../../../coordination/WP-0130/plan.md). Separate review commits added /001, /002 and their [systems](../../../coordination/WP-0130/systems-review.json) and [math](../../../coordination/WP-0130/math-review.json) receipts. Only this report follows for /003. Concurrent WP-0131 preparation is separate, outside the reviewed diff.

In the pinned environment and with py and r from the [commands](../../../research/WP-0130/findings.md#reproduction), I ran both test scripts (8 + 8 passed), `"$py" -I -B "$r/experiment130.py" > "$scratch/chair/rerun.json"` with scratch /home/eledgercare/eLedgerCare-Speed/WP-0130 (52.652 seconds wall), copied unchanged to evidence.json, ran `python3 -I -B "$r/score130.py"` and checked contacts by line. The earlier run stopped on a duplicate record key. During fixture preparation I kept the raster origin fixed to remove 31 boundary differences. I also ran `"$py" -I -B "$r/verify130.py"` at `6780795b3ee244340a2cc52717491253f5c4b298`. All 192 pages replayed byte for byte. No training, Baidu call, GPU, new external data or application work in WP-0130.

I published unchanged author and reviewer commits using normal pushes on the assigned branches and checked each tip with git ls-remote. Research worktrees, local CPU scratch and provider usage persist as recorded. No source entered the baseline. Independent disposition applies to these exact controls. The single subsequent fit derives its authority from Jack and the [WP-0131 assignment](../../../coordination/WP-0131/assignment.md).
