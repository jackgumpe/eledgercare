"""Compare three complete diagnostic calls directly. Timed calls retain only token clocks."""
from hashlib import sha256
import sys
from time import monotonic_ns

import bench
from audit import require
from series import DEPTH, P, N, STAGES, GATES, REFRESH
from reuse import Request

TOOL = 3


def exact(x):
    if x is None:
        return ("none",b"")
    shape = str((tuple(x.shape),str(x.dtype),str(x.device)))
    return shape,x.detach().contiguous().view(bench.torch.uint8).cpu().numpy().tobytes()


class Parity:
    """Record stock, compare both methods, retain only CPU refresh inputs until replay."""
    def __init__(self):
        self.completed = 0
        self.samples = []
        self.reference = []
        self.captured = None
        self.passed = False

    def begin(self,slot):
        require(slot==self.completed+1 and slot in GATES and not self.passed
                and ((slot==1 and not self.reference and self.captured is None)
                     or (slot>1 and self.captured and len(self.reference)==3*N*DEPTH)), "parity order")
        self.slot = slot
        self.cursor = 0
        self.hist = [None]*DEPTH
        self.digests = [sha256() for _ in range(DEPTH)]

    def observe(self,stage,loc,value):
        visit,j = divmod(self.cursor,len(STAGES))
        step,i = divmod(visit,DEPTH)
        p = P+step
        require(step<N and stage==STAGES[j],"parity chronology")
        if stage=="scores":
            k = loc["idx_k"]
            require(loc["q_pos"].item()==p and k.shape==(1,p+1,128), "parity position")
            if step:
                bench.same(k[:,:-1],self.hist[i],"non-append router history")
            self.hist[i] = k
            if self.slot==1:
                summary, presence = loc["k_bar"],loc["chunk_valid"]
                if p in REFRESH:
                    self.samples.append((i,p,k.detach().cpu().clone(),summary[:,:-1].detach().cpu().clone()))
            else:
                summary, presence = loc["engine"].table
            fields = (loc["idx_q"],k[:,-1:] if step else k,summary[:,:-1],presence,value)
        elif stage=="decisions":
            fields = (loc["block_cand"],*value)
        else:
            fields = (value,)
        actual = tuple(exact(x) for x in fields)
        if self.slot==1:
            self.reference.append(actual)
        else:
            expected = self.reference[self.cursor]
            for field,(a,b) in enumerate(zip(actual,expected,strict=True)):
                require(a==b,f"layer {i} position {p} {stage} field {field}")
        for header,data in actual:
            self.digests[i].update(header.encode()+b"\0"+len(data).to_bytes(8,"little"))
            self.digests[i].update(data)
        self.cursor += 1

    def finish(self):
        require(self.cursor==len(STAGES)*N*DEPTH,"incomplete parity")
        self.hist.clear()
        hashes = [d.hexdigest() for d in self.digests]
        if self.slot==1:
            self.captured = hashes
        else:
            require(hashes==self.captured,"tensor receipt")
            if self.slot==3:
                self.reference.clear()
                self.passed = True
        self.completed = self.slot
        return dict(stages=list(STAGES),per_layer=[N]*DEPTH,visits=N*DEPTH,
                    prefix_extensions=(N-1)*DEPTH,compared=self.slot>1,digests=hashes)


class Clock:
    def __init__(self,slot,codes,parity):
        self.edges = []
        self.parity = None
        self.gen = codes["gen"]
        self.targets = {}
        if slot in GATES:
            self.parity = parity
            parity.begin(slot)
            self.targets = {(codes["score"] if slot==1 else Request.score.__code__):"scores",
                            codes["select"]:"decisions",codes["attend"]:"attention"}

    def line(self,code,line):
        if line!=1177:
            return sys.monitoring.DISABLE
        t = monotonic_ns()
        local = sys._getframe(1).f_locals
        self.edges.append([t,local["nxt"],local["step"]])

    def returned(self,code,offset,value):
        stage = self.targets[code]
        loc = sys._getframe(1).f_locals
        if stage=="scores" and loc["idx_q"].shape[1]!=1:
            return
        if stage=="decisions" and loc["block_scores"].shape[1]!=1:
            return
        self.parity.observe(stage,loc,value)

    def __enter__(self):
        m = sys.monitoring
        m.use_tool_id(TOOL,"eld-page-comparison")
        try:
            m.register_callback(TOOL,m.events.LINE,self.line)
            m.set_local_events(TOOL,self.gen,m.events.LINE)
            if self.targets:
                m.register_callback(TOOL,m.events.PY_RETURN,self.returned)
                for code in self.targets:
                    m.set_local_events(TOOL,code,m.events.PY_RETURN)
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self,*_):
        m = sys.monitoring
        m.set_local_events(TOOL,self.gen,0)
        for code in self.targets:
            m.set_local_events(TOOL,code,0)
        m.register_callback(TOOL,m.events.LINE,None)
        m.register_callback(TOOL,m.events.PY_RETURN,None)
        m.free_tool_id(TOOL)
