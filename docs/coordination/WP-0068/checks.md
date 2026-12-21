# What the saved records already settle

Six official WP-0067 dense readings. One earlier warm-up in WP-0066 failed. WP-0067's one successful warm-up is excluded. The [phase boundaries](../../research/WP-0067/stock.py#L45-L79) let us narrow the next question without another run.

| Interval | Median milliseconds over six |
| --- | ---: |
| Read, render and check the image | 58.126 |
| Enter the observer, call inference, leave the observer and close the image | 17,636.186 |
| Save the raw reading, parse and finish the witness | 12.607 |
| Publish the result and synchronize | 2.012 |

The second interval takes **99.5771%** of combined elapsed time, calculated from sums across the six calls. The median complete time is **17.708815149 seconds**. The four medians need not add to the median total. These are host boundaries. Asynchronous work can cross them. No breakdown of the model call into prefill, token generation, observer, host waits or GPU compute follows from these clocks. A second, nested clock narrows the question further.

The [native generation loop](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1156-L1205) records time through the first selected token and time through final text decoding. The [observer](../../../workers/local_ocr/local_ocr/observer.py#L94-L104) saves both in each [raw receipt](../../research/WP-0067/evidence/raw-1.json). Subtracting within each call gives a median **17.429 s after first selection**, compared with **0.141 s through first selection** from the loop's own start. The post-first total is about **98.39%** of total page time over six slots. This is an approximate comparison of durations from two clocks. The inner loop uses wall time and the full page uses a monotonic clock. Post-first includes host dispatch, waits, monitoring, streaming if enabled, guards, later selections, teardown and text decoding. It is a reason to inspect the repeated path first. It does not identify an expensive kernel or imply this share is recoverable.

All six Linux output receipts are identical. Both saved modified Windows runs on this raster match Linux stock in all 363 emitted IDs, raw text and stop. Both earlier ordinary Windows runs differ from Linux stock at zero-based ID offset 341. The source PDF and rendered RGB agree across these records. A historical Windows reference would therefore misclassify at least one comparator here.

The high-pressure seal is printed `10-7O1`. The Linux and modified Windows readings give it the preceding row's ID `I0-701`. Neither a timing improvement nor an exact match would repair that error. Conversely a change to the right ID would need a separate quality evaluation. This check says nothing about other pages, intermediate states or relative speed on the two operating systems.

## Reproduce from the root

Read-only Python standard library on the [brief revision](https://github.com/jackgumpe/eledgercare/tree/d50abe5e3ae4c245f9b7e84b6ab919771bcb784b). No new inference.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
from statistics import median
import hashlib, json
def read(path):
    return json.loads(path.read_bytes())
e = Path("docs/research/WP-0067/evidence")
t = [read(e / f"time-{i}.json") for i in range(1,7)]
files = [e / f"output-{i}.json" for i in range(1,7)]
linux = [read(p) for p in files]
a = linux[0]
for f, r, d in zip(files, t, linux):
    assert hashlib.sha256(f.read_bytes()).hexdigest() == r["sha256"]
    assert d == a and r["elapsed_ns"] == r["phase_ns"][4] - r["phase_ns"][0]
assert a["count"] == len(a["token_ids"]) == 363 and a["stop"] == "stop"
assert a["native_match"] and a["witness"]["forwards"] == 364
print("median page seconds", median(r["elapsed_ns"] for r in t)/1e9)
def phase(r, i):
    return r["phase_ns"][i+1] - r["phase_ns"][i]
print("median phase ms", [round(median(phase(r,i) for r in t)/1e6,3) for i in range(4)])
print("call interval %", round(100*sum(phase(r,1) for r in t)/sum(r["elapsed_ns"] for r in t),4))
first, remaining = [], []
for i, slot in enumerate(linux, 1):
    native, = read(e / f"raw-{i}.json")["native"]
    assert native["text"] == slot["raw"] and native["token_ids"] == slot["token_ids"]
    assert native["prompt_len"] == 279 and native["finish_reason"] == slot["stop"]
    assert 0 < native["prefill_time_s"] <= native["time_s"] <= t[i-1]["elapsed_ns"]/1e9
    first.append(native["prefill_time_s"])
    remaining.append(native["time_s"] - native["prefill_time_s"])
print("medians to first and after first, s",median(first),median(remaining))
print("after first, approximate %",round(100*sum(remaining)/(sum(r["elapsed_ns"] for r in t)/1e9),4))
truth = read(Path("docs/evaluation/WP-0015/dev/dense/truth.json"))
assert truth["source_sha256"] == a["raster"]["source_sha256"]
row = truth["pages"][0]["tables"][0]["rows"][2]
assert [x["text"] for x in row[:2]] == ["10-7O1","Seal, high pressure"]
assert a["page"]["tables"][0]["rows"][2][:2] == ["I0-701","Seal, high pressure"]
assert "<td>I0-701</td><td>Seal, high pressure</td>" in a["raw"]
old = Path("docs/research/WP-0015/carbon-evidence")
for mode in ("carbon_bf16","native"):
    windows = sorted(old.glob(f"carbon-dense-*/*-{mode}/02-dense-{mode}/window-001.json"))
    assert len(windows) == 2
    for w in windows:
        v, raw = read(w), read(w.parent / "raw-001.json")
        assert v["source_sha256"] == raw["source_sha256"] == a["raster"]["source_sha256"]
        assert raw["rgb_sha256"] == a["raster"]["rgb_sha256"]
        assert v["finish_reason"] == a["stop"] and len(v["window_token_ids"]) == 363
        diff = [i for i,(x,y) in enumerate(zip(v["window_token_ids"],a["token_ids"])) if x!=y]
        assert diff == ([] if mode == "carbon_bf16" else [341])
        assert (v["raw_output"] == a["raw"]) == (mode == "carbon_bf16")
        print(w.parts[-4],mode,"different token offsets",diff)
PY
```
