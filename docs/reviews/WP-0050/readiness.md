# WP-0050 Pre-Execution Readiness Review

- **Reviewer / Custodian:** `eld-rd-reviewer` (independent non-author; Gemini 4 Neon, extra-high effort requested; local Antigravity CLI session `60f9463a-2a09-4ba6-8408-5d683b4e1924`)
- **Branch / Worktree:** `review/wp-0050-located-fields` (`w050-review`)
- **Base Commit:** `597c007f9d54a3dbd41a45d6426b8838542a39fa`
- **Packet Reservation:** `ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0`
- **Frozen Reviewer First Source & Custody Commit:** `5e9272788d20163b94c542e9ededb5c71be5ade3` (tree `33cd661b1a031ba1c9802ba39bb1cd6715de6c45`, opaque cohort freeze SHA-256 `67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f`)
- **Reviewed Author Candidate Commit:** `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` (`docs/research/WP-0050` tree `64f03f4f219524352b3779336a6fc75a9350bbe4`; pinned read-only `docs/research/WP-0049` tree `03fbf11e38ef471aac60760420768cee4a45ba40`; author session `e991ccff-3cc2-4a30-ad1c-a35f5dc12365` / `claude-opus-5-5`)
- **Reviewed Coordinator Release Commit:** `e361bcf014361a9c968ea51cd58ba90bb00176e1` (`docs/coordination/WP-0050`, WP-0049 supervisor blob `5684e4c067c7f810eb671180e3695ed4c16fd2bf`, plus delivered coordinator helper scripts `plan50.py`, `lease_broker.py` and proposed plans `plans-qualification-01.json`, `candidate-plans-qualification-01.json`)
- **Execution Mode & Bounds:** Offline CPU only (`CUDA_VISIBLE_DEVICES=-1`); zero GPU or model calls; no canonical `/002` report; no access to or permission to view fresh predictions; zero fresh images, truth literals, coordinates, seeds, or page-to-family mappings in provider context or Git.
- **Safe CPU Evidence:** [verify_readiness_cpu.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/verify_readiness_cpu.py) -> [readiness-cpu-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/readiness-cpu-checks.json) (audited against `sealed/truth.json`: 194 protected literals checked across 283 non-hash leaves, `0` leaks).

---

## 1. Readiness Disposition & Qualified Phases

| Phase | Scope & Budget | Disposition | Controlling Conditions |
| :--- | :--- | :--- | :--- |
| **Phase 1: `qualification` (`qualification-01`)** | Exposed dev page `T1-p0` (warm-up `T2-p0`), 1 cold load, 9 passes, `2,250 s` wall cap, `resume = null` | **QUALIFIED / CLEARED** on exact candidate `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` | Clean non-resumed launch under coordinator outer supervisor `e361bcf014361a9c968ea51cd58ba90bb00176e1`, exact plan `acf2aca71612f07836574498e2b3beb7f6688cd850558d1aec490d15e0507fe2`, ordinary-user limited scheduled task, and fresh sole GPU lease. |
| **Phase 2: `primary` (6 units)** | 6 blind sealed pages, 9 passes/unit (54 passes), `2,250 s`/unit | **HELD** (pre-specified release gate in Section 9) | Requires `qualification-01` exact native + committed-state parity pass at both checkpoints (Section 9.1). Narrow bug **`D1`** (`runner.py:156` crash on `--resume-of`) blocks any resumed unit on `6ad9c0d1...` until patched or avoided; parity gate for blind pages must use `audit_traces.py` + `wp50_scorer.py` (`D5`), not `runner.unit_gates.D0` or `located.parity`. |
| **Phase 3: `recheck` (1 unit)** | 1 frozen priority-chosen page, 9 passes, `2,250 s` wall cap (72/84 cumulative cap) | **HELD** (post-primary freeze gate in Section 9.3) | Requires globally frozen primary raw outputs + reviewer `wp50_scorer.select_recheck_page` opaque choice; coordinator `recheck-choice.json` must include `"page_id"` matching reviewer's `selected_page_id` (`D7`). |

**Why `D1..D7` do not block clean `qualification-01`:**
- **`D1`** (`runner.py:156` `AttributeError` when `resume_of` is set on a non-recheck phase) is unreachable when `resume = null` (as pinned in `candidate-plans-qualification-01.json`). Clean `qualification-01` cannot execute that branch.
- **`D2a`, `D2b`, `D3`, `D4`, `D5b`** are defects/divergences in author offline analysis ([located.py](file:///C:/Users/jackg/eLedgerCare-Speed/WP-0050/review/inputs/native-candidate/docs/research/WP-0050/located.py)), which is never imported or invoked during GPU execution (`runner.py launch`/`run`) and does not govern authoritative scoring or recheck selection ([wp50_scorer.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/wp50_scorer.py)).
- **`D5a`, `D5c`, `D7`** govern blind-page parity evaluation and recheck-choice ingestion after `qualification-01`.

---

## 2. Read-Only Source Preflight, Delivery Integrity & Isolated CPU Controls

All checks were executed offline (`CUDA_VISIBLE_DEVICES=-1`) under the read-only Q0 virtual environment (`C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe -B -s`). Every author candidate call ran in an isolated Python subprocess rooted at `w050-native` so author `docs/research/WP-0049/scorer.py` and reviewer `docs/reviews/WP-0049/scorer.py` never shared `sys.modules`.

### 2.1 Git Blobs & Candidate Checkout Preflight
- **Author delivery (`review/inputs/native-candidate`):** `6/6` files match `git show 6ad9c0d1eba8a40d7b0951054eb52c4eba640068:<path>` byte-for-byte.
- **Coordinator delivery (`review/inputs/coordinator-release`):** `20/20` tracked files match `git show e361bcf014361a9c968ea51cd58ba90bb00176e1:<path>` byte-for-byte.
- **Candidate native checkout (`w050-native`):** Clean working tree (`git status --porcelain == ""`), exact `HEAD == 6ad9c0d1eba8a40d7b0951054eb52c4eba640068`, `HEAD:docs/research/WP-0050 == 64f03f4f219524352b3779336a6fc75a9350bbe4`, immutable `HEAD:docs/research/WP-0049 == 03fbf11e38ef471aac60760420768cee4a45ba40` (zero copies of WP-0049 source; direct read-only import via `w50.wp49()`), and byte-identical to delivered `native-candidate`.
- **Supervisor provenance:** `e361bcf0...:docs/coordination/WP-0050/supervise.py` dynamically loads `docs/coordination/WP-0049/supervise.py` (exact Git blob `5684e4c067c7f810eb671180e3695ed4c16fd2bf`, matching `frozen-runtime.json`) and rebinds `PRIVATE` and `HERE` to `WP-0050` before calling `supervisor.run(path)`.

### 2.2 Executed Offline CPU Suites

| Suite / Command | Working Dir | Exit | Observed Result |
| :--- | :--- | :---: | :--- |
| Author unit tests (`unittest discover -s docs/research/WP-0050/tests -v`) | `w050-native` | `0` | `Ran 16 tests in 0.866s — OK` |
| Author negative controls (`docs/research/WP-0050/located.py selftest`) | `w050-native` | `0` | `13/13` constructed controls passed |
| Author plan verifier (`runner.py verify --plan .../candidate-plans-qualification-01.json`) | `w050-native` | `0` | `ok: true`, `plan_digest: acf2aca71612f07836574498e2b3beb7f6688cd850558d1aec490d15e0507fe2`, `ledger_used: 0` |
| Frozen reviewer controls (`unittest discover -s docs/reviews/WP-0050 -p "test_*.py" -v`) | `w050-review` | `0` | `Ran 14 tests in 0.894s — OK` |
| Independent readiness script (`docs/reviews/WP-0050/verify_readiness_cpu.py`) | `w050-review` | `0` | All integrity, exposed-dev, oracle, discrepancy, edge, and zero-leak checks recorded in `readiness-cpu-checks.json` |

---

## 3. Rule-by-Rule Verification of Execution Harness, Plan & Supervisor

### 3.1 Proposed CLI Recipe, `argv` & Process Environment
1. **Outer launch chain (`lease_broker.py` -> `ordinary.ps1` -> `WP-0050/supervise.py` -> `runner.py launch` -> `runner.py run`):**
   - `ordinary.ps1` registers an interactive limited-token (`-RunLevel Limited`) scheduled task executing `pythonw.exe -I -S -B supervise.py <planPath>`, with `ExecutionTimeLimit = seconds + 100` (`2,350 s` for `qualification-01`, bounded by `<= 14,500 s`), and always unregisters the task in `finally`.
   - `plans-qualification-01.json` pins `cwd = ...\w050-native`, `candidate = 6ad9c0d1eba8a40d7b0951054eb52c4eba640068`, and `argv = [<Q0 venv python.exe>, "-B", "-s", "...\\runner.py", "launch", "--plan", "...\\candidate-plans\\qualification-01.json"]`.
   - `runner.py launch` (`runner.py:347-354`) builds `env = gate.child_env(out)` (which sets `CUDA_VISIBLE_DEVICES = GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d`, `HF_HUB_OFFLINE = "1"`, `TRANSFORMERS_OFFLINE = "1"`, `PYTHONNOUSERSITE = "1"`, `PYTHONDONTWRITEBYTECODE = "1"`, `HF_MODULES_CACHE` read-only) and spawns `[<Q0 venv python.exe>, "-B", "...\\runner.py", "run", "--plan", "<out>\\plan.json"]`.
2. **Verified subtle environment checks (no failure, documented for transparency):**
   - `gate.child_env(out)` redirects `USERPROFILE` to `<out>/home`, shifting `w50.PRIVATE_ROOT` inside the `run` child. Verified safe because `run()` reads only absolute paths from `plan.json` (`outdir`, `unit.input_dir`, `warmup.input_dir`, `checkpoints.fitted.path`) and hardcoded `w50.Q0`/`w50.FITTED`, and calls `verify_plan(plan, at_head=True)` with `fresh=False` (so `ledger()` is not called inside `run()`).
   - `runner.py:348` omits `-s` on the `run` child `argv`, which is compensated by `PYTHONNOUSERSITE = "1"` inside `gate.child_env(out)`.
   - On inner timeout (`runner.py:360`), `proc.kill()` terminates the venv launcher PID only; termination of the grandchild base Python interpreter relies on the Windows Job Object managed by outer `WP-0049/supervise.py` (blob `5684e4c0...`).
   - Verified `Path(sys.executable).resolve() == w50.VENV_PYTHON.resolve()` passes `runner.env_ok`.

### 3.2 Plan Schema, Unit Counterbalancing, SHA Guards & Operating Paths
- **Plan schema & unit layout (`wp50-plan/1`):** 1 page per unit, 1 cold model load, 1 excluded warm-up (`T2-p0`, `theta0`, `stock`, `warm=False`, `label="warmup"`), followed by 8 measured arms (`theta0` & `fitted` × `stock`, `observe`, `duplicate`, `repeat`) = `9` passes/unit.
- **Outcome-independent counterbalancing (`w50.rotation(i)`):** Deterministic Williams 4×4 rotation (`((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))`) alternates starting checkpoint (`theta0` first at even index `i`) and balances arm position and ordered adjacent pairs across units independent of any model return. For `qualification-01` (`index=0`), schedule positions `0..7` are `theta0: stock, observe, repeat, duplicate` followed by `fitted: duplicate, repeat, observe, stock`.
- **SHA guards verified offline:**
  - `9/9` file pins in `plans-qualification-01.json` match on-disk SHA-256 (`qualification-01.json` plan, `sidecar-0008.safetensors`, `runner.py`, `controls.py`, `located.py`, `w50.py`, `T1-p0.png`, `train/pages.json`, `T2-p0.png`).
  - Fitted sidecar `sidecar-0008.safetensors`: exact size `8,356,120 B`, SHA-256 `e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d`.
  - Base model inventory (`Unlimited_OCR_2_04809669`, commit `0480966938291445591f69f08a13b041c073a96a`): all 18 object sizes and all 16 non-weight SHA-256s verified against `input-fingerprints.json`; full `.safetensors` pre-load and post-measurement SHA-256 hashing is enforced inside `Worker.preflight(weights=True)` / `Worker.verify_weights_after()`.
  - Exposed dev `T1-p0` anchor `expect.theta0_stock_token_ids_sha256` matches WP-0049 `qualify-depth-01` `stock`/`T1-p0` exactly (`5c366e2313d8d9b1c7e6a1e0cfe0168d4fc711d6c5d6840d467d517ce9e302e5`).
  - `runner.verify_plan(at_head=True)` enforces clean `HEAD` commit, `docs/research/WP-0050` tree, and `docs/research/WP-0049` tree before `launch` and before `run`.
- **Original / adapter / `field-v1` / 1,536-cap paths & untouched `stock` latency:**
  - `runner.operating()` imports `PROMPT`, `MAX_NEW_TOKENS = 1536`, `NGRAM_WINDOW = 128`, `Q0_KWARGS` (`base_size=1024`, `image_size=640`, `crop_mode=False`, `temperature=0.0`, `no_repeat_ngram_size=35`, `dash_topm=16`, `page_count_guard=True`), and `depth.MAX_SELECTED = 96` directly from pinned WP-0049 and rejects any mismatch against `plan["operating"]` or `expected_cap = 1536`.
  - In pinned `WP-0049/native.py:375-417`: `theta0-stock::stock` runs with `probe = None, ctrl = None` (zero Python hooks on `lm_head` or layer 11; untouched ordinary native `model.infer`); `fitted::stock` installs `Head(base, A, B, capture=False)` only (`ctrl = None`); `observe`, `duplicate`, and `repeat` install capturing `Head` + `FinalBlockController(selector="field-v1")` and uninstall both in `finally`.
  - `wall_s` is CUDA-synchronized around `model.infer`, excluding PNG read (`image_open_s`), `cold_load_s`, and excluded `T2-p0` warm-up; controller overhead is additionally timed in `depth.bookkeeping_s`.

### 3.3 Resource Ceilings, Increments & Returns
- **Packet ceilings:** `84` charged starts and `14,400 s` (`4 h`) outer wall time, independently checked by both coordinator `admission.account` (`admission.py:55`) and author `runner.ledger` (`runner.py:203`). Planned study uses `9` (qualification) + `54` (6 primary) + `9` (recheck) = `72 <= 84` passes (`12`-pass reserve).
- **Per-unit ceilings:** `passes = 1 + len(schedule) = 9`, `wall_s = 900 + 150 * passes = 2,250 s`.
- **Device & disk floors:** Allocator cap `10 GiB <= 12 GiB` (`w50.LIMITS`, enforced via `torch.cuda.set_per_process_memory_fraction` and post-call `peak_reserved_bytes <= 10 GiB`); free VRAM launch floor `12,288 MiB` in `admission.snapshot` (`admission.py:30`, stricter than `w50.py` `11 GiB` inner floor; `initial-census.json` recorded `14,056 MiB`); free VRAM during decode `>= 2 GiB` (`native.Worker.bump`); scratch disk `>= 3 GiB` initial (`admission.py:58`), `>= 2 GiB` during (`supervise.py`).
- **GPU census & returns:** `admission.snapshot` verifies GPU UUID, driver `621.01`, and SHA-256-matched desktop graphics inventory (`desktop-inventory.json`), rejecting any unclassified compute process. `lease_broker.harvest` commits an immutable return receipt per lease, conservatively charging full planned passes (`9`) on any failed launched unit, and redacting raw OCR strings via WP-0049 `freeze_predictions.py`.
- **Resumed-unit aggregation caveat:** `lease_broker.py:80` invokes `audit_traces.py` only when `finished == q['passes'] == 9`, and `measurements.py:17` reads one return JSON per unit. If any primary unit ever requires `--resume-of` (after fixing `D1`), merged cross-unit parity (`audit_traces` + `wp50_scorer`) and cost/row aggregation must be explicitly verified across the parent + resume streams.

---

## 4. Real Native `<BLOCK>` Parsing Qualification (Source + Exposed WP-0049 Dev)

The unmodified WP-0049 `Worker.call` emits raw native `<PAGE><BLOCK>type[x0, y0, x1, y1]<FORK>body` streams (including HTML `<table>` blocks on tabular regions). Real parsing was qualified on the two exposed WP-0049 development runs (`T1-p0`, `T3-p0`) without touching or inspecting any fresh WP-0050 output:

| Exposed Dev Stream | Non-empty Rows | Valid Boxes in `0..999` (Rev / Auth) | Invalid / Absent Boxes (Rev) | HTML Tables (Rev / Auth) | `v1_1` Wrapper Identity | Posted Fields (`v1_1` / Author `v2`) | Posted-Value Hash Equal | `audit_traces` (`T1-p0` / `T3-p0`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `qualify-depth-01` (`theta0`) | `10 / 10` | `79 / 79` | `0 / 0` | `10 / 10` | `10 / 10` | `20 / 20` | `true` | `pass / pass` |
| `qualify-fitted-depth-01` (`fitted`) | `9 / 9` | `100 / 100` | `0 / 0` | `2 / 2` | `9 / 9` | `18 / 18` | `true` | `pass / pass` |

Every native block box observed on exposed dev outputs lay cleanly inside `0..999` integers, with 100% element-count and table-count agreement between reviewer `wp50_scorer.parse_emitted_blocks` and author `located.elements`, and 100% wrapper-identity equivalence between `wp50_scorer.extract_fields_v1_1_with_provenance` and frozen WP-0049 `scorer_v1_1`. Zero fresh pages were selected or adjusted from these outcomes.

---

## 5. Redacted Offline Verification of Frozen Independent Oracle (`5e927278...`)

Re-running frozen [oracle_verifier.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/oracle_verifier.py) (`a7419c2a...`) offline against `%USERPROFILE%\eLedgerCare-Speed\WP-0050\sealed\input` and private truth/proofs (emitting only redacted booleans, counts, and hashes):

- **Cryptographic commitment checks (all `true`):**
  - `opaque_freeze_sha256` == `67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f` (matches `sealed-commitments.json`).
  - `sealed/input/pages.json` SHA-256 == `8c266152844ac93c9d2fe304aafb70d888c01b5a9a1243b808cf1c3471df51a4` (matches `first-freezes.json`).
  - `sealed/truth.json` SHA-256 == `4f0abab174270b068396c333d7b753837bb54a6c46f3b2322c7af60b26198955` (matches `first-freezes.json`).
  - Canonical compact `verify_cohort` output SHA-256 == `c0bb7bfc973a9339010863205661e9fdff13d384d490534cbdce4d7ec4f3bbaa` (matches coordinator `mark-verification.json` bit-for-bit).
  - Intrinsic single-image check (`bg_dir=None, proofs_path=None`) also passed (`oracle_intrinsic_passed: true`).
- **Author `located.check_truth` compatibility (isolated redacted subprocess):**
  - `check_truth(truth, images=None)`: **`structural_ok = true`**, `0` schema errors across all 6 pages.
  - `check_truth(truth, images=sealed/input)`: **`heuristic_raster_ok = false`** (`clipped_component`, `undeclared_ink_component` on 6/6 pages). **Expected & non-authoritative:** `located.raster_check` (`located.py:105-159`) applies a single-image threshold `lum < 160` with `line_px = 2`, which cannot distinguish 3–4 px decorative card borders, shading frames, and header rules from printed glyphs (matching `comparisons.md:7`, which excludes decorative elements from the text inventory). Differential `I_final - I_bg` verification in `oracle_verifier.py` is exact and authoritative.

### 5.1 Exact Image-Grounding Coverage vs. Unproved Assumptions
- **Proved by raster verification (`oracle_verifier.py`):**
  1. `227 / 227` declared visible printed-text items across 6 pages (`12` labels, `12` values, `70` distractors, `133` content; `2` families per stratum across 3 strata) match their independently isolated render RGB crop SHA-256 and differential ink mask SHA-256 (`I_final != I_bg`), with exact bounding-box tightness (`0 px` slack) and `0 px` exterior glyph bleed.
  2. `0` pairwise overlapping declared boxes (`min_pairwise_box_gap_px = 16 px`) and `0` undeclared text-ink pixels (`sum((I_final != I_bg) & ~union(B_i)) == 0`).
  3. All 6 blind PNGs are 8-bit RGB with `0` text/metadata chunks, min target WCAG contrast `17.399`, min all-item WCAG contrast `15.547`, min target height at 1,024 px scale `12.463 px`, `0` distractor-to-target literal collisions, and 6 fonts disjoint from WP-0049 train/val.
- **Explicitly unproved / outside oracle proof:**
  1. **Decorative non-text chrome:** Rules, borders, and filled panels rendered into `I_bg` are outside the frozen declared text inventory and have no implied OCR completeness metric (`comparisons.md:7`).
  2. **Model coordinate-frame convention on non-square pages:** Both primary scorings assume Baidu's native `draw_bounding_boxes` stretch mapping `x = u * W / 999`, `y = v * H / 999` (`S = 999`). Whether the unmodified checkpoint emits stretched `0..999` or letterboxed `1024 x 1024` coordinates across non-square synthetic aspect ratios is an **empirical runtime property**, not provable offline. Author `located.py` reports a separate `letterbox` sensitivity check (never mixed with `native-draw`), while frozen `wp50_scorer.py` keeps primary `S = 999` fixed and exposes box-alignment fractions transparently.
  3. **External validity & human ground truth:** Zero real camera/scanner captures, zero customer documents, and zero independent human double-keying exist in WP-0050; results apply strictly to these `m = 6` synthetic designs (`N = 12` target fields).

---

## 6. Geometry-Induced Artificial `"Corrected Literal"` Credit & Observable Conditions

### 6.1 Can Geometry Alone Fabricate `"Corrected Literal"` Credit?
**Yes — reproduced on author `located.py` via two distinct mechanisms (`D2a`, `D2b`), and bounded on reviewer `wp50_scorer.py`:**

1. **`D2a` — 2D Vertical HTML Table Flattening (`located.py:235, 288-292, 543-546`):**
   - `located.elements()` flattens HTML `<table>` cells row-major into `units`, and `anchored()` takes `units[j+1]` after a bare label.
   - *Smallest distinguishing case (`readiness-cpu-checks.json:D2a`):* Control emits a 100%-correct 2-column vertical header table `<table><tr><td>Reference</td><td>Amount</td></tr><tr><td>0417</td><td>$88.50</td></tr></table>` covering both fields; treatment emits separate `<BLOCK>text` cells with the exact same literals.
   - *Outcome:* Author `located.py` extracts `"Amount"` as `Reference`'s reading (`cls = "wrong"`, `unique = True`) and awards **`corrected_misread_unique = True`** (which would also trigger Priority 1 recheck!) even though no glyph was misread. Reviewer `wp50_scorer.py` classifies the table block as `merged_multi_item` (`E2E = C_UNION`) and sets **`corrected_misread_same_location = False`**.
2. **`D2b` — One-Sided Coverage With Zero Emitted-Box Precision Floor (`located.py:262, 316, 323`):**
   - `located.py` defines box membership solely by target coverage `o(i, e) = |b_i ∩ m_e| / |b_i| >= 0.5` with no emitted-box precision floor and no sub-0.5 multi-item contamination guard.
   - *Smallest distinguishing case (`readiness-cpu-checks.json:D2b`):* Control emits wide drifted box `[260, 150, 665, 180]` containing distractor `D2`'s string `"7731"` (`Cov_T(V1) = 1.00`, `Prec_E(V1) = 0.247 < 0.25`, `Cov_T(D2) = 0.45 < 0.50`); treatment emits tight box `[260, 150, 360, 180]` with `"0417"`.
   - *Outcome:* Author `located.py` treats the drifted box as `members = {V1}` (`isolated`, `cls = "wrong"`) and awards **`corrected_misread_unique = True`** purely from a boundary/ownership shift. Reviewer `wp50_scorer.py` rejects it as `merged_multi_item` (`Cov_T(D2) = 0.45 >= 0.35`, `Prec_E < 0.25`) with **`corrected_misread_same_location = False`**.
3. **Additional author relaxation (`located.py:543-546`):** `pair_events` checks `c["unique"] and t["unique"]` (absence of `repeated_location`), NOT `kind == "isolated"`, allowing `anchored_merged -> isolated` transitions to receive `corrected_misread_unique`.
4. **Honest residual boundary on frozen reviewer `wp50_scorer.py`:** If a model emits a tight single-cell box localized strictly over `t_val` (`IoU >= 0.30` or `Cov_T >= 0.60 & Prec_E >= 0.25`, zero other item with `Cov_T >= 0.35`) whose text happens to be another item's literal (or reflects a sub-threshold `< 0.35` partial neighbor graze), `wp50_scorer.py` classifies `L_WRONG -> L_EXACT`. At scoring time, keeping frozen primary rules unchanged while privately inspecting whether any observed `L_WRONG` literal matches another truth item (`other_item` vs glyph edit) or exhibits sub-threshold overlap (`0 < Cov_T(other) < 0.35`) guards interpretation transparently.

### 6.2 Observable Conditions for Both Analysis Methods (Preserved Prospectively)

Methodological differences between the independent reviewer scorer (`wp50_scorer.py`, governing for independent disposition and recheck selection) and author analysis (`located.py`, preserved prospectively without post-hoc retuning) are fixed prior to viewing any fresh prediction:

| Construct | Reviewer (`wp50_scorer.py`, frozen `5e927278...`) | Author (`located.py`, frozen `6ad9c0d1...`) | Preserved Prospective Difference |
| :--- | :--- | :--- | :--- |
| **End-to-end blind extractor** | Frozen WP-0049 `scorer_v1_1` (`extract_fields_v1_1_with_provenance`), tracing `Sighting.target_key` directly (never value equality). | Frozen WP-0049 author `scorer.bind` (`v2`) + post-hoc `evidence_block()` re-match over `scorer.parse_blocks()`. | **`D6`** stacked KPI card divergence (`v2` `_right_or_below` jumps horizontally across gutter to adjacent card `distractor`, whereas `v1_1` binds cleanly below); **`D4`** `<BBOX>`/`<|det|>` blocks parsed in `located.elements` but missed by `scorer.parse_blocks()`. |
| **Observable condition: Wrong-owner provenance** | Posted `v1_1` binding whose chosen native evidence block (non-null box) maps via `classify_provenance_region` to any of: `wrong_owner_own_label_cell`, `wrong_owner_other_target_field`, `wrong_owner_distractor`, `wrong_owner_content`, or `wrong_owner_union_excludes_target` — **even when extracted literal == truth** (`X_WRONG_OWNER_SAME_LITERAL`). | Posted `v2` binding whose `evidence_block` maps via `cover >= 0.5` (`region_class`) to `wrong_owner` (other target value only), `distractor`, `label_only`, or `content_only` (`strict = False` even when `code == "C"`). | Reviewer separates `union_multi_item_includes_target` (`C_UNION`, non-single-cell) from `single_marked_target_cell` (`C_CELL`); author **`D4`** labels `own_value + own_label + content` unions as `own_value` (`strict = True`). Author **`D3`** `select_recheck` P2 checks `region == "wrong_owner"` only, omitting `distractor`. |
| **Observable condition: Confirmed wrong-to-right same-field literal** | `corrected_misread_same_location = True` iff BOTH arms satisfy `clean_native_stop`, BOTH arms have a unique single-cell box match on `t_val` (`|E_elig(t_val)| == 1`, `E_merge == E_tie == ∅`, `IoU >= 0.30` or `Cov_T >= 0.60 & Prec_E >= 0.25`, `|T_hit(e)| == 1` with `tau_hit = 0.35`, no tie within `0.05` IoU), comparator is `L_WRONG` (non-empty wrong string), and treatment is `L_EXACT`. | `corrected_misread_unique = True` iff BOTH arms have `termination == "stop"`, comparator `cls == "wrong"`, treatment `cls == "exact"`, and `"repeated_location"` absent on both. | Reviewer requires isolated single-cell match + emitted precision floor + `0.35` neighbor contamination guard; author allows `anchored_merged -> isolated`, omits precision floor (**`D2b`**), and flattens 2D tables (**`D2a`**). |
| **Repeated identical-box readings** | `|E_elig(t_val)| > 1` -> `ambiguous_spatial_tie` (`is_unique_cell_observation = False`, never `L_EXACT`). | Identical reading across duplicates -> `cls = "exact"` with flag `"repeated_location"` (`unique = False`); differing readings -> `cls = "ambiguous"`. | Reviewer never credits duplicated same-box emissions in `L_EXACT`; author credits `located_exact` while excluding them from `corrected_misread_unique`. |
| **Coordinate convention** | Primary `S = 999` (`draw_bounding_boxes`) fixed; exact quantization boundary audited. | Primary `native-draw` (`S = 999`) plus separate `letterbox` (`ImageOps.pad 1024`) sensitivity output (never mixed). | Separate `letterbox` sensitivity is useful diagnostic evidence if systematic aspect-ratio shift is observed on fresh pages. |

---

## 7. Comparative Edge-Check Matrix (`E1..E6`)

All six required edge families were executed identically against both implementations (and coordinator `audit_traces.py` for runtime/zero-selection controls) on constructed toy pages (`readiness-cpu-checks.json:edge_matrix`):

| Edge ID | Case Description | Reviewer (`wp50_scorer.py`) | Author (`located.py`) | Assessment |
| :--- | :--- | :--- | :--- | :--- |
| **`E1`** | Clean native `stop` with 5/9 visible content items omitted | `termination = clean_native_stop`, `clean_stop_with_omitted_visible_content = true`, `omitted_count = 5` | `termination = stop`, `covered_total = 4 / 9` | Both cleanly separate normal stop from incomplete visible-content coverage. |
| **`E2`** | `length` cap with `Reference` intact and `Amount` truncated mid-literal (`"$88."`) | Authoritative: `Fl`, `Fl`; Capped prefix diagnostic: `L_EXACT`, `L_WRONG` | Authoritative: `F`, `F`; Prefix diagnostic: `exact`, `truncated_prefix` | Both keep authoritative capped decisions strictly failed while preserving separate prefix diagnostics. |
| **`E3`** | Duplicate identical box (`Reference`) & two labels sharing one value (`Amount`) | `Reference`: `ambiguous_spatial_tie`; `Amount`: `X` | `Reference`: `exact` (`unique = false`); `Amount`: `A` | Prospective divergence preserved: reviewer declines `L_EXACT` on duplicated boxes; `v1_1` vs `v2` differ on wrong-value vs abstention here. |
| **`E4`** | Wrong owner (`distractor` box) carrying exact target literal (`"$88.50"`) | `wp49 = C`, `e2e = X_WRONG_OWNER_SAME_LITERAL`, `provenance = wrong_owner_distractor` | `code = C`, `region = distractor`, `strict = false` | Both strip single-cell credit when provenance points to a distractor despite matching literal. |
| **`E5`** | Lost boxes (plain text `Reference`), malformed `[bad,...]` box (`Amount`), spurious extra block | `Reference`: `omitted_or_unlocated` / `C_UNPROVENANCED`; `invalid_boxes = 1`; `spurious_valid_blocks = 1` | `Reference`: `missing_unboxed`; `unaligned = 1` | Both prevent unboxed text from earning located credit and count spurious/invalid markers. |
| **`E6`** | Runtime `error` / `halted` & `n_selected == 0` | `error -> Fl`, `halted -> Fl`; `n_selected == 0` -> `repeat_efficacy_admissible = false` | `error -> F`, `halted -> F`; `audit_traces` -> `controls_pass = false` | Both fail closed on runtime errors, halts, and vacuous zero-selection opportunities. |

---

## 8. Narrow Discrepancy Register (`D1..D7`)

Every discrepancy below was directly reproduced in `verify_readiness_cpu.py` (`readiness-cpu-checks.json:discrepancies_and_edges`):

| ID | Component & Exact Location | Narrow Exact Discrepancy | Smallest Distinguishing Case | Blocks `qualification-01`? | Required Narrow Fix / Operational Guard |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **`D1`** | Author `runner.py:156` | `prior.get("recheck", {}).get("prior_freeze")` crashes with `AttributeError: 'NoneType' object has no attribute 'get'` whenever `resume_of` is passed on `qualification` or `primary` (because `prior["recheck"]` is `None`, not absent). | Build any `qualification`/`primary` plan, write 1 completed row, call `runner.build_plan(phase, out2, resume_of=out1)`. | **No** (`resume = null` in `qualification-01`), **BLOCKS any `--resume-of`** | Narrow fix: `(prior.get("recheck") or {}).get("prior_freeze")` and `...get("choice")`. Must be fixed before relying on `--resume-of` (any candidate SHA change requires re-pinning / re-verification). |
| **`D2a`** | Author `located.py:235, 288-292, 543-546` | Row-major table flattening causes `anchored()` to read adjacent header `"Amount"` as `Reference`'s reading (`cls = "wrong"`), fabricating `corrected_misread_unique = True` on pure table-to-block re-serialization. | 2×2 vertical header table `Reference | Amount / 0417 | $88.50` vs clean `<BLOCK>text` blocks with identical literals. | **No** (offline analysis only) | Preserve prospectively as known author-script artifact; reviewer `wp50_scorer.py` governs `corrected_misread_same_location` and Priority 1 recheck. |
| **`D2b`** | Author `located.py:262, 316, 323` | One-sided `cover >= 0.5` with zero precision floor classifies a wide drifted box (`Prec_E = 0.247`, `Cov_T(D2) = 0.45`) emitting distractor `"7731"` as isolated `wrong` on `V1`, fabricating `corrected_misread_unique = True` on box tightening. | Box `[260,150,665,180]` (`"7731"`) vs tight `[260,150,360,180]` (`"0417"`). | **No** (offline analysis only) | Same as `D2a`: reviewer `wp50_scorer.py` (`Prec_E >= 0.25`, `tau_hit = 0.35`) governs authoritative located correction. |
| **`D3`** | Author `located.py:653` | `select_recheck` Priority 2 checks `t["region"] == "wrong_owner"` only, omitting `"distractor"` (and `label_only`/`content_only`), falling through to Priority 4 `first_family`. | 2-page cohort where `p2` `fitted::repeat` newly binds `Amount` to a distractor cell. | **No** (offline analysis only) | Coordinator already binds reviewer `wp50_scorer.select_recheck_page` as authoritative recheck chooser (`comparisons.md:15`). |
| **`D4`** | Author `located.py:378, 409-416` | (a) `region_class` marks `own_value + own_label + content` 3-item unions as `own_value` (`strict = True`); (b) `evidence_block` calls WP-0049 `scorer.parse_blocks()`, missing `<BBOX>`/`<|det|>` blocks that `elements()` parses. | (a) Single block covering `C1+L1+V1` (`"Toy Ledger\nReference: 0417"`); (b) `<BLOCK>text<BBOX>[...]<FORK>...`. | **No** (offline analysis only) | Reviewer `wp50_scorer.py` strictly separates `C_CELL` vs `C_UNION` and uses one unified parser. |
| **`D5`** | `runner.py:251-263` (`D5a`); `located.py:612-629` (`D5b`); `audit_traces.py:45-46` (`D5c`) | **`D5a`:** `runner.unit_gates.D0` requires `ok_stop(stock)`, returning `False` on a bit-identical capped (`length`) primary page. **`D5b`:** `located.parity` ignores `finish_reason`, `status`, `raw_text`, `final_block_calls`, `rollbacks`, `alias_restored_all`, `one_entry_per_position`, `calls_identity`, and `branch0 == committed`/`h == h0`. **`D5c`:** `audit_traces.py:45-46` checks `rollbacks == 0` on `repeat` (`rd`) inside `controls_pass`, coupling a lawful P3 treatment rollback on `repeat` into control parity failure. | **`D5a`:** Bit-identical `length` cap across `stock`/`observe`/`duplicate`. **`D5b`:** Tamper `duplicate` with `+5` calls, `finish_reason="length"`, `rollbacks=1` -> `located.parity` still all `True`. **`D5c`:** Valid `stock`/`observe`/`duplicate` + `repeat` with `rollbacks=1` -> `audit_traces.controls_pass == False`. | **No** for `qualification-01` (`T1-p0` must stop cleanly with `0` rollbacks) | For blind `primary`, govern parity strictly by `audit_traces.py` + `wp50_scorer.verify_checkpoint_three_way_parity` (never `located.parity`, never require `D0` `ok_stop` on capped blind pages), and if `repeat` records a lawful P3 rollback (`rd.rollbacks > 0` while `dd.rollbacks == 0`), inspect `audit_traces` checks individually alongside `wp50_scorer` so lawful P3 rollbacks are reported separately from `duplicate` control parity. |
| **`D6`** | Author `located.py` (`v2`) vs Reviewer `wp50_scorer.py` (`v1_1`) | Stacked KPI card layout where `v2` `_right_or_below` jumps horizontally across gutter to adjacent card (`X`, `distractor`) while governing `v1_1` binds cleanly below (`C`, `C_CELL`). | 3-card row: `Reference/0417`, `Surcharge/$19.25`, `Amount/$88.50`. | **No** (prospective method difference) | Preserve both selectors prospectively without retuning; `wp50_scorer.py` (`v1_1`) governs independent scoring. |
| **`D7`** | Author `runner.py:153` vs Reviewer `wp50_scorer.py:926` | `runner.build_plan("recheck", ...)` requires key `"page_id"` in `recheck-choice.json`, whereas frozen `wp50_scorer.select_recheck_page` emits `"selected_page_id"`. | Pass reviewer choice JSON containing only `"selected_page_id"` to `runner.build_plan("recheck", ...)`. | **No** (post-primary recheck only) | When coordinator writes `docs/coordination/WP-0050/recheck-choice.json`, include `"page_id"` set equal to reviewer's `"selected_page_id"` (preserving full reviewer record + SHA-256). |

---

## 9. Pre-Specified Subsequent Release Gates (`qualification` -> `primary` -> `recheck`)

### 9.1 First Allowable Phase: `qualification-01` (Cleared Now)
Run `qualification-01` (`T1-p0`, 9 passes, `2,250 s`, `resume=None`) on exact candidate `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` via `ordinary.ps1` / `WP-0050/supervise.py` under a fresh sole GPU lease.

### 9.2 Gate to Release `primary` (6 Blind Units)
Release of `primary` requires **ALL** of the following observed on `qualification-01`:
1. **Execution & runtime provenance:** Outer supervisor `exit == 0`, `error == null`, `launched == true`, limited ordinary-user token, `0` unclassified GPU processes, allocator `<= 10 GiB`, free VRAM floors maintained; `unit.json` `status == "finished"`, `passes == 9`, `rows == 8`, `actual_head == 6ad9c0d1...`, `18/18` base model preflight/postflight intact, `weights_hashed_after_measurement == true`, `8` dynamic HF modules verified, `grad_enabled_params == 0`, `eos_observed == 1`, and `expect_theta0_stock_tokens == true` (`5c366e23...`).
2. **True cross-run native & committed-state parity (BOTH `theta0-stock` and `fitted`):**
   - Complete bit-identical native outputs (`token_ids`, `raw_text`, `finish_reason == "stop"`, `status == "ok"`, `n_tokens`, `image_sha256`, `checkpoint_sha256`) across `stock == observe == duplicate`.
   - Non-vacuous position-matched cross-run state equality (`n_selected > 0` on `observe`, `duplicate`, and `repeat`; every selected position `(k, token_in, pos)` has identical `observe.committed == duplicate.committed`, identical pre-second-pass hidden digest `observe.h == duplicate.h0`, and identical cumulative `observe.committed_state_sha256 == duplicate.committed_state_sha256`).
3. **Branch-local internal assertions & call accounting (BOTH `theta0-stock` and `fitted`):**
   - `duplicate.committed == duplicate.branch0` at every selected position, `branch_equal_all == true`, `raw_winner_equal_all == true`, `D6_deciding_win_is_chosen == true`, `one_entry_per_position == true`, `alias_restored_all == true`, `calls_identity == true`, `rollbacks == 0` on `duplicate`, and exact physical call increments (`final_block_calls == model_forward_calls + n_selected` on `duplicate` and `repeat`; `+ 0` on `stock` and `observe`).
   - Zero runtime errors/halts (`status not in ("error", "halted")`) and zero vacuous selections (`n_selected > 0`).
4. **Operational readiness for primary:** Keep `D1` documented — if no unit is interrupted, `6ad9c0d1...` runs all 6 non-resumed primary units cleanly; if any resume is ever needed, patch `runner.py:156` (`D1`) and re-verify before issuing a resume lease. Enforce `D5` parity routing on blind primary units (`audit_traces.py` + `wp50_scorer.py`).

### 9.3 Gate to Release `recheck` (1 Unit)
Release of `recheck` requires: (1) all 6 primary units finished and globally frozen (`primary-freeze.json`) with all 48 primary page-arm rows accounted for (including any failures/caps preserved, never overwritten); (2) reviewer offline scoring on the sealed truth yielding the opaque recheck choice under the immutable `P1 -> P2 -> P3 -> P4` priority; (3) coordinator `recheck-choice.json` populated with `"page_id"` matching reviewer's `"selected_page_id"` (`D7`); and (4) remaining packet budget `>= 9` passes (`<= 84` cumulative) and `>= 2,250 s` (`<= 14,400 s` cumulative).

---

## 10. Factual / Observational Endpoints When a Mechanistic Contrast Is Held

**Confirmed YES (consistent with `comparisons.md:13` and WP-0049 precedent):** If exact native output or committed-state parity fails, or if `n_selected == 0` (zero selection opportunities) or a controller error/halt occurs on checkpoint $c \in \{\text{theta0-stock}, \text{fitted}\}$, **mechanistic depth-repeat attribution (`duplicate -> repeat`) on checkpoint $c$ is withheld (`repeat_efficacy_admissible = False`)**. However, all **factual and observational endpoints** remain fully reportable on their predeclared denominators ($m = 6$ pages, $N = 12$ assigned fields), with the parity failure or zero-opportunity condition explicitly labeled beside them:
- Ordinary uninstrumented `theta0-stock::stock` vs `fitted::stock` outcomes (termination, marked-content completeness, located single-cell accuracy, and end-to-end located bindings).
- Per-arm raw terminations (`stop`, `length`, `error`, `halted`), generated token lengths, physical `model_forward_calls` / `final_block_calls`, warm synchronized `wall_s`, `cold_load_s`, excluded `warmup` times, `bookkeeping_s`, and peak memory/board VRAM observations.
- Descriptive per-arm located/end-to-end distributions and failure/wrong-owner/omission breakdowns, strictly without attributing any `duplicate -> repeat` difference on an invalid-parity checkpoint to the depth-repeat operator.
