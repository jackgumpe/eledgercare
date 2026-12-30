"""Offline sensitivity and paired page differences. Never run in the decoder."""
from base64 import b64decode
from hashlib import sha256
import json
from math import inf, isfinite, log
from pathlib import Path
from struct import pack, unpack
import sys
from zlib import decompress, error as ZlibError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "WP-0125"))
from predict125 import BLOCK, N, decide

PAGE, LF = 128827, 201
LIMIT = log(2)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, expected=None):
    data = path.read_bytes()
    need(expected is None or sha256(data).hexdigest() == expected, path.name)
    return json.loads(data)


def raw(event, ids):
    n = len(ids)
    need(event["position"] == n and event["prefix"] == sha256(pack(f"<{n}I", *ids)).hexdigest(),
         "event history")
    receipt = event["raw"]
    buf = decompress(b64decode(receipt["zlib_b64"], validate=True))
    need(len(buf) == 4*N and sha256(buf).hexdigest() == receipt["sha256"], "raw receipt")
    v = unpack(f"<{N}f", buf)
    need(all(map(isfinite, v)), "nonfinite raw scores")
    return v


def continuation(event, ids):
    """Recover the native next winner even if the pair defers to I."""
    d, n = event["decision"], len(ids)
    values = list(raw(event, ids))
    seen = [k for k in range(max(0, n-1024)+34, n) if ids[k-34:k] == ids[-34:]]
    banned = sorted({ids[k] for k in seen})
    need(banned == d["blocked"] and seen == event["earlier"], "next repeat history")
    for k in banned:
        values[k] = -inf
    need(sha256(pack(f"<{N}f", *values)).hexdigest() == event["repeat"], "repeat mask")
    pages, length = ids.count(PAGE), ids[::-1].index(PAGE)
    need(event["guard"] == dict(marker_cum=pages, scanned=n, page_len=length), "page state")
    forced = pages > 3 or length >= 20000
    if forced:
        k = 1 if pages >= 3 else PAGE
        values = [-inf]*k + [values[k]] + [-inf]*(N-k-1)
    elif pages < 3:
        values[1] = -inf
    need(sha256(pack(f"<{N}f", *values)).hexdigest() == event["page"], "page mask")
    top = values.index(max(values))
    need(top == d["native"] and isfinite(values[top]), "next winner")
    protected = forced or bool(banned) or top != d["choice"] or top in (0, 1, PAGE, 128829)
    return top, values, protected


def sensitivity(z_l, z_i, left, right):
    prediction = decide(z_l, z_i, left, right)
    lead = z_l - z_i
    need(lead >= 0, "inverted first choice")
    l, i = prediction["top_l"], prediction["top_i"]
    quiet = BLOCK not in (l, i)
    veto = "I" if l == BLOCK else "L"
    changed = veto != prediction["pick"]
    small = quiet and lead <= LIMIT
    need(not changed or small, "decision outside the sensitivity bound")
    return prediction, dict(quiet=quiet, small=small, veto=veto, changed=changed)


def analyze(out, traces, selection):
    x, y = (o["token_ids"] for o in out)
    j = selection["j"]
    need(out[0]["rasters"] == out[1]["rasters"] and
         out[0]["witness"]["prompt_ids"] == out[1]["witness"]["prompt_ids"], "input pair")
    need(all(t["fork"] == j for t in traces), "fork mismatch")
    event_lists = [t["events"] for t in traces]
    info = dict(j=j, reason=selection["reason"], lead=None, tops=None, page=None,
                eligible=False, quiet=None, small=None, veto="I", changed=None)

    def defer(reason):
        need(selection["reason"] == reason and selection["pick"] == selection["soft"] == "I",
             "incorrect fallback")
        return info

    if j is None:
        need(x == y and event_lists[0] == event_lists[1] and
             all("comparison" not in e for e in event_lists[0]), "unpaired no-fork case")
        return defer("no_fork")

    need(x[:j] == y[:j] and 1 <= x[:j].count(PAGE) <= 3, "prefix mismatch")
    before = [[e for e in events if e["position"] < j] for events in event_lists]
    need(before[0] == before[1], "earlier disagreement")
    forks, nexts = [], []
    for ids, events in zip((x, y), event_lists, strict=True):
        fork, = [e for e in events if "comparison" in e]
        after, = [e for e in events if e["position"] == j+1]
        need(fork["position"] == j and after["follow"] and fork["decision"]["choice"] == ids[j]
             and after["decision"]["choice"] == (ids+[1])[j+1], "choice not emitted")
        forks.append(fork)
        nexts.append(continuation(after, ids[:j+1]))
    a, b = forks
    need(all(a[k] == b[k] for k in ("raw", "prefix", "guard", "earlier", "repeat",
                                    "page", "comparison")), "different decision evidence")
    comp = a["comparison"]
    f, h = (comp[k]["decision"] for k in ("first", "candidate"))
    distinct = h["reason"] == "horizontal_survivor" and h["choice"] not in (h["native"], f["choice"])
    need(f == a["decision"] and (h if distinct else f) == b["decision"], "branch identity")
    z = raw(a, x[:j])
    piece = b["parts"][str(y[j])]
    horizontal = bool(piece) and not piece.strip(" \t")
    info.update(page=x[:j].count(PAGE), choices=(x[j], y[j]), tops=tuple(s[0] for s in nexts),
                lead=z[LF]-z[y[j]] if horizontal else None)
    if not distinct:
        need(x == y, "same action drift")
        return defer("same")
    if x[j] != LF or a["parts"].get("201") != "\n" or not horizontal:
        return defer("unsupported")
    if any(s[2] for s in nexts):
        return defer("protected")
    pred, flags = sensitivity(z[LF], z[y[j]], nexts[0][1], nexts[1][1])
    need(all(selection[k] == v for k, v in pred.items()) and
         (selection["z_l"], selection["z_i"]) == (z[LF], z[y[j]]), "recorded score disagreement")
    return dict(info, eligible=True, **flags)


def differences(baseline, other):
    return [p for p, (i, b) in enumerate(zip(baseline, other, strict=True), 1) if b and not i]


def compare(info, grades):
    base = grades["I"]["pages"]
    gains = {a: differences(base, r["pages"]) for a, r in grades.items()}
    losses = {a: differences(r["pages"], base) for a, r in grades.items()}
    rescues = gains["L"] if info["eligible"] else []
    return dict(info, gains=gains, losses=losses, rescues=rescues,
                fork_rescue=info["page"] in rescues, grades=grades)


def study(packet):
    root = HERE.parents[1]
    folder = root / "research" / packet / "evidence"
    data = read(root / "coordination" / packet / "results.json")
    rows = {(r["case"], r["arm"]): r for r in data["summary"]}
    need(data["slots"] == 18 and len(data["summary"]) == len(rows) == 30, "incomplete schedule")
    cases = [r["case"] for r in sorted(rows.values(), key=lambda r: r["slot"]) if r["arm"] == "L"]
    need(len(cases) == 6 and set(data["selections"]) == set(cases), "case coverage")
    result = []
    for index, case in enumerate(cases):
        grades = {a: rows[case, a] for a in "LIASP"}
        for r in grades.values():
            need(len(r["pages"]) == 3 and all(type(p) is bool for p in r["pages"]) and
                 r["ids"] == 2*sum(r["pages"]) and type(r["passed"]) is bool, "page grades")
        selection = data["selections"][case]
        outputs, traces, hashes = [], [], {}
        for slot, arm in enumerate("LI", 3*index):
            valid = read(folder / f"valid-{slot}.json")
            trial = read(folder / f"trial-{slot}.json", valid["sha256"])
            out, tr = (read(folder / f"{key}-{slot}.json", trial[key]) for key in ("output", "scores"))
            need(valid["slot"] == grades[arm]["slot"] == slot and
                 trial["target"] == [out["case"], tr["arm"]] == [case, arm], "misbound trial")
            need(out["stop"] == "stop" and out["token_ids"].count(PAGE) == 3 and
                 not tr["discarded"], "incomplete branch")
            hashes[arm] = trial["output"]
            outputs.append(out)
            traces.append(tr)
        need(trial["selection"] == selection and data["pairs"][case]["LI"]["paired"], "pair record")
        for arm, choice, digest in (("P", "pick", "selected"), ("S", "soft", "soft_selected")):
            source = selection[choice]
            need(selection[digest] == hashes[source] and grades[arm]["source"] == source and
                 all(grades[arm][k] == grades[source][k] for k in ("slot", "pages", "passed")),
                 "routed grades")
        info = analyze(outputs, traces, selection)
        grades["V"] = grades[info["veto"]]
        result.append(dict(compare(info, grades), case=case, pick=selection["pick"], soft=selection["soft"]))
    return result


def report(records):
    for r in records:
        print(r["case"], r["reason"], "j", r["j"], "page", r["page"], "L/I", r.get("choices"),
              "LF lead", r["lead"], "next", r["tops"], "quiet", r["quiet"], "small", r["small"],
              "S/P/V", r["soft"]+r["pick"]+r["veto"], "changed", r["changed"],
              "LF rescue", r["rescues"], "at fork", r["fork_rescue"] if r["eligible"] else None)
        for arm in "LASPV":
            window = int(r["grades"][arm]["passed"]) - int(r["grades"]["I"]["passed"])
            if r["gains"][arm] or r["losses"][arm] or window:
                print(" ", arm, "vs I gained", r["gains"][arm], "lost", r["losses"][arm],
                      "window", f"{window:+d}")
    for name, group in (("challenges", records[:4]), ("offset", records[4:5]), ("prior", records[5:])):
        n = len(group)
        counts = [sum(bool(r[k]) for r in group) for k in ("eligible", "quiet", "small", "changed")]
        e, q, b, c = counts
        print(name, f"eligible {e}/{n} quiet {q}/{e} small {b}/{q} changed {c}/{q}",
              f"LF rescues {sum(len(r['rescues']) for r in group)}/{3*n} fork {sum(r['fork_rescue'] for r in group)}/{e}")
        for arm in "ILASPV":
            rows = [r["grades"][arm] for r in group]
            gain, loss = [sum(len(r[k][arm]) for r in group) for k in ("gains", "losses")]
            print(arm, f"orders {sum(r['ids'] for r in rows)}/{6*n} pages {sum(sum(r['pages']) for r in rows)}/{3*n}",
                  f"windows {sum(r['passed'] for r in rows)}/{n} pages vs I +{gain} -{loss}")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["WP-0125"], ["WP-0126"]):
        raise SystemExit("usage: rescue126.py [WP-0125|WP-0126]")
    try:
        report(study(sys.argv[1] if len(sys.argv) == 2 else "WP-0126"))
    except (OSError, ValueError, IndexError, KeyError, TypeError, ZlibError) as exc:
        raise SystemExit(f"Incomplete or inconsistent evidence: {exc}") from exc
