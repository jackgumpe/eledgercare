"""Additional numerical checks accompanying the corrections to the second review."""
from fractions import Fraction as F
from itertools import product
from math import ceil, comb, log, sqrt

def main():
    m, alpha = 400, .05
    widths = {L: L * sqrt(log(2/alpha)/(2*m)) for L in (2,4)}
    exact = {}
    for L, w in widths.items():
        tail = sum(comb(m,j) for j in range(m+1) if abs(F(4*j,m)-2)>w)
        exact[L] = F(tail,2**m)
    assert round(widths[2],4)==.1358 and round(widths[4],4)==.2716
    assert round(float(exact[2]),4)==.1769 and round(float(exact[4]),4)==.0059
    assert [ceil(L**2*log(2/alpha)/(2*.05**2)) for L in (2,4)]==[2952,11805]
    rare_n=ceil(log(alpha)/log(1-.001))
    assert rare_n==2995 and 1-alpha**(1/rare_n)<=.001<1-alpha**(1/(rare_n-1))
    ratio_cases=0
    for n,delta,d in product(range(1,9),[F(x,4) for x in range(-4,5)],[F(x,8) for x in range(-8,9)]):
        lo,hi=-8*(1+delta),8*(1-delta)
        assert lo<=n*(d-delta)<=hi and hi-lo==16
        ratio_cases+=1
    same_cost=list(product((0,1),(0,1)))
    assert max(a-b for a,b in same_cost)-min(a-b for a,b in same_cost)==2
    assert max(a for a,_ in same_cost)-min(a for a,_ in same_cost)==1
    residuals=[y-p for y,p in same_cost]
    assert max(residuals)-min(residuals)==2
    for p in (F(0),F(1,3),F(1)):
        assert (1-p)-(0-p)==1
    c=[(1,1,1,1),(1,0,1,1),(0,1,1,1),(0,1,1,1),(0,1,0,1),(0,0,0,0),(1,1,1,1),(1,1,1,1)]
    assert sum(t-b for b,t,_,__ in c)==2
    assert sum(z-a for _,__,a,z in c)==1
    print("m=400 widths", *(round(w,6) for w in widths.values()))
    print("exact binomial miscoverage", *(round(float(v),8) for v in exact.values()))
    print("zero event upper limit sample",rare_n,"bounded ratio tuples",ratio_cases)
    print("Eight fields: gain 2/8, added coverage 1/8; all checks passed.")
if __name__=="__main__":
    main()
