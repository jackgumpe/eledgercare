"""Offline w09 control. Read tracked bytes only. The choices supply a script, not logits."""
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S, PAGE, IMAGE, EOS = 827, 128827, 128815, 1
LOOP, CONTEXT, PAGE_LIMIT = 24000, 131072, 20000


def require(ok, why):
    if not ok:
        raise ValueError(why)


def pinned(name, digest):
    data = (ROOT / name).read_bytes()
    require(sha256(data).hexdigest() == digest, f"changed input {name}")
    return data


def inputs():
    for name, digest in (
        ("hf-modeling_unlimitedocr", "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f"),
        ("hf-modeling_deepseekv2", "24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2"),
        ("hf-_sparse_base_impl", "86da9c5638704bb9338575040568a97b3e10820bbeb426f51c07e866f3423ccd"),
    ):
        pinned(f"research/astra/sources/{name}.py.txt", digest)
    base = "docs/research/WP-0092/evidence/"
    out = json.loads(pinned(base + "output-25.json",
                            "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf"))
    trace = json.loads(pinned(base + "trace-25.json",
                              "52d58603d84362750f7ddd8b97c832c29dff160dff76303cc7f293e79a98ecc8"))
    w, kw = out["witness"], out["kwargs"]
    prompt, x = w["prompt_ids"], out["token_ids"]
    require(prompt == [0] + ([PAGE] + [IMAGE] * 273) * 3 + [37460, 4366, 76466, 16]
            and len(prompt) == S and w["prefill_ids"] == list(range(12)), "prefill")
    require(out["case"] == trace["case"] == "w09" and trace["slot"] == 25
            and out["native_match"] and out["stop"] == "stop" and len(x) == 210
            and EOS not in x and w["eos"] == EOS and x.count(PAGE) == 3, "reference")
    require([(i, v) for _, v, i in trace["choices"]] == list(enumerate(x + [EOS])), "script")
    require([kw[k] for k in ("max_new_tokens", "max_length", "max_page_tokens",
                             "no_repeat_ngram_size", "ngram_window", "ngram_whitelist_token_ids",
                             "page_count_guard", "temperature", "eval_mode")]
            == [LOOP, CONTEXT, PAGE_LIMIT, 35, 1024, None, True, 0, False], "settings")
    layout = w["prefill_layout"]
    spans = tuple(zip(layout["bmin"][0], layout["bmax"][0], strict=True))
    require(len(trace["layers"]) == 12 and all(layer["positions"] == [S] + list(range(832, 1037, 32))
            for layer in trace["layers"]), "refresh positions")
    return prompt, x + [EOS], spans


@dataclass(frozen=True)
class Cache:
    main: int = S
    router: int = S
    markers: int = 0
    page: int = 0
    token: int = 4
    blocks: tuple = ()
    refresh: tuple = ()


def consume(c, token, spans):
    """One symbolic cached row. Only the three w09 response pages are in scope."""
    p = c.main
    markers = c.markers + (token == PAGE)
    page = min(3, c.page + (token == PAGE))
    require(1 <= markers <= 3, "unsupported page")
    remote = tuple(range(p // 32 - 3))
    same = tuple(i for i, (lo, hi) in enumerate(spans) if 0 <= lo <= markers - 1 <= hi and i in remote)
    return Cache(p + 1, c.router + 1, markers, page, 274 if token == PAGE else c.token + 1,
                 same or remote, c.refresh + ((p,) if p == S or p % 32 == 0 else ()))


def reference(prompt, x):
    """Reconstruct from the entire committed prefix and prompt image locations."""
    n = len(prompt) + len(x)
    if not x:
        return Cache(n, n, 0, 0, prompt[::-1].index(IMAGE))
    page = x.count(PAGE)
    blocks = {i // 32 for i, v in enumerate(prompt)
              if v == IMAGE and prompt[:i].count(PAGE) == page and i // 32 <= (n - 1) // 32 - 4}
    require(blocks, "unexpected fallback")
    return Cache(n, n, page, page, 274 + x[::-1].index(PAGE), tuple(sorted(blocks)),
                 (S, *range(832, n, 32)))


def guard(x, scores, limit=PAGE_LIMIT):
    """Sparse artificial scores, with every omitted score equal to negative infinity."""
    tail = x[-1024:]
    banned = {tail[i] for i in range(34, len(tail)) if tail[i-34:i] == tail[-34:]}
    pages = x.count(PAGE)
    age = x[::-1].index(PAGE) if pages else len(x)
    keep = None
    if pages > 3:
        keep = EOS
    elif age >= limit:
        keep = PAGE if pages < 3 else EOS
    valid = [v for v in scores if v not in banned and
             (v == keep if keep is not None else v != EOS or pages >= 3)]
    # With no finite survivor the lowest vocabulary ID wins the all-tied row.
    choice = min(valid, key=lambda v: (-scores[v], v)) if valid else 0
    return choice, banned, (len(x), pages, age)


def replay(script, spans, at=None, draft=None, *, loop=LOOP, context=CONTEXT, leak=False, log=None):
    """Try one pair, then resume singleton rows. No second choice until its prefix commits."""
    x, states = [], []
    events = [] if log is None else log
    c, staged, trial = Cache(), None, None
    finish = "length"
    try:
        events.append(("prefill", S))
        while True:
            t = len(x)
            if t:
                c = staged if staged is not None else consume(c, x[-1], spans)
                staged = None
                events.append(("consume", x[-1]))
            states.append(c)
            if t == loop:
                break
            if t == at and t + 1 < loop and S + t + 1 < context:
                staged = consume(c, draft, spans)
                trial = (c, staged)
            token, banned, scanned = guard(x, {script[t]: 1})
            require(not banned and token == script[t], f"script guard at {t}")
            events.append(("choice", token, scanned))
            if token == EOS:
                finish = "stop"
                break
            if staged is not None and token != draft:
                if leak:  # Fault injection. Crop both lengths but carry the tentative coordinates.
                    c = replace(c, page=staged.page, token=staged.token)
                    states[-1] = c
                staged = None
            x.append(token)
            events.extend([("append", token), ("put", token)])
            if S + len(x) >= context:
                break
    finally:
        events.extend([("restore",), ("end",)])
    return x, states, events, finish, trial


def check_guards():
    q = list(range(10, 44))
    require(guard([7] * 34, {7: 1})[:2] == (7, set()), "no full gram")
    require(guard([7] * 35, {7: 3, 9: 1, 8: 1})[:2] == (8, {7}), "overlap and tie")
    require(guard(q + [5] + q + [6] + q, {5: 3, 6: 2, 8: 1})[:2] == (8, {5, 6}), "two bans")
    inside = q + [5] + [9] * 955 + q
    require(len(inside) == 1024 and guard(inside, {5: 2, 6: 1})[:2] == (6, {5}), "oldest")
    outside = inside[:-34] + [9] + q
    require(guard(outside, {5: 2, 6: 1})[:2] == (5, set()), "expiry")
    scores = {EOS: 3, 8: 2, PAGE: 1}
    require(guard([PAGE] * 2, scores)[0] == 8 and guard([PAGE] * 3, scores)[0] == EOS, "unlock")
    require(guard([PAGE] * 4, {EOS: 1, 8: 2})[0] == EOS, "extra marker")
    long = [9] * PAGE_LIMIT
    require(guard([PAGE] + long[:-1], scores)[0] == 8 and guard([PAGE] + long, scores)[0] == PAGE
            and guard([PAGE] * 3 + long, {EOS: 1, 8: 2})[0] == EOS, "page limit")
    require(guard(q + [PAGE] + q, scores, limit=34)[:2] == (0, {PAGE}), "forced banned PAGE")
    require(guard([], scores) == (8, set(), (0, 0, 0)), "reset")


def main():
    prompt, script, spans = inputs()
    serial = replay(script, spans)
    require(serial == replay(script, spans), "unstable symbolic control")
    x, states, events, finish, _ = serial
    require(states == [reference(prompt, x[:t]) for t in range(211)], "serial state")
    require(x == script[:-1] and finish == "stop" and events[-3:] ==
            [("choice", EOS, (210, 3, 68)), ("restore",), ("end",)], "terminal choices")
    for kind in ("consume", "append", "put"):
        require([e[1] for e in events if e[0] == kind] == x, kind)

    cases = [(69, 201), (69, PAGE), (70, PAGE), (71, 128828), (141, PAGE),
             (209, 64839), (210, 201)]
    for t, d in cases:
        trial = replay(script, spans, t, d)
        require(trial[:4] == serial[:4], f"retained state, guards or callbacks at {t}, draft {d}")
        require(trial[4] == (states[t], reference(prompt, x[:t] + [d])), f"staging at {t}")
        kept = 1 + int(d == script[t] != EOS)
        print(f"t={t} draft={d} decisions={script[t:t+kept]} retained={states[t+kept-1].main}")

    bad = replay(script, spans, 69, PAGE, leak=True)
    require(bad[0] == x and bad[2:4] == serial[2:4] and bad[1][:69] == states[:69]
            and bad[1][69] != states[69], "token-only false pass")
    require((bad[1][70].main, bad[1][70].page, bad[1][70].token) == (897, 2, 275)
            and (states[70].main, states[70].page, states[70].token) == (897, 1, 343), "leak")
    print("Fault detected at t=69 despite identical IDs and callbacks")
    check_guards()
    for loop, context, emitted, consumed in ((70, CONTEXT, 70, 70), (LOOP, S+70, 70, 69),
                                             (71, CONTEXT, 71, 71), (LOOP, S+71, 71, 70)):
        y, rows, callbacks, reason, trial = replay(script, spans, 69, 201, loop=loop, context=context)
        require(y == x[:emitted] and rows == states[:consumed+1] and reason == "length"
                and (trial is None) == (emitted == 70), "budget state")
        require(callbacks == events[:1 + 3 * emitted + consumed] + events[-2:], "budget callbacks")
    log = []
    try:
        replay([], spans, log=log)
    except IndexError:
        require(log == [("prefill", S), ("restore",), ("end",)], "exception cleanup")
    else:
        raise ValueError("missing script did not fail")
    print("PASS w09 symbolic controls, repeat and page guards, budgets and cleanup")


if __name__ == "__main__":
    main()
