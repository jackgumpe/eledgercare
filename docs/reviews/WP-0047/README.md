# WP-0047 Stage 1a — eld-rd-reviewer independent review, fixtures and reproduction plan

These files were written by eld-rd-reviewer (claude-opus-5-5; high requested) from base `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`. I froze them before seeing the observer author's WP-0047 work and before any Q0 launch. I have not started any Q0 child, imported third-party code, used torch or the GPU, or run inference.

| Path | Content |
| --- | --- |
| [preflight.md](preflight.md) | Research-style preflight. Claims C1–C7 cover the startup closure, the incompatibility of the original 31-key profile, and the guard key decision (ALLOW for Stage 1a under conditions K1–K7). |
| [plan.md](plan.md) | Frozen review and reproduction plan: five cold units, required raw witnesses, the decision rule and what is shared or independent. |
| `intake/` | Read-only Q0 static intake (65/65 pins match) and inert non-Q0 development fixtures D0–D2. D0–D2 are outside the five-unit count. |
| `expectations/profile.json` | Expected profile generated from Stage-0 sources (`tools/profile.py`): all 105 Π₁ₐ rows classified, plus 5 declared amendments. |
| `expectations/units.json` | Frozen per-unit expected records: u01/u02 P, c01 M, c02 U, c03 M, with exact conflict and missing atom sets. |
| `fixtures/` | 32 synthetic observation cases, 4 route sets and 17 bridge (XB1) truth cases. The answers were hand-frozen (`tools/expected_spec.py`, `bridge-expected.json`) before any checker run. |
| `tools/` | Stdlib-only normal-entry tools: `check.py` (scorer), `bridge.py`, `selftest.py`, `static_intake.py`, `roots.py`, `make_fixtures.py`, `dev_pth_smoke.py`. |
| `results/` | Checker self-test results. They are committed after the freeze commit. |
| `prerun/review.md` | Pre-run review of candidate d643007c: NOT ADMITTED (B1, R1, R2–R5). |
| `live/results.md` | Independent results of the reviewer route (frozen before comparison): frozen verdicts M on all units through A5 PATHEXT session drift; normalized analysis and commitments. |
| `prerun/final-admission.md` | Final gate for r2 (`2dc63e2a`, source `fb7d5a4f`): READY. Includes the exact-bridge appendix (`64bc9894`) verdict, plans and evidence (`prerun/gate/`). |

Public files hold only symbolic roots (`@base`, `@venv`, …), digests and normalized facts. The roots manifest, host paths, raw transcripts and any HMAC keys stay in private scratch.

Normal entries (`python -I -S -B`):

```
tools/static_intake.py --manifest <private roots.json> --out intake/static-intake.json
tools/profile.py --out expectations/profile.json
tools/make_fixtures.py --profile expectations/profile.json --intake intake/static-intake.json --out fixtures/cases
tools/expected_spec.py
tools/selftest.py --work <new private dir> --out results/selftest.json
tools/check.py --profile expectations/profile.json --controls expectations/units.json --obs <unit.json>... --out <file>
tools/bridge.py --cases fixtures/bridge-cases.json --out <file>
```
