"""One finite shadow series. The first six slots index the frozen WP-0103 design."""
SCHEDULE = [[c, arm, offset+j] for c, offset in (("w09",0),("w02",4))
            for j, arm in enumerate("AAP")] + [["gpu","audit",None],["gpu","timing",None]]
SLOTS = len(SCHEDULE)
GROUPS = {"S": list(range(SLOTS))}
POLICIES = "S"
SUITE = 3600
ARMS = ("gather", "grid")
STAGES = ("gate", "up", "silu", "product", "down", "routed", "final")
WIDTH = (5376, 5376, 5376, 5376, 7680, 1280, 1280)
REPEATS = 16
BLOCKS = 8


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def legal(rows):
    return len(rows) in (1,2) and all(len(row)==6 and len(set(row))==6 and
        all(type(k)==int and 0<=k<64 for k in row) for row in rows)


def index_rounds(record):
    index = 0
    for (t, _, _, d), verdict in zip(record["rounds"],record["verdicts"],strict=True):
        check((d is None) == (verdict == "single"), "round type")
        size = 1 + int(d is not None)
        yield index, size, t, verdict
        index += size
    check(index == record["graph_calls"][0], "physical row count")


def order(keys, block):
    shift = (block//2) % len(keys)
    out = keys[shift:]+keys[:shift]
    return out[::-1] if block%2 else out


def screen(control, candidate):
    from statistics import median
    check(len(control)==len(candidate)==BLOCKS and all(type(x)==int and x>0 for series in
          (control,candidate) for x in series), "clock grid")
    d = [a-b for a,b in zip(control,candidate,strict=True)]
    span = max(max(v)-min(v) for v in (control,candidate))
    delta = median(d)
    return dict(wins=sum(x>0 for x in d), median_delta_ns=delta, span_ns=span,
                outcome="faster" if min(d)>0 and delta>span else
                "slower" if max(d)<0 and -delta>span else "unresolved")
