"""Supplement only. Replay both actual page guards and validate per-step copies before rejoining."""
from pathlib import Path
import ast
from collections import Counter
import inspect
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from placement import HISTORY,PLAN,ROOT,read,require,sha
import report,measure,timeline
from measure import pairs,decision
from timeline import unpack,split,read_parts,LO,HI,brackets

SOURCE="f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f"
PRIOR="4ffd9cbfa783ebb5c32845309fe58f9417f2ac6a993d1d3b676ae21a5713e32c"
RELEASE="f7942fe07fb737c5ff4e24772536cf17cab47de6"
FROZEN="5809cf08735555e3cb48a1280c45c840c155e790"


def guards():
    p=ROOT/"research/astra/sources/hf-modeling_unlimitedocr.py.txt"
    require(sha(p.read_bytes())==SOURCE,"guard source")
    nodes=[n for n in ast.parse(p.read_bytes()).body if isinstance(n,ast.FunctionDef)
           and n.name in ("_uocr_page_count_guard","_uocr_no_repeat_ngram")]
    require(len(nodes)==2,"guard functions")
    env={}
    exec(compile(ast.Module(nodes,type_ignores=[]),str(p),"exec"),env)
    return env["_uocr_page_count_guard"],env["_uocr_no_repeat_ngram"]


class Sink:
    def __init__(self):
        self.writes=[]

    def __setitem__(self,index,value):
        require(type(index) is int and index==1 and value==float("-inf"),"unexpected write")
        self.writes.append(index)


def predictions(output,t):
    page,repeat=guards()
    ids=output["token_ids"]
    cfg=output["kwargs"]
    require(len(ids)==210 and [e[1] for e in t["choices"]]==ids+[1] and output["expected"]==3
            and output["stop"]=="stop" and cfg["page_count_guard"] and cfg["max_page_tokens"]==20000
            and cfg["no_repeat_ngram_size"]==35 and cfg["ngram_whitelist_token_ids"] is None
            and cfg["ngram_window"]==1024,"control stream")
    state=dict(scanned=0,marker_cum=0,page_len=0)
    pred=[]
    for length in range(len(ids)+1):
        log=Sink()
        prefix=ids[:length]
        repeat(log,prefix,35,1024,set())
        if LO<length<=HI:
            require(not log.writes,"other guard")
        page(log,prefix,3,128827,1,20000,state)
        if LO<length<=HI:
            require(len(log.writes)==int(prefix.count(128827)<3),"guard equation")
            pred.append(len(log.writes))
    return pred


def check_transfers(chunks,pred):
    require(len(chunks)==len(pred)==8 and all(v in (0,1) for v in pred),"windows")
    for transfers,write in zip(chunks,pred,strict=True):
        expected=[(1,8)]*2+[(2,512)]*11+[(1,4)]*write+[(2,8)]
        require([(a,b) for _,a,b in sorted(transfers)]==expected,"step copies")
    return 16+sum(pred)


def census(folder,index):
    t=read(folder/f"trace-{index}.json")
    stock=folder/f"output-{index}.json"
    if index==20:
        require(sha(stock.read_bytes())==PRIOR,"historical return")
    output=read(stock)
    pred=predictions(output,t)
    times=[x[0] for x in t["choices"]]
    chunks=[[] for _ in pred]
    for k,a,b,lane,info,c,aux in unpack(folder,t):
        if k!=2 or aux==8 or a>=times[HI] or b<=times[LO]:
            continue
        hits=[i for i in range(LO,HI) if times[i]<=a<=b<=times[i+1]]
        require(len(hits)==1,"transfer boundary")
        chunks[hits[0]-LO].append((a,aux,info))
    n=check_transfers(chunks,pred)
    return dict(marker_offsets=[j for j,x in enumerate(output["token_ids"]) if x==128827],
                stop_writes=pred,uploads=n,reads=96,stream_syncs=n+96)


def negative_controls():
    def fixture(x):
        seq=[(1,8)]*2+[(2,512)]*11+[(1,4)]*x+[(2,8)]
        return [(j,a,b) for j,(a,b) in enumerate(seq)]
    for pred in [[1]*8,[0]*8,[1]*3+[0]*5]:
        data=[fixture(v) for v in pred]
        require(check_transfers(data,pred)==16+sum(pred),"constructed transitions")
        for bad in (data[:-1],[data[0][:-1]]+data[1:],
                    [fixture(1-pred[0])]+data[1:], [data[0]+[(77,1,4)]]+data[1:],
                    [data[0][1:]]+data[1:]):
            try:
                check_transfers(bad,pred)
            except RuntimeError:
                continue
            raise AssertionError("mismatched copies admitted")


def analyze(folder,t,uploads,archive=False):
    edges=[v[0] for v in t["choices"]]
    if archive:
        spans=[]
        for pos in range(1021,1029):
            row=t["marks"][str(pos)]
            spans.extend((x,y) for (x,k),(y,h) in zip(row,row[1:]) if (k,h)==("count","dispatch"))
    else:
        spans=[(x,y) for i,j,x,y in brackets(t) if LO<=i<HI and j<11]
    require(len(spans)==88,"count population")
    arg=None if archive else [(x,y) for i,j,x,y in brackets(t) if LO<=i<HI and j==11]
    return reconcile(unpack(folder,t),t["tid"],edges[LO],edges[HI],spans,arg,uploads)


def reconcile(records,tid,lo,hi,counts,arg,uploads):
    api,device,sync={},[],[]
    for k,a,b,lane,info,c,aux in records:
        require(1<=k<=5 and 0<a<=b,"row")
        if a>=hi or b<=lo:
            continue
        if k in (1,2,3):
            require(k in (1,2) and lo<=a<=b<=hi and c>0,"device boundary")
            device.append((a,b,c,k,info,aux,lane))
        elif k==4 and info in (41,211,131):
            require(aux==0 and lane==tid and lo<=a<=b<=hi and c>0,"runtime boundary")
            if info==131:
                sync.append((a,b))
            else:
                require(c not in api,"duplicate launch")
                api[c]=(a,b,info)
    device.sort()
    require(len({r[-1] for r in device})==1 and len({r[2] for r in device})==len(device)==len(api)
            and api.keys()=={d[2] for d in device},"one stream and complete launch pairing")
    parts=[0]*3
    work=Counter()
    last=prev_exit=lo
    previous_kernel=None
    queued=0
    kernel_count=0
    copies=[]
    per_kind=Counter()
    for i,(a,b,c,k,info,aux,lane) in enumerate(device):
        enter,leave,cb=api[c]
        require(cb==(211 if k==1 else 41) and prev_exit<=enter<=a and last<=a,"launch ordering")
        prev_exit=leave
        if i:
            pieces=split(last,enter,leave,a)
            parts=[x+y for x,y in zip(parts,pieces)]
        if k==1:
            require(aux==0,"kernel device")
            queued+=int(previous_kernel is not None and previous_kernel>enter)
            kernel_count+=1
            previous_kernel=b
            work["kernel"]+=b-a
        else:
            require(aux in (1,2,8),"copy direction")
            work["copy"]+=b-a
            if aux!=8:
                if aux==2:
                    require(i and device[i-1][3]==1 and info in (512,8),"read predecessor")
                copies.append((enter,leave,a,b,aux,info,previous_kernel,api[device[i-1][2]][0] if i else None))
                per_kind["upload" if aux==1 else "count" if info==512 else "choice"]+=1
        last=b
    duration=hi-lo
    borders=device[0][0]-lo+hi-last
    require(sum(work.values())+sum(parts)+borders==duration,"time partition")
    require(per_kind==Counter(upload=uploads,count=88,choice=8) and len(sync)==len(copies),"copy census")
    count_obs=[]
    choice_obs=[]
    sync_ns=copy_api_ns=0
    for i,((enter,leave,m,n,aux,size,q,prior_launch),(s,e)) in enumerate(zip(copies,sorted(sync),strict=True)):
        require(leave<=s<=e and n<=e and (i+1==len(copies) or e<=copies[i+1][0]),"sync order")
        sync_ns+=e-s
        copy_api_ns+=leave-enter
        if aux==2:
            if size==512:
                x,y=counts[len(count_obs)]
                require(prior_launch<=x,"pre-read launch")
                count_obs.append(read_parts(x,y,q,m,n,enter,e))
            elif arg is not None:
                x,y=arg[len(choice_obs)]
                choice_obs.append(read_parts(x,y,q,m,n,enter,e))
    require(len(count_obs)==88 and (arg is None or len(choice_obs)==8),"handoff coverage")
    times=[sum(v) for v in zip(*count_obs)]
    count_ns=sum(y-x for x,y in counts)
    require(sum(times)==count_ns and kernel_count>1,"read totals")
    # First kernel has no in-window predecessor and is excluded from this fraction.
    prediction=10*queued<kernel_count-1 and 2*times[0]<count_ns
    opposite=2*queued>kernel_count-1 or 2*times[0]>count_ns
    return dict(window_ns=duration,kernels=kernel_count,queued=queued,work_ns=dict(work),
                gaps_ns=parts,borders_ns=borders,stream=device[0][-1],host_copies=dict(per_kind),
                sync_ns=sync_ns,host_copy_api_ns=copy_api_ns,count_ns=count_ns,count_split_ns=times,
                counts_with_backlog=sum(x[0]>0 for x in count_obs),
                choice_split_ns=[sum(v) for v in zip(*choice_obs)],prediction=prediction,opposite=opposite)


def summarize(folder,rows,uploads):
    groups=pairs(rows)
    findings={k:decision(groups,k) for k in ("elapsed_ns","decode_ns","read_ns")}
    captured=analyze(folder,read(folder/"trace-79.json"),uploads)
    require(captured["window_ns"]==rows[79]["window_ns"],"captured interval")
    archive=timeline.historical()
    # Side controls stay outside the topology comparison.
    q=[(70,71),(73,72),(75,74),(76,77)]
    changes=[rows[y]["decode_ns"]-rows[x]["decode_ns"] for x,y in q]
    ready=[rows[y]["ready"] for _,y in q]
    probes=dict(ready=ready,query_extra_ns=changes,probe_ns=[rows[y]["query_ns"] for _,y in q],
                clock_extra_ns=[rows[x]["decode_ns"]-rows[y]["decode_ns"] for x,y in [(3,2),(68,69)]],
                trace_extra_ns=rows[79]["window_ns"]-rows[78]["window_ns"])
    return dict(pages=rows,contrasts=findings,prior=archive,activity=captured,probes=probes)


def identity():
    # Limit the changes to passing an upload count and replacing that single constant.
    ref=inspect.getsource(timeline.reconcile).replace("counts,arg):","counts,arg,uploads):").replace(
        "Counter(upload=24","Counter(upload=uploads")
    require(inspect.getsource(reconcile)==ref,"join differs")
    ref=inspect.getsource(timeline.analyze).replace("folder,t,archive=False","folder,t,uploads,archive=False").replace(
        "spans,arg)","spans,arg,uploads)")
    require(inspect.getsource(analyze)==ref,"window differs")
    ref=inspect.getsource(measure.summarize).replace("def summarize(folder,rows):","def summarize(folder,rows,uploads):").replace(
        'timeline.analyze(folder,read(folder/"trace-79.json"))','analyze(folder,read(folder/"trace-79.json"),uploads)')
    require(inspect.getsource(summarize)==ref,"other measures differ")


def replay():
    identity()
    negative_controls()
    folder=HERE/"evidence"
    seals=read(PLAN/"checks.json")
    require({f.name:sha(f.read_bytes()) for f in folder.iterdir()}==seals["files"] and
            len(seals["files"])==489,"inventory")
    release=read(PLAN/"release.json")
    require(seals["source"]==release["source"]==FROZEN and
            seals["release_revision"]==read(folder/"return.json")["release_commit"]==RELEASE and
            seals["matches_before_and_after"]=={k:release[k] for k in ("installed","preflight","rasters")},
            "release and preflight")
    status=read(PLAN/"primary-status.json")
    require(status["primary"]=="withheld" and status["failure"]=="copy census","primary status")
    pages=report.audit(folder)
    try:
        measure.summarize(folder,pages)
    except RuntimeError as e:
        require(str(e)==status["failure"],"different failure")
    else:
        raise AssertionError("primary failure missing")
    old=census(HISTORY,20)
    current=census(folder,79)
    require(old["uploads"]==24 and analyze(HISTORY,read(HISTORY/"trace-20.json"),old["uploads"],True)
            ==timeline.historical(),"archive unchanged")
    result=summarize(folder,pages,current["uploads"])
    result.update(primary="withheld",analysis="retrospective",prior_census=old,current_census=current)
    return result


if __name__=="__main__":
    data=replay()
    summary=PLAN/"supplement.json"
    if summary.exists():
        require(read(summary)==json.loads(json.dumps(data)),"supplement changed")
    if sys.argv[1:]==["--brief"]:
        print("Primary withheld. Reproduced copy census failure. 489 seals verified.")
        print(data["prior_census"],data["current_census"])
        for key,test in data["contrasts"].items():
            print(key,test["repeat"],test["veto"])
            for name,r in test["results"].items():
                print(name,r["decision"],r["median"],r["m"],r["hurdle"])
        for k in ("prior","activity","probes"):
            print(k,data[k])
    else:
        print(json.dumps(data,indent=2))
