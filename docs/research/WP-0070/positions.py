"""Host-only region clocks and an excluded, private one-layer input capture."""
import inspect
import sys
from time import monotonic_ns
from types import SimpleNamespace

from audit import require

SCHEDULE = ("warm", "A", "B", "B", "A", "B", "A", "A", "B", "capture")
P, N, LAYER = 279, 363, 5
SAMPLE = range(477, 485)
TOOL = 3
ARMS = ("native", "fresh", "vectors", "summaries")
ORDERS = tuple(tuple(ARMS[(i+j)%4] for j in (0,1,3,2)) for i in (0,1,2,3,3,2,1,0))
BASE = {"gen": {1177:"token"}, "dec":{486:"layer",516:"end_preparation",521:"eligibility"},
        "indexer":{132:"rotary_setup"}, "attend":{462:"end_selection"}}
FINE = {"qk":{367:"project_norm",372:"rotate_clean"},
        "select":{353:"topk",354:"entmax",355:"bias_validity"}}
CAPTURE = {"gen":{1177:"token"}, "dec":{486:"layer",520:"inputs"},
           "score":{411:"table"}, "select":{346:"select_inputs"}, "attend":{462:"consumer"}}
COARSE_ORDER = ["layer","rotary_setup","end_preparation","eligibility","end_selection"]
FINE_ORDER = ["layer","rotary_setup","project_norm","rotate_clean","end_preparation",
              "eligibility","topk","entmax","bias_validity","end_selection"]


def modules(model):
    prefix = type(model).__module__.rsplit(".",1)[0] + "."
    ds = sys.modules[prefix+"modeling_deepseekv2"]
    fn = dict(gen=model._uocr_generate,dec=ds._dash_decode_forward,indexer=ds._dash_indexer_rope,
              qk=ds._router_qk,score=ds._block_scores_infer,select=ds._infer_route_select,
              attend=ds._decode_attend)
    return ds,{k:inspect.unwrap(f).__code__ for k,f in fn.items()}


def validate(trace, slot, ids):
    edges = trace["choices"]
    require(trace["slot"] == slot and trace["arm"] == SCHEDULE[slot], "clock slot")
    require(len(ids) == N and [e[1] for e in edges] == ids+[1]
            and [e[2] for e in edges] == list(range(N+1)), "choices")
    require(all(0 < a[0] < b[0] for a,b in zip(edges,edges[1:])), "clock order")
    marks = trace["marks"]
    if slot == 9:
        require(not marks, "no measured capture")
        return
    require(set(marks)=={str(p) for p in SAMPLE}, "clock positions")
    order = FINE_ORDER if SCHEDULE[slot]=="B" else COARSE_ORDER
    for p in SAMPLE:
        rows = marks[str(p)]
        require([(name,i) for _,name,i in rows] == [(name,i) for i in range(12) for name in order],
                "clock sequence")
        chain = [edges[p-P][0]]+[r[0] for r in rows]+[edges[p-P+1][0]]
        require(all(a < b for a,b in zip(chain,chain[1:])), "nested timing order")


class Probe:
    def __init__(self, slot, codes):
        self.slot = slot
        self.mode = SCHEDULE[slot]
        spec = CAPTURE if self.mode=="capture" else {**BASE, **(FINE if self.mode=="B" else {})}
        self.mapping = {codes[k]:v for k,v in spec.items()}
        self.consumer = codes["attend"]
        for code,lines in self.mapping.items():
            require(set(lines) <= {line for _,_,line in code.co_lines()}, f"missing line {code.co_name} {set(lines)-{line for _,_,line in code.co_lines()}}")
        self.choices, self.marks, self.rows = [], {}, []
        self.pos, self.layer, self.current = -1, -1, None

    def line(self, code, number):
        label = self.mapping[code].get(number)
        if label is None:
            return sys.monitoring.DISABLE
        if label == "token":
            t = monotonic_ns()
            loc = sys._getframe(1).f_locals
            self.pos = P + len(self.choices)
            self.choices.append([t,loc["nxt"],loc["step"]])
            self.layer = -1
        elif self.pos >= P and self.mode == "capture":
            if label == "layer":
                self.layer = sys._getframe(1).f_locals["self"].layer_idx
            elif self.layer == LAYER:
                self.retain(label,sys._getframe(1).f_locals)
        elif self.pos in SAMPLE:
            t = monotonic_ns()
            if label=="layer":
                self.layer=sys._getframe(1).f_locals["self"].layer_idx
            self.marks.setdefault(str(self.pos),[]).append([t,label,self.layer])

    def retain(self, label, loc):
        if label == "inputs":
            require(self.current is None and len(self.rows)==self.pos-P, "capture chronology")
            router = loc["router"]
            view = SimpleNamespace(stage0=router.stage0, block_size=router.block_size, head_cls=router.head_cls,
                                   q_chunk=router.q_chunk, local_blocks=router.local_blocks)
            self.current = SimpleNamespace(pos=self.pos,router=view,iq=loc["idx_q"],ik=loc["idx_k"],
                                           qp=loc["position_ids"],width=loc["nblk"])
        elif label == "table":
            self.current.summary = loc["k_bar"]
            self.current.chunk = loc["chunk_valid"]
        elif label == "select_inputs":
            self.current.score = loc["block_scores"]
            self.current.cand = loc["block_cand"]
            self.current.params = dict(loc["p"])
        elif label == "consumer":
            row = self.current
            row.decision = (loc["topi"],loc["bias"],loc["valid"])
            row.att = (loc["q"],loc["k_all"],loc["v_all"])
            row.tail = (loc["q_pos"],loc["block_size"],loc["local_window"],loc["scale"])
            require(row.qp is row.tail[0], "position ownership")

    def returned(self, code, offset, value):
        if self.layer == LAYER:
            require(code is self.consumer and self.current is not None, "attention return")
            self.current.output = value
            self.rows.append(self.current)
            self.current = None

    def __enter__(self):
        m = sys.monitoring
        m.use_tool_id(TOOL,"eld-router-study")
        try:
            m.register_callback(TOOL,m.events.LINE,self.line)
            if self.mode=="capture":
                m.register_callback(TOOL,m.events.PY_RETURN,self.returned)
            for code in self.mapping:
                flag = m.events.LINE
                if self.mode=="capture" and code is self.consumer:
                    flag |= m.events.PY_RETURN
                m.set_local_events(TOOL,code,flag)
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self,*_):
        m = sys.monitoring
        for code in self.mapping:
            m.set_local_events(TOOL,code,0)
        m.register_callback(TOOL,m.events.LINE,None)
        m.register_callback(TOOL,m.events.PY_RETURN,None)
        m.free_tool_id(TOOL)

    def record(self,ids):
        trace = dict(slot=self.slot, arm=self.mode, choices=self.choices, marks=self.marks)
        validate(trace,self.slot,ids)
        require(len(self.rows)==(N if self.mode=="capture" else 0) and self.current is None, "row count")
        return trace
