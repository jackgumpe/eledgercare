"""Independent non-author CPU readiness verification for WP-0050.

Owner: eld-rd-reviewer (Gemini 4 Neon, extra-high effort requested).
Strictly offline CPU (`CUDA_VISIBLE_DEVICES=-1`, zero GPU/torch/model runs).
Executes every author candidate check (`located.py`, `runner.py`, `controls.py`,
`tests/test_wp50.py`) in an isolated Python subprocess (`cwd=w050-native`) so
`docs/research/WP-0049/scorer.py` and `docs/reviews/WP-0049/scorer.py` never
share `sys.modules`. Never prints fresh images, truth literals, coordinates,
seeds, or transcripts.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PRIVATE_WP50 = Path.home() / "eLedgerCare-Speed" / "WP-0050"
PRIVATE_WP49 = Path.home() / "eLedgerCare-Speed" / "WP-0049"
NATIVE_TREE = Path(r"C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w050-native")
DELIVERED_AUTHOR = PRIVATE_WP50 / "review" / "inputs" / "native-candidate"
DELIVERED_COORD = PRIVATE_WP50 / "review" / "inputs" / "coordinator-release"
Q0_PYTHON = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "venv" / "Scripts" / "python.exe"

AUTHOR_COMMIT = "6ad9c0d1eba8a40d7b0951054eb52c4eba640068"
COORD_COMMIT = "e361bcf014361a9c968ea51cd58ba90bb00176e1"
REVIEW_FREEZE = "5e9272788d20163b94c542e9ededb5c71be5ade3"
EXPECTED_WP49_TREE = "03fbf11e38ef471aac60760420768cee4a45ba40"
EXPECTED_WP50_TREE = "64f03f4f219524352b3779336a6fc75a9350bbe4"
EXPECTED_FITTED_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"
EXPECTED_FITTED_BYTES = 8356120

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import oracle_verifier  # noqa: E402
import wp50_scorer as rev_scorer  # noqa: E402


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_out(args: list[str], cwd: Path = REPO_ROOT) -> bytes:
    return subprocess.check_output(["git", "-C", str(cwd), *args], stderr=subprocess.DEVNULL)


def load_module_from(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def run_author_subproc(code: str, payload: dict[str, Any] | None = None, timeout: int = 120) -> Any:
    """Run Python snippet inside an isolated Q0-venv CPU subprocess rooted at w050-native."""
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    prefix = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(NATIVE_TREE / 'docs/research/WP-0050')!r})\n"
        "PAYLOAD = json.loads(sys.stdin.read() or '{}')\n"
    )
    p = subprocess.run(
        [str(Q0_PYTHON), "-B", "-s", "-c", prefix + code],
        cwd=str(NATIVE_TREE),
        env=env,
        input=json.dumps(payload or {}),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if p.returncode != 0:
        raise RuntimeError(f"Author isolated subprocess failed ({p.returncode}):\nSTDOUT:{p.stdout}\nSTDERR:{p.stderr}")
    return json.loads(p.stdout)


def check_git_and_deliveries() -> dict[str, Any]:
    def _verify_dir(rev: str, base_dir: Path, rel_root: str) -> dict[str, Any]:
        files = sorted(p for p in (base_dir / rel_root).rglob("*") if p.is_file())
        mismatches = []
        for p in files:
            rel = p.relative_to(base_dir).as_posix()
            if p.read_bytes() != git_out(["show", f"{rev}:{rel}"]):
                mismatches.append(rel)
        return {"count": len(files), "all_exact": len(mismatches) == 0, "mismatches": mismatches}

    nc_res = _verify_dir(AUTHOR_COMMIT, DELIVERED_AUTHOR, "docs/research/WP-0050")
    cr_res = _verify_dir(COORD_COMMIT, DELIVERED_COORD, "docs/coordination/WP-0050")

    native_head = git_out(["rev-parse", "HEAD"], cwd=NATIVE_TREE).decode().strip()
    native_dirty = git_out(["status", "--porcelain"], cwd=NATIVE_TREE).decode().strip()
    native_wp50_tree = git_out(["rev-parse", "HEAD:docs/research/WP-0050"], cwd=NATIVE_TREE).decode().strip()
    native_wp49_tree = git_out(["rev-parse", "HEAD:docs/research/WP-0049"], cwd=NATIVE_TREE).decode().strip()
    wp49_sup_blob = git_out(["rev-parse", f"{COORD_COMMIT}:docs/coordination/WP-0049/supervise.py"]).decode().strip()

    native_vs_delivered_ok = all(
        (NATIVE_TREE / p.relative_to(DELIVERED_AUTHOR)).is_file()
        and (NATIVE_TREE / p.relative_to(DELIVERED_AUTHOR)).read_bytes() == p.read_bytes()
        for p in sorted((DELIVERED_AUTHOR / "docs/research/WP-0050").rglob("*"))
        if p.is_file()
    )

    return {
        "author_commit": AUTHOR_COMMIT,
        "coord_commit": COORD_COMMIT,
        "delivered_author_matches_git_blobs": nc_res,
        "delivered_coord_matches_git_blobs": cr_res,
        "w050_native_head_exact": native_head == AUTHOR_COMMIT,
        "w050_native_clean": native_dirty == "",
        "w050_native_wp50_tree_exact": native_wp50_tree == EXPECTED_WP50_TREE,
        "w050_native_wp49_tree_exact": native_wp49_tree == EXPECTED_WP49_TREE,
        "w050_native_matches_delivered_bytes": native_vs_delivered_ok,
        "wp49_supervisor_blob_matches_frozen_runtime": wp49_sup_blob == "5684e4c067c7f810eb671180e3695ed4c16fd2bf",
    }


def run_isolated_author_cpu_controls() -> dict[str, Any]:
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(args, cwd=str(NATIVE_TREE), env=env, capture_output=True, text=True, timeout=60)

    ut = _run([str(Q0_PYTHON), "-B", "-s", "-m", "unittest", "discover", "-s", "docs/research/WP-0050/tests", "-v"])
    st = _run([str(Q0_PYTHON), "-B", "-s", "docs/research/WP-0050/located.py", "selftest"])
    st_json = {k: bool(v.get("pass")) for k, v in sorted(json.loads(st.stdout).items())} if st.returncode == 0 else None

    cand_plan_path = DELIVERED_COORD / "candidate-plans-qualification-01.json"
    vp = _run([str(Q0_PYTHON), "-B", "-s", "docs/research/WP-0050/runner.py", "verify", "--plan", str(cand_plan_path)])
    vp_parsed = json.loads(vp.stdout) if vp.returncode == 0 else None

    outer_plan = json.loads((DELIVERED_COORD / "plans-qualification-01.json").read_text(encoding="utf-8"))
    cand_plan = json.loads(cand_plan_path.read_text(encoding="utf-8"))
    pin_checks = [
        {"name": Path(pin["path"]).name, "exists": Path(pin["path"]).is_file(),
         "sha_match": Path(pin["path"]).is_file() and sha256_file(Path(pin["path"])) == pin["sha256"]}
        for pin in outer_plan["pins"]
    ]

    dev_qual_raw = PRIVATE_WP49 / "author/runs/qualify-depth-01/raw.jsonl"
    anchor_match = False
    if dev_qual_raw.is_file():
        for line in dev_qual_raw.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("arm") == "stock" and r.get("page_id") == "T1-p0":
                anchor_match = r.get("token_ids_sha256") == cand_plan["expect"]["theta0_stock_token_ids_sha256"]
                break

    fitted_path = Path(cand_plan["checkpoints"]["fitted"]["path"])
    fitted_ok = (
        fitted_path.is_file()
        and fitted_path.stat().st_size == EXPECTED_FITTED_BYTES
        and sha256_file(fitted_path) == EXPECTED_FITTED_SHA
    )

    exe_probe = _run([str(Q0_PYTHON), "-B", "-s", "-c", "import sys; from pathlib import Path; print(Path(sys.executable).resolve())"])
    sys_exe_matches_venv = exe_probe.returncode == 0 and Path(exe_probe.stdout.strip()).resolve() == Q0_PYTHON.resolve()

    fp = json.loads((DELIVERED_COORD / "docs/coordination/WP-0050/input-fingerprints.json").read_text(encoding="utf-8"))
    model_dir = Path.home() / "eLedgerCare-Q0/WP-0005/models/Unlimited_OCR_2_04809669"
    base_size_ok = True
    base_nonweight_sha_ok = True
    for fname, info in fp["model_objects_read_via_sha256"].items():
        mp = model_dir / fname
        if not mp.is_file() or mp.stat().st_size != info["bytes"]:
            base_size_ok = False
        elif not fname.endswith(".safetensors") and sha256_file(mp) != info["sha256"]:
            base_nonweight_sha_ok = False

    return {
        "author_unittest_exit": ut.returncode,
        "author_unittest_summary": ut.stderr.strip().splitlines()[-3:],
        "author_selftest_exit": st.returncode,
        "author_selftest_controls_all_pass": bool(st_json and all(st_json.values())),
        "author_selftest_count": len(st_json or {}),
        "runner_verify_qual01_exit": vp.returncode,
        "runner_verify_qual01_result": vp_parsed,
        "outer_plan_all_pins_match": all(x["exists"] and x["sha_match"] for x in pin_checks),
        "outer_plan_pins_count": len(pin_checks),
        "outer_plan_candidate_matches": outer_plan["candidate"] == AUTHOR_COMMIT,
        "outer_plan_passes_and_wall": {"passes": outer_plan["passes"], "seconds": outer_plan["seconds"]},
        "cand_plan_cap_and_selector": {
            "max_new_tokens": cand_plan["operating"]["max_new_tokens"],
            "expected_cap": cand_plan["operating"]["expected_cap"],
            "selector": cand_plan["operating"]["selector"],
            "max_selected": cand_plan["operating"]["max_selected"],
        },
        "fitted_adapter_bytes_and_sha_exact": fitted_ok,
        "dev_T1_p0_anchor_token_sha_matches": anchor_match,
        "q0_venv_sys_executable_matches_env_ok": sys_exe_matches_venv,
        "base_18_objects_sizes_match": base_size_ok,
        "base_16_nonweight_objects_sha_match": base_nonweight_sha_ok,
    }


def qualify_real_parsing_on_exposed_dev() -> dict[str, Any]:
    """Qualify real WP-0049 Worker `<BLOCK>` parsing & audit_traces on exposed dev streams ONLY."""
    audit_mod = load_module_from("coord_audit_traces", DELIVERED_COORD / "docs/coordination/WP-0050/audit_traces.py")
    streams = {
        "qualify-depth-01": PRIVATE_WP49 / "author/runs/qualify-depth-01/raw.jsonl",
        "qualify-fitted-depth-01": PRIVATE_WP49 / "author/runs/qualify-fitted-depth-01/raw.jsonl",
    }
    # Author-side isolated parsing stats on the exact same exposed dev streams
    auth_dev = run_author_subproc(
        """
import located as L
from pathlib import Path
out = {}
for sname, sp in PAYLOAD['streams'].items():
    p = Path(sp)
    if not p.is_file():
        out[sname] = {'present': False}
        continue
    rows = [json.loads(ln) for ln in p.read_text(encoding='utf-8').splitlines() if ln.strip()]
    tot_el = tot_boxed = tot_tbl = posted = checked = 0
    per_row_bind = []
    for r in rows:
        rt = r.get('raw_text')
        if not isinstance(rt, str) or not rt.strip():
            continue
        el = L.elements(rt)
        tot_el += len(el)
        tot_boxed += sum(1 for e in el if e['box'] is not None)
        tot_tbl += sum(1 for e in el if e['table'])
        b = L.scorer.bind(rt)
        row_b = {}
        for fld in ('Reference', 'Amount'):
            checked += 1
            if b[fld]['status'] == 'posted':
                posted += 1
                row_b[fld] = b[fld]['value']
            else:
                row_b[fld] = None
        per_row_bind.append(row_b)
    out[sname] = {'present': True, 'total_elements': tot_el, 'total_boxed': tot_boxed,
                  'total_table_elements': tot_tbl, 'posted_fields': posted, 'checked_fields': checked,
                  'binds_sha256': L.w50.digest(per_row_bind)}
print(json.dumps(out))
""",
        {"streams": {k: str(v) for k, v in streams.items()}},
    )

    summary: dict[str, Any] = {}
    for sname, spath in streams.items():
        if not spath.is_file():
            summary[sname] = {"present": False}
            continue
        raw_rows = [json.loads(ln) for ln in spath.read_text(encoding="utf-8").splitlines() if ln.strip()]
        by_page: dict[str, list[dict[str, Any]]] = {}
        rev_stats = {
            "rows_total": len(raw_rows),
            "rows_non_empty_text": 0,
            "all_valid_boxes_in_0_999": True,
            "total_valid_blocks_rev": 0,
            "total_invalid_blocks_rev": 0,
            "total_absent_blocks_rev": 0,
            "total_html_tables_rev": 0,
            "v1_1_wrapper_identity_assertions_passed": 0,
            "wp49_v1_1_posted_fields": 0,
            "total_fields_checked": 0,
        }
        rev_binds = []
        for r in raw_rows:
            if r.get("label") in ("P", "O", "D", "R"):
                by_page.setdefault(r["page_id"], []).append(r)
            rt = r.get("raw_text")
            if not isinstance(rt, str) or not rt.strip():
                continue
            rev_stats["rows_non_empty_text"] += 1
            w, h = (r.get("image_size") or [2550, 3300])
            parsed_rev = rev_scorer.parse_emitted_blocks(rt, int(w), int(h))
            rev_stats["total_valid_blocks_rev"] += parsed_rev["counts"]["valid_box_blocks"]
            rev_stats["total_invalid_blocks_rev"] += parsed_rev["counts"]["invalid_box_blocks"]
            rev_stats["total_absent_blocks_rev"] += parsed_rev["counts"]["absent_box_blocks"]
            rev_stats["total_html_tables_rev"] += parsed_rev["counts"]["html_table_blocks"]
            for b in parsed_rev["blocks"]:
                if b["box_norm"] is not None and any(v < 0 or v > 999 for v in b["box_norm"]):
                    rev_stats["all_valid_boxes_in_0_999"] = False

            ext_rev = rev_scorer.extract_fields_v1_1_with_provenance(rt)
            rev_stats["v1_1_wrapper_identity_assertions_passed"] += 1
            row_b = {}
            for fld in ("Reference", "Amount"):
                rev_stats["total_fields_checked"] += 1
                if ext_rev[fld]["decision"] == "post":
                    rev_stats["wp49_v1_1_posted_fields"] += 1
                    row_b[fld] = ext_rev[fld]["extracted"]
                else:
                    row_b[fld] = None
            rev_binds.append(row_b)

        rev_binds_sha = rev_scorer.canon_hash(rev_binds)
        trace_checks = {pid: audit_mod.check(prows)["controls_pass"] for pid, prows in sorted(by_page.items())}
        summary[sname] = {
            "present": True,
            "reviewer_parse_stats": rev_stats,
            "author_parse_stats": {k: v for k, v in auth_dev[sname].items() if k != "binds_sha256"},
            "reviewer_vs_author_posted_values_hash_equal": rev_binds_sha == auth_dev[sname]["binds_sha256"],
            "audit_traces_pass_by_page": trace_checks,
        }
    return summary


def run_adversarial_discrepancy_and_edge_checks() -> dict[str, Any]:
    """Run exact smallest distinguishing cases across author (isolated subprocess), reviewer, and audit_traces."""
    audit_mod = load_module_from("coord_audit_traces", DELIVERED_COORD / "docs/coordination/WP-0050/audit_traces.py")

    toy = {
        "width": 999,
        "height": 999,
        "stratum": "toy",
        "family": "TOY_CMP",
        "items": [
            {"id": "C1", "role": "content", "owner": None, "text": "Toy Ledger", "box": [100, 30, 350, 70]},
            {"id": "L1", "role": "label", "owner": "Reference", "text": "Reference", "box": [100, 150, 220, 180]},
            {"id": "V1", "role": "value", "owner": "Reference", "text": "0417", "box": [260, 150, 360, 180]},
            {"id": "L2", "role": "label", "owner": "Amount", "text": "Amount", "box": [100, 230, 220, 260]},
            {"id": "V2", "role": "value", "owner": "Amount", "text": "$88.50", "box": [260, 230, 380, 260]},
            {"id": "D1", "role": "distractor", "owner": None, "text": "Batch", "box": [500, 150, 590, 180]},
            {"id": "D2", "role": "distractor", "owner": None, "text": "7731", "box": [620, 150, 720, 180]},
            {"id": "D3", "role": "distractor", "owner": None, "text": "Fee", "box": [500, 230, 570, 260]},
            {"id": "D4", "role": "distractor", "owner": None, "text": "$19.25", "box": [620, 230, 740, 260]},
        ],
        "fields": {
            "Reference": {"label_id": "L1", "value_id": "V1"},
            "Amount": {"label_id": "L2", "value_id": "V2"},
        },
    }
    toy_wide = copy.deepcopy(toy)
    toy_wide["items"] = [i for i in toy_wide["items"] if i["id"] != "D1"]
    toy_kpi = {
        "width": 999, "height": 999, "stratum": "spatial_ownership_distractors", "family": "TOY_KPI",
        "items": [
            {"id": "L1", "role": "label", "owner": "Reference", "text": "Reference", "box": [100, 150, 220, 180]},
            {"id": "V1", "role": "value", "owner": "Reference", "text": "0417", "box": [110, 200, 210, 230]},
            {"id": "D1", "role": "distractor", "owner": None, "text": "Surcharge", "box": [420, 150, 540, 180]},
            {"id": "D2", "role": "distractor", "owner": None, "text": "$19.25", "box": [430, 200, 530, 230]},
            {"id": "L2", "role": "label", "owner": "Amount", "text": "Amount", "box": [680, 150, 800, 180]},
            {"id": "V2", "role": "value", "owner": "Amount", "text": "$88.50", "box": [680, 200, 800, 230]},
        ],
        "fields": {"Reference": {"label_id": "L1", "value_id": "V1"}, "Amount": {"label_id": "L2", "value_id": "V2"}},
    }

    def _blk(b: list[int], txt: str, kind: str = "text") -> str:
        return f"<BLOCK>{kind}[{b[0]}, {b[1]}, {b[2]}, {b[3]}]<FORK>{txt}\n"

    def _row(raw: str | None, status: str = "ok", finish: str | None = "stop", arm: str = "stock", ck: str = "theta0-stock", n_sel: int = 4, rollbacks: int = 0) -> dict[str, Any]:
        toks = [10, 20, 30] if raw is not None else None
        r: dict[str, Any] = {
            "schema": "wp49-raw/2", "page_id": "p1", "checkpoint": ck,
            "checkpoint_sha256": None if ck == "theta0-stock" else EXPECTED_FITTED_SHA,
            "image_sha256": "a" * 64, "arm": arm, "label": "P", "phase": "predict", "warm": True,
            "status": status, "finish_reason": finish, "raw_text": raw,
            "raw_text_sha256": sha256_bytes(raw.encode()) if isinstance(raw, str) else None,
            "token_ids": toks,
            "token_ids_sha256": sha256_bytes(json.dumps(toks, separators=(",", ":")).encode()) if toks is not None else None,
            "n_tokens": len(toks) if toks is not None else None,
            "model_forward_calls": (1 + len(toks)) if toks is not None else None,
            "final_block_calls": ((1 + len(toks)) + (n_sel if arm in ("duplicate", "repeat") else 0)) if toks is not None else None,
            "wall_s": 5.0,
        }
        if arm != "stock":
            sel = []
            for k in range(n_sel):
                e = {"len": 301 + k, "k": f"k{k}", "v": f"v{k}", "idx": f"i{k}", "rope": [k, 0]}
                it: dict[str, Any] = {"k": k + 1, "token_in": 42, "pos": 301 + k, "committed": e}
                if arm == "observe":
                    it["h"] = f"h{k}"
                else:
                    it["branch0"] = e
                    it["h0"] = f"h{k}"
                    it["h1"] = f"h{k}"
                    it["branch_equal"] = True
                    it["raw0"] = {"win": 7, "margin": 1.0, "finite": True}
                    it["raw1"] = {"win": 7, "margin": 1.0, "finite": True}
                sel.append(it)
            tr = [[s["k"], s["token_in"], s["pos"], s["committed"]] for s in sel]
            r["depth"] = {
                "arm": arm, "selector": "field-v1", "final_block_calls": r["final_block_calls"],
                "decode_calls": len(toks) if toks else 0, "prefills": 1, "n_selected": n_sel,
                "capped": 0, "rollbacks": rollbacks,
                "committed_state_sha256": sha256_bytes(json.dumps(tr, sort_keys=True, separators=(",", ":")).encode()),
                "bookkeeping_s": 0.1, "selected": sel, "calls_identity": True,
                **({"branch_equal_all": n_sel > 0, "raw_winner_equal_all": n_sel > 0} if arm == "duplicate" else {}),
                **({"one_entry_per_position": True, "alias_restored_all": True} if arm != "observe" else {}),
            }
        return r

    perfect_raw = "<PAGE>" + "".join(_blk(i["box"], i["text"]) for i in toy["items"])
    raw_vert_tbl = "<PAGE>" + _blk([95, 145, 390, 265], "<table><tr><td>Reference</td><td>Amount</td></tr><tr><td>0417</td><td>$88.50</td></tr></table>", kind="table")
    raw_wide_drift = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 665, 180], "7731") + _blk([100, 230, 220, 260], "Amount") + _blk([260, 230, 380, 260], "$88.50")
    raw_dist_bind = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([500, 230, 570, 260], "Amount") + _blk([620, 230, 740, 260], "$19.25") + _blk([260, 230, 380, 260], "$88.50")
    raw_union_content = "<PAGE>" + _blk([100, 30, 360, 180], "Toy Ledger\nReference: 0417") + _blk([100, 230, 220, 260], "Amount") + _blk([260, 230, 380, 260], "$88.50")
    raw_bbox_tag = "<PAGE><BLOCK>text<BBOX>[100, 150, 220, 180]<FORK>Reference\n<BLOCK>text<BBOX>[260, 150, 360, 180]<FORK>0417\n"
    raw_kpi = "<PAGE>" + "".join(_blk(i["box"], i["text"]) for i in toy_kpi["items"])
    raw_omit = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([100, 230, 220, 260], "Amount") + _blk([260, 230, 380, 260], "$88.50")
    raw_lucky_wo = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([500, 230, 570, 260], "Amount") + _blk([620, 230, 740, 260], "$88.50")
    raw_lost_added = "<PAGE>Reference: 0417\n<BLOCK>text[bad,230,380,260]<FORK>$88.50\n<BLOCK>text[800,800,900,840]<FORK>SPURIOUS\n"
    raw_shared_val = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([100, 230, 220, 260], "Amount") + _blk([260, 230, 380, 260], "0417")
    raw_dup_eq = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([260, 150, 360, 180], "0417")
    raw_cap_pre = "<PAGE>" + _blk([100, 150, 220, 180], "Reference") + _blk([260, 150, 360, 180], "0417") + _blk([100, 230, 220, 260], "Amount") + _blk([260, 230, 380, 260], "$88.")

    st_ok = _row(perfect_raw, arm="stock")
    ob_ok = _row(perfect_raw, arm="observe")
    du_ok = _row(perfect_raw, arm="duplicate")
    re_ok = _row(perfect_raw, arm="repeat")
    re_rb = _row(perfect_raw, arm="repeat", rollbacks=1)

    cap_raw = "<PAGE>" + _blk([100, 150, 220, 180], "Reference")
    st_cap = _row(cap_raw, status="length", finish="length", arm="stock")
    ob_cap = _row(cap_raw, status="length", finish="length", arm="observe")
    du_cap = _row(cap_raw, status="length", finish="length", arm="duplicate")
    re_cap = _row(perfect_raw, arm="repeat")

    du_bad = copy.deepcopy(du_ok)
    du_bad["final_block_calls"] += 5
    du_bad["finish_reason"] = "length"
    du_bad["depth"]["rollbacks"] = 1

    ob_zero = _row(perfect_raw, arm="observe", n_sel=0)
    du_zero = _row(perfect_raw, arm="duplicate", n_sel=0)
    re_zero = _row(perfect_raw, arm="repeat", n_sel=0)

    # Execute ALL author-candidate evaluations in one clean isolated subprocess
    auth_out = run_author_subproc(
        """
import copy, tempfile
from pathlib import Path
import w50, located as L, runner as R
w50.wp49(check_tree=False)
import native as wp49_native

P = PAYLOAD
toy, toy_wide, toy_kpi = P['toy'], P['toy_wide'], P['toy_kpi']
out = {}

# D1: runner.build_plan resume crash on non-recheck phase
with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    prior_run = tdp / 'qual-01'
    (prior_run / 'unit').mkdir(parents=True)
    cp = json.loads(Path(P['cand_plan_path']).read_text(encoding='utf-8'))
    cp['outdir'] = str(prior_run)
    (prior_run / 'unit' / 'plan.json').write_text(json.dumps(cp), encoding='utf-8')
    (prior_run / 'unit' / 'raw.jsonl').write_text(json.dumps({'label': 'Q', 'schedule_position': 0, 'status': 'ok'}) + '\\n', encoding='utf-8')
    err = None
    try:
        R.build_plan('qualification', str(tdp / 'resume-01'), resume_of=str(prior_run), runs=str(tdp))
    except Exception as exc:
        err = f'{type(exc).__name__}: {exc}'
    out['D1'] = {'reproduced': err == "AttributeError: 'NoneType' object has no attribute 'get'", 'error': err}

# D2a: vertical HTML table flattening
a_tbl = L.analyse_row(P['rows']['vert_tbl'], toy)
a_perf = L.analyse_row(P['rows']['perfect'], toy)
ev_tbl = sorted(L.pair_events(L.field_view(a_tbl, 'Reference'), L.field_view(a_perf, 'Reference'), a_tbl, a_perf, 'Reference'))
out['D2a'] = {
    'table_located_cls': L.field_view(a_tbl, 'Reference')['cls'],
    'table_reading_is_other_label': L.field_view(a_tbl, 'Reference')['reading'] == 'Amount',
    'corrected_misread_unique': 'corrected_misread_unique' in ev_tbl,
}

# D2b: wide low-precision shifted box
a_wd = L.analyse_row(P['rows']['wide_drift'], toy_wide)
a_wp = L.analyse_row(P['rows']['perfect'], toy_wide)
ev_wd = sorted(L.pair_events(L.field_view(a_wd, 'Reference'), L.field_view(a_wp, 'Reference'), a_wd, a_wp, 'Reference'))
out['D2b'] = {
    'drifted_located_cls': L.field_view(a_wd, 'Reference')['cls'],
    'corrected_misread_unique': 'corrected_misread_unique' in ev_wd,
}

# D3: select_recheck P2 misses distractor wrong-owner bind
rows_p2 = {}
for pid in ('p1', 'p2'):
    for ck in ('theta0', 'fitted'):
        for arm in w50.ARMS:
            r = copy.deepcopy(P['rows']['dist_bind'] if (pid == 'p2' and ck == 'fitted' and arm == 'repeat') else P['rows']['perfect'])
            r.update(page_id=pid, arm=arm, checkpoint='theta0-stock' if ck == 'theta0' else 'fitted')
            rows_p2[(pid, ck, arm)] = r
res_p2 = L.compute(rows_p2, {'pages': {'p1': toy, 'p2': toy}}, ['p1', 'p2'])
out['D3'] = L.select_recheck(res_p2, ['p1', 'p2'])

# D4: 3-item content+label+value union marked strict own_value & <BBOX> split
a_uc = L.analyse_row(P['rows']['union_content'], toy)
a_bb = L.analyse_row(P['rows']['bbox_tag'], toy)
out['D4'] = {
    'union_region_strict': [L.field_view(a_uc, 'Reference')['region'], L.field_view(a_uc, 'Reference')['strict']],
    'bbox_located_cls_vs_e2e_region': [L.field_view(a_bb, 'Reference')['cls'], L.field_view(a_bb, 'Reference')['region']],
}

# D5: runner.unit_gates on capped exact match & located.parity on tampered duplicate
ug_cap = R.unit_gates([P['rows']['st_cap'], P['rows']['ob_cap'], P['rows']['du_cap'], P['rows']['re_cap']], wp49_native.depth_gates, wp49_native.ok_stop)
par_bad = L.parity({('p1', 'theta0', 'stock'): P['rows']['st_ok'], ('p1', 'theta0', 'observe'): P['rows']['ob_ok'], ('p1', 'theta0', 'duplicate'): P['rows']['du_bad']}, ['p1'])['p1|theta0']
out['D5'] = {'unit_gates_D0_on_capped_match': ug_cap['theta0']['D0_observer_neutral_nonvacuous'], 'located_parity_on_tampered_dup': par_bad}

# D6: stacked KPI horizontal gutter jump
a_kpi = L.analyse_row(P['rows']['kpi'], toy_kpi)
out['D6'] = {
    'ref': [L.field_view(a_kpi, 'Reference')['code'], L.field_view(a_kpi, 'Reference')['region']],
    'amt': [L.field_view(a_kpi, 'Amount')['code'], L.field_view(a_kpi, 'Amount')['region']],
}

# D7: recheck choice key mismatch
with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    ch_p, fr_p = tdp / 'choice.json', tdp / 'freeze.json'
    ch_p.write_text(json.dumps({'selected_page_id': 'p50_2e29a8fac1e4', 'priority_rank': 1}), encoding='utf-8')
    fr_p.write_text(json.dumps({'frozen': True}), encoding='utf-8')
    rc_err = None
    try:
        R.build_plan('recheck', str(tdp / 'rc-01'), page_id='p50_2e29a8fac1e4', input_dir=P['sealed_input'], prior_freeze=str(fr_p), choice=str(ch_p), runs=str(tdp))
    except Exception as exc:
        rc_err = f'{type(exc).__name__}: {exc}'
    out['D7'] = {'rejected_only_selected_page_id': rc_err == 'ValueError: recheck page differs from the frozen choice', 'error': rc_err}

# Edges E1..E6
r_omit = L.analyse_row(P['rows']['omit'], toy)
r_cap = L.analyse_row(P['rows']['cap_pre'], toy)
r_dup = L.analyse_row(P['rows']['dup_eq'], toy)
r_sh = L.analyse_row(P['rows']['shared_val'], toy)
r_lwo = L.analyse_row(P['rows']['lucky_wo'], toy)
r_la = L.analyse_row(P['rows']['lost_added'], toy)
r_err = L.analyse_row(P['rows']['err'], toy)
r_hlt = L.analyse_row(P['rows']['hlt'], toy)
out['edges'] = {
    'E1': {'term': r_omit['termination'], 'covered_total': r_omit['authoritative']['covered_total'], 'items': r_omit['authoritative']['items']},
    'E2': {'auth': [L.field_view(r_cap, 'Reference')['code'], L.field_view(r_cap, 'Amount')['code']],
           'prefix': [r_cap['diagnostic_prefix']['fields']['Reference']['value']['cls'], r_cap['diagnostic_prefix']['fields']['Amount']['value']['cls']]},
    'E3': {'dup_eq_ref': [L.field_view(r_dup, 'Reference')['cls'], L.field_view(r_dup, 'Reference')['unique']],
           'shared_amt': L.field_view(r_sh, 'Amount')['code']},
    'E4': [L.field_view(r_lwo, 'Amount')['code'], L.field_view(r_lwo, 'Amount')['region'], L.field_view(r_lwo, 'Amount')['strict']],
    'E5': {'ref_cls': L.field_view(r_la, 'Reference')['cls'], 'unaligned': r_la['authoritative']['unaligned_elements']},
    'E6': {'err': L.field_view(r_err, 'Reference')['code'], 'halted': L.field_view(r_hlt, 'Reference')['code']},
}
print(json.dumps(out))
""",
        {
            "toy": toy,
            "toy_wide": toy_wide,
            "toy_kpi": toy_kpi,
            "cand_plan_path": str(DELIVERED_COORD / "candidate-plans-qualification-01.json"),
            "sealed_input": str(PRIVATE_WP50 / "sealed/input"),
            "rows": {
                "perfect": _row(perfect_raw),
                "vert_tbl": _row(raw_vert_tbl),
                "wide_drift": _row(raw_wide_drift),
                "dist_bind": _row(raw_dist_bind),
                "union_content": _row(raw_union_content),
                "bbox_tag": _row(raw_bbox_tag),
                "kpi": _row(raw_kpi),
                "omit": _row(raw_omit),
                "cap_pre": _row(raw_cap_pre, "length", "length"),
                "dup_eq": _row(raw_dup_eq),
                "shared_val": _row(raw_shared_val),
                "lucky_wo": _row(raw_lucky_wo),
                "lost_added": _row(raw_lost_added),
                "err": _row(None, "error", None),
                "hlt": _row(None, "halted", "halted"),
                "st_ok": st_ok, "ob_ok": ob_ok, "du_ok": du_ok, "re_ok": re_ok,
                "st_cap": st_cap, "ob_cap": ob_cap, "du_cap": du_cap, "re_cap": re_cap,
                "du_bad": du_bad,
            },
        },
    )

    # Reviewer & coordinator audit_traces results on the exact same cases
    r_tbl = rev_scorer.evaluate_page_arm(_row(raw_vert_tbl), toy)
    r_perf = rev_scorer.evaluate_page_arm(_row(perfect_raw), toy)
    r_tr_tbl = rev_scorer.classify_field_transition(r_tbl, r_perf, "Reference")

    r_wd = rev_scorer.evaluate_page_arm(_row(raw_wide_drift), toy_wide)
    r_wp = rev_scorer.evaluate_page_arm(_row(perfect_raw), toy_wide)
    r_tr_wd = rev_scorer.classify_field_transition(r_wd, r_wp, "Reference")

    rev_eval_p2 = {
        (ck, arm): {
            pid: rev_scorer.evaluate_page_arm(
                _row(raw_dist_bind if (pid == "p2" and ck == "fitted" and arm == "repeat") else perfect_raw, arm=arm, ck=ck),
                toy,
            )
            for pid in ("p1", "p2")
        }
        for ck in rev_scorer.CHECKPOINTS
        for arm in rev_scorer.ALL_ARMS
    }
    rev_rc_p2 = rev_scorer.select_recheck_page(rev_eval_p2, ["p1", "p2"])
    r_uc = rev_scorer.evaluate_page_arm(_row(raw_union_content), toy)
    r_kpi = rev_scorer.evaluate_page_arm(_row(raw_kpi), toy_kpi)

    audit_cap = audit_mod.check([st_cap, ob_cap, du_cap, re_cap])
    audit_bad = audit_mod.check([st_ok, ob_ok, du_bad, re_ok])
    audit_zero = audit_mod.check([st_ok, ob_zero, du_zero, re_zero])
    audit_rep_rb = audit_mod.check([st_ok, ob_ok, du_ok, re_rb])
    rev_par_cap = rev_scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": st_cap}, {"p1": ob_cap}, {"p1": du_cap}, ["p1"])
    rev_par_bad = rev_scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": st_ok}, {"p1": ob_ok}, {"p1": du_bad}, ["p1"])
    rev_par_zero = rev_scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": st_ok}, {"p1": ob_zero}, {"p1": du_zero}, ["p1"])

    r_omit = rev_scorer.evaluate_page_arm(_row(raw_omit), toy)
    r_cap = rev_scorer.evaluate_page_arm(_row(raw_cap_pre, "length", "length"), toy)
    r_dup = rev_scorer.evaluate_page_arm(_row(raw_dup_eq), toy)
    r_sh = rev_scorer.evaluate_page_arm(_row(raw_shared_val), toy)
    r_lwo = rev_scorer.evaluate_page_arm(_row(raw_lucky_wo), toy)
    r_la = rev_scorer.evaluate_page_arm(_row(raw_lost_added), toy)
    r_err = rev_scorer.evaluate_page_arm(_row(None, "error", None), toy)
    r_hlt = rev_scorer.evaluate_page_arm(_row(None, "halted", "halted"), toy)

    return {
        "D1_runner_resume_build_plan_crash": auth_out["D1"],
        "D2a_artificial_correction_from_vertical_table_flattening": {
            "author": auth_out["D2a"],
            "reviewer": {
                "table_located_status": r_tbl["fields"]["Reference"]["located_value_status"],
                "table_e2e_outcome": r_tbl["fields"]["Reference"]["end_to_end_located_outcome"],
                "corrected_misread_same_location": r_tr_tbl["events"]["corrected_misread_same_location"],
            },
        },
        "D2b_artificial_correction_from_low_precision_drifted_box": {
            "author": auth_out["D2b"],
            "reviewer": {
                "drifted_located_status": r_wd["fields"]["Reference"]["located_value_status"],
                "corrected_misread_same_location": r_tr_wd["events"]["corrected_misread_same_location"],
            },
        },
        "D3_recheck_p2_distractor_wrong_owner_gap": {
            "author_selected": auth_out["D3"],
            "reviewer_selected": {k: rev_rc_p2[k] for k in ("selected_page_id", "priority_rank", "priority_code")},
        },
        "D4_union_strict_and_bbox_tag_split": {
            "author": auth_out["D4"],
            "reviewer_3item_union": [r_uc["fields"]["Reference"]["provenance"]["provenance_class"], r_uc["fields"]["Reference"]["end_to_end_located_outcome"]],
        },
        "D5_parity_controls_comparison": {
            "capped_exact_match": {
                "runner_unit_gates_D0": auth_out["D5"]["unit_gates_D0_on_capped_match"],
                "coord_audit_traces_pass": audit_cap["controls_pass"],
                "reviewer_parity_admissible": rev_par_cap["repeat_efficacy_admissible"],
            },
            "tampered_dup_finish_calls_rollbacks": {
                "author_located_parity": auth_out["D5"]["located_parity_on_tampered_dup"],
                "coord_audit_traces_pass": audit_bad["controls_pass"],
                "reviewer_parity_passed": rev_par_bad["passed"],
            },
            "zero_selected_opportunities": {
                "coord_audit_traces_pass": audit_zero["controls_pass"],
                "reviewer_parity_admissible": rev_par_zero["repeat_efficacy_admissible"],
            },
            "lawful_repeat_rollback_control_coupling": {
                "coord_audit_traces_controls_pass": audit_rep_rb["controls_pass"],
                "coord_audit_single_commit_and_alias": audit_rep_rb["checks"]["single_commit_and_alias"],
            },
        },
        "D6_stacked_kpi_selector_divergence_prospective": {
            "author_v2": auth_out["D6"],
            "reviewer_v1_1": {
                "ref": [r_kpi["fields"]["Reference"]["wp49_outcome"], r_kpi["fields"]["Reference"]["end_to_end_located_outcome"]],
                "amt": [r_kpi["fields"]["Amount"]["wp49_outcome"], r_kpi["fields"]["Amount"]["end_to_end_located_outcome"]],
            },
        },
        "D7_recheck_choice_key_mismatch": auth_out["D7"],
        "edge_matrix": {
            "E1_stop_omitted_content": {
                "author": auth_out["edges"]["E1"],
                "reviewer": {
                    "termination": r_omit["termination"],
                    "clean_stop_omitted_flag": r_omit["clean_stop_with_omitted_visible_content"],
                    "omitted_count": r_omit["content_all"]["omitted_or_unlocated_count"],
                },
            },
            "E2_cap_only_prefix": {
                "author": auth_out["edges"]["E2"],
                "reviewer": {
                    "auth": [r_cap["fields"]["Reference"]["wp49_outcome"], r_cap["fields"]["Amount"]["wp49_outcome"]],
                    "prefix": [r_cap["capped_prefix_diagnostic"]["fields"]["Reference"]["located_value_status"], r_cap["capped_prefix_diagnostic"]["fields"]["Amount"]["located_value_status"]],
                },
            },
            "E3_repeated_shared_equal": {
                "author": auth_out["edges"]["E3"],
                "reviewer": {
                    "dup_eq_ref": r_dup["fields"]["Reference"]["located_value_status"],
                    "shared_amt": r_sh["fields"]["Amount"]["wp49_outcome"],
                },
            },
            "E4_wrong_owner_matching_literal": {
                "author": auth_out["edges"]["E4"],
                "reviewer": [r_lwo["fields"]["Amount"]["wp49_outcome"], r_lwo["fields"]["Amount"]["end_to_end_located_outcome"], r_lwo["fields"]["Amount"]["provenance"]["provenance_class"]],
            },
            "E5_lost_added_markers": {
                "author": auth_out["edges"]["E5"],
                "reviewer": {
                    "ref_loc": r_la["fields"]["Reference"]["located_value_status"],
                    "ref_e2e": r_la["fields"]["Reference"]["end_to_end_located_outcome"],
                    "invalid_boxes": r_la["emitted_block_counts"]["invalid_box_blocks"],
                    "spurious_valid_blocks": r_la["spurious_unmatched_valid_blocks"],
                },
            },
            "E6_error_halted": {
                "author": auth_out["edges"]["E6"],
                "reviewer": {
                    "err": r_err["fields"]["Reference"]["wp49_outcome"],
                    "halted": r_hlt["fields"]["Reference"]["wp49_outcome"],
                },
            },
        },
    }


def verify_sealed_oracle_against_commitments() -> dict[str, Any]:
    """Redacted offline check of on-disk sealed input & truth vs committed fingerprints (zero literals)."""
    sealed_dir = PRIVATE_WP50 / "sealed"
    pub_commit = json.loads((HERE / "sealed-commitments.json").read_text(encoding="utf-8"))
    coord_mark = json.loads((DELIVERED_COORD / "docs/coordination/WP-0050/mark-verification.json").read_text(encoding="utf-8"))
    coord_freezes = json.loads((DELIVERED_COORD / "docs/coordination/WP-0050/first-freezes.json").read_text(encoding="utf-8"))

    res_full = oracle_verifier.verify_cohort(
        sealed_dir / "input",
        sealed_dir / "truth.json",
        bg_dir=sealed_dir / "bg",
        proofs_path=sealed_dir / "item-proofs.json",
        expected_pages=6,
        expected_strata_counts={
            "long_termination_stress": 2,
            "spatial_ownership_distractors": 2,
            "readable_recognition_controls": 2,
        },
    )
    res_intr = oracle_verifier.verify_cohort(
        sealed_dir / "input",
        sealed_dir / "truth.json",
        expected_pages=6,
        expected_strata_counts={
            "long_termination_stress": 2,
            "spatial_ownership_distractors": 2,
            "readable_recognition_controls": 2,
        },
    )
    res_full_sha = rev_scorer.canon_hash(res_full)

    # Run author's structural check_truth in isolated subprocess (strictly redacted booleans/error codes only)
    auth_truth_chk = run_author_subproc(
        """
import located as L, w50
td = w50.read_json(PAYLOAD['truth'])
s = L.check_truth(td, images=None)
r = L.check_truth(td, images=PAYLOAD['images'])
print(json.dumps({
    'structural_ok': s['ok'],
    'structural_error_codes': sorted({e for p in s['pages'].values() for e in p['errors']}),
    'heuristic_raster_ok': r['ok'],
    'heuristic_raster_error_codes': sorted({e for p in r['pages'].values() for e in p['errors']}),
    'heuristic_raster_pages_with_err': sum(1 for p in r['pages'].values() if p['errors']),
}))
""",
        {"truth": str(sealed_dir / "truth.json"), "images": str(sealed_dir / "input")},
        timeout=120,
    )

    freeze_payload = {
        "pages_json_sha256": res_full["pages_json_sha256"],
        "truth_json_sha256": res_full["truth_json_sha256"],
        "item_proofs_sha256": sha256_file(sealed_dir / "item-proofs.json"),
        "private_manifest_sha256": sha256_file(sealed_dir / "private-manifest.json"),
        "private_seed_sha256": sha256_file(sealed_dir / "private-seed.json"),
        "private_generator_sha256": sha256_file(sealed_dir / "generate_cohort.py"),
        "pages": [
            {"id": p["id"], "image": p["image"], "image_sha256": p["image_sha256"], "image_bytes": p["image_bytes"]}
            for p in res_full["pages"]
        ],
    }
    live_freeze_sha = sha256_bytes(json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode("utf-8"))

    return {
        "oracle_full_passed": res_full["passed"],
        "oracle_intrinsic_passed": res_intr["passed"],
        "live_freeze_sha_matches_committed": live_freeze_sha == pub_commit["opaque_freeze_sha256"],
        "live_freeze_sha": live_freeze_sha,
        "pages_json_sha_matches_first_freezes": res_full["pages_json_sha256"] == coord_freezes["cohort_artifacts"]["input/pages.json"],
        "truth_json_sha_matches_first_freezes": res_full["truth_json_sha256"] == coord_freezes["cohort_artifacts"]["truth.json"],
        "whole_result_sha_matches_coord_mark_verification": res_full_sha == coord_mark["whole_result_sha256"],
        "image_verified_regions": res_full["total_proof_items_verified"],
        "overlap_pairs": res_full["total_overlap_pairs"],
        "undeclared_ink_pixels": res_full["total_undeclared_ink_pixels"],
        "author_located_truth_compatibility": auth_truth_chk,
    }


def main() -> int:
    report = {
        "schema": "wp50-readiness-cpu-checks/1",
        "reviewer_freeze_commit": REVIEW_FREEZE,
        "author_candidate_commit": AUTHOR_COMMIT,
        "coordinator_release_commit": COORD_COMMIT,
        "git_and_deliveries": check_git_and_deliveries(),
        "isolated_author_cpu": run_isolated_author_cpu_controls(),
        "exposed_dev_real_parsing": qualify_real_parsing_on_exposed_dev(),
        "discrepancies_and_edges": run_adversarial_discrepancy_and_edge_checks(),
        "sealed_oracle_recheck": verify_sealed_oracle_against_commitments(),
    }
    import re
    hex40 = re.compile(r"^[0-9a-f]{40}$")
    def _mask_sha1(x: Any) -> Any:
        if isinstance(x, dict):
            return {k: _mask_sha1(v) for k, v in x.items()}
        if isinstance(x, list):
            return [_mask_sha1(v) for v in x]
        if isinstance(x, str) and hex40.match(x):
            return "<git_sha1>"
        return x

    truth_doc = json.loads((PRIVATE_WP50 / "sealed/truth.json").read_text(encoding="utf-8"))
    leak = rev_scorer.audit_no_secret_leaks(_mask_sha1(report), truth_doc)
    if not leak["passed"]:
        raise RuntimeError(f"Readiness evidence leak check failed: {leak}")
    report["redaction_audit"] = leak

    out_path = HERE / "readiness-cpu-checks.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
