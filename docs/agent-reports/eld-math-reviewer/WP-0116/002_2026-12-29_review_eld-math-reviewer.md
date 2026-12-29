# WP-0116 / 002 · Score and design review

- Path `docs/agent-reports/eld-math-reviewer/WP-0116/002_2026-12-29_review_eld-math-reviewer.md`
- Reservation INDEX.md WP-0116 /002 · Category review · Author `eld-math-reviewer`
- Model Gemini Neon (requested `gemini-4-neon-xhigh`, `xhigh`, Antigravity CLI, effort requested only, backend metering not exposed)
- Session auto-assigned by chair on return · Environment Antigravity CLI, Linux CPU offline Python 3.12
- Published by `eld-coordinator`, receipt pending · UTC 2026-12-29T21:24:34Z
- Branch `jackgumpe/eledgercare` `review/wp-0116-outcomes` · Inspected base `ff6dc149d92d41b09eb07670eb2be5d77b31b68e`
- Related WP-0116 /001, /004–/006 · Status accepted · Next owner `eld-coordinator`

## Summary

**Accepted for the single-prefix measurement and bounded offline discussion.** No mathematical or custody blocker exists. This independent review has no WP-0116 authorship. The replay proves local displacement at index 1995 only. All four remedies remain unexecuted research proposals and support no recovery, accuracy, latency, or deployment claim.

## Reconstructed measurement

Raw reconstruction matches WP-0115 `output-w62.json` byte for byte across 2,888 generated IDs, normal stop, one exception at 864, 2,889 ordered guard calls each, and all six vectors at 864 and 865. Reading `hf-modeling_unlimitedocr.py.txt` confirms the repeat lookback spans 1005 through 1994 at 1995. The sole 34-ID match ends at 1909, banning only space 223. With three page markers and page length 70, the page guard leaves all scores and EOS unchanged.

All 129,280 pre-mask float32 logits at 1995 are finite with unique winners. Space 223 scores 45.25 against comma 14 at 17.375, an exact 27.875 logit gap. With lowest-index tie breaking in `torch.argmax` and 14 preceding 223, a positive gap decides displacement. After masking 223, comma beats newline 201 (14.875) by 2.5 units. Logits are uncalibrated, and no continuation after 1995 was computed.

## Proposals and priority

Testing narrow syntax first against the chair's ban-preserving newline option follows from the records because both avoid the untested KV-cache and router rollback of `spatial.md` and `adaptive.md`. Continuations, page 186 recovery, layout stability, and transfer beyond four diagnostic windows remain uncertain.

- `syntax.md` (/004) validly bounds rescues at floor(max(0,T-34)/2) and keeps the 1996 ban on 964 (ID 33415), but its first-character digit check misses fused invalid tokens like `107,,` and covers `text[` only.
- `alternative.md` keeps every repeat ban and selects legal newline 201 under `formats.py` and `headings.py`, but drops 30.375 logits below space, clears the 1996 ban on 964, and can abstain at two candidates.
- `spatial.md` (/005) bounds valid headers at 16 IDs and catches overlapping loops like 435 on page 67, but rejects valid overlapping or multi-column boxes and passes fabricated rows below 99 on page 186.
- `adaptive.md` (/006) validly proves the shifted window bans `x_{i+1}`, but without a syntax gate risks touching healthy steps like page 69, rejects two-token repeats, and passes drifting loops.

## Verification and limits

Supplied readings covered routing, WP-0115/0116 protocols, sources, summary, findings, and all four memos. I directly read `negative.py`, manifests, receipts, `release.json`, `source-review.json`, reports /001 and /004–/006, checkpoint guards, `formats.py`, `headings.py`, `rules114.py`, `pairs.json`, and WP-0115 memos.

All eleven permitted standalone commands passed (`date -u`, clean `git status`, `git rev-parse HEAD`, both `sha256sum` checks, `check116.py` 6/6, `recount116.py`, `crosscheck.py`, `negative.py` 24/24, `grammar.py`, `next_mask.py`). I ran no model, GPU, environment check, `cpu116.py`, or memo snippets, relying on custody receipts and accepted /001 for live execution.

## Disposition

**Accepted** for WP-0116 measurement and offline discussion, with zero blockers and no required corrections. Optional pre-experiment refinements are rejecting fused illegal digits in `syntax.md`, checking `alternative.md` survivors on WP-0114 failures, and verifying rollback isolation before speculative arms. No denials or file changes. Next owner `eld-coordinator` for verbatim publication (receipt pending) and /003 synthesis.
