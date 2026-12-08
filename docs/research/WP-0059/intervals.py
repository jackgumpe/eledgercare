"""Half-open, integer-nanosecond partitions for the WP-0058 issuing thread."""
from bisect import bisect_right
from collections import defaultdict


class Partition:
    def __init__(self, spans):
        self.spans = []
        for a, b, label in spans:
            if a >= b:
                continue
            if self.spans and self.spans[-1][1] > a:
                raise ValueError("overlapping partition")
            if self.spans and self.spans[-1][1:] == (a, label):
                self.spans[-1] = (self.spans[-1][0], b, label)
            else:
                self.spans.append((a, b, label))
        self.ends = [s[1] for s in self.spans]

    def cut(self, a, b, missing="uncertain"):
        i = bisect_right(self.ends, a)
        while a < b and i < len(self.spans):
            l, r, label = self.spans[i]
            if l >= b:
                break
            if a < l:
                yield a, l, missing
                a = l
            end = min(b, r)
            yield a, end, label
            a = end
            i += 1
        if a < b:
            yield a, b, missing

    def eroded(self, eta):
        lo, hi = eta
        return Partition((l+hi, r+lo, k) for l,r,k in self.spans)


def innermost(active):
    if not active:
        return []
    return [r for r in active if all(v["start"] <= r["start"] and r["end"] <= v["end"] for v in active)]


def intervals(rows, limits, key):
    events = defaultdict(list)
    a, b = limits
    events[a]; events[b]
    for i,r in enumerate(rows):
        l,h = max(a,r["start"]), min(b,r["end"])
        if l < h:
            events[l].append((True,i))
            events[h].append((False,i))
    active = set()
    stamps = sorted(events)
    for l,h in zip(stamps,stamps[1:]):
        for add,i in events[l]:
            if add: active.add(i)
            else: active.remove(i)
        candidates = innermost([rows[i] for i in active])
        keys = {key(row) for row in candidates}
        yield l,h,("outside" if not active else keys.pop() if len(keys)==1 else "ambiguous")


def scheduler(events, limits):
    edge = defaultdict(set)
    for r in events:
        if r[1] == "sample":
            continue
        if r[1] == "ready":
            state = "ready"
        elif r[1] == "switch":
            state = "running" if r[2] else {"Ready":"ready","Wait":"waiting","Waiting":"waiting"}.get(r[3],"unknown")
        else:
            state = "unknown"
        edge[r[0]].add(state)
    points = sorted(set(edge)|set(limits))
    state = "unknown"
    for a,b in zip(points,points[1:]):
        if a in edge:
            state = next(iter(edge[a])) if len(edge[a])==1 else "unknown"
        yield a,b,state


def core(e,s,f,delta,eta):
    a=e+delta[1]+eta[1]
    b=min(s+delta[0],f)+eta[0]
    return a,max(a,b)


def terminal(c,a,tau,eta):
    l,h=c
    begin=max(l,a-tau+eta[1])
    return begin,max(begin,min(h,a+eta[0]))


def joins(window, partitions):
    result=[(*window,())] if window[0] < window[1] else []
    for p in partitions:
        result=[(a,b,labels+(label,)) for l,h,labels in result for a,b,label in p.cut(l,h)]
    return result
