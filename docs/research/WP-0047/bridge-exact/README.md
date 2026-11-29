# WP-0047 Stage 1a Offline Exact-Value `XB1` Bridge Contract (`wp0047-bridge-exact/1`)

- **Author / Role:** `eld-owner-probe` (`Gemini 4 Neon (XHigh)`, `xhigh` requested; backend checkpoint not independently attested).
- **Isolated Deliverable Location:** `docs/research/WP-0047/bridge-exact/`.
- **Preserved Immutable Ancestors (byte-for-byte untouched):**
  - `v1/r0`: `a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7` / `d643007c94383fbc8eed4d9e13420be1a8f1883a`
  - `r1`: `3504b161c92f824a66ea6eed3e36f3f31fb4b78e` / `5254cfae3c615078b7432cbbc935012caaf1439e`
  - `r2`: `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a` / `2dc63e2a2896ec452fef0db07819441cd09fd9d0` (exact `r2/stage1a_scorer.py` SHA-256 `e493b238077e7372e8348bab0cb98701e2ed9d8412b72f5e625382ee7b0d88eb` is reused verbatim without modification)
  - All private plans (`@speed_root/WP-0047/gemini/ready-plan*.json`) and coordinator `roots.json` unchanged; `decisive-01` absent; canonical `/001` report NOT written; zero Stage-2 execution; zero Q0/host/device/GPU/CUDA calls.

## 1. Scientific Question, Baseline, and Counterexample

**Question.** Can the Stage-1a $\to$ Stage-2 bridge evaluator $\Delta(e_1, e_2)$ (T8a Eq. (12), R-F1 / XB1) enforce **exact expected endpoint values** offline — catching wrong early, wrong late, wrong both, look-alike nonempty `GPU-*` labels, absent references, and missing+conflict combinations — without running Stage 2, without querying a host GPU, and without modifying frozen `r2` native source?

**Baseline (preserved untouched in `r2/stage1a_scorer.py`).**
Let $\mathcal{T} = \{(\text{present}, v) \mid v \in \mathcal{V}\} \cup \{(\text{absent}), (\text{unobserved})\}$ be the set of tagged values, with strict type-preserving equality $=_{\mathrm{strict}}$ (`bool != int`). For an observation bundle $E = (\text{scope}, \mathrm{verdict}_1, \mathrm{Plan}_2, \mathrm{Rev}_2, D, e_1, e_2)$ where $e_1, e_2 : \mathcal{K} \rightharpoonup \mathcal{T}$ are the early and late projections and $D \subseteq \mathcal{K}$ is the declared delta key set, the baseline evaluator `r2/stage1a_scorer.py:eval_bridge_delta_v2(..., use_default_predicates=True)` falls back to `DEFAULT_BRIDGE_DELTA_PREDICATES` whenever no explicit predicate map is passed. For $k = \texttt{CUDA\_VISIBLE\_DEVICES}$:
$$\Phi_{\mathrm{CVD}}^{(1,\mathrm{default})}(v_1) \equiv \bigl(v_1 =_{\mathrm{strict}} (\text{present}, \text{""})\bigr), \qquad \Phi_{\mathrm{CVD}}^{(2,\mathrm{default})}(v_2) \equiv \bigl(v_2 = (\text{present}, s) \land s.\text{startswith}(\text{"GPU-"}) \land |s| > 4\bigr).$$

**Counterexample (Claude's frozen `XB1b` / `PROBE_XB1b_default_predicates`, preserved untouched in `r2`).**
Let the independently expected Stage-2 value be $r_{\mathrm{CVD}}^{(2)} = (\text{present}, \text{"GPU-Y"})$ (illustrative offline tag), and let candidate observation $E$ report $e_1(\text{CVD}) = (\text{present}, \text{""})$ and $e_2(\text{CVD}) = (\text{present}, \text{"GPU-Z"})$ with $\mathrm{verdict}_1 = P$, $\mathrm{Plan}_2 = \mathrm{Rev}_2 = \text{true}$, and no `delta_predicates` embedded in $E$. Under the old permissive default:
- $\Phi_{\mathrm{CVD}}^{(1,\mathrm{default})}((\text{present}, \text{""})) = \text{true}$,
- $\Phi_{\mathrm{CVD}}^{(2,\mathrm{default})}((\text{present}, \text{"GPU-Z"})) = \text{true}$ (because `"GPU-Z"` starts with `"GPU-"` and $|s| = 5 > 4$),
- yielding **false `P`** (`conflicts = []`, `missing = []`, `joined = True`) despite `"GPU-Z" != "GPU-Y"`.

## 2. Exact-Value Offline Contract (`wp0047-bridge-exact/1`)

`bridge_exact.py` is a thin, versioned pure-stdlib offline normal entry that loads the exact frozen `../r2/stage1a_scorer.py` (verifying its SHA-256 `e493b238...` and `../r2/source-manifest.json` `24e5b6f8...`) and evaluates:
$$F_{\mathrm{exact}}(E, R) = \text{eval\_bridge\_delta\_v2}\bigl(\mathrm{strip}(E) \cup \{\text{delta\_predicates} \mapsto \mathrm{exact\_only}(R, D)\},\ \text{use\_default\_predicates}=\text{False}\bigr) \oplus \mathrm{RefChecks}(R, D)$$
under four explicit operating invariants:

1. **Separate Frozen Reference Plan $R$ (never derived from candidate evidence $E$).**
   - $\mathrm{strip}(E)$ discards any `delta_predicates` or `lease` field embedded inside candidate evidence $E$ and records `candidate_embedded_predicates_ignored = True` when present.
   - Bindings come exclusively from a separate frozen JSON file (`--reference-plan`, optionally digest-pinned with `--reference-plan-sha256`), schema `wp0047-bridge-exact-reference-plan/1`.
2. **Exact-Value-Only Predicate Rule (no generic prefix/wildcard/set substitution).**
   - For every $k \in D \cap \mathrm{dom}(R)$, both `early` and `late` MUST have `op == "exact"` with a concrete tagged value in $\{(\text{present}, v), (\text{absent})\}$:
     $$\Phi_k^{(1)}(v_1) \equiv \bigl(v_1 =_{\mathrm{strict}} r_k^{(1)}\bigr), \qquad \Phi_k^{(2)}(v_2) \equiv \bigl(v_2 =_{\mathrm{strict}} r_k^{(2)}\bigr).$$
   - Any non-exact operator (`present_prefix_nonempty`, `present_nonempty_str`, `present_nonempty_list`, `present_regex`, `in_set`, or `unobserved` target) in $R$ is rejected as `M_static_plan` (`conflict_keys += "bridge.<k>.predicate"`, reason `non_exact_predicate_forbidden_in_bridge_exact`).
3. **Closed-World Missing-Reference Guarantee.**
   - If $R$ is absent (`--reference-plan` omitted or file missing), `missing` receives `bridge.reference_plan` (`reference_plan_absent`) AND every $k \in D$ receives `bridge.<k>.predicate` (`declared_delta_predicate_unbound`) because `use_default_predicates=False`. Hence verdict $\in \{U, M\}$; **absent reference can never yield `P`**.
   - If $k \in D \setminus \mathrm{dom}(R)$, `use_default_predicates=False` emits `missing += "bridge.<k>.predicate"` (`declared_delta_predicate_unbound`) and never falls back to `DEFAULT_BRIDGE_DELTA_PREDICATES`.
4. **Joint Retention of Missing & Conflict Findings (and Original `XB2` Preservation).**
   - Because `r2_scorer.eval_bridge_delta_v2` evaluates $K_{\mathrm{all}} = \mathrm{dom}(e_1) \cup \mathrm{dom}(e_2) \cup D$ and `make_return` computes $\text{verdict} = M \text{ if } C \neq \emptyset \text{ else } U \text{ if } U_{\mathrm{miss}} \neq \emptyset \text{ else } P$ while returning both sorted sets $C$ and $U_{\mathrm{miss}}$ verbatim, any missing endpoint or missing reference co-occurring with an endpoint mismatch or undeclared drift yields `M` with **both** `conflict_keys` and `missing_keys` retained.
   - Original WP-0046 `XB2` (declared `CUDA_VISIBLE_DEVICES` unprojected on both sides + undeclared `PYTHONUTF8` mismatch) remains preserved verbatim (`M`, `conflict_keys = ["bridge.PYTHONUTF8"]`, `missing_keys = ["bridge.CUDA_VISIBLE_DEVICES"]`).

### Worked Example (`BE09` / `XB1b`) & Boundary Counterexamples
- **Worked check (`BE09_lookalike_gpu_z_vs_gpu_y`):** Given separate `reference-plan-offline.json` ($r_{\mathrm{CVD}}^{(1)} = (\text{present}, \text{""})$, $r_{\mathrm{CVD}}^{(2)} = (\text{present}, \text{"GPU-Y"})$) and observation $e_1(\text{CVD}) = (\text{present}, \text{""})$, $e_2(\text{CVD}) = (\text{present}, \text{"GPU-Z"})$: `strict_equal(present("GPU-Z"), present("GPU-Y")) == False` $\implies$ `verdict = "M"`, `conflict_keys = ["bridge.CUDA_VISIBLE_DEVICES"]`, `endpoint = "late"`, `reason = "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"`.
- **Boundary 1 (`BE11` anti-self-reference):** Candidate embeds `"lease": "GPU-Z"` and `"delta_predicates": {"CUDA_VISIBLE_DEVICES": {"early": exact(""), "late": exact("GPU-Z")}}`. $\mathrm{strip}(E)$ discards both $\implies$ still evaluated against separate `GPU-Y` plan $\implies$ `M`.
- **Boundary 2 (`BE12` anti-prefix):** Reference plan `reference-plan-invalid-prefix-fixture.json` sets `late = {"op": "present_prefix_nonempty", "prefix": "GPU-"}` $\implies$ rejected as `M_static_plan` (`bridge.CUDA_VISIBLE_DEVICES.predicate`).
- **Boundary 3 (`BE13`/`BE15` absent reference):** Missing plan file yields `U` alone (`BE13`) and `M` with both undeclared conflict and missing reference keys retained (`BE15`).
- **Preserved discrepancy (`XB1g`):** For a declared delta with no predicate in the reference plan, Gemini emits `U` (`bridge.<k>.predicate` missing) while Claude emits `M` (`undeclared_predicate` conflict). Both fail closed; preserved intact without reclassification.

## 3. Explicit Binding vs Source-Fix vs Stage-2 Proposal Classification

| Element | Classification | Stage Scope & Live Status |
| --- | --- | --- |
| `bridge-exact/bridge_exact.py` normal entry (`use_default_predicates=False`, separate `--reference-plan`, exact-only validation) | **Stage-1a Offline Source Fix** | Offline only; reuses frozen `r2/stage1a_scorer.py` (`e493b238...`) verbatim. No live code or native runtime change. |
| `CUDA_VISIBLE_DEVICES` early predicate `exact(present(""))` | **Binding (Stage-1a register)** | Already bound in Stage-1a register `cpu.env.CUDA_VISIBLE_DEVICES`. |
| `CUDA_VISIBLE_DEVICES` late predicate `exact(present("GPU-Y"))` (`reference-plan-offline.json`) and `exact(present("GPU-11111111-2222-3333-4444-555555555555"))` (`reference-plan-uuid-offline.json`) | **Constructed Offline Illustrative Exact Binding** | Pinned separately offline for finite XB1 validation only. Zero host/device/GPU queries. |
| `SETUPTOOLS_USE_DISTUTILS` early `exact(present("stdlib"))` / late `exact(absent)` (`reference-plan-offline.json`) | **Early: Binding Stage-1a Guard; Late: Constructed Offline Exact Test Binding** | Offline test binding for XB1k/XB1l exact-value coverage. |
| Binding `CUDA_VISIBLE_DEVICES` late value to an actual coordinator-leased GPU UUID (`D1`) | **Proposal for Stage 2 (`Rev_2`)** | Deferred to Stage 2; **no Stage-2 execution or GPU lease here**. |
| Freezing the single live Stage-2 value of `SETUPTOOLS_USE_DISTUTILS` (`D2`) & unifying `XB1g`/`XB2` bridge conventions (`D3`) | **Proposal for Stage 2 (`Rev_2`)** | Deferred to Stage 2; **no Stage-2 execution here**. |

## 4. Normal Offline CLI Usage (Base CPython 3.12 `-I -S -B`, Zero Q0/Stage-2 Calls)

```text
@base/python.exe -I -S -B docs/research/WP-0047/bridge-exact/build_bridge_exact_artifacts.py --verify
@base/python.exe -I -S -B docs/research/WP-0047/bridge-exact/bridge_exact.py eval-suite --cases docs/research/WP-0047/bridge-exact/bridge-exact-cases.json --reference-plan docs/research/WP-0047/bridge-exact/reference-plan-offline.json --expected docs/research/WP-0047/bridge-exact/bridge-exact-expected.json
@base/python.exe -I -S -B docs/research/WP-0047/bridge-exact/bridge_exact.py verify-regression-default-false-p --wp46-cases docs/reviews/WP-0046/final/challenges/final-cases.json --wp46-expected docs/reviews/WP-0046/final/expectations/final-expected.json
```
