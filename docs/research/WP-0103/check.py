"""CPU-only predictor, work and receipt probes. No weights or runtime state."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.append(str(HERE.parent/"WP-0101"))
import oracle
from proposal import lookup, propose
from design import SCHEDULE, INPUT, SAMPLE, MAX_STEPS, reference, digest, check
from judgment import decisions, judge, counts, visits, status


def walk(ids, k):
    rows = []
    t = 1
    while t<=len(ids):
        row = propose(ids[:t],k)
        rows.append(row)
        # Grade the isolated proposal only after it is recorded.
        t += 1+int(t<len(ids) and row[-1]==ids[t])
    return rows


def fixture(slot, ids, rows):
    case, _, pair = SCHEDULE[slot]
    ref = reference(case)
    sample = SAMPLE[case] if not pair else ()
    tags = []
    saved = {}
    mark = length = 0
    for t,token in enumerate([None]+ids):
        if token==128827:
            mark += 1
            length = 0
        elif token is not None:
            length += 1
        tags.append(dict(guard=dict(scanned=t,marker_cum=mark,page_len=length),
                         raw=None if pair else "a"*64,masked=None if pair else "b"*64))
        if t in sample:
            saved[str(t)]=dict(length=827+t,markers=3+mark,hidden="h",
                               routes=[dict(width=(826+t)//32+1)]*12,
                               state=[dict(page=mark,token=274+length)]*12)
    verdicts = decisions(ids,rows)
    pos = list(visits(rows))
    kept = dict(choices=ids+[1],streamed=ids,text=ref["raw_sha256"],scores=tags,
                rows=saved,hidden=[] if pair else ["h"]*len(ids),end=[len(ids)],prefill=[827],
                refresh=[[827]+list(range(832,827+len(ids),32))]*12)
    stages = {str(t+1):digest(saved[str(t+1)]) for t,_,_,d in rows if t+1 in sample and d is not None}
    checks = [[826+t]*25 for t,_,_,d in rows if d is not None] if SCHEDULE[slot][1]=="C" and not pair else []
    return dict(position_checks=checks, opened=1, first_put=2, closed=3, design=SCHEDULE[slot],retained=kept,rounds=rows,verdicts=verdicts,staged=stages,
                observed_positions=len(pos),graph_calls=[len(pos)//12]*12,
                singleton_forwards=1+verdicts.count("single"),positions_sha256=digest(pos))


def tests():
    for n in range(11):
        for ids in product((2,3),repeat=n):
            for k in (1,2):
                check(lookup(ids,k)==oracle.propose(ids,k),"suffix")
                check(walk(list(ids),k)==oracle.rounds(ids,k),"partition")
    check(lookup((7,7,7),1)==(2,2,7) and lookup((7,7,7),2)==(0,None,None),"overlap")
    for k in (1,2):
        for edge in (1039,1040):
            trail = [11,2,3,8,*range(20,edge),2,3]
            check(propose(trail,k)[-1]==(8 if edge==1039 else None),"expiry")
        for seq in ([7]*4,[7,7,7,2],[2,3,9,3,4,5,2,3,4,5],[0,128827,128828]*12,
                    [128827]*3+[0,13,2,3]*260,[2,3,4]*3, [0], []):
            check(walk(seq,k)==oracle.rounds(seq,k),"future or correction")
    print("4,094 prefix checks and disjoint walks passed, including overlap, expiry, reset and stops")
    controls = {}
    checked = 0
    for i,(case,arm,light) in enumerate(SCHEDULE):
        k = int(arm != "A")
        ref = reference(case)
        ids = ref["token_ids"]
        rows = walk(ids,k) if k else [[t,0,None,None] for t in range(1,len(ids)+1)]
        if k and not light:
            check(rows == oracle.rounds(ids,k),"oracle")
            check(not any(a==b for a,b in zip(ids,ids[1:])),"adjacency")
            print(case,arm,oracle.account(ids,k,rows),digest(rows))
        record = fixture(i,ids,rows)
        check(judge(i,record,controls.get(case),ref) is None,"fixture")
        if case not in controls:
            controls[case] = deepcopy(record["retained"])
        stats = counts(record)
        check(stats["decisions"]==len(ids) and stats["physical"]==len(ids)+stats["misses"],"counts")
        if i==2:
            for change in ("draft","end","discard","score","guard","next","physical","position","stage"):
                bad = deepcopy(record)
                a = bad["retained"]
                if change=="draft":
                    bad["rounds"][0][-1] = 42
                elif change=="end":
                    a["end"] = []
                elif change=="discard":
                    bad["verdicts"][bad["verdicts"].index("miss")] = "hit"
                elif change=="score":
                    a["scores"][53]["raw"] = "f"*64
                elif change=="guard":
                    a["scores"][13]["guard"]["scanned"] += 1
                elif change=="next":
                    a["rows"]["14"]["state"][0]["token"] += 1
                elif change=="physical":
                    bad["graph_calls"][2] -= 1
                elif change=="position":
                    bad["positions_sha256"] = "x"
                else:
                    bad["staged"]["53"] = "z"
                check(judge(i,bad,controls[case],ref) is not None,change)
                checked += 1
        if i==3:
            for site in range(25):
                record["position_checks"][0][site] += 1
                check(judge(i,record,controls[case],ref)=="position snapshots","missed changed read")
                record["position_checks"][0][site] -= 1
        if light:
            record["position_checks"]=[[0]*25]
            check(judge(i,record,controls[case],ref)=="position snapshots","timed snapshots")
        check(status(i,"x")==("difference" if arm=="C" else "inconclusive"), "failure handling")
    check(len(SCHEDULE)==32 and MAX_STEPS>2878, "schedule")
    print("32 receipt fixtures passed. Rejected",checked,"original corruptions, 25 bad sites and 24 timed leaks")


def structural():
    # Verify the full pair arithmetic and cache work against the original, not just a call count.
    import ast
    def extract(path, name):
        return next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    before = extract(HERE.parent/"WP-0100/transaction.py","dual")
    after = extract(HERE/"checked.py","checked_dual")
    check(after.args.args[-2].arg=="p" and after.args.args[-1].arg=="records","extra parameters")
    del after.args.args[-2:]
    after.name=before.name
    class RemoveSnapshots(ast.NodeTransformer):
        def visit_Assign(self,node):
            if ast.unparse(node.targets[0])=="samples":
                return None
            return self.generic_visit(node)
        def visit_If(self,node):
            if ast.unparse(node.test)=="samples is not None":
                return None
            return self.generic_visit(node)
    class HostPosition(ast.NodeTransformer):
        def visit_Call(self,node):
            if ast.unparse(node) in ("pos.item()", "int(pos.item())"):
                return ast.Name(id="p", ctx=ast.Load())
            return self.generic_visit(node)
    check(ast.dump(HostPosition().visit(before))==ast.dump(RemoveSnapshots().visit(after)),"pair algorithm")
    print("Pair AST matches after replacing base reads and excluding diagnostic sample blocks")


if __name__=="__main__":
    structural()
    tests()
    from scoring import controls
    controls()
