"""Independent CPU fixtures for the triplet algorithm."""
import sys
from pathlib import Path
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parent))
import triple107 as t


def fixture(k, mix):
    pool = list(range(k))
    edges = []
    rng = Random(k)
    while len(pool)>1:
        if mix:
            rng.shuffle(pool)
        a,b = pool[:2]
        edges.append([a,b])
        pool = pool[2:]+[k+len(edges)-1]
    return edges


def frozen(k,edges):
    branches = [frozenset([i]) for i in range(k)]
    for i,j in edges:
        branches.append(branches[i]|branches[j])
    return set(branches[k:])


for k in (64,896,1280):
    for mode in (False,True):
        gold = fixture(k,mode)
        trail = t.paths(k,gold)
        result = t.reconstruct(k,lambda batch:t.classify(trail,batch))
        assert result["status"]=="survived" and frozen(k,result["edges"])==frozen(k,gold)
        print(k,mode,result["count"],len(result["waves"]),result["depth"])

def unsupported(q):
    raise t.Unresolved("unknown")
assert t.reconstruct(896,unsupported)["status"]=="unknown"
assert t.reconstruct(896,lambda q:[2]*len(q))["status"]=="triplet budget"
assert t.reconstruct(128,lambda q:[2]*len(q))["status"]=="wave budget"
print("Recovered every clade, rejected unknown and capped path length")
