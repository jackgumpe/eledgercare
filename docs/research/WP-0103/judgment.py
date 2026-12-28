"""Account for real visits and compare the retained histories. CPU only."""
from functools import lru_cache
from design import SCHEDULE, SAMPLE, PROMPT, digest, check
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent/"WP-0101"))
import oracle


@lru_cache
def expected(ids, policy):
    if policy:
        return oracle.rounds(ids,policy)
    return [[t,0,None,None] for t in range(1,len(ids)+1)]


def decisions(ids, rows):
    return ["single" if d is None else "first-stop" if t==len(ids) else
            "hit" if ids[t]==d else "miss" for t,_,_,d in rows]


def visits(rows):
    for t, _, _, draft in rows:
        for layer in range(12):
            yield layer, PROMPT+t-1
            if draft is not None:
                yield layer, PROMPT+t


def counts(record):
    v = record["verdicts"]
    s, h = v.count("single"), v.count("hit")
    x = v.count("miss")+v.count("first-stop")
    check(len(v)==s+h+x, "unknown verdict")
    return dict(rounds=len(v), single=s, attempts=h+x, hits=h, misses=x,
                physical=s+2*(h+x), decisions=len(v)+h, terminal=v[-1])


def judge(slot, record, baseline, reference):
    case, arm, light = SCHEDULE[slot]
    policy = int(arm != 'A')
    if record["design"] != SCHEDULE[slot]:
        return "schedule"
    a = record["retained"]
    ids = reference["token_ids"]
    n = len(ids)
    if a["choices"] != ids+[1] or a["streamed"] != ids or a["text"] != reference["raw_sha256"]:
        return "reference output"
    if a["prefill"] != [PROMPT] or a["end"] != [n] or len(a["scores"]) != n+1:
        return "callback count"
    if a["refresh"] != [[827]+list(range(832,827+n,32))]*12:
        return "summary refresh"
    rows = expected(tuple(ids), policy)
    if record["rounds"] != rows or record["verdicts"] != decisions(ids, rows):
        return "causal rounds"
    copies = [[PROMPT+t-1]*25 for t,_,_,d in rows if d is not None] if arm == "C" and not light else []
    if record["position_checks"] != copies:
        return "position snapshots"
    if not (record["opened"] < record["first_put"] <= record["closed"]):
        return "first callback"
    stats = counts(record)
    if (stats["decisions"] != n or record["graph_calls"] != [stats["physical"]]*12
            or record["observed_positions"] != stats["physical"]*12
            or record["singleton_forwards"] != stats["single"]+1
            or record["positions_sha256"] != digest(list(visits(rows)))):
        return "work accounting"
    samples = () if light else SAMPLE[case]
    if set(a["rows"]) != set(map(str,samples)) or len(a["hidden"]) != (0 if light else n):
        return "observation coverage"
    stages = record["staged"]
    if set(stages) != {str(t+1) for t,_,_,d in rows if d is not None and t+1 in samples}:
        return "staged coverage"
    for t,_,_,d in rows:
        key = str(t+1)
        if key in stages and t<n and ids[t]==d and stages[key]!=digest(a["rows"][key]):
            return "commit "+key
    if not light and baseline is not None and a!=baseline:
        # Preserve numeric chronology rather than dictionary sort order.
        for i in range(n+1):
            for field in ("rows", "hidden", "scores"):
                left,right = a[field],baseline[field]
                if field=="rows":
                    left,right = left.get(str(i)),right.get(str(i))
                elif field=="hidden":
                    if i==0:
                        continue
                    left,right = left[i-1],right[i-1]
                else:
                    left,right = left[i],right[i]
                if left!=right:
                    return f"retained {field} {i}"
        return "retained metadata"
    if light and (baseline is None or any(a[k]!=baseline[k] for k in a if k not in ("scores","hidden","rows"))):
        return "light metadata"
    marks = page_len = 0
    for i, score in enumerate(a["scores"]):
        if i:
            if ids[i-1]==128827:
                marks += 1
                page_len = 0
            else:
                page_len += 1
        if score["guard"] != dict(scanned=i,marker_cum=marks,page_len=page_len):
            return "page guard "+str(i)
        if any((score[key] is not None if light else len(score[key])!=64) for key in ("raw","masked")):
            return "logit scope"
        if i in samples:
            row = a["rows"][str(i)]
            if (row["length"] != PROMPT+i or row["markers"] != marks+3
                    or len(row["routes"])!=12 or len(row["state"])!=12
                    or any(r["width"]!=(PROMPT+i+31)//32 for r in row["routes"])
                    or row["hidden"]!=a["hidden"][i-1]
                    or any((r["page"],r["token"])!=(marks,274+page_len) for r in row["state"])):
                return "retained state "+str(i)
    if not light and baseline is None and (policy or slot not in (0,4)):
        return "missing baseline"
    return None


def status(slot, issue):
    if not issue:
        return "pass"
    return "difference" if SCHEDULE[slot][1] == "C" else "inconclusive"
