"""Disjoint host timestamps. All modes keep native safety and route checks."""
from contextlib import contextmanager
from time import monotonic_ns as now
import sys
from audit import require
from chronology import Clock
from paired_observer import Witness

# The active layer callbacks include both the original and private score code objects.
EXTRA = {"_dash_decode_forward","_block_scores_infer","_decode_attend",
         "_dash_indexer_rope","_main_rope_coords"}


@contextmanager
def watch_mode(watch,light):
    original = watch.targets
    if light:
        roles = [s.role for s in original.values()]
        require(EXTRA<=set(roles) and roles.count("_block_scores_infer")==2,"layer targets")
        watch.targets = {code:s for code,s in original.items() if s.role not in EXTRA}
    try:
        with watch:
            yield
    finally:
        watch.targets = original


def finish(watch,light):
    if not light:
        return watch.finish()
    require(watch.active is watch.pending is None and not watch.decoding and not watch.prefill
            and all(not any(v) for v in watch.counts.values()),"unexpected layer observation")
    return dict(watch.num, forwards=watch.forward_progress, tripwire=watch.tripwire_hits,
                prompt_ids=watch.prompt_ids, prefill_layout={k:v.tolist() for k,v in watch.layout.items()},
                eos=watch.eos, triton=watch.triton_starts, triton_none=watch.triton_none_returns,
                handled=watch.triton_handled_exceptions, dense=watch.dense_starts)


SITES = {
    "prepare": {540:"input",580:"input"},
    "gen": {1167:"head_and_guards",1176:"argmax",1177:"choice"},
    "dec": {486:"attention_input",509:"main_append",516:"index_append",520:"score",
            521:"eligibility",530:"output",531:"other"},
    "indexer": {132:"index_rotary"},
    "qk": {367:"index_projection",372:"rotate_clean"},
    "select": {353:"topk",354:"entmax",355:"bias"},
    "attend": {462:"mask",475:"convert",477:"attention_math"},
    "route": {729:"gate",746:"shared",748:"other"},
    "experts": {752:"pack",790:"read_counts",792:"dispatch",800:"expert",801:"dispatch",804:"combine"},
}
LAYER = ("attention_input","main_append","index_rotary","index_projection","rotate_clean",
         "index_append","score","eligibility","topk","entmax","bias","mask","convert",
         "attention_math","output","other")
MOE = ("gate","pack","read_counts","dispatch")+("expert","dispatch")*6+("combine","shared","other")
STEP = LAYER+(LAYER+MOE)*11+("head_and_guards","argmax")


class Regions(Clock):
    def __init__(self,codes):
        self.mapping = {codes[name]:labels for name,labels in SITES.items()}
        self.choices,self.prefill,self.marks = [],[],[]
        require(len(self.mapping)==len(SITES) and all(set(labels)<={n for _,_,n in c.co_lines()}
                for c,labels in self.mapping.items()),"missing phase anchor")

    def line(self,code,n):
        label = self.mapping[code].get(n)
        if label is None:
            return sys.monitoring.DISABLE
        t = now()
        if label=="choice":
            loc = sys._getframe(1).f_locals
            self.choices.append([t,loc["nxt"],loc["step"]])
        elif label=="input":
            self.prefill.append(t)
        elif self.choices:
            self.marks.append((t,label))

    def stamps(self):
        require(len(self.marks)==(len(self.choices)-1)*len(STEP) and
                all(x[1]==STEP[i%len(STEP)] for i,x in enumerate(self.marks)),"live site order")
        return [x[0] for x in self.marks]


def validate_stamps(t):
    marks = t["marks"]
    if t["mode"]!="D":
        require(not marks and not t["step"],"extra intervals")
        return
    edges = t["choices"]
    width = len(STEP)
    require(t["step"]==list(STEP) and len(marks)==(len(edges)-1)*width,"phase population")
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        cells = marks[i*width:(i+1)*width]
        require(a[0]<cells[0] and cells[-1]<b[0] and all(x<y for x,y in zip(cells,cells[1:])),
                "phase boundary")
