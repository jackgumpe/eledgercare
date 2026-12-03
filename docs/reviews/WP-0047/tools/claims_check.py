"""Read-only check of specific author claims against original raw evidence of both routes.

eld-rd-reviewer, post-comparison (WP-0047 /002 preparation). For each run directory it derives:
  * the number of DISTINCT ordinary-token Python processes (recorder P1, unit supervisors P2, workers P3);
  * job_total_processes per edge versus observed creation/debug events (is conhost observed or inferred?);
  * the coarse/precise FILETIME bracket variants per creation edge;
  * real exit codes behind every error-*.json file;
  * the OS-7 propagation chain (recorder receipt -> P2 own capture -> P3 launch env -> P3 child env).
Output holds counts, booleans and sha256 of instance identities only.
    python -I -S -B claims_check.py --run claude=<dir> --run gemini=<dir> --out <public json>
"""
import argparse
import hashlib
import json
from pathlib import Path

UNITS = ["u01", "u02", "c01", "c02", "c03"]
OS7 = ["ComSpec", "NUMBER_OF_PROCESSORS", "OS", "PATHEXT", "PROCESSOR_ARCHITECTURE", "SystemRoot", "windir"]


def load(p):
    return json.loads(Path(p).read_bytes())


def h(x):
    return hashlib.sha256(json.dumps(x).encode()).hexdigest()


def one(run):
    run = Path(run)
    p1, p2, p3, tok = set(), set(), set(), []
    edges, exits, chain = {}, {}, {}
    rec = load(run / "os-passthrough-receipt.json")["os_passthrough_7"]
    for u in UNITS:
        arm = run / u
        out, ch = load(arm / "supervisor-call.json"), load(arm / "child-call.json")
        sp, wk = load(arm / "supervisor.json"), load(arm / "worker.json")
        sc = load(arm / "scorer.json")
        p1.add(h(out["caller"]))
        p2.add(h(out["returned_instance"]))
        p3.add(h(ch["returned_instance"]))
        tok += [sc.get("outer_token"), sp.get("token"), wk.get("token")]
        for name, t in (("outer", out), ("worker", ch)):
            birth = t["returned_instance"][1]
            pids = t.get("debug_event_pids") or [e[1] for e in t.get("events", [])]
            edges[f"{u}.{name}"] = {
                "job_total_processes": t.get("job_total_processes"), "create_events": t.get("create_events"),
                "debug_pids_all_child": all(p == t["child_pid"] for p in pids), "debug_events": len(pids),
                "process_image_enumeration_recorded": any(k in t for k in ("job_process_ids", "job_processes", "conhost")),
                "bracket_coarse_before_precise_after": t["call_ft_coarse"] <= birth <= t["returned_ft_precise"],
                "bracket_precise_before_precise_after": t["call_ft_precise"] <= birth <= t["returned_ft_precise"],
                "birth_le_returned_coarse": birth <= t["returned_ft_coarse"],
                "exit_code": t["exit"][0]}
        ew = load(arm / "error-worker.json") if (arm / "error-worker.json").is_file() else None
        es = load(arm / "error-supervisor.json") if (arm / "error-supervisor.json").is_file() else None
        exits[u] = {"worker_exit_code_observed": ch["exit"][0], "supervisor_exit_code_observed": out["exit"][0],
                    "error_worker_is_SystemExit0": bool(ew) and ew["error"].rstrip().endswith("SystemExit: 0"),
                    "error_supervisor_is_SystemExit0": bool(es) and es["error"].rstrip().endswith("SystemExit: 0")}
        st = load(arm / "members" / "cut1a-startup.json")["environment"]["win32_raw_env"]
        chain[u] = {k: {"p2_equals_recorder": sp.get("supervisor_os_7", {}).get(k) == rec.get(k),
                        "p3_launch_equals_recorder": ch["environment"].get(k) == rec.get(k),
                        "p3_child_equals_recorder": st.get(k) == rec.get(k)} for k in OS7}
    pathext = rec.get("PATHEXT")
    return {"distinct_python_processes": {"recorder_P1": len(p1), "supervisors_P2": len(p2), "workers_P3": len(p3),
                                          "total": len(p1) + len(p2) + len(p3)},
            "token_records": len(tok), "all_tokens_ordinary": all(t == {"integrity_rid": 8192, "elevated": 0, "effective_admin": False} for t in tok),
            "edges": edges, "exit_codes_and_error_files": exits, "os7_propagation": chain,
            "route_PATHEXT": pathext, "route_PATHEXT_entries": len(pathext.split(";")) if pathext else None,
            "route_PATHEXT_sha256": hashlib.sha256(pathext.encode()).hexdigest() if pathext else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {"schema": "wp47-claude-claims-check/1"}
    for spec in a.run:
        name, path = spec.split("=", 1)
        res[name] = one(path)
    Path(a.out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    for name in res:
        if name == "schema":
            continue
        r = res[name]
        print(name, r["distinct_python_processes"], r["token_records"], r["all_tokens_ordinary"],
              {k: (v["job_total_processes"], v["create_events"], v["debug_pids_all_child"], v["birth_le_returned_coarse"],
                   v["bracket_coarse_before_precise_after"]) for k, v in r["edges"].items()},
              {k: (v["worker_exit_code_observed"], v["supervisor_exit_code_observed"], v["error_worker_is_SystemExit0"],
                   v["error_supervisor_is_SystemExit0"]) for k, v in r["exit_codes_and_error_files"].items()},
              all(all(all(x.values()) for x in u.values()) for u in r["os7_propagation"].values()), r["route_PATHEXT_entries"])


if __name__ == "__main__":
    main()
