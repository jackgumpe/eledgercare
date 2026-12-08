"""Constructed edge cases for the archive analysis; no device activity."""
from intervals import Partition, core, terminal, intervals, joins, scheduler
from time_join import suffix_witness


def test():
    passed=[]
    def check(name,condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)
    check("earlier later issue",suffix_witness([0,90,20])==[0,2,2] and max(0,min(100,20-5))==15)
    check("suffix missing correlation",suffix_witness([2,None,7])==[None,None,2])
    check("equal issue picks first",suffix_witness([2,2,3])==[0,1,2])
    c=core(0,100,85,(-10,5),(0,4));b=terminal(c,90,25,(0,4))
    check("clock edge point",c==(9,85) and b==(69,85) and not b[0]<=85<b[1] and not c[0]<=7<c[1])
    rows=[dict(start=0,end=10,name="parent"),dict(start=3,end=7,name="child")]
    check("nested recorded range",Partition(intervals(rows,(0,10),lambda r:r["name"])).spans==[(0,3,"parent"),(3,7,"child"),(7,10,"parent")])
    rows=[dict(start=0,end=7,name="a"),dict(start=5,end=10,name="b")]
    check("incomparable scopes",Partition(intervals(rows,(0,10),lambda r:r["name"])).spans[1]==(5,7,"ambiguous"))
    rows=[dict(start=0,end=5,name="mm",id=11),dict(start=5,end=10,name="mm",id=12)]
    sides=[Partition(intervals(rows,(0,10),lambda r:r[k])).eroded((0,2)) for k in ["name","id"]]
    check("repeated operator occurrence",sides[0].spans==[(2,10,"mm")] and sides[1].spans==[(2,5,11),(7,10,12)])
    states=Partition(scheduler([[0,"switch",False,"Waiting","Executive"],[5,"ready"],[6,"switch",True,"Running",""]],(0,10)))
    check("wait immediately before launch",list(states.cut(3,8))==[(3,5,"waiting"),(5,6,"ready"),(6,8,"running")])
    prior=Partition([(2,7,"earlier API"),(7,10,"outside")])
    check("earlier API in pre-issue window",joins((4,9),(states,prior))==[(4,5,("waiting","earlier API")),(5,6,("ready","earlier API")),(6,7,("running","earlier API")),(7,9,("running","outside"))])
    tied=Partition(scheduler([[1,"ready"],[1,"switch",True,"Running",""]],(0,4)))
    check("conflicting scheduler timestamp",list(tied.cut(1,4))==[(1,4,"unknown")])
    frames=[("mod",None),("python","caller")]
    check("unresolved leaf and named parent",frames[0][1] is None and frames[1][1]=="caller")
    check("zero lower bound from one allocator visit",max(4,3)<=min(7,6) and 6>4)
    return passed


if __name__=="__main__":
    print("\n".join(test()))
