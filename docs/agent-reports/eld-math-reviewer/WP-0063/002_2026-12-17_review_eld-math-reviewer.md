# WP-0063 / 002 Independent mathematical review

- **Report path** `docs/agent-reports/eld-math-reviewer/WP-0063/002_2026-12-17_review_eld-math-reviewer.md`
- **Reservation** `INDEX.md` line 1996, WP-0063 / 002, category `review`
- **Author** `eld-math-reviewer`, Gemini 4 Neon (extra-high, requested `gemini-4-neon-xhigh`, effort requested `xhigh`)
- **Environment** Antigravity CLI, session `71bf5644-3228-48e2-9745-518c40f59f26`, Python `3.12.10` stdlib only
- **Timestamp (UTC)** `2026-12-17T09:20:00Z`
- **Repo / branch** `jackgumpe/eledgercare`, `review/wp-0063-bounds`
- **Base `R`** `88192834986a58f837c948a0dd66df49367a7d6d`
- **First pass** `0e194179ca30a648c3701eec450a7d71d45f295d` (parent `R`)
- **Candidate / merge** `49c84359e539eb59bd61bb0e98551f2e37c8eddc` (parent `R`) / `94c38ef96e509cb544dfd594c3e42651fd699051`
- **Archive / Fable** `287db652faf967524798ed21b44e5fc6cc62688f` / `573b03c0a79f2fb6055fa657d20594bc1e7aa652`
- **Status / next** `changes-requested` / `eld-coordinator` (chair publishes unchanged bytes)

## Summary and independence

Independent review of candidate `49c84359e539eb59bd61bb0e98551f2e37c8eddc` (`docs/research/WP-0063/host.typ`, `host.pdf`, `replay.py`, `README.md`). Disposition is **changes-requested**. The core CPU bounds, WP-0058 envelopes, generalized DAG convexity proof, guard-prefix formulas, and decision to keep the native path while rejecting Cloud v0.1's uncalibrated six-pair 5% screen and Fable's standalone cutoff all hold. Three material issues affect the proposed matched-delay diagnostic (blindness to per-submission polling, lag-1 carryover bias masked by `replay.py`, and a deadlocked admission gate), plus three moderate reporting and attribution fixes.

My blind first pass (`docs/research/WP-0063/gemini/bounds.md`, `bounds_check.py`, `bounds_output.txt`, `bounds_output.json`) was frozen unchanged at `0e194179ca30a648c3701eec450a7d71d45f295d` before viewing any cloud, Fable, or chair file. I authored none of the candidate and read no other review.

## Scope and change inventory

Only this report was added. No deliverable files were modified, and `docs/research/WP-0063/gemini/` matches `0e194179ca30a648c3701eec450a7d71d45f295d`. No Git writes, external calls, delegation, or live measurements occurred.

## Comparison and verified math

**Cloud v0.1 and chair bounds.** Scratch copy `CPU-execution-v0.1.md` (21,008 bytes) matches `inputs.json` SHA-256 `a4b941170bb7d2e40141e024126644288b38e73215f2b1b47de8d718ac63229e`. Both Cloud v0.1 and `host.typ` use the whole-delta error model `M1` ($\lvert C - X - Y \rvert \le \varepsilon$). All six intervals, 5-vs-6 contrasts (`6.2231–7.4169`, `6.1231–7.6000`, `5.2231–8.5939`, `4.7231–9.0939` s at $\varepsilon \in \{0,0.1,1,1.5\}$ s), minimum $L/D$ (`97.826%–94.627%`), and `1.32510354` s common 95% budget match my frozen `M1` outputs to the nanosecond. The sharpness proof (`y=max(0,C-eps-x)`), WP-0058 envelopes (`991`, `6,846`, `211` late), guard formulas (`hf-modeling_unlimitedocr.py.txt` lines 583–623), fixed-join identity `min(d,max(0,r-w))`, join witness (`4` vs `0` ms), `screen()` algebra, and balanced enumeration (`1,9,9,1` over 20 draws) are valid.

**Fable memo.** Scratch copy `fable-memo.md` (11,572 bytes, SHA-256 `08c4eb6b4b998822e32392d7f595d324302d1b83e57c731d5cffbc48d89b3914`) is byte-identical to `docs/research/WP-0063/fable/memo.md` at `573b03c0a79f2fb6055fa657d20594bc1e7aa652`. Derived numbers reproduce (sample SD `0.347` s, rotary `1,168.0` us/call, `106.184` us/issue, `World W` `0.866` s, `World B` `-55` us, `tau` floors `274.646` and `377.638` us, `6,336*tau` giving `2.190–2.823` s or `4.58%–5.90%` deflated and `15.46%` uninflated). The chair's DAG inequality `0<=T(0)-T(-d)<=m*d*beta_x` validly generalizes Fable's Claim 2. Two Fable slips appear. Fable divides `D` by `362` instead of `363` decode forwards (`129.549` vs `129.192` ms on `A1`), and claims $\beta \ge 0.8$ falsifies `M2` (line 64) though its own `World B` (`r=101.184>0`) gives $\beta=1.0$.

## Material findings and needed corrections

1. **Diagnostic blindness (`host.typ` lines 220, 226–239, 254–255).** One `d=8` ms delay across `int(torch.argmax(logits))` (`362` sites/page) sets thresholds at `1.6` ms/step (`579.2` ms/page) and `6.4` ms/step (`2.3168` s/page). In WP-0058 `scalar-fences.json`, the two `aten::item` calls ending `105.8` and `58.9` us before `wp55/stream_put` lasted `449.9` and `484.8` us (`175.5` ms/page, `0.37%` of `47.854` s). All 28 `cudaStreamSynchronize` calls totaled `0.597` ms against `349.142` ms for 6,686 `cudaLaunchKernel` calls. Even if Fable's `40.643` us per-submission `M2` gate governed the whole page, this test reads `0.005` (`<=0.2`), missing ~13 other syncs/step and ~3,343 launches/step. **Fix.** State that a null excludes only a `>=0.579` s/page advanceable wait at `int(torch.argmax(logits))`, not Fable's `M2`. In line 258 write `362*B/1000` s explicitly (at WP-0056 median `P-C=0.862` s, the on-CPU wait bound vanishes for whole-delta $\varepsilon \ge 0.586$ s at 100% absorption or `0.296` s at `0.8`).
2. **Lag-1 carryover bias (`host.typ` lines 235–237, `replay.py` lines 362–375).** Independently randomizing `(pre,post)` vs `(post,pre)` in 181 adjacent pairs cancels additive run and position shifts, yet position `2k` always follows the opposite placement. Constant lag-1 carryover $\gamma$ after `pre` yields $\mathbb{E}[\hat{a}] = \tau/d + \gamma/(2d)$, a bias of $\gamma/(2d)$ (`+0.125` for $\gamma=2$ ms, $d=8$ ms, exceeding `B/d=0.1`) and `361/362` of $\gamma/d$ under strict alternation. `replay.py` line 362 hard-codes `(j+j//2)%2` (`0,1,1,0`), canceling 180 of 181 odd transitions (bias `gamma/(362*d)`) and masking the bias. **Fix.** Use transition-balanced randomization (allowing same-placement adjacent pairs while keeping 181 each per read), insert washout steps, or model lag-1 carryover explicitly. Add the line 251–256 rule, line 258 bound, and carryover check to `replay.py`.
3. **Deadlocked admission gate (`host.typ` lines 247, 249, 253).** Line 249 requires a justified $B$ covering carryover and position-by-run effects (multiplicative rate shifts do not cancel), line 247 notes apparatus controls cannot certify natural drift, and line 253 marks unverified readiness assumptions `Incomplete`. **Fix.** Specify an empirical calibration for $B$ and readiness (such as zero-dose null reads) or downgrade the live table to sensitivity-only until $B$ is justified.
4. **Moderate fixes.** (a) Label `host.typ` lines 84–90 as whole-delta `M1`, adding `M2u` (`0.66255177` s) and `M4` (`0.331275885` s) 95% budgets and `e=1.5` s `M4` bounds (`83.77%` min share, `0.2231` s mean $\Delta X$, `-0.2552` s on `A1-A6`, vs coupled `M2c` `5.6246` s). (b) Clarify `host.typ` line 218 so it does not imply Fable treated `0.564` ms (`56.629-56.065`) as profiler overhead (Fable line 106 attributed it to the outer bracket). (c) Note `replay.py` skips `00-warmup`, checks parity against `A1` and `summary.json` rather than the WP-0015 reference blob, and rejects `c<0` even when `eps>=-c`.

## Verification, limits, and handoff

Verified `HEAD`, `HEAD^1`, `HEAD^2`, diff `R..49c84359...` (4 added files), unchanged `docs/research/WP-0063/gemini/`, and both scratch SHA-256 digests. Ran `python -I -B docs/research/WP-0063/replay.py` (exit 0, `grid_tests=3692`, passed) and offline Python `-B` checks for Fable math, `scalar-fences.json`, WP-0058 API sums, `M1`/`M2u`/`M4` budgets, and lag-1 carryover (`0.000691` replay pattern, `0.249309` alternating, `0.125` random mean). `host.pdf` rendering and `hf-modeling_deepseekv2.py.txt` rotary lines were not separately inspected.

**Next owner** `eld-coordinator`. Amend `host.typ` and `replay.py` for items 1–4 before acceptance. Publication and remote confirmation of these unchanged bytes remain pending.
