"""Check the numerical claims against the complete replay and archived B grades."""
from pathlib import Path
import sys,json,re
p=Path(__file__).resolve().parent
c=p.parents[1]/"coordination/WP-0121"
e=p/'evidence'
sys.path.insert(0,str(p.resolve()))
import recount121 as r
inputs=r.r.inputs()
report=r.r.read(c/"results.json")
assert report["slots"]==12 and report["events"]==28 and report["release"]=="b035e70832a5852fef23388c0ade4cc799a1d343"
for arm in "FHA":
 a=report["totals"][arm]
 assert a["paired"]==4 and a["ids"]==(84 if arm=="A" else 82)
 assert a["pages"]==(12 if arm=="A" else 11)
 assert a["lines"]==(192 if arm=="A" else 186)
 assert a["extra_decode"]==(394 if arm=="F" else 0)
 assert a["extra_prefills"]==(2 if arm=="F" else 0)
 if arm!="A": assert a["final_decode"]==4029
 print(arm,a)
bids=blines=bpages=0
for case,triples in report["same"].items():
 for methods,match in triples.items():
  assert list(match.values())==[methods=="FH"]*2
 old,tr=r.archived(case)
 if case=="prior":old["case"]=case
 grade=r.grade119 if case in ("aligned","moved") else r.grade118
 past=grade.score([case,"B"],old,tr,inputs)
 for pg in past["pages"]:
  if pg["passed"]:
   bids+=len(pg["ids"]["expected"])
   blines+=len(pg["lines"]["expected"])
   bpages+=1
 for q in report["results"]:
  if q["case"]!=case:continue
  arm=q["arm"]
  assert q["stopped"] and q["loop"] is None
  same=arm=="A" or case in ("prior","w62")
  assert list(q["history"]["same"].values())==[same,same]
  assert q["passed"]==(arm=="A" or case!="prior")
  assert [x["passed"] for x in q["pages"]]==[True,q["passed"],True]
  raw=r.r.read(e/f'output-{q["slot"]}.json')["raw"]
  if case in ("aligned","moved"):
   top=319 if case=="moved" else 171 if arm=="A" else 172
   assert re.search(r"<BLOCK>text\[55, +"+str(top)+r", [^\]]+\]<FORK>Order 703",raw)
  if case=="w62" and arm!="A":assert '55,  883,' in raw or '56,  883,' in raw
assert (bids,blines,bpages)==(78,174,9)
print("Prior B",bids,blines,bpages,"OK")
