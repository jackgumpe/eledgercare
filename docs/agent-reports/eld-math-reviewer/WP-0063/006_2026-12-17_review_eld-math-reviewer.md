# WP-0063 / 006 Final mathematical reconciliation addendum

- **Report** `docs/agent-reports/eld-math-reviewer/WP-0063/006_2026-12-17_review_eld-math-reviewer.md`
- **Reservation** `INDEX.md` line 2002 at `5943ec434e155f23344a5e848577bb7dfbc421b1`, WP-0063 / 006, category `review`
- **Author** `eld-math-reviewer`, Gemini 4 Neon (extra-high, requested `gemini-4-neon-xhigh`, effort requested `xhigh`)
- **Environment** Antigravity CLI, session `71bf5644-3228-48e2-9745-518c40f59f26`, Python `3.12.10` stdlib
- **Timestamp (UTC)** `2026-12-17T09:32:00Z`
- **Repo / branch** `jackgumpe/eledgercare`, `review/wp-0063-bounds`
- **Reviewed HEAD** `518b1ab0986653c591f9a3c8bc40de65f9c18942` (parent `5943ec434e155f23344a5e848577bb7dfbc421b1`, prior design `49c84359e539eb59bd61bb0e98551f2e37c8eddc`)
- **Predecessor / first pass** `/002` at `54a495ea8a41f863f684b1f6b8cac625f6e95ff8` / `0e194179ca30a648c3701eec450a7d71d45f295d`
- **Base / archive** `88192834986a58f837c948a0dd66df49367a7d6d` / `287db652faf967524798ed21b44e5fc6cc62688f`
- **Status / next** `accepted` (for this offline hold decision) / `eld-coordinator`

## Summary and judgment

Reconciliation of `49c84359e539eb59bd61bb0e98551f2e37c8eddc` against `518b1ab0986653c591f9a3c8bc40de65f9c18942` (`docs/research/WP-0063/host.typ`, `replay.py`, `README.md`, `host.pdf`). **Judgment** accepted for this offline decision. All six findings from immutable predecessor `/002` are resolved, and both withdrawing the 8 ms token-read crossover and holding the native path with no live test are mathematically justified.

## Review map and verification of findings

1. **Diagnostic scope and `P-C` median.** Withdrawn to sensitivity-only, adding the 11 MoE routing reads per forward, both `scalar-fences.json` `aten::item` tails (`449.9` and `484.8` us, opposite `end_minus_item_start` signs), `0.5792` and `2.3168` s page cutoffs, and `362*B/1000` s error deduction. In `/002`, my `0.862` s figure used the five-row median (`0.8620893` s) instead of the exact six-row median `0.8604152` s (`(0.8587411+0.8620893)/2`). I confirm the chair's `0.8604152` s, which yields `0.8855696` s at `z=8` ms, `B=0.8` ms, `eps=0`, vanishing at `0.4427848` s per read (`002`'s net `B=0` illustration shifts from `0.586`/`0.296` s to `0.588`/`0.298` s).
2. **Lag-1 carryover.** `carryover()` and `host.typ` correctly derive `gamma*(2s-361)/(362*d)` for lag `gamma` after `pre` (switches `+gamma`, repeats `-gamma`, opposite sign if after `post`), `E[s]=271`, expected bias `+gamma/(2d)=0.125` at `gamma=2` ms, `d=8` ms, alternating `0.2493`, prior pattern `0.000691`, and `2,046` enumerated schedules (`m=1..10`).
3. **Admission gate.** Withdrawn to sensitivity-only (`withdrawn()` verifies 10 synthetic outcomes including `infeasible`, `incomplete`, `veto`).
4. **Error models.** Page 2 is labeled `M1`. `M2u` (`0.66255177` s) and `M4` (`0.331275885` s) 95% budgets, `e=1.5` s `M4` bounds (`83.775%`, `0.223086` s, `-0.2552112` s), and telescoping `M2c` (`(235.203125-3.4194251-2e)/5-40.1321406 = 5.62459938` s at `e=1.5` s) match my frozen LP exactly (at `e=0` the telescoping formula is a valid `1.19` ms looser bound).
5. **Fable attribution.** `host.typ` accurately notes Fable credited distinct timer endpoints (`0.563700` ms difference), `World B`, and `D/363=129.192` ms vs `362`.
6. **`replay.py` checks.** Direct WP-0015 reference tree `64d6b584b6f458e633a1e862e0c59c9086e18664` checks added, `00-warmup` exclusion documented, and `bounds()` accepts signed `c>=-eps` across `4,472` grid cases.

## Command, changed files, limits, and handoff

Ran `python -I -B docs/research/WP-0063/replay.py` (exit 0, all assertions passed, `grid_tests=4472`) plus offline `Fraction` cross-checks and Git diff inspection. Only this addendum was added. Earlier files, `/002`, and `docs/research/WP-0063/gemini/` are untouched. `host.pdf` binary rendering (`262,857` bytes) and `hf-modeling_deepseekv2.py.txt` / `_sparse_base_impl.py` routing lines were not separately rendered or audited. No Git writes, external access, delegation, or live runs occurred. Return to `eld-coordinator` for unchanged-byte publication and remote verification.
