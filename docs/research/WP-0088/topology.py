"""Issuer-only affinity during decode. No extra synchronization inside the model."""
from pathlib import Path
from time import monotonic_ns as now, thread_time_ns
import ctypes
import gc
import os
import sys
import threading

from placement import SCHEDULE,MASKS,TOPOLOGY,ALL,N
from audit import require
from chronology import Clock

# Position 1024 refreshes one table. Include two guard steps at either end of the trace.
START, LO, HI, END = 192,194,202,204
CPU = ctypes.CDLL(None).sched_getcpu
CPU.restype=ctypes.c_int
CPU.argtypes=[]


def allowed():
    return sorted(os.sched_getaffinity(0))


def parse_list(s):
    values=[]
    for item in s.strip().split(","):
        bits=list(map(int,item.split("-")))
        values.extend(range(bits[0],bits[-1]+1))
    return sorted(values)


def inspect_host():
    root=Path("/sys/devices/system/cpu")
    require(parse_list((root/"online").read_text())==allowed()==ALL,"CPU availability")
    for c in ALL:
        path=root/f"cpu{c}"
        require(parse_list((path/"topology/thread_siblings_list").read_text())==TOPOLOGY["cores"][c%6],
                "sibling topology")
        cache=path/"cache/index3"
        require((cache/"level").read_text().strip()=="3" and
                parse_list((cache/"shared_cpu_list").read_text())==TOPOLOGY["l3"][(c%6)//3],"L3 topology")
    return TOPOLOGY


def snapshot():
    tick=now()
    fields={}
    for line in Path("/proc/thread-self/sched").read_text().splitlines():
        k,_,v=line.partition(":")
        if k.strip() in ("se.nr_migrations","nr_voluntary_switches","nr_involuntary_switches"):
            fields[k.strip().split(".")[-1]]=int(v)
    require(len(fields)==3,"scheduler counters")
    _,wait,_=map(int,Path("/proc/thread-self/schedstat").read_text().split())
    fields.update(cpu_ns=thread_time_ns(),runqueue_ns=wait,
                  collections=sum(g["collections"] for g in gc.get_stats()))
    return dict(begin=tick,end=now(),mask=allowed(),values=fields)


def tasks():
    return {int(path.name) for path in Path("/proc/self/task").iterdir()}


def new_masks(before):
    flags=[]
    for tid in sorted(tasks()-before):
        try:
            flags.append(sorted(os.sched_getaffinity(tid)))
        except ProcessLookupError:
            pass
    return flags


class Binding:
    def __init__(self,mask):
        self.mask=mask
        self.saved=allowed()
        require(self.saved==ALL and mask in MASKS,"initial mask")
        self.active=False
        self.data={}

    def bind(self):
        require(not self.active and not self.data and allowed()==self.saved,"unexpected affinity")
        self.threads=tasks()
        self.active=True
        os.sched_setaffinity(0,self.mask)
        require(allowed()==self.mask,"bind")
        self.data["entry"]=snapshot()

    def restore(self):
        if self.active:
            os.sched_setaffinity(0,self.saved)
            self.active=False
            self.data["restored"]=allowed()
            self.data["new_threads"]=new_masks(self.threads)
            require(all(x==ALL for x in self.data["new_threads"]),"inherited mask")
            require(self.data["restored"]==self.saved,"affinity return")

    def finish(self):
        require(self.active,"missing binding")
        try:
            self.data["exit"]=snapshot()
            require(allowed()==self.mask,"mask drift")
        finally:
            self.restore()


class Handoffs(Clock):
    def __init__(self,slot,codes,stream,activity):
        super().__init__(codes)
        self.gen=codes["gen"]
        self.experts=codes["experts"]
        self.mode=SCHEDULE[slot][1]
        self.affinity=Binding(MASKS[slot])
        self.tid=threading.get_native_id()
        self.stream=stream
        self.activity=activity
        require((activity is not None)==(self.mode=="G") and (stream is not None)==(self.mode=="Q"),"mode")
        self.cpus,self.marks,self.queries,self.span=[],[],[],[]
        if self.mode!="F":
            self.mapping[self.gen].add(1176)
            self.mapping[self.experts]={790,792}
        for code,labels in self.mapping.items():
            require(labels<={n for _,_,n in code.co_lines()},"handoff anchors")

    def line(self,code,n):
        if n not in self.mapping[code]:
            return sys.monitoring.DISABLE
        stamp=now()
        if code is self.gen and n==1177:
            loc=sys._getframe(1).f_locals
            j=len(self.choices)
            require(self.tid==threading.get_native_id() and loc["step"]==j,"issuer")
            self.choices.append([stamp,loc["nxt"],j])
            if j==0:
                self.affinity.bind()
            self.cpus.append(CPU())
            if j==N:
                self.affinity.finish()
            if self.activity:
                if j==START:
                    self.activity.start()
                    self.span.append(now())
                elif j==END:
                    self.span.append(now())
                    self.activity.stop()
        elif code is self.gen or code is self.experts:
            if self.choices:
                self.marks.append((n,stamp))
                if self.stream is not None and n!=792:
                    ready=self.stream.query()
                    self.queries.append([ready,now()])
        else:
            self.prefill.append(stamp)

    def __exit__(self,*args):
        try:
            self.affinity.restore()
        finally:
            try:
                super().__exit__(*args)
            finally:
                if self.activity and self.activity.running:
                    self.activity.stop()

    def export(self,folder):
        return dict(policy=self.affinity.data,cpus=self.cpus,tid=self.tid,
                    events=self.marks,queries=self.queries,span=self.span,
                    activity=self.activity.publish(folder) if self.activity else None)


def brackets(t):
    # Each of 11 count reads ends at 792. The greedy scalar ends at choice 1177.
    marks=t["events"]
    for i,edge in enumerate(t["choices"][1:]):
        row=marks[23*i:23*(i+1)]
        require([v[0] for v in row]==[790,792]*11+[1176],"read order")
        stamps=[v[1] for v in row]+[edge[0]]
        require(t["choices"][i][0]<stamps[0] and all(x<y for x,y in zip(stamps,stamps[1:])),"brackets")
        for j,(a,b) in enumerate(zip(stamps[::2],stamps[1::2],strict=True)):
            yield i,j,a,b


def validate(t,slot):
    data=t["policy"]
    a,b=data["entry"],data["exit"]
    mask=MASKS[slot]
    edges=t["choices"]
    require(a["mask"]==b["mask"]==mask and data["restored"]==ALL and
            all(x==ALL for x in data["new_threads"]) and len(t["cpus"])==N+1 and set(t["cpus"])<=set(mask),"affinity evidence")
    require(edges[0][0]<=a["begin"]<=a["end"]<edges[1][0] and edges[-1][0]<=b["begin"]<=b["end"]
            and a["values"].keys()==b["values"].keys()
            and all(b["values"][k]>=v>=0 for k,v in a["values"].items()),"counter interval")
    mode=SCHEDULE[slot][1]
    require(len(t["events"])==(0 if mode=="F" else N*23) and
            len(t["queries"])==(N*12 if mode=="Q" else 0),"probes")
    if mode!="F":
        for i,j,x,y in brackets(t):
            if mode=="Q":
                flag,end=t["queries"][12*i+j]
                require(type(flag) is bool and x<end<y,"query shape")
    if mode=="G":
        u,v=t["span"]
        require(edges[START][0]<=u<edges[LO][0]<edges[HI][0]<v<edges[END+1][0] and t["activity"],"capture")
    else:
        require(not t["span"] and t["activity"] is None,"unplanned activity")
