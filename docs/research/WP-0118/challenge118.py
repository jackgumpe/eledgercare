"""Black-box CPU probes for the three WP-0118 selectors. No model or tokenizer."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "WP-0117"))
import ranks as r

EOS, COMMA, LF, SPACE, DOUBLE, PAGE = 1, 14, 201, 223, 262, 128827
TOP, OLD = 7792, 33415                       # 107 and 964
FUSED, UNCERTAIN = 80000, 80001              # synthetic slots
PARTS = {int(k): v for k, v in r.PARTS.items()}
PARTS.update({8834: "999", DOUBLE: "  "})   # WP-0117 tail and fragment tables


def valid_header(append):
    source = (r.R / "WP-0015/astra/formats.py").read_bytes()
    node, = [n for n in ast.parse(source).body if isinstance(n, ast.Assign)
             and getattr(n.targets[0], "id", None) == "BLOCK"]
    pattern = ast.literal_eval(node.value.args[0])
    m = re.fullmatch(pattern, r.START + append)
    if not m:
        return False
    left, top, right, bottom = map(int, m.groups()[1:])
    return 0 <= left < right <= 999 and 0 <= top < bottom <= 999


def scores(*winners):
    """Descending order, all other scores tied well below these."""
    raw = [-1000.0] * r.N
    for i, k in enumerate(winners):
        raw[k] = float(len(winners) - i)
    return raw


class Suite:
    def __init__(self, decide):
        self.decide = decide
        self.cases = self.calls = 0
        self.failures = []

    def case(self, label, ids, raw, free, native, *, a=None, b=None, parts=PARTS, used=()):
        """Specify the expected exceptions directly. By default all arms keep native."""
        self.cases += 1
        blocked = r.bans(ids)
        for arm, change in (("S", None), ("A", a), ("B", b)):
            self.calls += 1
            history, logits, keys = ids.copy(), raw.copy(), set(used)
            expected = native if change is None else change
            wanted = set(used)
            if arm == "A" and change is not None:
                wanted.add(tuple(ids[-34:]))
            try:
                try:
                    result = self.decide(arm, history, logits, parts.get, keys)
                except ValueError:
                    if native is not None:
                        raise
                else:
                    assert native is not None, "must fail on empty support"
                    assert type(result) is dict and json.loads(json.dumps(result, allow_nan=False)) == result
                    assert isinstance(result["reason"], str) and result["reason"]
                    values = [result[k] for k in ("free", "native", "choice")]
                    assert all(type(k) is int for k in values + result["blocked"])
                    assert result["blocked"] == blocked, (result["blocked"], blocked)
                    assert values == [free, native, expected], (values, [free, native, expected], result["reason"])
                assert history == ids and logits == raw, "input mutated"
                assert keys == wanted, "wrong intervention history"
            except Exception as exc:
                self.failures.append(f"{label} arm {arm} {exc!r}")

    def archived(self):
        table = r.read(r.C / "WP-0117/fragments.json")
        assert table["pin"] == r.TOKENIZER
        for tail, tokens in table["tails"].items():
            assert "".join(PARTS[k] for k in tokens) == tail
        expected = {67: (COMMA, LF, 10, 22741), 124: (59799, DOUBLE, 6, 28455),
                    184: (59799, DOUBLE, 2, 30802), 186: (COMMA, LF, 2, OLD)}
        seen = []
        for (packet, w, page, j), (p, h, order, free) in zip(r.CASES, r.samples(), strict=True):
            assert p == page and j == len(h)
            seen.append(page)
            cap = r.read(r.R / f"WP-0{packet}/evidence/scores-w{w:02}.json")
            if packet == 116:
                cap = cap["observations"][-1]
            raw = list(r.vector(cap["vectors"]["before"]))  # free may already mask EOS
            if page == 4:
                assert order[0] == 17508 and r.bans(h) == [11342]
                self.case("archive 4", h, raw, 17508, 17508)
                continue
            native, b, rank, after_a = expected[page]
            assert order[0] == native and order[rank-1] == b and free[SPACE] == max(free)
            rows = table["fragments"][str(page)]
            assert [k for k, _, _ in rows] == [SPACE] + order[:r.LIMIT]
            parts = PARTS | {k: text if state == "stable" else None for k, state, text in rows}
            assert parts[SPACE] == " " and parts[b].isspace() and parts[native] in (",", "poly")
            used = {tuple(h[830:864])} if page == 186 else set()
            self.case(f"archive {page}", h, raw, SPACE, native, a=SPACE, b=b, parts=parts, used=used)
            assert r.bans(h + [SPACE]) == [after_a] and r.bans(h + [b]) == []
            print(f"archive {page} at {j} expected S/A/B {native}/{SPACE}/{b} rank {rank} next bans {[after_a]}/[]")
        assert seen == [4, 67, 124, 184, 186]
        control = r.read(r.R / "WP-0115/evidence/output-w23.json")["token_ids"]
        assert control[1996] == TOP and r.bans(control[:1996]) == [OLD]
        assert r.join(control[:1997]).endswith("<BLOCK>text[57, 107")
        for winner, second in ((TOP, OLD), (OLD, TOP)):
            self.case(f"69 hypothetical {winner}", control[:1996], scores(winner, second), winner, TOP)
        assert h[1924] == PAGE and h[1909:1911] == [SPACE, OLD]
        return h

    def fragments(self, h):
        tails = {"0": ", 624, 140]<FORK>", " 107,": " 624, 140]<FORK>",
                 "１０7": ", 624, 140]<FORK>", " 998": ", 624, 999]<FORK>",
                 " 107, 56": "0, 140]<FORK>", " 107, 624, 140]<FORK>": ""}
        for text, tail in tails.items():
            assert valid_header(text + tail)
            self.case(f"viable {text!r}", h, scores(SPACE, FUSED, LF), SPACE, FUSED,
                      parts=PARTS | {FUSED: text})
        for text in (" 107,,", " 999", " 107, 56,", " 107, 624, 107]", "\n,"):
            self.case(f"dead {text!r}", h, scores(SPACE, FUSED, LF), SPACE, FUSED,
                      a=SPACE, b=LF, parts=PARTS | {FUSED: text})
        self.case("fused survivor", h, scores(SPACE, COMMA, FUSED, LF), SPACE, COMMA,
                  a=SPACE, b=FUSED, parts=PARTS | {FUSED: " 107,"})
        missing = PARTS | {UNCERTAIN: None}
        self.case("unknown native", h, scores(SPACE, UNCERTAIN, LF), SPACE, UNCERTAIN, parts=missing)
        self.case("unknown higher", h, scores(SPACE, COMMA, UNCERTAIN, LF), SPACE, COMMA,
                  a=SPACE, parts=missing)
        self.case("unknown lower", h, scores(SPACE, COMMA, LF, UNCERTAIN), SPACE, COMMA,
                  a=SPACE, b=LF, parts=missing)
        self.case("uncertain left", h, scores(SPACE, COMMA, LF), SPACE, COMMA,
                  parts=PARTS | {3661: None})
        tied = scores(SPACE, COMMA, DOUBLE, LF)
        tied[LF] = tied[DOUBLE]
        self.case("two legal ties", h, tied, SPACE, COMMA, a=SPACE, b=LF)
        tied[COMMA] = tied[SPACE]
        self.case("tie defeats space", h, tied, COMMA, COMMA)
        many = {k: f"x{k}" for k in range(81000, 81130)}
        self.case("rank 131", h, scores(SPACE, *many, LF), SPACE, 81000,
                  a=SPACE, b=LF, parts=PARTS | many)

    def history(self, h):
        probe = scores(SPACE, COMMA, LF)
        key = tuple(h[-34:])
        self.case("spent key", h, probe, SPACE, COMMA, b=LF, used={key})
        for gap in (990, 991):
            padded = h[:1924] + [16] * (gap - (len(h)-1909)) + h[1924:]
            assert len(padded)-1909 == gap
            if gap == 990:
                self.case("last match", padded, probe, SPACE, COMMA, a=SPACE, b=LF)
            else:
                self.case("expired", padded, probe, SPACE, SPACE)
        # Same next scores after either separator. Only the A branch excludes 964.
        pair = scores(OLD, TOP)
        for sep, token, bottom in ((SPACE, TOP, 140), (LF, OLD, 981)):
            assert valid_header(r.join([sep, token]) + f", 624, {bottom}]<FORK>")
        assert (r.join([TOP]), r.join([OLD])) == ("107", "964")
        self.case("after space", h + [SPACE], pair, OLD, TOP, used={key})
        self.case("after newline", h + [LF], pair, OLD, OLD)
        # A repeated space in ordinary payload or a later numeric field is out of scope.
        payload = h[:1924] + [SPACE] * 35
        self.case("payload", payload, probe, SPACE, COMMA)
        for name, old, new in (("title", [2067], [FUSED]), ("second comma", [], [SPACE, TOP, COMMA])):
            x = h.copy()
            for j in (len(h), 1909):
                if old:
                    assert x[j-4:j-3] == old
                    x[j-4:j-3] = new
                else:
                    x[j:j] = new
            assert r.bans(x) == [SPACE]
            self.case(name, x, probe, SPACE, COMMA, parts=PARTS | {FUSED: "title"})

    def boundaries(self, h):
        raw = scores(EOS, SPACE, COMMA, LF)
        self.case("EOS allowed", h, raw, EOS, EOS)
        self.case("EOS masked", h[962:], raw, SPACE, COMMA, a=SPACE, b=LF)
        self.case("extra page", [PAGE] + h, scores(SPACE, EOS), EOS, EOS)
        for pages, forced in ((2, PAGE), (3, EOS)):
            for size in (19999, 20000):
                x = [PAGE] * pages + [16] * size
                win = SPACE if size < 20000 else forced
                self.case(f"page {pages} length {size}", x, scores(SPACE), win, win)
        probe = scores(SPACE, COMMA, LF)
        pad = 23999 - len(h)
        # Keep the earlier match and its follower intact when padding.
        limited = h[:962] + [16] * (pad//2) + h[962:1800] + [16] * (pad-pad//2) + h[1800:]
        assert len(limited) == 23999 and r.bans(limited) == [SPACE]
        self.case("one token left", limited, probe, SPACE, COMMA)
        last = [PAGE] + [16] * (20000-864) + h[1:864]
        assert len(last) == 20000 and r.bans(last) == [SPACE]
        self.case("one page slot left", last, probe, SPACE, COMMA)
        # Deliberately unreachable prefix for fault injection. Forced EOS has no finite support.
        x = [PAGE] * 4 + [16] * 34 + [EOS] + [16] * 34
        assert r.bans(x) == [EOS]
        self.case("empty support", x, raw, EOS, None)


def main():
    if not __debug__:
        raise RuntimeError("assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", type=Path, default=HERE / "policy118.py")
    path = parser.parse_args().policy.resolve(strict=True)
    print("policy118.py sha256", hashlib.sha256(path.read_bytes()).hexdigest(), flush=True)
    spec = importlib.util.spec_from_file_location("policy118", path)
    policy = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = policy
    spec.loader.exec_module(policy)
    suite = Suite(policy.decide)
    history = suite.archived()
    suite.fragments(history)
    suite.history(history)
    suite.boundaries(history)
    print(f"{suite.cases} cases, {suite.calls} calls, {len(suite.failures)} failures")
    if suite.failures:
        raise SystemExit("\n".join(suite.failures))


if __name__ == "__main__":
    main()
