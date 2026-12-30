"""One constructed B conflict. Symbols are IDs, opaque bytes are uncertified."""
from dataclasses import dataclass, replace
import re

NL, PAD, BLOCK, PAGE, EOS = "\n", "  ", "<BLOCK>", "<PAGE>", "<EOS>"
OPEN = (PAGE, BLOCK, "text", "[", "55", ",")
ENDING = (",606,360]<FORK>Order", EOS)
CONTROLS = {PAGE, BLOCK, EOS, "<FORK>", "<BOS>"}


class Abort(Exception):
    pass


@dataclass(frozen=True)
class Prefix:
    # Certificates are supplied in post-guard order with proven dead ends removed.
    ids: tuple = OPEN
    banned: tuple = (" ",)
    native: str = " on"
    ranked: tuple = (NL, PAD)
    score_tag: int = 0


@dataclass(frozen=True)
class Next:
    ranked: tuple = (BLOCK,)
    banned: tuple = ()
    forced: str | None = None
    valid: bool = True
    score_tag: int = 0

    def winner(self):
        if not self.valid or self.forced not in (None, PAGE, EOS):
            raise Abort("invalid guard")
        allowed = [k for k in self.ranked if k not in self.banned
                   and self.forced in (None, k)]
        if not allowed:
            raise Abort("empty support")
        return allowed[0]


class Cache:
    """Synthetic decoder state sufficient to distinguish histories and page positions."""
    def __init__(self):
        self.ids = []
        self.page = self.offset = 0

    def append(self, token):
        self.ids.append(token)
        self.page += token == PAGE
        self.offset = 0 if token == PAGE else self.offset + 1

    def state(self):
        return tuple(self.ids), self.page, self.offset


def candidates(p):
    for token in p.ranked:
        if token in p.banned:
            raise Abort("invalid survivor")
        if isinstance(token, bytes) or token in CONTROLS:
            return
        yield token


def horizontal(piece):
    padding = piece[:len(piece)-len(piece.lstrip())]
    return not padding.strip(" \t")


def run(rebuild, decode, publish, mode="retry"):
    """decode sees only the current cache. The returned tail is lazy."""
    origin = original_step = None
    attempts = []
    for phase in ("B", "second", "fallback"):
        p = rebuild()
        cache = Cache()
        for symbol in p.ids:
            cache.append(symbol)
        checkpoint = p, cache.state()
        if origin is None:
            origin = checkpoint
        if checkpoint != origin:
            raise Abort("prefix mismatch")
        if p.native in p.banned or " " not in p.banned:
            raise Abort("invalid conflict guard")
        options = candidates(p)
        first = next(options, p.native)
        if mode == "horizontal":
            token = next((k for k in candidates(p) if horizontal(k)), p.native)
        elif phase == "second":
            token = next(options)
        else:
            token = first
        cache.append(token)
        step, finish = decode(cache.state())
        if step is None:
            raise Abort("interrupted")
        winner = step.winner()
        if phase == "fallback" and step != original_step:
            raise Abort("B follow mismatch")
        attempts.append((token, winner))
        if mode == "retry" and winner == BLOCK and step.forced is None:
            if phase == "B" and token != p.native and token.isspace():
                if next(options, None) is not None:
                    original_step = step
                    continue
            elif phase == "second":
                continue
        cache.append(winner)
        if winner != EOS:
            for k in finish():
                cache.append(k)
                if k == EOS:
                    break
            else:
                raise Abort("interrupted")
        publish(tuple(cache.ids))  # sole external effect, after normal end only
        return attempts


def check(steps, expected, *, prefix=Prefix(), mode="retry", drift=None, tail=ENDING):
    """Supply a fresh prefix per attempt and reject any provisional delivery."""
    calls, sent = [], []

    def fresh():
        return drift if drift and calls else replace(prefix)

    def decode(state):
        cache, page, offset = state
        assert not sent and cache[:-1] == prefix.ids
        assert page == 1 and offset == len(OPEN)
        i = len(calls)
        calls.append(cache[-1])

        def finish():
            assert i == len(steps) - 1 and not sent
            yield from tail

        return steps[i], finish

    try:
        visits = run(fresh, decode, sent.append, mode)
    except Abort as exc:
        assert str(exc) == expected and not sent
        return
    assert calls == list(expected) and len(calls) == len(steps)
    assert len(sent) == 1 and sent[0][-1] == EOS
    assert sent[0][:len(prefix.ids)+2] == prefix.ids + visits[-1]
    return "".join(sent[0])


def main():
    alarm, digit = Next(), Next(("319",))
    clean = check([digit], (NL,))
    spaced = check([alarm], (PAD,), mode="horizontal")
    valid = r"<PAGE><BLOCK>text\[55,\s*319,606,360\]<FORK>Order<EOS>"
    assert re.fullmatch(valid, clean) and not re.fullmatch(valid, spaced)
    print("newline succeeds, horizontal restarts")
    retried = check([alarm, digit], (NL, PAD))
    assert re.fullmatch(valid, retried)
    assert retried == check([digit], (PAD,), mode="horizontal")
    stock = check([alarm], (NL,), mode="B")
    assert check([alarm]*3, (NL, PAD, NL)) == stock
    check([alarm]*3, (NL, "319", NL), prefix=Prefix(ranked=(NL, "319")))
    print("single alarm succeeds, double alarm reproduces B after 3 attempts")

    for suffix in ((), (b"\xd9", PAD), (b"\x82", PAD), (PAGE, PAD)):
        assert check([alarm], (NL,), prefix=Prefix(ranked=(NL,) + suffix)) == stock
    check([alarm], (" on",), prefix=Prefix(ranked=(b"\xd9", NL)))
    check([alarm], (NL,), prefix=Prefix(native=NL))
    check([alarm], ("319",), prefix=Prefix(ranked=("319", PAD)))
    check([Next((BLOCK, "319"), (BLOCK,))], (NL,))
    check([Next((BLOCK, PAGE), forced=PAGE)], (NL,))
    check([Next((PAGE,))], (NL,))
    check([Next((EOS,))], (NL,), tail=())
    check([Next((PAD,))], (NL,), tail=(BLOCK, EOS))
    print("absent/uncertain, unchanged, digit, guard, stop and late restart passed")

    for drift in (Prefix(ids=OPEN[:-1]), Prefix(banned=()), Prefix(score_tag=1)):
        check([alarm], "prefix mismatch", drift=drift)
    check([alarm, alarm, digit], "B follow mismatch")
    check([alarm, alarm, Next(score_tag=1)], "B follow mismatch")
    check([alarm, Next(valid=False)], "invalid guard")
    check([Next(forced=BLOCK)], "invalid guard")
    check([Next(banned=(BLOCK,))], "empty support")
    check([alarm], "invalid conflict guard", prefix=Prefix(banned=()))
    check([alarm], "invalid survivor", prefix=Prefix(ranked=(NL, " ")))
    check([None], "interrupted")
    check([alarm, digit], "interrupted", tail=())
    print("replay drift, invalid guard, empty support and cancellation publish nothing")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()
