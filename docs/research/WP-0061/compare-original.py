"""Join privately held raw event tuples to unique public ordinals; emit aggregates only."""
from pathlib import Path
import sys, gzip, json, hashlib
from collections import Counter, defaultdict

def sha(data):return hashlib.sha256(data).hexdigest()

def j(path):return json.loads(path.read_bytes())

archius=Path(sys.argv[1])
copies=Path(sys.argv[2])
evidence=Path(sys.argv[3])
inputs=j(archius/'inputs.json')
ds=[]
for m in inputs:
 u=m['unit']; f=archius/(u+'.jsonl')
 def ptr(v):return int(v,16) if isinstance(v,str) else v
 result=[json.loads(z) for z in f.read_bytes().splitlines() if z.strip()]
 raw=(copies/u/'raw.tsv').read_text('utf8').splitlines()
 public=json.loads(gzip.decompress((evidence/(u+'.json.gz')).read_bytes()))
 admitted={e['ordinal'] for e in public['events']}; ex=defaultdict(list)
 for line in raw:
  if not line.startswith('S\t'):continue
  _,ix,q,cpu,ver,width,length,typed,payload,target_tid,decoded_tid,decoded_pid,task,op=line.split('\t')
  if int(ix) in admitted:ex[(int(q),int(cpu),int(target_tid),ptr(payload),int(ver),int(width),int(length))].append(int(ix))
 actual=Counter((r['qpc'],r['cpu'],r['tid'],ptr(r['pc']),r['version'],r['width'],r['bytes']) for r in result)
 expected=Counter({k:len(v) for k,v in ex.items()})
 assert sum(expected.values())==len(admitted)
 overlap=actual & expected
 keys=sorted([m['trace_sha256'],ix] for k,n in overlap.items() if expected[k]==actual[k]==1 for ix in ex[k])
 ds.append(dict(unit=u,trace=m['trace_sha256'],all_target_records_reader=sum(actual.values()),filtered_reference=len(admitted),equal_complete_tuples=sum(overlap.values()),missing_reference=sum((expected-actual).values()),extra_target_records=sum((actual-expected).values()),ambiguous_occurrences=sum(n for k,n in overlap.items() if expected[k]!=1 or actual[k]!=1),high_bit_matches=sum(n for k,n in overlap.items() if k[3]>=2**63),unique_exact_ordinal_keys=len(keys),joined_key_sha256=sha(json.dumps(keys,separators=(',',':')).encode()),qualified=len(keys)==len(admitted) and actual==expected))
print(json.dumps(dict(method='Exact private comparison on raw QPC, CPU, TID, full unsigned PC, version, width and payload size. Map an observed tuple to its original chair ordinal only if unique. No absolute addresses released.',rows=ds),indent=2))
