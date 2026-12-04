"""Verify the scorer's phase adapter against the frozen schedule without access to the answer key or OCR text."""
import argparse
import ast
from collections import Counter
import importlib.util
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def verify(packet, reviewer):
    spec = importlib.util.spec_from_file_location("wp50_frozen_scorer", reviewer/"wp50_scorer.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tree = ast.parse((reviewer/"score_primary_wp50.py").read_bytes())
    candidates = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name=="_phase_first_classify"]
    if len(candidates)!=1:
        raise ValueError("Ambiguous reviewer adapter")
    func = candidates[0]
    func.returns = None
    for arg in func.args.args:
        arg.annotation = None
    scope = {"orig_classify":module.classify_record_role}
    exec(compile(ast.Module(body=[func],type_ignores=[]),"<reviewed role adapter>","exec"), scope)
    frozen, adapted, assigned = Counter(),Counter(),Counter()
    plans = {r["unit"]:r for r in read(packet/"admission-freeze.json")["study_family_units"]}
    for segment in read(packet/"primary-freeze.json")["order"]:
        plan = plans[segment["unit"]]
        ret = read(packet/"returns"/(segment.get("native_unit",segment["unit"])+".json"))
        projection = ret["opaque_native_rows"]
        assert projection["stream_sha256"]==segment["raw_sha256"]
        assert len(projection["rows"])==9
        for i,r in enumerate(projection["rows"]):
            if i==0:
                assert r["warm"] is False and r["label"]=="warmup"
                expected="warmup"
            else:
                s=plan["ordered_conditions"][i-1]
                ck="theta0-stock" if s["checkpoint"]=="theta0" else "fitted"
                assert (r["page_id"],r["image_sha256"],r["checkpoint"],r["arm"])==(plan["page_id"],plan["image_sha256"],ck,s["arm"])
                assert r["phase"]=="wp50-primary" and r["label"]=="P" and r["warm"] is True
                expected="primary"
            a=module.classify_record_role(r)
            b=scope["_phase_first_classify"](r)
            assert b==expected
            frozen[a]+=1; adapted[b]+=1; assigned[expected]+=1
    return {"pre_outcome_scorer_roles":dict(frozen), "post_opening_adapter_roles":dict(adapted),
            "independent_assignment_from_pre_run_schedule":dict(assigned), "rows_checked":sum(assigned.values()),
            "scope":"Every original row was checked using only its public metadata and raw stream commitment. Parsing, field values and outcomes were unavailable to this check."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("packet","reviewer","new_output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    data=verify(a.packet,a.reviewer)
    with a.new_output.open("x",encoding="utf8",newline="\n") as f:
        json.dump(data,f,indent=2)
        f.write("\n")
