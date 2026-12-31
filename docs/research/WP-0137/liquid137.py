"""Small binary64 LTC reference. No framework, learned weights, or global state.

Each input row is one observation. The six-stage source contract and the
entry-held comparator are defined in docs/coordination/WP-0137/plan.md.
Use wrt=("recurrent", source, destination, 1) for one slope derivative.
"""

from math import exp, fsum, isfinite
from typing import NamedTuple


class Trace(NamedTuple):
    states: list       # [sample][stage][destination], no initial row
    tangents: list     # same shape, one directional derivative
    final: tuple
    derivative: tuple


def _vector(values, length=None):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("expected a nonempty vector")
    if length is not None and len(values) != length:
        raise ValueError("inconsistent tensor shape")
    return values


def _number(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError("expected a finite real scalar")
    return float(x)


def _check(model, initial, samples):
    """Validate before advancing. Return scalar paths for derivative selection."""
    if not isinstance(model, dict) or set(model) != {
        "c", "g", "v", "scale", "bias", "sensory", "recurrent"
    }:
        raise ValueError("invalid model fields")
    n = len(_vector(initial))
    m = len(_vector(model["scale"]))
    paths = []
    for name, values, width in (
        ("initial", initial, n), ("c", model["c"], n), ("g", model["g"], n),
        ("v", model["v"], n), ("scale", model["scale"], m), ("bias", model["bias"], m)
    ):
        for i, v in enumerate(_vector(values, width)):
            if _number(v) <= 0 and name in ("c", "g"):
                raise ValueError("c and g must be positive")
            paths.append((name, i))
    for name, rows in (("sensory", m), ("recurrent", n)):
        for j, row in enumerate(_vector(model[name], rows)):
            for i, gate in enumerate(_vector(row, n)):
                for r, value in enumerate(_vector(gate, 4)):
                    if _number(value) < 0 and r == 0:
                        raise ValueError("negative conductance weight")
                    paths.append((name, j, i, r))
    for t, row in enumerate(_vector(samples)):
        if row is not None:
            for j, value in enumerate(_vector(row, m)):
                _number(value)
                paths.append(("samples", t, j))
    return tuple(paths)


def scalar_paths(model, initial, samples):
    """Addressable scalars. Gate field order is weight, slope, center, reversal."""
    return _check(model, initial, samples)


def _conductances(model, name, sources, dsources, wrt):
    """Incoming (q, E, dq, dE) per destination, using one common source vector."""
    incoming = [[] for _ in model["c"]]
    for j, row in enumerate(model[name]):
        for i, gate in enumerate(row):
            w, k, mu, reversal = map(float, gate)
            key = (name, j, i)
            dw, dk, dmu, de = (float(wrt == (*key, r)) for r in range(4))
            a = k * (sources[j] - mu)
            if not isfinite(a):
                raise ArithmeticError("gate argument overflow")
            # Avoid exp(2000) and loss of the sigmoid derivative when p rounds to 1.
            tail = exp(-abs(a))
            p = (1.0 if a >= 0 else tail) / (1.0 + tail)
            da = dk * (sources[j] - mu) + k * (dsources[j] - dmu)
            dq = dw * p + w * tail / (1.0 + tail)**2 * da
            incoming[i].append((w * p, reversal, dq, de))
    return incoming


def simulate(model, initial, samples, *, mode="refresh", steps=6, wrt=None):
    """Return every inner state and optionally its derivative in one scalar.

    'held' holds the recurrent gates at entry to each observation, preserving
    their dependence on that entry state. None is padding (zero stages).
    Changing steps alone does not rescale c or conserve elapsed time.
    """
    if mode not in ("refresh", "held") or type(steps) is not int or steps < 1:
        raise ValueError("invalid update rule or stage count")
    paths = _check(model, initial, samples)
    if wrt is not None and wrt not in paths:
        raise ValueError("unknown derivative path")

    def seed(*path):
        return float(wrt == path)

    h = tuple(map(float, initial))
    dh = tuple(seed("initial", j) for j in range(len(h)))
    states, tangents = [], []
    for t, sample in enumerate(samples):
        states.append([])
        tangents.append([])
        if sample is None:
            continue
        x, dx = [], []
        for j, raw in enumerate(sample):
            scale = float(model["scale"][j])
            x.append(scale * raw + model["bias"][j])
            dx.append(scale * seed("samples", t, j) + raw * seed("scale", j)
                      + seed("bias", j))
        sensory = _conductances(model, "sensory", x, dx, wrt)
        for stage in range(steps):
            if stage == 0 or mode == "refresh":
                recurrent = _conductances(model, "recurrent", h, dh, wrt)
            next_h, next_dh = [], []
            for i, old in enumerate(h):
                c, g, v = (float(model[k][i]) for k in ("c", "g", "v"))
                gates = sensory[i] + recurrent[i]
                z = fsum([c, g] + [q for q, *_ in gates])
                new = fsum([c * old, g * v] + [q * e for q, e, _, _ in gates]) / z
                # Differentiate the implicit balance, including dZ.
                derivative = fsum([
                    c * dh[i], seed("c", i) * (old - new),
                    g * seed("v", i), seed("g", i) * (v - new),
                ] + [q * de + dq * (e - new) for q, e, dq, de in gates]) / z
                if not (isfinite(new) and isfinite(derivative)):
                    raise ArithmeticError("nonfinite state or derivative")
                next_h.append(new)
                next_dh.append(derivative)
            h, dh = tuple(next_h), tuple(next_dh)
            states[-1].append(h)
            tangents[-1].append(dh)
    return Trace(states, tangents, h, dh)
