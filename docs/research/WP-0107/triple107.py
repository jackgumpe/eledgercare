"""Infer a possible binary sum order from rooted triples. Standard library only."""
from hashlib import sha256
from random import Random

MAX_WAVES = 96
MAX_QUERIES = 65536
VALIDATION = 4096


class Unresolved(Exception):
    pass


def learn(k, query):
    """query gives the outlying leaf index (0,1,2) in each triple, or raises Unresolved."""
    leaves = list(range(k))
    Random(107).shuffle(leaves)
    groups = [(0, leaves)]
    fresh = 1
    # An outside subtree is rebuilt with a single leaf standing for the pivot clade.
    plan = {}
    count = 0
    for _ in range(MAX_WAVES):
        work = []
        batch = []
        for key, xs in groups:
            if len(xs) < 3:
                plan[key] = (xs[0] if len(xs)==1 else tuple(xs))
                continue
            a,b = xs[:2]
            batch.extend((a,b,x) for x in xs[2:])
            work.append((key,xs))
        if not batch:
            break
        count += len(batch)
        if count>MAX_QUERIES:
            raise Unresolved("triplet budget")
        labels = query(batch)
        if len(labels)!=len(batch):
            raise ValueError("missing classification")
        groups = []
        cursor = 0
        for key,xs in work:
            a,b = xs[:2]
            left,right,outside = [a],[b],[a]
            for x in xs[2:]:
                # If a is the outlier, x belongs to b's side. If x is, it lies outside LCA(a,b).
                (right,left,outside)[labels[cursor]].append(x)
                cursor += 1
            plan[key] = (fresh,fresh+1,fresh+2,a)
            groups.extend(((fresh,left),(fresh+1,right),(fresh+2,outside)))
            fresh += 3
    else:
        raise Unresolved("wave budget")

    def join(node, pivot, subtree):
        if isinstance(node,int):
            return subtree if node==pivot else node
        return tuple(join(x,pivot,subtree) for x in node)

    def restore(key):
        step = plan[key]
        if isinstance(step,int) or len(step)==2:
            return step
        i,j,h,pivot = step
        return join(restore(h),pivot,(restore(i),restore(j)))

    edges = []
    def visit(node):
        if isinstance(node,int):
            return node
        a,b = map(visit,node)
        edges.append([a,b])
        return k+len(edges)-1
    visit(restore(0))
    if len(edges)!=k-1 or sorted(x for pair in edges for x in pair)!=list(range(2*k-2)):
        raise ValueError("invalid inferred topology")
    return edges


def paths(k, edges):
    trail = {2*k-2:""}
    for i in reversed(range(len(edges))):
        a,b = edges[i]
        trail[a] = trail[k+i]+"0"
        trail[b] = trail[k+i]+"1"
    return [trail[i] for i in range(k)]


def classify(trail, batch):
    def one(t):
        a,b,c = (trail[i] for i in t)
        for i,j,k in zip(a,b,c):
            if i!=j or i!=k:
                return 0 if j==k else (1 if i==k else 2)
        raise ValueError("invalid triple")
    return [one(t) for t in batch]


def holdout(k, trained):
    rng = Random(1407+k)
    seen = {tuple(sorted(q)) for q in trained}
    if k*(k-1)*(k-2)//6 - len(seen) < VALIDATION:
        raise ValueError("fixture too small for held-out population")
    result = []
    for _ in range(32*VALIDATION):
        if len(result)==VALIDATION:
            return result
        t = tuple(rng.sample(range(k),3))
        key = tuple(sorted(t))
        if key not in seen:
            seen.add(key)
            result.append(t)
    raise Unresolved("holdout budget")


def reconstruct(k, probe):
    trace = []
    waves = []
    def query(batch):
        trace.extend(batch)
        waves.append(len(batch))
        return probe(batch)
    try:
        edges = learn(k,query)
        trail = paths(k,edges)
        test = holdout(k,trace)
        observed = probe(test)
        predicted = classify(trail,test)
        misses = sum(a!=b for a,b in zip(observed,predicted,strict=True))
        return dict(waves=waves, count=len(trace), misses=misses,
                    status="rejected" if misses else "survived",
                    depth=max(map(len,trail)), edges=edges,
                    held=sha256(str(test).encode()).hexdigest())
    except (Unresolved, RecursionError) as exc:
        return dict(waves=waves,count=len(trace),status=str(exc) if isinstance(exc,Unresolved) else "depth")
