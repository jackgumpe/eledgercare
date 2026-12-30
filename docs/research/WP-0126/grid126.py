"""Measure the design margin at a matched second-page opportunity, even if L equals I."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys
from zlib import decompress

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("WP-0125")
GRID = (404, 424, 444, 464)


def margin(root, slot, case):
    def get(kind, k):
        return json.loads((root / "evidence" / f"{kind}-{k}.json").read_bytes())
    l, i = [get("scores", k) for k in (slot, slot+1)]
    u, v = [get("output", k) for k in (slot, slot+1)]
    assert u["case"] == v["case"] == case and (l["arm"], i["arm"]) == ("L", "I")
    j = l["fork"]
    assert j == i["fork"]
    if j is None:
        return None
    a, b = [[e for e in row["events"] if e["position"] == j] for row in (l, i)]
    e, = a
    f, = b
    assert all(e[key] == f[key] for key in ("comparison", "guard", "prefix", "raw"))
    h = u["token_ids"][:j]
    assert h == v["token_ids"][:j]
    if (e["guard"]["marker_cum"] != 2 or not e["displaced"] or
            e["decision"]["free"] != 223 or 223 not in e["decision"]["blocked"]):
        return None
    # Restrict the secant check to the same box and exact token suffix as the endpoints.
    ref = json.loads((OLD / "evidence/output-9.json").read_bytes())["token_ids"]
    if h[-34:] != ref[196-34:196]:
        return None
    raw = decompress(b64decode(e["raw"]["zlib_b64"], validate=True))
    assert len(raw) == 129280*4 and sha256(raw).hexdigest() == e["raw"]["sha256"]
    lf, spaces = [unpack_from("<f", raw, 4*k)[0] for k in (201, 262)]
    return lf - spaces, j, u["token_ids"][j], v["token_ids"][j]


def main():
    endpoints = [margin(OLD, 9, "inset_far"), margin(OLD, 6, "inset_near")]
    assert endpoints == [(2.9375, 196, 201, 262), (-1.8125, 196, 262, 262)]
    print("Endpoint margins at 224 and 604", endpoints)
    if sys.argv[1:] == ["endpoints"]:
        return
    assert not sys.argv[1:]
    observed = []
    print("y estimated observed residual j L I")
    for k, y in enumerate(GRID):
        m = margin(HERE, k*3, f"y{y}")
        expected = (459-y)/80
        observed.append(m[0] if m else None)
        if m is None:
            print(y, expected, "no matched margin")
        else:
            print(y, expected, m[0], m[0]-expected, *m[1:])
    for k, (a, b) in enumerate(zip(observed, observed[1:])):
        print(GRID[k], GRID[k+1], "unresolved" if None in (a, b)
              else "decrease" if b < a else "tie" if b == a else "increase")


if __name__ == "__main__":
    main()
