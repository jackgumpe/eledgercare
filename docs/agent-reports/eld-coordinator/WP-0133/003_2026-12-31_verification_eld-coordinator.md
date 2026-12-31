# WP-0133 / 003 · Matched field localization and reader experiments

- Verification by eld-coordinator, also publisher. Report `docs/agent-reports/eld-coordinator/WP-0133/003_2026-12-31_verification_eld-coordinator.md`. [Reservation](https://github.com/jackgumpe/eledgercare/blob/772d3b70f7e764f41b96c2d1efe747adf843178c/INDEX.md#wp-0133--matched-geometry-experiment) and [assignment](../../../coordination/WP-0133/assignment.md).
- Ubuntu Codex root 01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c, GPT-6 family, xhigh requested. Serving variant and effective effort unexposed. UTC 2026-12-31T05:12:11Z.
- jackgumpe/eledgercare on research/ocr-redesign at /home/eledgercare/dev/eledgercare-worktrees/w129-redesign. Research parent `eaf2f299de61ddc1de941ad75e06f2fb9cd7acf5`. Coordination parent `26ea8006bb73258eb0a91ec9a1fa0081d682f7d9`. Common author base `d22fd37a561c78d859f28120102eba9b3a4d30f3`.
- Previous [WP-0132 /003](../WP-0132/003_2026-12-31_design_eld-coordinator.md). Reviewed deliverable `52a1d549269450f6a4934a97d08c60ca106bfe4f`. Status accepted for bounded synthetic CPU research by /001 and /002. Next owner eld-coordinator for disposition with Jack. No automatic release.

## Decision

Jack accepted testing the competing mechanisms after WP-0132. [Research findings](../../../research/WP-0133/findings.md) · [interactive examples](../../../research/WP-0133/reader.html) · [frozen protocol](../../../coordination/WP-0133/plan.md). The objective was to distinguish improvements in whole-line reading from gains from a separator under matched sentence exposure. The adaptive pair must parse complete paths. No oracle crop selection. The learned candidate must beat the deterministic dual path without page loss or extra false positives.

On 1,152 positive source lines, learned cuts without contact plus the original WP-0131 reader beat deterministic dual by 513 to 192 and 329 to 216 exact pages out of 576. The fixed adaptation tied the original on learned cuts. Varied line improved to 423 from 50 on fixed line, gaining 373 and losing zero. Varied line had 39 wrong returns, 690 misses and 274 exact pages. All arms passed the 1,152 negatives including 144 all-negative pages. On the held-out face no arm recovered a single complete field in 576 attempts. The 19 underlying target numbers, repeated renderings, fitted vocabulary, known line boundaries and one seed restrict interpretation. No product quality claim.

Carry forward plain learned cuts with the original reader as the accuracy candidate and varied line for speed. Extra contact improved box counts and lost field reads. Full-height and tight **reference** strips reveal a reader scale mismatch. The proposed next comparison varies training fonts while holding mixed isolated-word and sentence exposure fixed. No further fit released. **Timing correction.** Use 4.65× to two decimals. The raw page-time ratio is 4.65476 for original plus learned relative to varied line. The 4.66 figure in findings divides the displayed 21.00 by 4.51 ms. Timings exclude page analysis and model loading.

## Contributions and exact pins

| Author report | Source or inspected revision | Report publication |
| --- | --- | --- |
| [eld-owner-probe /001](https://github.com/jackgumpe/eledgercare/blob/c6e1a22bebe2ec6f50364061917eb0f6bb6b0c2f/docs/agent-reports/eld-owner-probe/WP-0133/001_2026-12-31_review_eld-owner-probe.md) | `52a1d549269450f6a4934a97d08c60ca106bfe4f` | `c6e1a22bebe2ec6f50364061917eb0f6bb6b0c2f` |
| [eld-math-reviewer /002](https://github.com/jackgumpe/eledgercare/blob/5bf027595caacfbe7ce8dea40264524fd5d1fed2/docs/agent-reports/eld-math-reviewer/WP-0133/002_2026-12-31_review_eld-math-reviewer.md) | `52a1d549269450f6a4934a97d08c60ca106bfe4f` | `5bf027595caacfbe7ce8dea40264524fd5d1fed2` |
| [eld-rd-carbon /004](https://github.com/jackgumpe/eledgercare/blob/23d29eb4f01011e90d62bc83731e7816e3239255/docs/agent-reports/eld-rd-carbon/WP-0133/004_2026-12-31_research_eld-rd-carbon.md) | `47a050a8edfa66a675508a94b884dbdfd68231a4` | `23d29eb4f01011e90d62bc83731e7816e3239255` |
| [eld-decoder-systems /005](https://github.com/jackgumpe/eledgercare/blob/986413229a05ff1dd07d478f1a74671fa85c4881/docs/agent-reports/eld-decoder-systems/WP-0133/005_2026-12-31_research_eld-decoder-systems.md) | `3a6ef210b34c988df73451acbf303cff502569d2` | `986413229a05ff1dd07d478f1a74671fa85c4881` |
| [eld-field-geometry /006](https://github.com/jackgumpe/eledgercare/blob/2b71ce90471926ee6ab739c01e35d3d95a5804ae/docs/agent-reports/eld-field-geometry/WP-0133/006_2026-12-31_research_eld-field-geometry.md) | `a66bc75e8f8da6bbf4270a06330b9b19ac7257f8` | `2b71ce90471926ee6ab739c01e35d3d95a5804ae` |

The three original native authors own the paths, scorer and boundary model with individual tests and design notes. Their role IDs, requests and disclosures are preserved. I authored the generator, optimization and evaluation harnesses, metrics orchestration, arithmetic cross-check, post-hoc failure breakdown, interactive comparison and interpretation. My checks are author verification. Independent dispositions follow.

[Systems receipt](../../../coordination/WP-0133/systems-review.json). Claude Code metered claude-opus-5-6. Requested xhigh, no effort meter exposed. /001 accepted the bounded source and runtime claims after all eight commands, including a complete independent replay. Its dispatch, top-level CLI session_id and assigned scratch session directory agree on `6878c28d-c763-46d7-82d6-9ded40353195`. The additional tool-path identifier in /001 has no matching provider session evidence and is not used for attribution. I checked the source diff the reviewer left open. All seven executable files in the freeze, the preflight receipt and plan were unchanged at the reviewed pin.

I adopt /001's qualifications here. **Varied line fails the frozen selection rule** and remains a speed comparison only, with 39 wrong values against zero for original plus plain learned cuts. True boxes disprove boundary errors as the sole explanation of the unseen-face failure. Setup sets three PyTorch compute threads and one interop thread for the timing run after the one-thread shell defaults. Homogeneous minibatches and running batch-normalization statistics could contribute to the tight-crop failure. That mechanism remains untested.

[Mathematics receipt](../../../coordination/WP-0133/math-review.json). Antigravity CLI session `39ed3b6c-0703-4a9e-af30-1c3697b2e026`, requested gemini-4-neon-xhigh, effort xhigh. Actual backend and effort unexposed. /002 accepted after four public Python checks, paired and interaction reconstruction and inspection of the timing trials. No review blockers. /002 assigns the viewer check to systems, but it was my own verification only.

I adopt the raw 4.65× ratio and distinguish the changes in training. Only numbers varied directly in glyph height and vertical offset. Order's slot remained 36 of 46 rows. Other gaps, margins and resampling also changed. Automatic full-height cuts with the varied reader were not tested. More than half the 886-count interaction against learned cuts came from losing the fixed reader's 513 tight-crop successes. This contrast alone does not identify the cause. Adjacent cuts made up only 392/786,132 transitions. Rejecting this fitted contact variant does not rule out a future one. The negatives never exercise a valid-looking but semantically unrelated Order followed by digits. Runtime sampled 12 pages of the first template only. All of these limits apply to the choice of the next test.

## Execution and failures

1. After checking the clean routing, roles, remote baseline and preserved WP-0131 state, I published the scoped assignment at `772d3b70f7e764f41b96c2d1efe747adf843178c`. I merged that revision into the isolated branch and provided new worktrees to the three continuing Codex authors. I inspected the source/report diff, authorship, clean status and SHA, pushed each unchanged branch, compared its tip with git ls-remote and merged without squashing.
2. Before freeze a generator guard rejected a token taller than its available baseline span. I bounded the resized height for words without descenders. The guard passed on the complete population. No fitting or assessment had started. A dispatch smoke test used a training sample. All gradient checks left initial states unchanged. Fixed and varied training had minimum alignment slack 44 and 36 frames.
3. I froze and verified `1070fa27658bc89af6c418f3d76a762e1157eec5` on the remote before fitting. Rechecked HEAD and clean status before each serial fit. All checks and all 1,280 steps per condition completed. No restart, adaptation to held-out scores or early selection. Checkpoints remained private. I sealed their hashes at `da15a2fb631d208152082761a41c773405028a88` before measurement. Timing ran separately after predictions. I committed the evidence at `4f79586437aeb65cb16a352b9737762155a055e2`.
4. Added read-only audit and viewer code at `d3c391e2be98eefe0f8d696fb56fcc7f49286906`, rendered evidence and post-hoc diagnostics at `0501174ccd6d9fd036d11ae590cbfee317a48dee`. Replaying the three readers and both learned paths matched all 4,250,638 raw trace bytes, SHA-256 `700e434ce2e5238bb499d5f4a50f4f38c1fd226c0c3d915db73589f9c428519a`. A separate regex and set recount agreed on all 19 sections and 30 arms. The input, fit and evaluation sources did not change after freeze.
5. I generated the interactive HTML from 144 exact input PNGs and the frozen transcripts, reproduced the file byte-for-byte, inspected the 1180×1140 and 400×1160 screenshots, and checked all 1,152 selector combinations in a temporary copy with DOM assertions. Used isolated google-chrome --headless --disable-gpu, disabled background networking and name resolution, private profiles and local file URLs. No external assets. The display is illustrative and contributes no predictions.

Commands below omit output capture and Git bookkeeping. The training loop records the historical execution only. No authorization to repeat it. The assigned Python executable is CPython 3.12.10 with torch 2.13.0+cu130 on CPU, numpy 2.2.6, Pillow 13.0.0 and pypdfium2 5.15.2. System python3 is 3.12.3.

```bash
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
y=docs/research/WP-0133
"$py" -I -B "$y/synthetic133.py"
"$py" -I -B "$y/train133.py" preflight
"$py" -I -B "$y/paths133.py"
python3 -I -B "$y/score133.py"
"$py" -I -B "$y/boundary133.py"
"$py" -I -B "$y/train133.py" check | cmp - "$y/preflight.json"
for arm in fixed varied plain contact; do
  timeout --kill-after=5s 900s "$py" -I -B "$y/train133.py" "$arm"
done
"$py" -I -B "$y/evaluate133.py" seal
"$py" -I -B "$y/evaluate133.py" predict
"$py" -I -B "$y/evaluate133.py" time
python3 -I -B "$y/recount133.py" score
python3 -I -B "$y/recount133.py" verify
python3 -I -B "$y/audit133.py"
python3 -I -B "$y/diagnose133.py"
"$py" -I -B "$y/evaluate133.py" verify
"$py" -I -B "$y/viewer133.py" build
"$py" -I -B "$y/viewer133.py" verify
```

## Inventory and external effects

- Routing and reports. CURRENT.md, INDEX.md and docs/coordination/WP-0133/{assignment.md,plan.md,systems-review.json,math-review.json}. All six reserved report paths identified above. This report follows the deliverable. Closure routing follows verified publication.
- Under docs/research/WP-0133 the authors supplied paths133.py, paths.md, score133.py, score.md, boundary133.py and boundary.md. Chair code and design include synthetic133.py, train133.py, evaluate133.py, recount133.py, audit133.py, diagnose133.py, viewer133.py, reader.template and findings.md. Evidence comprises preflight.json, fits.json, lines.json.gz, timing.json, results.json and reader.html.
- Only owned Git branches, isolated worktrees and assigned provider reviews. Scratch under /home/eledgercare/eLedgerCare-Speed/WP-0133 holds final NPZs, run logs, private review and display outputs. The previous reader is read-only. No Baidu run or update, GPU execution, VRAM measurement, customer data, product change, deployment or dependency installation. Stationary baseline/baidu-ocr2-eleven-i remains `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad`.
- Author and review publication receipts verified. This report's own tip is pending the coordinator's separate INDEX and remote verification.
