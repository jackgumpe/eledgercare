"""WP-0124 I on the WP-0113 register. No model imports or schedule edits."""
from hashlib import sha256
from pathlib import Path
import sys
from types import FunctionType

_ROOT = Path(__file__).resolve().parents[1]
_SOURCES = """0113/fixture113 0114/rules114 0118/layout118 0118/policy118 0118/probe118
0119/bytes119 0121/options121 0122/byte122 0122/layout122 0123/probe123
0123/select123 0123/watch123 0124/immediate124 0124/layout124 0124/probe124""".split()


def _load():
    # Include private spec-loaded modules, which need not appear in sys.modules.
    paths = [_ROOT / f"WP-{name}.py" for name in _SOURCES]
    pin = sha256(b"".join(sha256(f.read_bytes()).digest() for f in paths)).hexdigest()
    if pin != "ef026d57146fdfcf62800f2968646d6daa1e4e1d4fca771a05cd66b363347474":
        raise RuntimeError("spacing source drift")
    saved = sys.path.copy()
    try:
        sys.path.insert(0, str(_ROOT / "WP-0124"))
        import probe124
        for f in paths:
            if f.stem in sys.modules and Path(sys.modules[f.stem].__file__).resolve() != f:
                raise RuntimeError(f"unexpected import for {f.stem}")
        return probe124
    finally:
        sys.path[:] = saved


_probe = _load()
KEYS, Pieces = _probe.KEYS, _probe.Pieces
_CASES = tuple(f"w{i:02d}" for i in range(1, 65))
# Only the verifier's initial membership check depends on SCHEDULE. Reuse its
# exact code object and all original helpers with a private immutable schedule.
_verify = FunctionType(_probe.verify.__code__,
                       dict(vars(_probe), SCHEDULE=tuple((c, "I") for c in _CASES)),
                       argdefs=_probe.verify.__defaults__)


def capture(pieces, remaining, device="cuda:0"):
    return _probe.Immediate("I", pieces, remaining, device=device)


def verify(case, out, trace, pieces=None):
    """Accept exactly snapshot() plus peak. No discarded attempts are possible."""
    _probe.need(type(case) is str and type(out["case"]) is str and
                set(trace) == {"stage", "events", "calls", "fork", "alert", "peak"} and
                type(trace["events"]) is list and
                all(type(trace[k]) is int for k in ("stage", "calls", "peak")) and
                (trace["fork"] is None or type(trace["fork"]) is int), "register trace")
    return _verify((case, "I"), out, dict(trace, arm="I", discarded=[]), pieces)
