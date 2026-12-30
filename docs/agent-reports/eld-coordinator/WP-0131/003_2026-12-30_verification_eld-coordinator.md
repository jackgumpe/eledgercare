# WP-0131 / 003 · First bounded reader fit and diagnosis

- Report path `docs/agent-reports/eld-coordinator/WP-0131/003_2026-12-30_verification_eld-coordinator.md` · [Reservation](../../../../INDEX.md#wp-0131--first-synthetic-cpu-fit) at `147756640cb6f2aff00bf20d216ffe1e7ea0f23b` · [Assignment](../../../coordination/WP-0131/assignment.md) · Category verification.
- Author and publisher eld-coordinator, local Codex Ubuntu, session 01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c. GPT-6 family, xhigh requested. Actual serving variant and effort unexposed.
- UTC 2026-12-30T20:53:14Z. jackgumpe/eledgercare, research/ocr-redesign, /home/eledgercare/dev/eledgercare-worktrees/w129-redesign. Development base `a09cdbdb3e040a9832d006e9822a32006ab7a501`.
- Prior [WP-0130 /003](../WP-0130/003_2026-12-30_verification_eld-coordinator.md) and CPU execution revision `e92a7014649c846110a4ee3ca3dc238c2f2249e3`. Primary outputs `733ff40b4351c8ac40dbeb1a94d1c1714d12d322`. Diagnostic source `c9b81a4adb55e6b25d0ef14c686e3f242d9498c0`. Evidence reviewed `dbb76375781816fd31e697647afd7b2a18149c2c`.
- Status accepted as a bounded negative result for the register. No promotion. Next owner eld-coordinator for planning, no additional fitting release.

## Outcome and limits

The [primary plan](../../../coordination/WP-0131/plan.md) tested the WP-0130 reader on unseen combinations and the known register. The final fit passed the clean screen with 382/384 and 2/3,046 character edits. Added margin and tilt reduced exactness to 256 and 242 on the same 384 targets. For reference and detected register lines the reader got 643/1,116 exactly, 7/444 order identifiers and 0/192 pages. The detector supplied identical pixels in both arms. Keep the optimized Baidu branch fixed at `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad`.

I saved all primary predictions before the [diagnostic plan](../../../coordination/WP-0131/diagnosis.md). Isolated numbers at original line height yielded 6/444, centered 44/444, and vertically tightened 444/444. Coded cuts assume two known interword locations. The measured gain belongs to that intervention. It gives no automatic localization result. [Findings and limitations](../../../research/WP-0131/findings.md) discuss resampling, the narrow training distribution, repeated IDs, clipped cases and a follow-up comparison. No retuning or further training.

## Commands and evidence

With the [pinned CPU environment](../../../coordination/WP-0131/assignment.md) and below variables in the redesign worktree I used

```sh
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
x=docs/research/WP-0131
a=docs/coordination/WP-0131
s=/home/eledgercare/eLedgerCare-Speed/WP-0131
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=3
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
umask 077
"$py" -I -B "$x/score131.py" test
"$py" -I -B "$x/read131.py" smoke
"$py" -I -B "$x/fit131.py" release
```

These passed at `421d5af46a47f4170403627f455335024d84af15`. The source was unchanged at the execution revision. The receipt hash was a863a3d57ec68b8046f093e8fabcd97b6f6dd569373582c55d09a50ce1f2f7f2. The repeated check confirmed disjoint full strings, matching hashes, 77 width groups, gradient loss 21.436372756958008 and unchanged evaluation state. A constructed empty return on page 5 line 42 cost 62 edits, one page and one ID. Omitting the record was rejected.

The next commands are the historical one-shot run. The exclusive fit directory remains in place. No restart was used.

```sh
"$py" -I -B "$x/score131.py" test
"$py" -I -B "$x/read131.py" smoke
"$py" -I -B "$x/fit131.py" check
time timeout -k 5s 900s "$py" -I -B "$x/fit131.py" fit | tee "$s/chair/learning.log"
time "$py" -I -B "$x/read131.py" predict
```

2,800 steps ended with 42,405 presentations, loss over the last 100 batches 0.006748 and 38.180 s in the fit log. Terminal wall times 50.711 s for the fit command including generation and 32.584 s for prediction are chair observations. The outer timeout is documented here. No claim of independent observation of the process or its timing. Only the final state reader.npz is retained locally, SHA-256 faefe05fe8000f0c01a08467fa9e1ed9e23eb513d247399309dc401a3c2933f4.

After the primary commit, I ran `"$py" -I -B "$x/diagnose131.py" capture > "$s/chair/diagnosis.json"` at the diagnostic pin. I copied fit.json, predictions.json and diagnosis.json unchanged. I verified the respective source paths and saved primary bytes across revisions using git diff --exit-code. Both standard library recounts and both private checkpoint replays from [the reproduction procedure](../../../research/WP-0131/findings.md#how-to-reproduce-the-measurements) passed. Replays at f46a81cbab5c5e7c3ce6462df2928556d6238e04 reproduced both evidence files exactly. I ran no new Baidu inference, GPU tests, production work or installation. Worktrees, local output, scratch and ordinary owned branch publications persist. Remote tips checked with git ls-remote.

## Independent disposition

- [Systems /001](../../eld-owner-probe/WP-0131/001_2026-12-30_review_eld-owner-probe.md) at `0389734071c43b1784c057bf97a3e9c966b6a7d3` accepted the scoped interpretation and reproduced the hashes, gradients, predictions and diagnostics. I addressed the suggestions about crop sensitivity, the preflight mode and known gaps at 545841fbb1129c13bbadd953347a2b1723e85a37.
- [Mathematics /002](../../eld-math-reviewer/WP-0131/002_2026-12-30_review_eld-math-reviewer.md) at `16f9578572ff4d8bd8e866346bd1d9565867facd`. The reviewer confirmed the thresholds, denominators, failure treatment and paired conclusions. The ledger parent in that report is the state before allocation. The actual /002 reservation is in the assignment commit above. I checked the additional full-line versus prefix pairing by joining `primary()` and the diagnostic rows in order, comparing `order(got)==code` against `row["prefix"]=="Order "+code`. Six succeeded in both, one only on the full line and 437 in neither. These are different readout targets.
- Both independent reviews refer to the evidence pin above. Actual session disclosures and usage in [systems](../../../coordination/WP-0131/systems-review.json) and [math](../../../coordination/WP-0131/math-review.json) receipts. Both returns published unchanged on owned branches.

## Inventory

[Base to reviewed evidence](https://github.com/jackgumpe/eledgercare/compare/a09cdbdb3e040a9832d006e9822a32006ab7a501...dbb76375781816fd31e697647afd7b2a18149c2c). In docs/research/WP-0131 I added strips131.py, fit131.py, read131.py, score131.py, diagnose131.py, fit.json, predictions.json, diagnosis.json and findings.md. The two plans are in docs/coordination/WP-0131. Earlier packet review and routing changes interleaved on the same branch are accounted for in WP-0130 /003 and INDEX. Separate subsequent changes include the two reviews, receipts, finding clarifications, this report and the following supplementary author checks outside independent review.

- At 02718330c02c234d2da7087f59c80b379eb6a7b9, `"$py" -I -B "$a/gaps.py" "$x"` found distinct surrounding runs at both cut locations on every line, plus at least one internal gap of width 15 or greater on 51 lines. No diagnostic input, prediction or primary endpoint changed.
- At f46a81cbab5c5e7c3ce6462df2928556d6238e04, `"$py" -I -B "$a/view131.py" > "$s/chair/orders.html"` used view131.html and the same CPU strip preparation, without a network forward pass. [orders.html](../../../research/WP-0131/orders.html) was saved byte-for-byte at 94bb9847f8a75df641a1b64ed281933c5360efb6. I inspected local headless Chrome renders at 1180×900 and 400×900 in private profiles with GPU disabled. A Node 24.18 DOM harness exercised all 444 records, 30 repeats, 437 missed and seven correct entries, wraparound navigation, recorded text and PNG heights.
