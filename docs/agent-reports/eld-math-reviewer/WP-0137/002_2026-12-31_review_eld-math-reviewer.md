# WP-0137 / 002 · Independent mathematical reconstruction and replay

- Report path `docs/agent-reports/eld-math-reviewer/WP-0137/002_2026-12-31_review_eld-math-reviewer.md` · Category `review` · Author `eld-math-reviewer`
- Reservation [INDEX WP-0137 /002](../../../../INDEX.md#wp-0137--liquid-cpu-reference) · [Assignment](../../../coordination/WP-0137/assignment.md) · Status `accepted` (fixed CPU exercise only)
- Route requested `gemini-4-neon-xhigh` effort `xhigh` via Antigravity CLI, actual model Gemini Neon (XHigh), serving effort unexposed, session `0214f125-2194-4f6b-8c1b-97a22453ce1c`
- UTC `2026-12-31T13:38:51Z` · Repo `jackgumpe/eledgercare` · Branch `review/wp-0137-math` · Inspected base `8314493eef9e5d564ccdb8e6db6289652392dca3`
- Change inventory this report only, returned inline for verbatim publication by `eld-coordinator`, receipt pending, no workspace writes
- Reviewed [README](../../../research/WP-0137/README.md), [plan](../../../coordination/WP-0137/plan.md), [geometry](../../../research/WP-0137/geometry.md), [/004](../../eld-rd-carbon/WP-0137/004_2026-12-31_implementation_eld-rd-carbon.md), [/005](../../eld-field-geometry/WP-0137/005_2026-12-31_research_eld-field-geometry.md), WP-0137 scripts and JSON outputs

## Disposition

**Accept** the WP-0137 CPU reference, 96-digit Decimal comparator, combined numerical study, and spatial audit on their tested synthetic cases. No release blockers or required corrections were found. No training, fitting, OCR inference, GPU use, or reader promotion is released.

## Readings and executed checks

Dispatch supplied embedded governance docs, assignment, plan, WP-0137 memos, scripts, and `geometry.json`. Independently, I read `/home/eledgercare/eLedgerCare-Speed/WP-0136/sources/experiments_with_ltcs/ltc_model.py`, WP-0135 and WP-0136 docs, reports `/004` and `/005`, worktree WP-0137 files, and cited Baidu encoder, worker protocol, and WP-0130 reader sources, then ran all authorized commands once each (all exit 0).

- `date -u`, `git status --short --branch`, and `git rev-parse HEAD` confirmed `2026-12-31T13:38:51Z`, clean `review/wp-0137-math`, and `8314493eef9e5d564ccdb8e6db6289652392dca3`.
- `python3 -I -B docs/research/WP-0137/test137.py` passed 9/9 unit tests (0.005s).
- `python3 -I -B docs/research/WP-0137/oracle137.py` passed 96-digit hand, affine, dense, ±2000 tail, isolation, and 15 rejection checks.
- `python3 -I -B docs/research/WP-0137/geometry137.py` verified the 25-file pin, 16×16 grid (273 slots), 4,096 widths, 9 controls, and `eligible = false`.
- `python3 -I -B docs/research/WP-0137/study137.py verify` matched both JSON files byte for byte (`results.json` SHA-256 `98e2cce6729218720bccc6aac43dba1adc63503dd0e6a906e8b3b2cd075be144`) over 86 traces, 10,909 states (max error `9.44e-16`, hull excess `0.0`), and 203 gradients (Decimal `1.11e-16`, binary64 `1.70e-5` diagnostic at `2^-12`, `6.62e-8` at `2^-16`, `2.48e-10` at `2^-20`).

## Mathematical reconstruction

**Operator, thresholds, and derivatives.** Both [liquid137.py](../../../research/WP-0137/liquid137.py) and [oracle137.py](../../../research/WP-0137/oracle137.py) reproduce `ltc_model.py` lines 59–74, 146–169, and 230–234. Positive `c, g` and nonnegative weights make each update a coordinatewise convex average bounded by initial, leak, and incoming reversal levels. The forward tangent rule matches implicit quotient differentiation, retains held-mode entry dependence, and uses `exp(-|a|)/(1+exp(-|a|))^2` to avoid `p(1-p)` cancellation at `+40`. Reconstructed states `(1/5)^6`, `(3/5)^6`, pair `(1/6,1/6)` and `(7/36,10/39)`, stale `(7/36,7/36)`, early `3/13`, transposed `(1/3,0)`, and equilibrium slopes `1/4096`, `5461/4096`, `15625/4096` all match. On `k=16` refresh, `O(s^2)` cubic truncation drives the ~256× drop from `2^-12` to `2^-16` before `O(u/s)` roundoff appears at `2^-20`.

**Stability, invariant, and clock.** At `x=0`, the refreshed equilibrium slope is `1/4 + k/16`, giving exact `4^-6` decay per observation at `k=0`, neutral slope with downward drift `-3h^2/4 + O(h^3)` toward a negative attractor near `-0.08476` at `k=12`, and instability at `k=16`. Under `x=-1/16`, `s > 0.218`, and for source `<= -0.1`, `r < 0.085`. Monotonicity in `h` and `r` plus `1.1r - 0.9s + 0.1 < -0.0027` at `h=-0.1` proves `[-1,-0.1]` invariant for refreshed and held rules. With `C=2` on `[0,1]`, matched `c(K)=2K` yields `(K/(K+1))^K -> exp(-1)` at `O(1/K)` error versus `(6/7)^K` for fixed `c=12`. RK4 at 512 and 1024 steps agrees to `2.7e-15`, confirming refinement from `K=6` to `768`.

**Geometry audit.** Inspected sources confirm Baidu pads to `1024×1024` (color 127) with `64×64` patches and `16×16` positions plus 17 markers (273 slots), while immediate spacing edits logits only. The retired stride-4 reader emits 128 frames only at widths `509–512`, where terminal clipping alone yields ratios `4` and `2` despite uniform interior bins. All 9 rational controls pass and the 103/128 screen stays unmeasured.

## Non-blocking limitations and handoff

No blockers or denials apply. Optional limits are non-blocking. Below 1 the hybrid error is absolute, and left-to-right 96-digit summation in `oracle137.py` cancels the `k=0` tail near observation 27 (`~1e-98`), whereas `math.fsum` preserves it to `1e-233` (verified via `ldexp`). Binary64 slopes underflow beyond `|a| ~ 745`, stress and masked cases sit outside the 203-row gradient check, `oracle137.py` permits empty samples or extra keys, and neither TensorFlow parity nor a formal ODE error certificate is claimed. Next owner is `eld-coordinator` for verbatim publication on `review/wp-0137-math` and WP-0137 /003 synthesis.
