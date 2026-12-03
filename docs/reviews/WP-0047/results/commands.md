# Commands and results (eld-rd-reviewer, WP-0047 Stage 1a, pre-exposure)

Environment: this Claude Code CLI session (claude-opus-5-5; high requested) on Windows 11. Interpreter is `@base/python.exe` 3.12.10, always run with `-I -S -B` unless stated otherwise. The token of this CLI session was not verified, and none of these runs is a five-unit attempt. Times are 2026-11-28 UTC.

## Static and development checks (run before the freeze commit b3eb89e3)

| # | Command (symbolic) | Result |
| --- | --- | --- |
| 1 | `sha256(<private roots.json>)` | `60d57a28…06e9`, equal to `roots-commitments.json` roles.claude |
| 2 | `tools/static_intake.py --skip-large` (private scratch) | 62/62 small pins match, 3 skipped |
| 3 | `tools/static_intake.py` (full, private scratch) | 65/65 match, 8.8 s |
| 4 | Final `tools/static_intake.py --out intake/static-intake.json` (adds the registry, model-revision and OS-value sections) | 65/65 match, 8.1 s. Model revision witness: 18 metadata files, 1 revision equal to the pin. |
| 5 | D0: base interpreter with `-S` plus the standard and c01 options | flags per `intake/flags-derivation.json` |
| 6 | D1 attempt 01 `tools/dev_pth_smoke.py` | **Failed** before any child started: the script passed the `@base` directory as the executable (WinError 5). Recorded privately and kept. |
| 7 | D1 attempt 02 (fixed path) | 7/7 variants exit 0; `intake/dev-fixture-D1.json` |
| 8 | D2: base `-I -S` child with a `%SystemRoot%` PATH template | child PATH is literal; `intake/dev-fixture-D2.json` |
| 9 | Read-only `Grep` of `setuptools/{__init__,monkey,dist,discovery,_core_metadata}.py` | `import distutils.core` at `__init__.py:31` (module scope) |
| 10 | `ast.parse` of all tools | 9/9 parse |

## Checker runs (after the freeze)

| # | Candidate | Command | Result |
| --- | --- | --- | --- |
| 11 | b3eb89e3 | `tools/selftest.py --work <private>/selftest-01` | cases **32/32**, bridge **17/17**, routes **3/4**. R2 expected u02 control P and observed M (`debug_scope`, `order.call_brackets_birth`): the frozen R2 fixture was not single-cause, and the checker was correct. Route verdict M as expected. `results/selftest-01.json` |
| 12 | fcd5d1a1 (post-run R2b added) | `check.py … R2b_reused_instance_consistent/*` | distinct instances M, objects P, controls 5/5 P, route M; equal to `postrun-expected.json` (not blind) |
| 13 | — | Inspection of #11 output | **Checker defect**: `first_finding` returned the first conflict whenever any conflict existed, contrary to `plan.diagnostics` (minimum over X∪U). Fixed in 68de1534, with `fixtures/postrun-expected-2.json` frozen before the fixed code ran. |
| 14 | 68de1534 | `tools/selftest.py --work <private>/selftest-02` | cases 32/32, bridge 17/17, routes 3/4 (same frozen R2 miss), first-key regressions **4/4**. `results/selftest-02.json` |
| 15 | 68de1534 | R2b again | equal to #12 |

Per unit, the decision scope is 107 obligations in every case. F00: 107 P and the unit verdict is P. Its original-register view reports `cpu.env.closed_allowlist_31` M and `cpu.env.PATH` M, as frozen.

## Not run

- No Q0 child, stock unit, third-party import, torch, CUDA or model load.
- No author candidate inspection: none has been supplied.
- No five-unit reproduction.
- No push.
