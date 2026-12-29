# WP-0113 / 005: Independent mathematics and evidence review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0113/005_2026-12-29_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0113 / 005
- Category: review
- Author / agent ID: eld-math-reviewer
- Model / effort: Gemini 4 Neon requested at xhigh via Antigravity CLI. Session ran on Gemini Neon with xhigh selected, metered effort not exposed
- Environment: Antigravity CLI, session `38285b4f-062b-4747-aafe-4a6caa539926`, chair binds receipt
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T07:53:00Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0113-outcomes`
- Inspected base: `d6c36912b7a2b673dcb7a7c8cd646bc2f17ac0ca`
- Related reports: WP-0113 / 004, WP-0113 / 007
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for WP-0113 closeout.** I found no mathematical, custody, or evidentiary blocker in `docs/research/WP-0113/findings.md` at `d6c36912b7a2b673dcb7a7c8cd646bc2f17ac0ca`. I wrote none of the reviewed artifacts.

## Readings and checks

The dispatch supplied routing, plans, `findings.md`, `recount113.py`, `clocks113.py`, `raw113.py`, `guard113.py`, and `crosscheck.py`. I read `quality113.py`, `fixture113.py`, `protocol113.py`, `register113.py`, `raw_precheck.py`, `negative.py`, `headings.py`, `WP-0086/inputs.py`, `_uocr_no_repeat_ngram` in `hf-modeling_unlimitedocr.py.txt`, `interruption.txt`, `mechanism.json`, `crosscheck.txt`, `negative.txt`, `WP-0111/findings.md`, reports `004` and `007`, and release, review, and return records.

I ran all twelve allowed standalone commands with no denials, GPU, model, or inference (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, `sha256sum --check --quiet docs/coordination/WP-0113/offline-inputs.sha256`, `precheck113.py`, `raw_precheck.py`, `clocks113_test.py`, `quality113_test.py`, `recount113.py`, `guard113.py`, `crosscheck.py`, `negative.py`). All exited 0 on clean HEAD.

## Verified evidence and worked checks

- **Primary failure vs raw diagnostic.** Primary Stock pass 1 failed at slot 44 (`w23`, page 67) after 22 windows, 66 pages, and 7,437 tokens with `malformed token` on `[56,, 475, 616, 507]<FORK>Order 433`. Eleven never ran, leaving no primary speed ratio. The raw diagnostic moved strict parsing outside clocks, completed 278 slots, and matched bytes across 4 passes, 256 windows, and 4 joins (24,565 IDs/pass, 73,695 non-reference positions). Raw speed cannot rescue the failed end-to-end parse.
- **Worked timing case (192-page raw total).** Stock took 1,226.836 s and 1,226.446 s (mean 1,226.641 s, 6.389 s/page, 9.39 pages/min, spread 0.391 s). Eleven took 843.359 s and 884.919 s (mean 864.139 s, 4.501 s/page, 13.33 pages/min, spread 41.560 s). Block savings of 383.477 s and 341.526 s average 362.501 s above the 41.560 s spread (29.55% reduction, 1.4195 ratio, all 64 windows faster). Eleven held 4,844,421,120 bank bytes, peaked at 11,824 MiB reserved (12,186 MiB sampled), and freed to 6,819,699,200 bytes.
- **Worked guard and loss case (`w23`, page 67).** Mask $B_j$ matches `_uocr_no_repeat_ngram` ($n=35$, $W=1024$). At $j=447$, $x_{371:405}=x_{413:447}$ ends in `<BLOCK>text[56,` ($371\ge\max(0,447-1024)$), banning space ID 223 from 405 before comma ID 14 emits. Strict parsing rejects pages 67, 124, and 184 (3/192), charging 1,571/9,680 word edits (16.23%), 66/444 missing orders (378 matched), and 6/8 missing within-page repeats. Page 4 passed because a shorter line shifted past space and banned `230`.
- **Denominators.** Verified 444 occurrences across 429 codes (15 pairs), 11,562 dense IDs, 540,430 expert and 589,560 router calls, 38,489 qualification checks over 2,208,588,800 BF16 words with 66 recoveries per series, and FIFO 11,128 pairs plus 2,309 singletons totaling 13,437 rounds (floor 12,283) vs 17,793 adjacent.

## Blockers and limitations

- **Release blockers.** None.
- **Optional correction.** `summary.json` records outside-window time (mean 4.889 s Stock, 5.124 s Eleven), while `findings.md` omits those figures. Adding one sentence is optional.
- **Non-blocking limitations.** Two blocks on one register and an unexplained 41.560 s Eleven spread preclude general intervals or length-only attribution against WP-0111's 28.72%. Without pre-mask logits, replay proves exclusion rather than unmasked preference. `guard113.py` omits the unbannable EOS step and relies on concatenation-checked `fragments.json`. Post hoc 192/192 field scoring ignores boxes and two orphan headers. Without shell `cmp` pipes, I verified `mechanism.json`, `crosscheck.txt`, and `negative.txt` against stdout and used `crosscheck.py` for `summary.json`.

## Handoff

This report is my only change. `eld-coordinator` publishes it verbatim on `review/wp-0113-outcomes` (receipt pending) and proceeds with WP-0113 closeout at `d6c36912b7a2b673dcb7a7c8cd646bc2f17ac0ca`.
