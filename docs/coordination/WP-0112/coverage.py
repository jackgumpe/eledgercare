"""Chair's supplemental worked checks prompted by the math review."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import runpy

source=Path(__file__).resolve().parents[2]/"research/WP-0112/check.py"
study=runpy.run_path(str(source))
trace, align, dot, envelope=(study[k] for k in ("trace","align","dot","envelope"))

a=trace("w09",2,246,210)
b=trace("w02",5,3223,2878)
all_uses=sum(x.bit_count() for seq in (a,b) for x in seq)
eligible=sum(x.bit_count() for x in a)
actual=sum((x&y).bit_count() for x,y in zip(a,b))
ideal=align(a,b)
assert (all_uses,eligible,actual,ideal)==(203808,13860,3421,10543)
print("Whole history capacity %.2f%%, short side lockstep %.2f%%, ordered %.2f%%"%
      (100*eligible/all_uses,100*actual/eligible,100*ideal/eligible))

# Vary all seven edge rates independently. Every edge still has one scalar.
count=0
for rates in product((Q(1,4),Q(3,4)),repeat=7):
    for direction in ((1,-1),(-2,3),(0,1),(-1,-1)):
        incoming=[[(u,rates[i],(i-3,1-i%3)) for i,u in row] for row in
                  ([(0,0)],[(1,1)],[(2,0)],[(3,1),(4,3)],[(5,2),(6,4)])]
        lower,paths=envelope(incoming,(2,-1),direction)
        assert len(paths)==3 and lower==min(paths)
        count+=1
assert count==512
print(count,"two-feature rational cases with independently chosen edge scalars passed")
# The same old projection does not determine the next projection for a diagonal gate.
states=[(0,0),(1,1)]
w=(1,-1)
assert [dot(w,x) for x in states]==[0,0]
projected=[dot(w,(Q(x,4),Q(3*y,4))) for x,y in states]
assert projected==[0,Q(-1,2)]
print("Unequal feature gates separate a tied projection",list(map(str,projected)))
