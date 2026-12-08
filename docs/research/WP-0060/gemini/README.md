# WP-0060 Independent Mathematical Constructor and Exact Inference (`eld-math-reviewer`)

Pure Python 3.8+ standard-library CPU implementation of the WP-0060 equal-work Windows stack-collection control specification, frozen prior to inspecting any chair outputs or external role results.

## Scope and Files

All paths are relative to the repository root:

- `docs/research/WP-0060/gemini/__init__.py` — package exports.
- `docs/research/WP-0060/gemini/phase_constructor.py` — raw-transition scheduler phase constructor, equal-time conflict resolution, missing-ready and witnessed-missing-transition rules, QPC offset interval sweep (`worker_tick = trace_tick + offset`), target thread lifetime `[t0, t1)` clipping, descriptive waits $\ge 10\text{ ms}$, IEEE CRC-32 work-contract reference (`0x1f97d299`, 256-call block `0x97d29900`, 512-call full `0x2fa53200`), and distinct qualification gate checker.
- `docs/research/WP-0060/gemini/randomization.py` — exact enumeration of all $\binom{8}{4} = 70$ balanced schedules $\Omega = \{s \in \{-1, +1\}^8 : \sum_i s_i = 0\}$, exact rational (`fractions.Fraction`) least-favorable and most-favorable randomization tests (Equations 4–7), conservative multiple-endpoint decision rules ($\alpha = 0.025$ per endpoint, union-bound $\text{FWER} \le 0.05$, $1\text{ ms}$ engineering screen), order-split/carryover and early/late diagnostics, failure preservation by arm, and Proposition 4 visibility separation.
- `docs/research/WP-0060/gemini/cli.py` — CLI and programmatic interface for Fable input-only challenge fixtures (`score-challenges`), real capture qualification/scored runs (`score-capture`), and keyed minimal-witness comparison (`compare`).
- `docs/research/WP-0060/gemini/self_test.py` — constructed verification suite covering every handoff worked example, counterexample, edge case, 100-trial brute-force offset-bracket oracle check, and 256-corner Eq. (7) proof check.

## Mathematical Summary

1. **Exact Units (Eq. 2–3)**: Integer QPC ticks are preserved until final conversion $E = 1000(q_1 - q_0)/f$ using exact `fractions.Fraction`.
2. **Transition Semantics**:
   - Events sharing an identical tick are grouped without relying on input list order. If distinct implied states collide at the same tick ($|S_r| > 1$), the leaving state is `unknown` and any open preceding `wait` is downgraded to `unknown`.
   - Initial state before the first valid transition is `unknown`; `other` and unrecognized transition kinds map to `unknown`.
   - **Missing ready**: a `wait` segment $[t_r, t_{r+1})$ remains `blocked` iff the next transition tick is an unambiguous `ready` (`K_{r+1} == {'ready'}`) or end-of-stream; `wait -> in` (and `wait -> wait / out_ready / other / conflict`) becomes `unknown`.
   - **Witnessed missing transitions**: `running` (`in`) followed without an outgoing transition (`in -> in`, `in -> ready`), and `ready` (`ready`/`out_ready`) followed without `in`/`ready` (`ready -> wait / out_ready / other`), become `unknown`.
3. **QPC Offset Interval Uncertainty (`map_lo <= offset <= map_hi`)**:
   - For rigid translation `worker_tick = trace_tick + offset`, each worker window $[u, v)$ shifts to $[u - \delta, v - \delta)$ in trace ticks.
   - Exact piecewise-linear breakpoint sweeping computes $R_{\text{guar}} = \min_\delta R(\delta)$, $Q_{\text{guar}} = \min_\delta Q(\delta)$, $B_{\text{guar}} = \min_\delta B(\delta)$, and $U = E(W) - (R_{\text{guar}} + Q_{\text{guar}} + B_{\text{guar}})$, preserving exact accounting closure $R + Q + B + U = E(W)$ and conservative blocking bounds $B \le B^* \le B + U$ (with exact coupled diagnostic $[B_{\text{guar}}, \max_\delta(B(\delta) + U(\delta))]$ also reported).
4. **Exact 70-Schedule Conservative Multiple-Endpoint Inference (Eq. 4–7)**:
   - With $s_i^* = +1$ (ON second) and $s_i^* = -1$ (ON first), $d_i \in [a_i, b_i] = [l_{i2} - u_{i1}, u_{i2} - l_{i1}]$, and least-favorable difference $d_i^\dagger = a_i$ if $s_i^* = +1$ else $b_i$:
     $$\widehat{\tau}_{\text{low}} = T(s^*, d^\dagger), \qquad p_{\text{upper}} = \frac{1}{70} \sum_{s \in \Omega} \mathbf{1}\{T(s, d^\dagger) \ge T(s^*, d^\dagger)\}.$$
   - Positive control effect on an endpoint requires complete valid 16-run balanced data ($s^* \in \Omega$), $p_{\text{upper}} \le 1/40 = 0.025$ (i.e. numerator $\le 1$ of $70$), and $\widehat{\tau}_{\text{low}} \ge 1\text{ ms}$.
   - Any missing run, `valid=False`, mismatched arm, unbalanced schedule, or invalid interval withholds confirmatory calls (`incomplete_confirmatory`) while still reporting failure counts by arm, known distributions, and available pair contrasts.

## Offline Commands

Run from repository root using Python 3.8+ in isolated mode (`-I`):

```bash
python -I docs/research/WP-0060/gemini/self_test.py
python -I docs/research/WP-0060/gemini/cli.py score-challenges <challenges.json> -o <scores.json>
python -I docs/research/WP-0060/gemini/cli.py score-capture <capture.json> -o <capture_scores.json>
python -I docs/research/WP-0060/gemini/cli.py compare <mine.json> <other.json> -o <diff.json>
```
