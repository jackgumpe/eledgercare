"""PEP 669 line anchors on unmodified code objects, plus the optional activity window."""
import ctypes
import gzip
import inspect
import os
import sys
import threading
from time import monotonic_ns, thread_time_ns

from audit import publish, require, sha

SCHEDULE = ("warm", "ordinary", "light", "light", "ordinary", "host", "activity")
PROMPT = 279
LO, HI = 477, 485  # [LO, HI), zero-based forwarded positions
TOOL = 3
SITES = {
    "generator": {1177: "decision", 1167: "head_guards", 1176: "argmax"},
    "decode": {486: "attention_input", 509: "main_append",
               516: "index_append", 520: "summaries", 521: "selection",
               530: "attention_output", 531: "between"},
    "indexer": {132: "index_projection"},
    "scores": {411: "scoring"},
    "attend": {462: "attention_mask", 475: "casts", 477: "attention_math"},
    "route": {729: "gate", 746: "shared", 748: "between"},
    "experts": {752: "sort_pack", 790: "count_read", 792: "dispatch",
                800: "expert_call", 801: "dispatch", 804: "combine"},
}


def targets(model):
    prefix = type(model).__module__.rsplit(".", 1)[0] + "."
    ds = sys.modules[prefix + "modeling_deepseekv2"]
    moe = model.model.layers[1].mlp
    functions = dict(generator=model._uocr_generate, decode=ds._dash_decode_forward,
                     scores=ds._block_scores_infer, attend=ds._decode_attend,
                     indexer=ds._dash_indexer_rope,
                     route=moe.forward, experts=moe.moe_infer)
    return {key: inspect.unwrap(fn).__code__ for key, fn in functions.items()}


def expected():
    labels = []
    for i in range(12):
        labels.extend(["attention_input", "main_append", "index_projection", "index_append",
                       "summaries", "scoring", "selection", "attention_mask", "casts",
                       "attention_math", "attention_output", "between"])
        if i:
            labels.extend(["gate", "sort_pack", "count_read", "dispatch"])
            labels.extend(["expert_call", "dispatch"] * 6)
            labels.extend(["combine", "shared", "between"])
    return labels + ["head_guards", "argmax"]


def validate_trace(record, slot, ids):
    require(record["mode"] == SCHEDULE[slot] and record["slot"] == slot, "mode")
    edges = record["decisions"]
    require(len(edges) == len(ids)+1 == 364 and [x[2] for x in edges] == ids+[1], "decision IDs")
    require(all(i == row[3] for i, row in enumerate(edges)), "step identity")
    require(all(0 < a[0] < b[0] and 0 < a[1] <= b[1] for a,b in zip(edges, edges[1:])), "clock order")
    steps = range(LO, HI) if slot in (5, 6) else ()
    require(set(record["sites"]) == {str(p) for p in steps}, "sample positions")
    for p in steps:
        rows = record["sites"][str(p)]
        require([r[2] for r in rows] == expected(), "site path")
        require([r[3] for r in rows if r[2] == "attention_input"] == list(range(12)), "site layers")
        chain = [edges[p-PROMPT], *rows, edges[p-PROMPT+1]]
        require(all(a[0] < b[0] and a[1] <= b[1] for a,b in zip(chain, chain[1:])), "site clock order")
    if slot == 6:
        lo, hi = record["activity_span"]
        require(edges[LO-2-PROMPT][0] < lo < edges[LO-PROMPT][0] <
                edges[HI-PROMPT][0] < hi < edges[HI+3-PROMPT][0], "activity bracket")
    else:
        require(not record["activity_span"], "unexpected activity")


class Activity:
    def __init__(self, binary, digest):
        require(binary.is_file() and not binary.is_symlink() and sha(binary.read_bytes()) == digest,
                "activity reader identity")
        self.lib = ctypes.CDLL(str(binary))
        self.lib.trace_snapshot.restype = ctypes.c_size_t
        self.lib.trace_snapshot.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        self.running = False

    def start(self):
        status = self.lib.start_trace()
        require(status == 0, f"CUPTI enable {status}")
        self.running = True

    def stop(self):
        self.running = False
        status = self.lib.stop_trace()
        require(status == 0, f"CUPTI drain {status}")

    def publish(self, folder):
        address = ctypes.c_void_p()
        n = self.lib.trace_snapshot(ctypes.byref(address))
        require(0 < n <= 800000 and address.value, "activity count")
        data = ctypes.string_at(address, 56*n)
        packed = gzip.compress(data, compresslevel=5, mtime=0)
        dest = folder / "activity.u64.gz"
        tmp = dest.with_suffix(".pending")
        with tmp.open("xb") as f:
            f.write(packed)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, dest, follow_symlinks=False)
        tmp.unlink()
        return dict(rows=n, sha256=sha(packed), uncompressed_sha256=sha(data))


class Timer:
    def __init__(self, slot, codes, activity=None):
        self.slot = slot
        self.deep = slot in (5, 6)
        self.activity = activity
        require((activity is not None) == (slot == 6), "activity selection")
        self.mapping = {code: SITES[key] for key, code in codes.items() if key == "generator" or self.deep}
        self.sites = {}
        self.edges = []
        self.span = []
        self.pos = PROMPT-1
        self.tid = threading.get_native_id()
        for code, sites in self.mapping.items():
            require(set(sites) <= {line for _,_,line in code.co_lines()}, "code anchors")

    def line(self, code, lineno):
        label = self.mapping[code].get(lineno)
        if label is None or (not self.deep and label != "decision"):
            return sys.monitoring.DISABLE
        if label == "decision":
            wall, cpu = monotonic_ns(), thread_time_ns()
            loc = sys._getframe(1).f_locals
            self.pos = PROMPT + len(self.edges)
            self.edges.append([wall, cpu, loc["nxt"], loc["step"]])
            if self.activity and self.pos == LO-2:
                self.activity.start()
                self.span.append(monotonic_ns())
            elif self.activity and self.pos == HI+2:
                self.span.append(monotonic_ns())
                self.activity.stop()
        elif LO <= self.pos < HI:
            wall, cpu = monotonic_ns(), thread_time_ns()
            layer = sys._getframe(1).f_locals["self"].layer_idx if label == "attention_input" else None
            self.sites.setdefault(str(self.pos), []).append([wall, cpu, label, layer])

    def __enter__(self):
        m = sys.monitoring
        m.use_tool_id(TOOL, "eld-linux-timing")
        try:
            m.register_callback(TOOL, m.events.LINE, self.line)
            for code in self.mapping:
                m.set_local_events(TOOL, code, m.events.LINE)
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        m = sys.monitoring
        for code in self.mapping:
            m.set_local_events(TOOL, code, 0)
        m.register_callback(TOOL, m.events.LINE, None)
        m.free_tool_id(TOOL)
        if self.activity and self.activity.running:
            self.activity.stop()

    def save(self, folder, ids):
        row = dict(mode=SCHEDULE[self.slot], slot=self.slot, tid=self.tid, decisions=self.edges,
                   sites=self.sites, activity_span=self.span)
        if self.activity:
            row["activity"] = self.activity.publish(folder)
        publish(folder / f"trace-{self.slot}.json", row)
        validate_trace(row, self.slot, ids)
