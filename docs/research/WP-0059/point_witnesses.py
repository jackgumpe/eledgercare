"""Bind named sampled leaves to verified binary ranges. Inclusive callers remain separate."""
import bisect
import hashlib
import json
import sys
from pathlib import Path
from operator_join import read_rows
from time_join import load,write_rows

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"WP-0058"))
from symbols import named_ranges


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def main(out,private_path,public_trace):
    t=load(public_trace);expected=t["source_hashes"][private_path.name]
    assert digest(private_path)==expected
    raw=json.loads(private_path.read_bytes());assert (raw["pid"],raw["tid"],raw["lost"])==(9300,20168,0)
    bytime={e["qpc"]*10**9//raw["freq"]:e for e in raw["events"] if e["kind"]=="sample"}
    requested={}
    for r in read_rows(out/"attribution-rows.jsonl.gz"):
        for hit in r["samples"]:
            if hit["exact"]:
                requested[hit["qpc_ns"]]=hit
    tables={};result=[]
    for stamp,hit in sorted(requested.items()):
        e=bytime[stamp];key,rva=e["frames"][0];m=raw["modules"][key]
        if key not in tables:
            values=named_ranges(m["path"],m)
            tables[key]=(sorted(values),values,digest(m["path"]))
        starts,values,h=tables[key]
        i=bisect.bisect_right(starts,rva)-1
        assert i>=0
        addr=starts[i];end,symbol=values[addr]
        assert rva<end and (m["name"],symbol)==(hit["module"],hit["exact"])
        result.append(dict(pid=t["pid"],tid=t["tid"],qpc_ns=stamp,module=m["name"],symbol=symbol,
                           module_sha256=h,guid=m["pdb"],age=m["age"],export_rva=addr,sampled_rva=rva,
                           unwind_end_exclusive=end,decoded_sha256=expected))
    write_rows(out/"sample-symbols.jsonl.gz",result)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
