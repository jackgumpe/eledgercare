"""Observe two native Python functions on entry and return without replacing either."""
from contextlib import contextmanager
import sys

from rules115 import N, PAGE, EOS, SPACE, targets, need, prefix_hash, wrap

TOOL = 3


def copy_scores(tensor, device):
    import torch
    need(tensor.dtype==torch.float32 and tuple(tensor.shape)==(N,) and
         str(tensor.device)==device and sys.byteorder=="little", "native logits")
    return tensor.detach().cpu().contiguous().numpy().tobytes()


class Capture:
    def __init__(self, repeat, page, row, ids, device="cuda:0"):
        self.codes = (repeat.__code__,page.__code__)
        self.targets = {x["position"]:x for x in targets(row,ids)}
        self.exempt = row[3] if row[0]!=2 else None
        self.exceptions = []
        self.device = device
        self.images = {}
        self.calls = [0,0]
        self.sequence = 0
        self.identity = None

    def enter(self, code, offset):
        loc = sys._getframe(1).f_locals
        k = self.codes.index(code)
        h = loc["gen_ids"]
        need(self.sequence==2*len(h)+k and len(h)==self.calls[k], "guard order")
        self.calls[k] += 1
        n = len(h)
        if k==0:
            allowed = {SPACE} if n==self.exempt else set()
            need((loc["ngram_size"],loc["window_size"])==(35,1024)
                 and loc["whitelist"]==allowed,"repeat settings")
            if allowed:
                self.exceptions.append(n)
        else:
            need((loc["expected_pages"],loc["page_id"],loc["eos_id"],loc["max_page_tokens"])
                 ==(3,PAGE,EOS,20000), "page settings")
        if n not in self.targets:
            return
        need(prefix_hash(h)==self.targets[n]["prefix"], "observed prefix")
        x = loc["logits"]
        if k==0:
            self.identity = id(x)
            self.images[n] = dict(before=copy_scores(x,self.device))
        else:
            need(id(x)==self.identity,"logit identity")

    def leave(self, code, offset, value):
        loc = sys._getframe(1).f_locals
        k = self.codes.index(code)
        h = loc["gen_ids"]
        need(self.sequence==2*len(h)+k and value is loc["logits"], "guard return")
        self.sequence += 1
        if len(h) not in self.targets:
            return
        need(id(value)==self.identity and prefix_hash(h)==self.targets[len(h)]["prefix"], "return linkage")
        if k==1:
            need(loc["st"]==self.targets[len(h)]["state"], "unexpected page state")
        self.images[len(h)][("repeat","page")[k]] = copy_scores(value,self.device)

    @contextmanager
    def observe(self):
        m = sys.monitoring
        a, b = m.events.PY_START, m.events.PY_RETURN
        need(m.get_tool(TOOL) is None, "capture monitor occupied")
        m.use_tool_id(TOOL,"eld-wp0115")
        try:
            m.register_callback(TOOL,a,self.enter)
            m.register_callback(TOOL,b,self.leave)
            for code in self.codes:
                m.set_local_events(TOOL,code,a|b)
            yield
        finally:
            for code in self.codes:
                m.set_local_events(TOOL,code,0)
            m.register_callback(TOOL,a,None)
            m.register_callback(TOOL,b,None)
            m.free_tool_id(TOOL)

    def verify(self, n):
        need(sys.monitoring.get_tool(TOOL) is None and self.calls==[n+1,n+1]
             and self.sequence==2*(n+1) and list(self.images)==list(self.targets)
             and all(list(x)==["before","repeat","page"] for x in self.images.values()),
             "incomplete capture")

    def record(self, n):
        self.verify(n)
        return self.snapshot()

    def snapshot(self):
        return dict(calls=self.calls,exceptions=self.exceptions,
                    observations=[dict(target=self.targets[j],vectors={k:wrap(v) for k,v in d.items()})
                                  for j,d in self.images.items()])
