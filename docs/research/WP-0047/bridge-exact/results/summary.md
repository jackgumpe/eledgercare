# WP-0047 Offline Exact-Value `XB1` Bridge Post-Freeze Results Summary

- **Author / Role:** `eld-owner-probe` (`Gemini 4 Neon (XHigh)`, `xhigh` requested; backend checkpoint not independently attested).
- **Source & Expectations Freeze Commit:** `bab0e6a502d501abfa6618017dbc39db3e3e16e2` (`docs/research/WP-0047/bridge-exact/`, 9 files; `source-manifest.json` SHA-256 `3191ea69187ee39a55ca0f2430941d4aef3e8f6a8735edfebd3aa6877a1401d3`).
- **Reused Frozen `r2` Scorer:** `docs/research/WP-0047/r2/stage1a_scorer.py` at `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a` (SHA-256 `e493b238077e7372e8348bab0cb98701e2ed9d8412b72f5e625382ee7b0d88eb`, verified byte-identical).
- **Execution Bounds:** Pure stdlib CPython 3.12 `-I -S -B`, offline only, 0 Q0 child launches, 0 host/device/GPU/CUDA calls, 0 Stage-2 executions, 0 retries, canonical `/001` NOT written, `decisive-01` absent, nothing pushed.

## Executed Checks & Counts

| Check | Artifact | Result |
| --- | --- | --- |
| `build_bridge_exact_artifacts.py --verify` (repo & standalone git-archive export) | — | Exit `0` (6/6 deterministic artifacts + manifest verified, 27 cases) |
| `bridge_exact.py eval-suite` on frozen `bridge-exact-cases.json` vs `bridge-exact-expected.json` (repo & export) | [bridge-exact-results.json](bridge-exact-results.json) | **27/27 exact full-record matches** (0 mismatches, repo/export byte-identical; verdicts: `P=3, M=15, U=8, deferred=1`) |
| `bridge_exact.py eval-one` CLI spot checks (export) | — | `BE01` with pinned `reference-plan-offline.json`: exit `0` (`P`); `BE09` look-alike `GPU-Z` vs `GPU-Y`: exit `1` (`M`); `BE01` with absent plan: exit `1` (`U`) |
| `bridge_exact.py eval-claude-challenge` on Claude's 17 `bridge-cases.json` against separate `reference-plan-offline.json` (candidate `lease`/predicates stripped) | [claude-challenge-results.json](claude-challenge-results.json) | **16/17 full verdict + normalized-key agreement** (sole preserved diff: `XB1g_delta_without_predicates`, `U` vs `M`, both fail-closed). **`XB1b` (`GPU-Y` vs `GPU-Z`): `M` (`bridge.CUDA_VISIBLE_DEVICES`)** vs preserved `r2` default false `P`. |
| `bridge_exact.py verify-regression-default-false-p` against untouched `r2` + WP-0046 `final-cases.json` | [regression-preservation.json](regression-preservation.json) | Exit `0`: old permissive default false `P` on `XB1b` preserved (`P`), `bridge-exact` rejects `XB1b` (`M`), original WP-0046 `XB1`–`XB4` preserved (`3/4`, `XB2` `M` with `missing_keys=["bridge.CUDA_VISIBLE_DEVICES"]`). |

## Category Coverage Across the 27 Frozen Cases (`27/27` Matched)

- **Bounded true acceptable change (`3`):** `BE01` (`"" -> "GPU-Y"`), `BE02` (`"" -> "GPU-11111111-..."` on separate UUID plan), `BE03` (`SETUPTOOLS_USE_DISTUTILS` `"stdlib" -> absent`) -> all `P`.
- **Wrong early / late / both (`5`):** `BE04` (wrong early `GPU-X`), `BE05` (wrong late `"0"`), `BE06` (declared-but-unchanged `"" -> ""`), `BE07` (wrong BOTH `GPU-X -> GPU-Z`, emitting both early and late endpoint violations), `BE08` (wrong early guard `absent`) -> all `M`.
- **Look-alike nonempty `GPU-*` labels & anti-smuggling / anti-prefix (`4`):** `BE09` (`GPU-Z` vs `GPU-Y`), `BE10` (`GPU-99999999-...` vs `GPU-11111111-...`), `BE11` (candidate-embedded `delta_predicates` + `lease` ignored), `BE12` (`present_prefix_nonempty("GPU-")` in reference plan rejected as `M_static_plan`) -> all `M`.
- **Absent reference (`2`):** `BE13` (absent plan file), `BE14` (declared key `PATH` absent from plan, no default fallback) -> all `U`.
- **Missing endpoints (`4`):** `BE16` (missing late), `BE17` (missing early), `BE18` (missing BOTH early and late on declared delta), `BE19` (`stage2` receipt omitted) -> all `U`.
- **Missing with conflict retained together (`3`):** `BE15` (absent reference plan + undeclared `PYTHONUTF8` drift), `BE20` (wrong early `GPU-X` + missing late), `BE21` (missing early + wrong look-alike `GPU-Z` late) -> all `M` with both `conflict_keys` and `missing_keys` retained.
- **Original no-regression controls (`6`):** `BE22` (undeclared `PYTHONUTF8` with valid `CUDA_VISIBLE_DEVICES` -> `M`), `BE23` (original WP-0046 `XB2` unprojected declared delta + undeclared conflict -> `M` retaining missing), `BE24` (`XB3` one-sided key -> `U`), `BE25` (`XB4` `Rev_2=False` -> `M`), `BE26` (`XB1j` preflight `U` -> `U`), `BE27` (`XB1h` `scope="1a"` -> `deferred`).
