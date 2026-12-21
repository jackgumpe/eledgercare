# What survived the independent checks

[Neon](../../agent-reports/eld-math-reviewer/WP-0069/002_2026-12-21_review_eld-math-reviewer.md) grouped six attention index and mask intervals after reviewing the trace. [Opus](../../agent-reports/eld-owner-probe/WP-0069/005_2026-12-21_review_eld-owner-probe.md) checked the two leading subregions and launch mapping. The chair reproduced the following from the saved clocks. All results here describe this page and these steps.

| Portion of the matched eight steps | Host timing | With GPU activity recording |
| --- | ---: | ---: |
| Whole window | 400.423 ms | 609.302 ms |
| Attention routing and masks, six disjoint regions | 201.512 ms (50.32%) | 317.125 ms (52.05%) |
| Within that group, index preparation and block selection | 126.248 ms (31.53%) | 200.550 ms (32.91%) |

The group contains index projection and rotary preparation, index append, summary construction, scoring, selection and the attention mask. These are sparse-attention operations, separate from choosing experts. This is a post-hoc grouping of elapsed intervals. Do not add the subset to the parent. The 7.92% spent in the summary interval on the host run is neither an expected gain nor a bound on the effect of changing a schedule.

**A second tracing cost matters.** For the 196 steps before enabling collection, the host and activity reads respectively took 51.03 and 49.93 ms per step. For the final 154 steps after disabling collection they took 49.36 and 64.89 ms per step. That last difference amounts to 2.393 seconds of the 2.498-second page difference. The slower tail is consistent with an ongoing observation effect. It does not separate that effect from drift or other causes. The activity read was last and stays separate. The mark at choice 196 precedes enable. The first complete interval after disable begins at choice 209. The retained window uses edges 198…206.

The [launch cross-check](launches.json) also counted 204,800 calls to `cudaGetDevice` across the eight steps, among 273,464 runtime records. A query is not a kernel launch. The chair checked IDs 17 and 211 against the pinned CUPTI runtime header. High call counts, CPU occupancy and short kernels make host issue cost a plausible explanation. The 52.16% window expansion and missing untraced device clock prevent a categorical CPU-versus-GPU diagnosis. The 7.82% device overlap in the activity run cannot serve as an ordinary-run utilization estimate. The common observer also has unmeasured cost.

**Recommendation.** Use the [host-only comparison](../../research/WP-0069/findings.md#smallest-next-comparison) to distinguish position setup and projection from eligibility and ranking on a fixed prefix. Predeclare a comparison that can distinguish the measured separation from the cost of extra hooks, including balanced repeats. Defer a dispatch rewrite until attribution holds. The current measurements give no reason to put memory preallocation or expert-count transfer first.

## Reproduction

Use the primary replay and launch check linked in [the findings](../../research/WP-0069/findings.md). These additional standard-library checks read the original recorded boundaries and test three more rejection cases without opening a device. Run from the repository root.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
from collections import Counter
import json
s = json.loads(Path("docs/coordination/WP-0069/summary.json").read_bytes())
for k,slot in (("host",5),("activity",6)):
    f = Path(f"docs/research/WP-0069/evidence/trace-{slot}.json")
    t = json.loads(f.read_bytes())
    e = [x[0] for x in t["decisions"]]
    print(k,"before,enable,after ms per step",
          (e[196]-e[0])/196e6,(e[209]-e[196])/13e6,(e[363]-e[209])/154e6,
          "absolute after seconds",(e[363]-e[209])/1e9)
    sites = Counter()
    for n in range(477,485):
        markers = [(e[n-279],"between")]
        markers.extend((r[0],r[2]) for r in t["sites"][str(n)])
        markers.append((e[n-278],"end"))
        for (a,label),(b,_) in zip(markers,markers[1:]):
            sites[label] += b-a
    assert dict(sites)==s[k]["wall_ns"]
    group=sum(sites[label] for label in ("index_projection","selection","summaries","attention_mask","scoring","index_append"))
    print(group, sum(sites.values()),100*group/sum(sites.values()))
print("kernel counts",[b['kinds']['1'] for b in s['device_steps'].values()])
print("cuda runtime calls",sum(b['kinds']['4'] for b in s['device_steps'].values()))
PY
python3 -I -B - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, str(Path("docs/research/WP-0069").resolve()))
from launches import join, LO, HI, PROMPT, LAUNCH
edges = [[i*100] for i in range(364)]
trace = dict(tid=7, decisions=edges, sites={str(i):[] for i in range(LO,HI)})
a = edges[LO-PROMPT][0]
kernel = (1,a+15,a+16,2,0,1,0)
for start,tid,ret,expected in [(a-1,7,0,"partial boundary record"),(a+1,8,0,"unexpected thread or runtime error"),(a+1,7,1,"unexpected thread or runtime error")]:
    try:
        join(trace,[kernel,(4,start,a+5,tid,LAUNCH,1,ret)])
    except RuntimeError as e:
        assert str(e)==expected
    else:
        raise AssertionError("negative case accepted")
print("Cross-boundary, foreign-thread and nonzero status cases rejected.")
PY
```
