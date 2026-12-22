# WP-0075/007 Cross-review of Linux block selection proposal

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0075/007_2026-12-22_review_eld-math-reviewer.md` (`INDEX.md` WP-0075/007)
- **Category** review · **Author** `eld-math-reviewer` · **UTC** 2026-12-22T04:47:45Z
- **Route** requested `gemini-4-neon-xhigh` (`xhigh`), Antigravity CLI, exposed as Gemini Neon (extra high requested, backend unexposed). Session `27582565-cb34-40b2-8844-ca1d1807275e` (chair-recorded).
- **Branch and base** `jackgumpe/eledgercare` `research/wp-0075-evidence` at `0e3d10ca68818f61cb97e3810126e877e57f62e2` (clean)
- **Status** ready-for-review (inline only, chair publishes verbatim, receipt pending) · **Next owner** `eld-coordinator`

## Disposition and independence

**NARROW** the proposed order in `proposal.md`. Nothing blocks Step 1 on three-page `boundary` with WP-0071 reuse fixed. Narrow specific inferences now and adjust later Step 1 and Step 2 protocol gates. My role submitted opening `WP-0075/003`, so I claim no self-acceptance and reconstruct all claims independently.

## Reconstruction and narrowed inferences

**Ordered input.** Finite descending `topk(M)` rows stay ordered under `(v-max)/2` in real and clamped FP32 decode math (`|v|<=1.13e5`), so skipping the second sort preserves exact values. Narrow Step 2's byte gate. CUDA sorts can order `+0.0` and `-0.0` differently, so matching shifted-row bytes could reject identical downstream outputs. Test `[+0.0,-0.0]` explicitly because `check.py` puts `-0.0` first, collapsing shifted zeros to `+0.0` if `max` returns `-0.0`.

**K cutoff and eligibility.** Both counterexamples hold. On 13 scores `(1,0,...,0)` (`sigma=1`), `(r+1/2)^2+12r^2=1` gives `r=(sqrt(40)-1)/26` and contrast `2.47182556` vs `2.42442999` at `m=12`. Fable's `(0,-0.2,-0.4)` check (`±0.161` vs `±0.142`) also holds. Fallback and sentinel competition (`-884*sqrt(128)=-10001.32<-10000`) confirm masked entries cannot be dropped before `topk`.

**Timings and decision rule.** My runs matched `cpu.txt` and `trace.txt` (`S-P` `-2.492` to `+4.468 ms`, `W-Q` `+1.432` to `+6.033 ms`, shifts `20.725` to `83.881 ms`, `11/5,280` selection and `19/5,184` preparation kernels past exit, `0` past `next_count` across 96 visits). Narrow two inferences. First, WP-0069 tracing slowed the host `52.16%` (~19 µs/launch vs `1.06 µs` median kernel), artificially draining the queue, while `trace.py` ignores prior backlog and layer 0 lacks `count_read`. Step 1 measures host spans only. Second, hurdle `D` lets Arm C's 8-marker shift (`|T_C-T_A|`) or one noisy block veto Arm B's symmetric outer contrast, `P` carries `autocast` entry (line 514) while exit (line 530) sits outside both spans, and requiring both `S-P>D` and `W-Q>D` for Step 2 conflates span size with recoverable cost.

## Competing positions

Keep Step 1 ahead of Carbon's (`004`) bundled four-change patch for clean attribution, while adopting Carbon's point that an `S-P` tie should trigger an isolated contrast via Step 3. Opus (`002`) rightly notes host-clock limits, though deferring CUDA events avoids heavy tracing overhead in Step 1. Fable (`001`) rightly rejects K-truncation, while its equal-cost launch model remains unvalidated.

## Checks and gaps

Supplied readings covered routing docs, `INDEX.md`, assignment, brief, `001`–`004`, `proposal.md`, `offline.md`, `cpu.txt`, `trace.txt`, and pinned excerpts. Locally I ran `git status --short --branch` (clean), `git rev-parse HEAD`, `date -u`, `python3 -I -B docs/research/WP-0075/check.py`, and `python3 -I -B docs/research/WP-0075/trace.py` (both exited 0), and read `chair-opening.md`, WP-0074 `README.md`/`findings.md`/`inputs.py`, WP-0069 `timing.py`/`launches.py`/`findings.md`, and `hf-modeling_deepseekv2.py.txt` (120–160, 360–485). Without `--torch-cpu`, the 499-row CPU sort check stays chair-supplied. No GPU, model, write, delegation, or denial occurred.
