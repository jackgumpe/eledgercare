# WP-0117 / 002 · Formal and evidentiary review

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0117/002_2026-12-29_review_eld-math-reviewer.md` · [INDEX /002](../../../../INDEX.md#wp-0117--syntax-and-repetition) · `review`
- **Author** `eld-math-reviewer` (independent, no upstream authorship) · `2026-12-29T23:24:58Z`
- **Route** Requested Gemini 4 Neon at extra-high effort via Antigravity CLI, configured session Gemini Neon with extra-high effort requested, backend model and effort unexposed, session `5cf538d9-944f-44f0-8383-d86d2fab205a`
- **Branch and base** `jackgumpe/eledgercare` · `review/wp-0117-math` · clean `2ea813287c65c970ec698b6dacdfed8df4ace189` (inline report only, chair publication pending)
- **Disposition** `accepted` for this offline debate only (no live run or decoder change) · next owner `eld-coordinator` (`/003`)

## Readings and checks

Supplied readings covered routing, brief, scripts, archived tables, prior findings, and [findings](../../../research/WP-0117/findings.md), [rescue](../../../research/WP-0117/rescue.md), [survivor](../../../research/WP-0117/survivor.md), and [progress](../../../research/WP-0117/progress.md). I directly read [guard source](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L625) (plus lines 1126-1205), [formats.py](../../../research/WP-0015/astra/formats.py), [inputs.sha256](../../../coordination/WP-0117/inputs.sha256), [WP-0116 verification](../../../coordination/WP-0116/verification.md), and `/004`–`/006`. I ran all six permitted standalone commands (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, `sha256sum --check --quiet docs/coordination/WP-0117/inputs.sha256`, `python3 -I -B docs/research/WP-0117/exhibits.py`, `python3 -I -B docs/coordination/WP-0117/count.py`). All exited zero, matching 24 pinned inputs, twelve ranks, four prior witnesses, shifted masks, and controls. No tokenizer, model, hardware, or write ran.

## Formal check

$D_j$ matches `_uocr_no_repeat_ngram` (`ngram_size=35`, `window_size=1024`). A's identity $g(S\cup\{g(P)\})=g(P)$ and ceiling $\lfloor\max(0,T-34)/2\rfloor$ hold since distinct rescued 34-ID keys take disjoint index pairs in $\{34,\dots,T-1\}$. Interval $[10^k v,10^k(v+1)-1]$ over $k\in\{0,1,2,3\}$ is exact for $v\ge 0$. All three constructor Python examples hold on stipulated tables, and C's amendment fixes C0's fused-delimiter and zero defects. B's winners at ranks 10, 6, 2, 2 (IDs 201, 262, 262, 201) are uniquely certified under lower-ID ties with zero uncertain tokens above them in the top 128. Pages 4 and 69 stay untouched under the shared first-comma trigger.

## Inaccuracies versus unknowns

Two narrow inaccuracies appear. First, [findings.md](../../../research/WP-0117/findings.md) calls `۶` and `１０` revised C winners under fail-closed abstention on higher uncertain tokens, yet [exhibits.py](../../../research/WP-0117/exhibits.py) checked stability only through rank 128 and skipped ranks 129–42,767 for unassigned slots or partial UTF-8 bytes (`'\ufffd'`). They are proved only as top complete decimal-start tokens, not abstention-free C1 winners. Second, [progress.md](../../../research/WP-0117/progress.md) calls them isolated fragments awaiting contextual checks, whereas [numeric.py](../../../research/WP-0117/numeric.py) and [exhibits.py](../../../research/WP-0117/exhibits.py) already checked contextual appends and a witness tail.

Unknowns remain separate. No alternative continuation ran, so completion, coordinates, and recovery stay unmeasured. Logit gaps (30.375 on page 186) are uncalibrated. Archived `fragments.json` and `numeric.json` rely on chair tokenizer extraction outside `inputs.sha256`.

## Counterargument and discriminating test

Favoring A if one arm runs leans on an uncalibrated logit gap, a 2–1 vote, and three WP-0115 fixed-position overrides where the new top already led by 19–28 logits without testing A's rule or aligned pages. Comparing A and B only from fixed prefix 1994 tests B on A's history and on a non-aligned footer repeat where A's shifted ban helps.

First test the trigger offline on conflicts, controls, fused errors, uncertain higher tokens, and budget edges. If authorized later, run A and B from prefix 1994 and end-to-end from token zero on w02, w23, w42, and w62, plus synthetic reference-box fixtures with a repeated 34-ID context before a wrong top, an identical true top, and a loop. Keep failures and abstentions in the denominator. Clean end-to-end B recovery without aligned-top loss, paired with an aligned-top drop or loop under A, reverses priority.

## Disposition and corrections

The bounded debate is supportable and `accepted` for WP-0117 only, with zero release blockers. Optional runtime-spec limits include adding `max_length` (line 1184) and the `page_len == max_page_tokens` empty-payload edge to witnesses, guarding `_uocr_no_repeat_ngram` from masking a forced `_uocr_page_count_guard` transition, and setting C1's ASCII-versus-Unicode rule. Minimal `/003` fixes are relabeling `۶` and `１０` as top complete decimal-start tokens and aligning `progress.md` with `numeric.py`.
