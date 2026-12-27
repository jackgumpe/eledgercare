"""Request-scoped, CPU-only change of placement. Only the issuer handles scores."""
from contextlib import contextmanager
import inspect
import sys
from time import monotonic_ns as now

import host
from audit import require
from chronology import Clock


class Timeline(Clock):
    # Use a separate callback, since the frame immediately below the event is needed.
    def __init__(self, codes, kind):
        super().__init__(codes)
        self.kind = kind
        self.scan = None
        self.releases = []
        self.mapping[codes["gen"]].update((1161, 1189))
        require({1161, 1189} <= {n for _, _, n in codes["gen"].co_lines()}, "release sites")

    def line(self, code, n):
        if n not in self.mapping[code]:
            return sys.monitoring.DISABLE
        t = now()
        if n in (540, 580):
            self.prefill.append(t)
            return
        f = sys._getframe(1).f_locals
        if n == 1177:
            self.choices.append([t, f["nxt"], f["step"]])
            return
        # 1161 executes once before prefill. 1189 occurs after append and before
        # the context-cap test. Do not schedule if that test or the loop will stop.
        if n == 1189 and (f["pos"]+1 >= f["max_length"] or f["step"]+1 >= f["max_new_tokens"]):
            return
        offset = len(f["gen"])
        token = f["gen"][-1] if offset else None
        require(offset == len(self.releases) and (n == 1161) == (offset == 0), "release order")
        if self.kind == "H":
            self.scan.early(offset, token)
        self.releases.append([t, offset, token, now()])


def apply(logits, ids):
    if ids:
        logits[ids] = -float("inf")
    return logits


@contextmanager
def placed(model, watch, timer, kind, slot):
    env = inspect.unwrap(model._uocr_generate).__globals__
    original = env["_uocr_no_repeat_ngram"]
    require(original.__code__ in watch.targets and timer.kind == kind, "observer target")
    if kind == "N":
        yield
        require(env["_uocr_no_repeat_ngram"] is original, "native guard")
        return

    with host.Scan(kind, slot) as scan:
        timer.scan = scan

        def guard(logits, gen_ids, ngram_size, window_size, whitelist):
            require((ngram_size, window_size) == (35, 1024) and not whitelist, "guard profile")
            n = len(gen_ids)
            require(len(timer.releases) == n+1 and len(scan.records) == n, "guard position")
            ids = scan.guard(n, gen_ids[-1] if n else None)
            return apply(logits, ids)

        # Count the replacement at the same call boundary. The stock witness
        # requires exactly one visited repeat call per choice, including stop.
        require(guard.__code__ not in watch.targets, "duplicate observer")
        spec = watch.targets.pop(original.__code__)
        watch.targets[guard.__code__] = spec
        env["_uocr_no_repeat_ngram"] = guard
        try:
            yield
            require(env["_uocr_no_repeat_ngram"] is guard, "guard binding")
        finally:
            env["_uocr_no_repeat_ngram"] = original
            watch.targets[original.__code__] = watch.targets.pop(guard.__code__)
    require(env["_uocr_no_repeat_ngram"] is original and original.__code__ in watch.targets,
            "guard restoration")


def record(timer, slot):
    scan = timer.scan
    return dict(arm=timer.kind, slot=slot, releases=timer.releases,
                records=scan.records if scan else [], lifecycle=scan.lifecycle if scan else None)


def verify(h, slot, kind, token_ids, choices, phase):
    require((h["arm"], h["slot"]) == (kind, slot), "arm")
    releases = h["releases"]
    require(len(releases) == len(choices) == len(token_ids)+1, "release count")
    for i, (start, offset, token, finish) in enumerate(releases):
        require((offset, token) == (i, token_ids[i-1] if i else None), "token at issue")
        require((choices[i-1][0] if i else phase[1]) < start <= finish < choices[i][0],
                "release clocks")
    if kind == "N":
        require(not h["records"] and h["lifecycle"] is None, "native path")
        return
    host.validate(kind, slot, h["records"], token_ids)
    life = h["lifecycle"]
    require(phase[1] <= life["start"] <= life["opened"] < releases[0][0]
            and choices[-1][0] < life["closing"] <= life["closed"] < phase[2], "helper lifecycle")
    require((type(life["pid"]) is int and life["pid"] > 0) if kind in "HC"
            else life["pid"] is None, "child identity")
    for i, r in enumerate(h["records"]):
        start, _, _, finish = releases[i]
        if kind == "H":
            require(start <= r["send"] <= r["sent"] <= finish, "early submission")
        require(finish < r["guard"] <= r["received"] <= choices[i][0], "consumer clocks")
