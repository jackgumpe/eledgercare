"""Compare two complete diagnostic calls directly. Timed calls retain only token clocks."""
from hashlib import sha256
import sys
from time import monotonic_ns

import bench
from audit import require
from series import DEPTH, STAGES, GATES, SCHEDULE, width
from inputs import prompt, candidates
from reuse import Request

TOOL = 3


def exact(x):
    if x is None:
        return ("none",b"")
    shape = str((tuple(x.shape),str(x.dtype),str(x.device)))
    return shape,x.detach().contiguous().view(bench.torch.uint8).cpu().numpy().tobytes()


class Parity:
    """One slot writes immutable CPU bytes, the next compares each field, then drops them."""
    def __init__(self, case):
        self.case = case
        self.start = len(prompt(case))
        self.reference = []
        self.captured = None
        self.passed = False
        self.rows, self.expected = [], []

    def begin(self,slot):
        case, arm = SCHEDULE[slot]
        require(slot in GATES and case==self.case and not self.passed
                and ((arm=="G" and not self.reference and self.captured is None)
                     or (arm=="H" and self.captured and self.reference)), "parity order")
        self.stock = arm == "G"
        self.masks = []
        self.widths = []
        self.zero_permutations = 0
        self.cursor = 0
        self.hist = [None]*DEPTH
        self.seals = {k:sha256() for k in ("inputs","priors")}
        self.top = None
        self.digests = [sha256() for _ in range(DEPTH)]

    def observe(self,stage,loc,value):
        visit,j = divmod(self.cursor,len(STAGES))
        step,i = divmod(visit,DEPTH)
        p = self.start+step
        require(step<24000 and stage==STAGES[j],"parity chronology")
        if stage=="scores":
            k = loc["idx_k"]
            require(loc["q_pos"].item()==p and k.shape==(1,p+1,128), "parity position")
            if step:
                bench.same(k[:,:-1],self.hist[i],"non-append router history")
            self.hist[i] = k
            summary, presence = loc["engine"].table
            fields = (loc["idx_q"],k[:,-1:] if step else k,summary[:,:-1],presence,value)
        elif stage=="threshold":
            x, ordered = loc["X"], loc["Xsrt"]
            require(x.shape==(1,1,width(p)) and bench.torch.equal(x,ordered),"unordered threshold input")
            require(x.is_contiguous() and ordered.is_contiguous() and x.dtype==bench.torch.float32
                    and bool(bench.torch.isfinite(x).all()), "shifted layout")
            self.zero_permutations += int(not bench.torch.equal(
                x.view(bench.torch.uint8),ordered.view(bench.torch.uint8)))
            # Compare the shifted input, threshold and support across arms.
            # A sort may permute differently signed zero ties internally.
            fields = (x,*value)
        elif stage=="weight":
            x = loc["X"]
            require(x.shape==(1,1,width(p)) and x.dtype==bench.torch.float32
                    and x.is_contiguous() and bench.torch.isfinite(x).all().item()
                    and value.shape==x.shape and value.dtype==x.dtype and value.device==x.device
                    and bench.torch.isfinite(value).all().item()
                    and (x[...,1:]<=x[...,:-1]).all().item(),
                    "decode prior geometry")
            self.widths.append(x.size(-1))
            if self.stock:
                self.rows.append(x.detach().clone())
                self.expected.append(value.detach().clone())
            for name,t in (("inputs",x),("priors",value)):
                self.seals[name].update(exact(t)[1])
            fields = (x,value)
        elif stage=="decisions":
            cand = loc["block_cand"]
            require(cand is not None and cand.shape==(1,1,p//32+1), "candidate geometry")
            self.masks.append(cand[0,0].tolist())
            require(self.top is not None and self.top.shape==(1,1,width(p)), "full first selection")
            require(all(t.shape==(1,1,min(12,width(p))) for t in value),"selected width")
            fields = (cand,loc["cand"],loc["xv"],self.top,loc["is_cand"],*value)
            self.top = None
        else:
            fields = (value,)
        actual = tuple(exact(x) for x in fields)
        if self.stock:
            self.reference.append(actual)
        else:
            expected = self.reference[self.cursor]
            for field,(a,b) in enumerate(zip(actual,expected,strict=True)):
                require(a==b,f"layer {i} position {p} {stage} field {field}")
        for header,data in actual:
            self.digests[i].update(header.encode()+b"\0"+len(data).to_bytes(8,"little"))
            self.digests[i].update(data)
        self.cursor += 1

    def finish(self, ids):
        N = len(ids)
        expected = [mask for mask in candidates(self.case, ids) for _ in range(DEPTH)]
        require(self.masks == expected, "live page allowance")
        self.masks.clear()
        require(self.cursor==len(STAGES)*N*DEPTH,"incomplete parity")
        self.hist.clear()
        hashes = [d.hexdigest() for d in self.digests]
        if self.stock:
            self.captured = hashes
        else:
            require(hashes==self.captured,"tensor receipt")
            self.reference.clear()
            self.passed = True
        return dict(widths=self.widths,capture={k:v.hexdigest() for k,v in self.seals.items()},
                    zero_permutations=self.zero_permutations,stages=list(STAGES),per_layer=[N]*DEPTH,visits=N*DEPTH,
                    prefix_extensions=(N-1)*DEPTH,compared=not self.stock,digests=hashes)


class Clock:
    def __init__(self,slot,codes,parity,path):
        case, arm = SCHEDULE[slot]
        self.edges = []
        self.parity = None
        self.gen = codes["gen"]
        self.targets = {}
        if slot in GATES:
            self.parity = parity
            parity.begin(slot)
            self.selection = path.select.__wrapped__.__code__
            self.targets = {Request.score.__code__:"scores", path.threshold.__code__:"threshold",
                            path.weight.__code__:"weight", path.select.__wrapped__.__code__:"decisions",
                            codes["attend"]:"attention"}

    def line(self,code,line):
        if code is not self.gen:
            if line!=354:
                return sys.monitoring.DISABLE
            require(self.parity.top is None,"first selection order")
            self.parity.top = sys._getframe(1).f_locals["xi"]
            return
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
                    line = m.events.LINE if code is self.selection else 0
                    m.set_local_events(TOOL,code,m.events.PY_RETURN | line)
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
