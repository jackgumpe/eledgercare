"""Reconstruct only the next repeat mask from the prefix and an assumed token."""
from pathlib import Path
import json

here = Path(__file__).resolve().parent
data = here.parents[1] / "research/WP-0116/evidence"
out = json.loads((data / "output-w62.json").read_bytes())
tokens = out["token_ids"]
parts = json.loads((here.parent / "WP-0115/pieces.json").read_bytes())["parts"]
trial = json.loads((here / "summary.json").read_bytes())["replays"][0]
j = 1995
assert j == trial["position"] and tokens[j] == trial["native"]["token"] == 14
assert trial["unrestricted"]["token"] == 223 and trial["native"]["runner"] == 201
assert parts["33415"] == "964"
assert tuple(parts[str(i)] for i in (14, 223, 201)) == (",", " ", "\n")


def previous(prefix):
    """List (old continuation index, token ID) for every completed matching context."""
    n = len(prefix)
    key = prefix[-34:]
    return [(i, prefix[i]) for i in range(max(0, n - 1024) + 34, n)
            if prefix[i - 34:i] == key]


prefix = tokens[:j]
assert previous(prefix) == [(1909, 223)]
for k, expected in [(14, []), (223, [(1910, 33415)]), (201, [])]:
    bans = previous(prefix + [k])
    assert bans == expected
    print(f"{j} with {parts[str(k)]!r} ({k}) gives {bans} at {j+1}")
print("Only comma was emitted. No scores at 1996 or subsequent output are inferred.")
