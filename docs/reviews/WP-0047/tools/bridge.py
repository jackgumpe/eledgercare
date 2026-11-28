"""Standalone Stage-1a -> Stage-2 bridge relation with per-delta endpoint predicates (R-F1 / XB1).

eld-rd-reviewer, independent. Stdlib only.
    python -I -S -B bridge.py --cases ../fixtures/bridge-cases.json --out result.json

Relation (scope s, frozen domain K, declared deltas D subset of K, endpoint predicates pi1_k, pi2_k):
  s < 2                      -> status "deferred" (d_bridge = 2 > s): neither P nor U, listed as deferred.
  Plan_2, Rev_2              -> each must be True (False: M static plan; missing: U).
  k in D without both pi1_k, pi2_k frozen -> M  bridge.<k>.undeclared_predicate (a declared delta never
                                 exempts a key from its value predicate; this is the XB1 defect).
  preflight verdict          -> P required (M if M, U if U or missing).
  k in D                      -> pi1_k(x1_k) and pi2_k(x2_k), each three-valued (missing value: U).
  k not in D                  -> x1_k == x2_k typed (either missing: U; differ: M).
Verdict = min over atoms (M < U < P); conflicts and missing atoms are both returned.
Predicates: {"eq": tagged} exact typed value; {"eq_lease": true} present(value == case.lease).
"""
import argparse
import json
from pathlib import Path

RANK = {"M": 0, "U": 1, "P": 2}
STAGE = {"0": 0, "1a": 1, "1b": 1.5, "2": 2, "3": 3}
MISSING = object()


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def pred(spec, x, lease):
    if x is MISSING:
        return "U"
    if "eq" in spec:
        return "P" if same(spec["eq"], x) else "M"
    if spec.get("eq_lease"):
        if lease is None:
            return "U"
        return "P" if same({"state": "present", "value": lease}, x) else "M"
    return "M"


def evaluate(c):
    if STAGE[c.get("scope", "2")] < 2:
        return {"verdict": "deferred", "deferred": ["gate.stage1_to_stage2_bridge"], "conflict_keys": [],
                "missing_keys": []}
    atoms = {}
    for g in ("Plan_2", "Rev_2"):
        v = c.get(g, MISSING)
        atoms[f"bridge.{g}"] = "U" if v is MISSING else ("P" if v is True else "M")
    deltas = c.get("declared_deltas", {})
    pre, s2 = c.get("preflight", MISSING), c.get("stage2", MISSING)
    pv = MISSING if pre is MISSING else pre.get("verdict", MISSING)
    atoms["bridge.preflight_verdict"] = "U" if pv is MISSING or pv == "U" else ("P" if pv == "P" else "M")
    p1 = {} if pre is MISSING else pre.get("projection", {})
    p2 = {} if s2 is MISSING else s2.get("projection", {})
    domain = c.get("domain") or sorted(set(p1) | set(p2) | set(deltas))
    for k in domain:
        x1, x2 = p1.get(k, MISSING), p2.get(k, MISSING)
        if k in deltas:
            d = deltas[k] or {}
            if "stage1a" not in d or "stage2" not in d:
                atoms[f"bridge.{k}.undeclared_predicate"] = "M"
                continue
            atoms[f"bridge.{k}.stage1a_endpoint"] = pred(d["stage1a"], x1, c.get("lease"))
            atoms[f"bridge.{k}.stage2_endpoint"] = pred(d["stage2"], x2, c.get("lease"))
        else:
            atoms[f"bridge.{k}"] = "U" if x1 is MISSING or x2 is MISSING else ("P" if same(x1, x2) else "M")
    verdict = min(atoms.values(), key=RANK.__getitem__)
    return {"verdict": verdict, "conflict_keys": sorted(k for k, v in atoms.items() if v == "M"),
            "missing_keys": sorted(k for k, v in atoms.items() if v == "U")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cases = json.loads(Path(a.cases).read_bytes())["cases"]
    res = {cid: evaluate(c) for cid, c in cases.items()}
    Path(a.out).write_text(json.dumps({"schema": "wp47-claude-bridge-result/1", "results": res}, indent=1,
                                      sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v["verdict"] for k, v in res.items()}))


if __name__ == "__main__":
    main()
