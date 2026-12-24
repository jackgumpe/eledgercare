"""Join CPU requests to the captured process stream, never treat unmatched time as proof of idleness."""
from collections import Counter
import gzip
import struct
from placement import HISTORY,read,require,sha,TRACE
from topology import LO,HI,brackets


def unpack(folder,t):
    seal=t["activity"]
    packed=(folder/"activity.u64.gz").read_bytes()
    require(sha(packed)==seal["sha256"] and 0<seal["rows"]<=800000,"activity seal")
    raw=gzip.decompress(packed)
    require(len(raw)==56*seal["rows"] and sha(raw)==seal["uncompressed_sha256"],"activity size")
    return struct.iter_unpack("<7Q",raw)


def split(prev,entry,leave,start):
    """Three mutually exclusive parts of a same-stream gap."""
    require(entry<=leave and prev<=start and entry<=start,"gap order")
    a=max(entry,prev)
    b=min(max(leave,a),start)
    return a-prev,b-a,start-b


def read_parts(x,y,q,m,n,begin,done):
    require(x<=begin<=m<=n<=done<=y and q<=m,"read interval")
    beta=max(0,q-x)
    return [beta,m-max(x,q),n-m,y-n]


def analyze(folder,t,archive=False):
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
    return reconcile(unpack(folder,t),t["tid"],edges[LO],edges[HI],spans,arg)


def reconcile(records,tid,lo,hi,counts,arg):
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
    require(per_kind==Counter(upload=24,count=88,choice=8) and len(sync)==len(copies),"copy census")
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


def historical():
    require(sha((HISTORY/"trace-20.json").read_bytes())==TRACE,"prior identity")
    return analyze(HISTORY,read(HISTORY/"trace-20.json"),True)
