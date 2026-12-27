"""Reconstruct the first, unwarmed attempt from raw IDs, coordinates and receipts."""
from pathlib import Path
import json
import re
import sys
from hashlib import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from transaction import check
from judgment import replay
from design import SCHEDULE

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0100"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted", "binding")
    check(sha256((HERE.parents[2]/review["report"]).read_bytes()).hexdigest()
          == review["return_sha256"], "review receipt")
    opened, end, ret = read("opening"), read("terminal"), read("return")
    check(opened["release_sha256"] == sha256((C/"release.json").read_bytes()).hexdigest()
          and r["from"] <= opened["utc"] <= end["utc"] < r["until"]
          and 0 <= end["mono"] - opened["mono"] <= 2400*10**9, "lease interval")
    check(ret["service_inactive"] and ret["supervisor_and_worker_absent"] and
          ret["file_lock_reacquired_and_returned"] and ret["status"] == end["status"] and
          ret["compute_jobs_at_recheck"] == end["gpu"]["compute"] == opened["gpu"]["compute"] == 0,
          "retirement")
    rows = read("observations")
    check(len(rows) == ret["samples"] == end["observations"] and
          min(x["free"] for x in rows) == ret["min_free_disk_bytes"] >= 10*2**30
          and max(x["bytes"] for x in rows) == ret["peak_directory_sample_bytes"] <= 64*2**20
          and max(x["owned_mib"] for x in rows) == ret["peak_owned_mib"] > 0
          and all(x["compute"] in (0, 1) for x in rows), "resource samples")
    begin, exit_row, loaded, verified = map(read, ["begin-S", "exit-S", "loaded-S", "verified-S"])
    check(begin["pid"] == exit_row["pid"] and ret["workers"] == [begin["pid"]]
          and exit_row["returncode"] == end["returncode"] == 0
          and loaded["weights"] == verified["weights"] and loaded["modules"] == verified["modules"]
          and 0 <= loaded["ready_ns"] - begin["mono"] <= 600*10**9, "worker")
    last = loaded["ready_ns"]
    valid = end["valid"]
    check(valid == ret["valid"] == list(range(len(valid))) and
          end["not_started"] == ret["not_started"] == list(range(len(valid),len(SCHEDULE))), "slots")
    for kind in ("valid", "start", "trial"):
        check({p.name for p in E.glob(kind+"-*.json")} == {f"{kind}-{i}.json" for i in valid}, kind)
    for i in valid:
        start, receipt = read(f"start-{i}"), read(f"valid-{i}")
        check(start["slot"] == i and last <= start["mono"] < receipt["mono"] <= start["mono"]+420*10**9,
              "sequence")
        last = receipt["mono"]
    check(last <= verified["mono"] <= exit_row["mono"] <= end["mono"], "final checks")


def cold():
    output = (HERE.parent/"WP-0092/evidence/output-25.json").read_bytes()
    check(sha256(output).hexdigest() ==
          "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf", "fixture")
    ref = json.loads(output)
    custody()
    replay(E, ref)
    trial = read("trial-0")
    a = trial["retained"]
    check(not trial["action"] and not trial["staged"] and trial["singleton_forwards"] == 211 and
          trial["graph_calls"] == [210]*12 and trial["observed_positions"] == 2520 and
          read("terminal")["not_started"] == list(range(1,9)), "no treatment")
    check(a["end"] == [210] and a["choices"] == a["streamed"]+[1], "events")
    changes = [(i, x, y) for i, (x, y) in enumerate(zip(ref["token_ids"],a["streamed"],strict=True))
               if x != y]
    raw = read("transcript")["raw"]
    check(sha256(raw.encode()).hexdigest() == a["text"]
          and sha256(ref["raw"].encode()).hexdigest() == ref["raw_sha256"], "text hashes")
    mask = re.compile(r"\[(\d+), (\d+), (\d+), (\d+)\]")
    check(mask.sub("[]",raw) == mask.sub("[]",ref["raw"]), "non-coordinate content")
    boxes = list(zip(mask.findall(ref["raw"]), mask.findall(raw), strict=True))
    coords = [(i//3+25, i%3+1, ("left","top","right","bottom")[j], int(x), int(y))
              for i,(old,new) in enumerate(boxes) for j,(x,y) in enumerate(zip(old,new,strict=True))
              if x != y]
    check(len(boxes)==9 and len(coords)==len(changes)==6 and changes[0][0]==59 and
          all(abs(x-y)==1 for _,_,_,x,y in coords), "observed differences")
    print("Index, saved ID, observed ID",changes)
    print("Page, box, side, saved, observed",coords)
    print("No paired step executed. Control agreement with saved Linux output failed.")


if __name__ == "__main__":
    cold()
