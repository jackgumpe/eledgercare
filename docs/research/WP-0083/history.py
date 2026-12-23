"""Read-only layout verification and disjoint timestamp instrumentation."""
import sys
import threading
from time import monotonic_ns as now

from audit import require
from series import (SCHEDULE, SITES, LAYOUT, DEPTH, LENGTH, prompt, positions, volume_model)
from timing import Activity
import bench

TOOL = 3


def tensor_check(x,shape,dtype,device):
    require(tuple(x.shape)==shape and x.dtype==dtype and x.device==device, "layout geometry")


def same_bytes(a,b):
    torch = bench.torch
    require(a.shape==b.shape and a.dtype==b.dtype and
            torch.equal(a.contiguous().view(torch.uint8),b.contiguous().view(torch.uint8)),
            "history values")


class Layout:
    """Only in the excluded D requests. Retain one layer's old buffers until compared."""
    def __init__(self,case,device):
        self.case,self.device = case,device
        self.visits = self.phase = 0
        self.old = self.active = None
        self.seeds,self.offsets = [],[]
        self.observed = [0,0,0]

    def observe(self,label,loc,pos):
        torch = bench.torch
        step,i = divmod(self.visits,DEPTH)
        require(label==("prior","append","cast")[self.phase] and
                pos==len(prompt(self.case))+step and step<LENGTH[self.case],"layout sequence")
        if label=="prior":
            cache = loc["past_kv"]
            require(loc["self"].layer_idx==i and type(cache).__name__=="DynamicCache"
                    and type(cache).__module__=="transformers.cache_utils","native cache")
            self.old = (cache.key_cache[i],cache.value_cache[i],cache._dash_idx_k[i])
            if not step:
                self.seeds.append([list(t.stride()) for t in self.old])
                self.offsets.append([t.storage_offset() for t in self.old])
        elif label=="append":
            cache = loc["past_kv"]
            self.active = (loc["k_all"],loc["v_all"],loc["idx_k"])
            require(self.active[0] is cache.key_cache[i] and self.active[1] is cache.value_cache[i]
                    and self.active[2] is cache._dash_idx_k[i], "cache storage")
            for j,(old,new,row) in enumerate(zip(self.old,self.active,
                                                 (loc["k"],loc["v"],loc["idx_k_new"]),strict=True)):
                lead = (1,10) if j<2 else (1,)
                dtype = torch.bfloat16 if j<2 else torch.float32
                tensor_check(old, lead+(pos,128), dtype,self.device)
                tensor_check(row, lead+(1,128), dtype,self.device)
                tensor_check(new, lead+(pos+1,128), dtype,self.device)
                require(new.is_contiguous() and new.storage_offset()==0 and
                        new.untyped_storage().data_ptr() not in
                        (old.untyped_storage().data_ptr(),row.untyped_storage().data_ptr()), "fresh append")
                same_bytes(new[..., :-1, :],old)
                same_bytes(new[..., -1:, :],row)
                self.observed[int(j==2)] += new.numel()*new.element_size()
            self.old = None
        else:
            require(loc["H"]==10 and loc["S"]==pos+1, "head count")
            for j,(x,y) in enumerate((("k_all","kk"),("v_all","vv"))):
                src,dst = loc[x],loc[y]
                tensor_check(dst,(1,10,pos+1,128),torch.float32,self.device)
                require(src is self.active[j] and dst.is_contiguous() and dst.storage_offset()==0 and
                        src.untyped_storage().data_ptr()!=dst.untyped_storage().data_ptr(),"fresh cast")
                same_bytes(dst,src.float())
                self.observed[2] += dst.numel()*dst.element_size()
            self.active = None
            self.visits += 1
        self.phase = (self.phase+1)%3

    def finish(self):
        totals = volume_model(self.case)
        n = self.visits
        require(self.phase==0 and n==DEPTH*LENGTH[self.case] and self.active is self.old is None
                and self.observed==[totals[x] for x in ("main_bytes","index_bytes","cast_bytes")],
                "layout totals")
        return dict(visits=n,seed_strides=self.seeds,seed_offsets=self.offsets,main_cats=2*n,index_cats=n,
                    fp32_casts=2*n,logical=totals)


class Monitor:
    def __init__(self,slot,codes,device,activity=None):
        self.slot = slot
        self.case,self.arm = SCHEDULE[slot]
        self.p = len(prompt(self.case))
        self.pos = -1
        self.sample = set(positions(self.case))
        self.layout = Layout(self.case,device) if self.arm=="D" else None
        self.activity = activity
        require(bool(activity)==(self.arm=="T"),"activity selection")
        spec = LAYOUT if self.layout else ({} if self.arm=="L" else SITES)
        self.mapping = {codes[k]:labels for k,labels in spec.items()}
        self.mapping[codes["gen"]] = {1177:"token"}
        for code,labels in self.mapping.items():
            require(set(labels)<={line for _,_,line in code.co_lines()},"source anchors")
        self.edges,self.marks,self.span = [],{},[]
        self.tid = threading.get_native_id()

    def line(self,code,lineno):
        label = self.mapping[code].get(lineno)
        if label is None:
            if lineno in SITES.get("dec",{}) or lineno in SITES.get("attend",{}):
                return
            return sys.monitoring.DISABLE
        if label=="token":
            stamp = now()
            loc = sys._getframe(1).f_locals
            self.pos = self.p+len(self.edges)
            self.edges.append([stamp,loc["nxt"],loc["step"]])
            if self.activity:
                if self.pos==1019:
                    self.activity.start()
                    self.span.append(now())
                elif self.pos==1031:
                    self.span.append(now())
                    self.activity.stop()
        elif self.layout is not None and self.pos>=self.p:
            self.layout.observe(label,sys._getframe(1).f_locals,self.pos)
        elif self.pos in self.sample:
            stamp = now()
            rows = self.marks.setdefault(str(self.pos),[])
            # The split call on 510 also re-enters line 510 after line 511.
            if label=="projection" and rows and rows[-1][1]==label:
                return
            rows.append([stamp,label])

    def __enter__(self):
        m = sys.monitoring
        m.use_tool_id(TOOL,"eld-history")
        try:
            m.register_callback(TOOL,m.events.LINE,self.line)
            for code in self.mapping:
                m.set_local_events(TOOL,code,m.events.LINE)
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self,*_):
        m = sys.monitoring
        for code in self.mapping:
            m.set_local_events(TOOL,code,0)
        m.register_callback(TOOL,m.events.LINE,None)
        m.free_tool_id(TOOL)
        if self.activity and self.activity.running:
            self.activity.stop()

    def receipt(self,folder):
        return dict(tid=self.tid,choices=self.edges,marks=self.marks,span=self.span,
                    activity=self.activity.publish(folder) if self.activity else None,
                    layout=self.layout.finish() if self.layout else None)
