"""Synchronized observation only. Strip device addresses before publication."""
from time import monotonic_ns as now
from experiment import require

MIB = 2**20
LIMIT = 12*1024*MIB


class Labels:
    def __init__(self,main):
        self.streams = {int(main.cuda_stream):0}
        self.pools = {(0,0):0}

    def side(self,stream):
        if stream is None:
            return None
        key = int(stream.cuda_stream)
        return self.streams.setdefault(key,len(self.streams))

    def pool(self,pair):
        return self.pools.setdefault(tuple(pair),len(self.pools))

    def collect(self,segments):
        rows = {}
        for s in segments:
            require(s["device"]==0,"unexpected device")
            stream = int(s["stream"])
            key = (self.streams.setdefault(stream,len(self.streams)), self.pool(s["segment_pool_id"]))
            record = rows.setdefault(key,[0]*5)
            total,active,allocated = s["total_size"],s["active_size"],s["allocated_size"]
            require(0<=allocated<=active<=total and total>0,"segment accounting")
            # Segment byte categories are disjoint. Last value counts segments.
            for i,n in enumerate((allocated,active-allocated,total-active if active else 0,
                                  0 if active else total,1)):
                record[i]+=n
        return [[*key,*rows[key]] for key in sorted(rows)]

    def sample(self,torch):
        cuda=torch.cuda
        cuda.synchronize()
        stats=cuda.memory_stats()
        cells=self.collect(cuda.memory_snapshot(include_traces=False))
        row=dict(ns=now(),cells=cells,retries=stats["num_alloc_retries"])
        for k in ("allocated","active","reserved"):
            row[k]=stats[k+"_bytes.all.current"]
            row["peak_"+k]=stats[k+"_bytes.all.peak"]
        check(row)
        return row


def check(row):
    require(type(row["retries"]) is int and row["retries"]>=0,"retry counter")
    keys=set()
    allocated=active=reserved=0
    for cell in row["cells"]:
        stream,pool,a,b,c,d,n=cell
        require(all(type(x) is int and x>=0 for x in cell) and n>0 and a+b+c+d>0 and
                (stream,pool) not in keys,"duplicate or invalid allocator cell")
        keys.add((stream,pool))
        allocated+=a
        active+=a+b
        reserved+=a+b+c+d
    require(0<allocated<=active<=reserved and [allocated,active,reserved]==
            [row[k] for k in ("allocated","active","reserved")],"current byte totals")
    require(all(row[k]<=row["peak_"+k]<=LIMIT for k in ("allocated","active","reserved"))
            and 0<row["ns"],"allocator peak or clock")


def components(row):
    # Ordinary vs pool-tagged bytes, each partitioned into four categories.
    return [sum(v[2+i] for v in row["cells"] if bool(v[1])==private)
            for private in (False,True) for i in range(4)]
