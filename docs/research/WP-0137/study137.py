"""Reproduce the bounded WP-0137 study. No writes, fitting or stochastic inputs."""

import copy
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cases137 import RULES, asymmetric, cancellation, pair, scalar
from liquid137 import scalar_paths, simulate
from oracle137 import trajectory


HAND = 2e-13
FORWARD = 2e-12
DERIVATIVE = 1e-10
BINARY = 2e-6
SCALES = (2**-12, 2**-16, 2**-20)
MODES = ("refresh", "held")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def error(x, ref):
    require(math.isfinite(x) and math.isfinite(ref), (x, ref))
    return abs(x - ref) / max(1.0, abs(ref))


def hand(values, expected):
    for x, ref in zip(values, expected, strict=True):
        require(error(x, ref) <= HAND, ("hand check", x, ref))


def checksums():
    paths = [HERE / x for x in ("liquid137.py", "oracle137.py", "cases137.py",
                                "test137.py", "study137.py", "geometry137.py")]
    paths.append(HERE.parents[1] / "coordination" / "WP-0137" / "plan.md")
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in paths}


def shifted(problem, path, step):
    """Perturb one unshared scalar value. For a model key it is shared across time."""
    model, initial, samples = copy.deepcopy(problem)
    root = dict(model, initial=initial, samples=samples)
    target = root
    for key in path[:-1]:
        target = target[key]
    prev = target[path[-1]]
    if isinstance(step, Decimal):
        prev = Decimal(prev)
    delta = step * max(1, abs(prev))
    target[path[-1]] = prev + delta
    return (model, initial, samples), delta


def quotient(problem, path, mode, step):
    plus, delta = shifted(problem, path, step)
    minus, _ = shifted(problem, path, -step)
    if isinstance(step, Decimal):
        a = trajectory(*plus, mode=mode)[-1][-1]
        b = trajectory(*minus, mode=mode)[-1][-1]
    else:
        a = simulate(*plus, mode=mode).final
        b = simulate(*minus, mode=mode).final
    return [float((x-y) / (2*delta)) for x, y in zip(a, b, strict=True)]


def gradients():
    # Match every path of the asymmetric case, not just parameters of the last row.
    cases = [("asymmetric", asymmetric(), mode, None) for mode in MODES]
    cases.extend((name, (scalar(k), [0.0], [[0.0]]), mode, target)
                 for name, k, mode, target in RULES)
    rows = []
    with localcontext() as ctx:
        ctx.prec = 96
        for label, problem, mode, exact in cases:
            paths = scalar_paths(*problem) if exact is None else (("initial", 0),)
            for path in paths:
                a = simulate(*problem, mode=mode, wrt=path).derivative
                if exact is not None:
                    hand(a, [exact/4096])
                d = quotient(problem, path, mode, Decimal("1e-20"))
                estimates = [quotient(problem, path, mode, scale) for scale in SCALES]
                for i, value in enumerate(a):
                    de = error(value, d[i])
                    be = [error(b[i], value) for b in estimates]
                    require(de <= DERIVATIVE and max(be[1:]) <= BINARY,
                            ("derivative", label, path, mode, i, value, de, be))
                    rows.append(dict(case=label, mode=mode, path=path, output=i,
                                     analytic=value, decimal=d[i], decimal_error=de,
                                     binary=[b[i] for b in estimates], binary_error=be))
    require(len(rows) == 203, "missing derivatives")
    return dict(count=len(rows), binary_scales=SCALES,
                max_decimal=max(x["decimal_error"] for x in rows),
                max_binary=[max(x["binary_error"][i] for x in rows) for i in range(3)],
                rows=rows)


class Audit:
    """Retain all forward traces. Compare each stage, checking per-unit bounds."""

    def __init__(self):
        self.traces = {}

    def run(self, label, model, initial, samples, mode="refresh", steps=6):
        require(label not in self.traces, ("duplicate", label))
        t = simulate(model, initial, samples, mode=mode, steps=steps)
        d = trajectory(model, initial, samples, mode=mode, steps=steps)
        levels = [[v, model["v"][i]] + [row[i][3] for k in ("sensory", "recurrent")
                                       for row in model[k]] for i, v in enumerate(initial)]
        peak = excess = 0.0
        count = 0
        for block, target in zip(t.states, d, strict=True):
            for stage, reference in zip(block, target, strict=True):
                for i, (x, ref) in enumerate(zip(stage, reference, strict=True)):
                    gap = error(x, float(ref))
                    peak = max(gap, peak)
                    excess = max(excess, x - max(levels[i]), min(levels[i]) - x)
                    count += 1
        require(count == len(initial) * len(samples) * steps and
                max(peak, excess) <= FORWARD, ("trajectory", label, count, peak, excess))
        self.traces[label] = dict(states=t.states, mode=mode, steps=steps,
                                  count=count, max_error=peak, hull_excess=excess)
        return t

    def summary(self):
        return dict(traces=len(self.traces), states=sum(a["count"] for a in self.traces.values()),
                    max_error=max(a["max_error"] for a in self.traces.values()),
                    hull_excess=max(a["hull_excess"] for a in self.traces.values()))


def basics(audit):
    actual = audit.run("opposing", cancellation(), [1.0], [[0.0]])
    hand(actual.final, [1/15625])
    hand(actual.states[0][0], [1/5])
    rescaled = audit.run("insert_six", cancellation(3), [1.0], [[0.0]])
    hand(rescaled.final, [(3/5)**6])
    for name, slope, mode, _ in RULES:
        hand(audit.run("zero_" + name, scalar(slope), [0.0], [[0.0]], mode).final, [0.0])
    for mirror in (False, True):
        model = pair(mirror)
        label = "mirror" if mirror else "pair"
        order = -1 if mirror else 1
        moving = audit.run(label, model, [0, 0], [[0]])
        hand(moving.states[0][0], (1/6, 1/6))
        hand(moving.states[0][1][::order], (7/36, 10/39))
        stale = audit.run(label + "_stale", model, [0, 0], [[0]], "held")
        hand(stale.states[0][1], (7/36, 7/36))
        # Substitute the just-updated source into the other coordinate's first stage.
        early = audit.run(label + "_early_input", model, [1/6, 0][::order], [[0]], steps=1)
        hand([early.final[1 - int(mirror)]], (3/13,))
        model["recurrent"] = list(zip(*model["recurrent"]))
        wrong = audit.run(label + "_transposed", model, [0, 0], [[0]])
        hand(wrong.states[0][0][::order], (1/3, 0))
    for mode in MODES:
        audit.run("two_inputs_" + mode, *asymmetric(), mode=mode)
    extreme = scalar(16)
    extreme.update(c=[1e-6], g=[1000.0], v=[-0.25])
    extreme["sensory"][0][0][0] = extreme["recurrent"][0][0][0] = 1000.0
    for mode in MODES:
        audit.run("stress_" + mode, extreme, [1.0], [[x] for x in (-500, 500, 0)*8], mode)


def memory(audit):
    results = []
    for k in (0, 12, 16):
        model = scalar(k)
        for mode in MODES:
            histories = {}
            key = f"k{k}_{mode}"
            for sign in (1, -1):
                label = f"{key}_pulse{sign:+}"
                pulse = sign / 16
                sequence = [[pulse]] + [[0.0]] * 64
                states = audit.run(label, model, [0.0], sequence, mode).states
                endpoints = [block[-1][0] for block in states]
                require(endpoints[0] * pulse < 0, ("pulse polarity", label))
                if k == 0:
                    # With equal fixed rates the retained signal scales by 4^-6 per row.
                    for n, value in enumerate(endpoints):
                        expected = math.ldexp(endpoints[0], -12*n)
                        require(abs(value/expected - 1) <= HAND, ("linear retention", label, n))
                reversals = {}
                for amplitude in (1/16, 4.0):
                    tail = audit.run(f"{label}_reverse{amplitude}", model,
                                     [endpoints[-1]], [[-sign*amplitude]]*8, mode)
                    values = [block[-1][0] for block in tail.states]
                    first = next((i for i, v in enumerate(values, 1)
                                  if v*endpoints[-1] < 0), None)
                    reversals[str(amplitude)] = dict(first=first, values=values)
                histories[str(sign)] = dict(pulse=pulse, endpoints=endpoints,
                                             reversals=reversals)
            positive = histories["-1"]["endpoints"]
            negative = histories["1"]["endpoints"]
            results.append(dict(k=k, mode=mode, histories=histories,
                                separation=[a-b for a,b in zip(positive, negative, strict=True)]))
    return results


def smooth_rk4(count):
    """Independent scalar ODE reference, C=2, x=1/8. No calls to the fused step."""
    def rhs(y):
        sensory = 0.5 / (1 + math.exp(-0.5))
        recurrent = 0.5 / (1 + math.exp(-16*y))
        return (-y + sensory*(-1-y) + recurrent*(1-y)) / 2

    h = 0.3
    delta = 1/count
    for _ in range(count):
        a = rhs(h)
        b = rhs(h + a*delta/2)
        c = rhs(h + b*delta/2)
        d = rhs(h + c*delta)
        h += delta*(a + 2*b + 2*c + d)/6
    return h


def clocks(audit):
    exact = math.exp(-1)
    r1, r2 = smooth_rk4(512), smooth_rk4(1024)
    require(abs(r1-r2) <= 1e-11, ("RK4 discrepancy", r1, r2))
    rows = []
    for count in (1, 2, 4, 6, 12, 24, 48, 96, 192, 384, 768):
        c = 2.0 * count
        matched = audit.run(f"fixed_{count}", cancellation(c), [1.0], [[0]], steps=count)
        unchanged = audit.run(f"drift_{count}", cancellation(12), [1.0], [[0]], steps=count)
        nonlinear = scalar()
        nonlinear["c"][0] = c
        moving = audit.run(f"nonlinear_{count}", nonlinear, [0.3], [[0.125]], steps=count)
        y = matched.final[0]
        z = moving.final[0]
        hand([y, unchanged.final[0]], [(count/(count+1))**count, (6/7)**count])
        rows.append(dict(stages=count, c=c, constant=y, constant_error=abs(y-exact),
                         fixed_c=unchanged.final[0], moving=z, moving_error=abs(z-r2)))
    six = next(r for r in rows if r["stages"] == 6)
    for name in ("constant_error", "moving_error"):
        require(rows[-1][name] < six[name], ("no refinement improvement", name))
    return dict(exact=exact, rk4_512=r1, rk4_1024=r2, rows=rows)


def run():
    require(sys.float_info.mant_dig == 53 and sys.float_info.radix == 2, "need binary64")
    audit = Audit()
    basics(audit)
    derivatives = gradients()
    pulses = memory(audit)
    refinement = clocks(audit)
    return dict(sources=checksums(), forward=audit.summary(), traces=audit.traces,
                gradients=derivatives, memory=pulses, refinement=refinement)


def main():
    if sys.argv[1:] not in (["run"], ["verify"]):
        raise SystemExit("usage: study137.py run | verify")
    evidence = run()
    payload = json.dumps(evidence, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    if sys.argv[1:] == ["run"]:
        sys.stdout.write(payload)
        return
    require(payload.encode() == (HERE/"results.json").read_bytes(), "numerical replay mismatch")
    import subprocess
    geometry = subprocess.check_output([sys.executable, "-I", "-B", str(HERE/"geometry137.py")],
                                       timeout=30)
    require(geometry == (HERE/"geometry.json").read_bytes(), "geometry replay mismatch")
    print("PASS: exact numerical and geometry replay")
    print("forward:", evidence["forward"])
    print("derivatives:", {k: v for k,v in evidence["gradients"].items() if k != "rows"})
    print("results.json sha256:", sha256(payload.encode()).hexdigest())


if __name__ == "__main__":
    main()
