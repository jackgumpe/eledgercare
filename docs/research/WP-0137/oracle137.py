"""WP-0137 independent Decimal comparator for the fixed conductance update.

Derived from WP-0136/dynamics.md and ltc_model.py (4a8a4fa, lines 146–169).
A destination mixes its previous state, resting level and incoming reversals.
Each has mass c, g or W*logistic(slope*(source-threshold)), respectively.
The stored c already includes the step convention. No duration is inferred.
"""

from decimal import (
    Context, Decimal as D, DivisionByZero, InvalidOperation, Overflow,
    ROUND_FLOOR, ROUND_HALF_EVEN, Underflow, localcontext,
)
import json


_PRECISION = 96


def _context():
    # Supply all fields, independent of both the caller and decimal.DefaultContext.
    return Context(prec=_PRECISION, rounding=ROUND_HALF_EVEN, Emin=-999999,
                   Emax=999999, capitals=1, clamp=0, flags=[],
                   traps=[InvalidOperation, DivisionByZero, Overflow, Underflow])


def _number(value):
    if type(value) is float:
        result = D.from_float(value)
    elif type(value) in (int, D):
        result = D(value)
    else:
        raise TypeError("expected an int, float or Decimal")
    if not result.is_finite():
        raise ValueError("nonfinite value")
    return result


def _row(seq, length):
    if not isinstance(seq, (tuple, list)) or len(seq) != length:
        raise ValueError(f"expected a vector of length {length}")
    return seq


def _vector(seq, length):
    return tuple(_number(item) for item in _row(seq, length))


def _edges(table, sources, destinations):
    rows = tuple(tuple(_vector(link, 4) for link in _row(row, destinations))
                 for row in _row(table, sources))
    if any(link[0] < 0 for row in rows for link in row):
        raise ValueError("negative synaptic weight")
    return tuple(zip(*rows))  # one column per destination, in source order


def _incoming(column, signals):
    for (weight, slope, threshold, reversal), signal in zip(column, signals, strict=True):
        # Decimal exp covers both tails at ±2000 without binary conversion.
        mass = weight / (1 + (slope * (threshold - signal)).exp())
        yield mass, reversal


def _average(pairs):
    return sum(mass * level for mass, level in pairs) / sum(mass for mass, _ in pairs)


def trajectory(model, initial, samples, mode="refresh", steps=6):
    """Return Decimal states [observation][update][destination], excluding initial.

    Vectors c, g, v have length N and scale, bias length M, with N,M in {1,2}.
    sensory[M][N] and recurrent[N][N] contain (weight, slope, threshold, reversal).
    In held mode only the recurrent gate inputs freeze at each observation's entry.
    All modes chain the evolving state in the c term. No padding or state resets.
    """
    if type(steps) is not int or steps < 1 or mode not in ("refresh", "held"):
        raise ValueError("expected positive integer steps and refresh or held mode")
    with localcontext(_context()):
        n, m = len(model["c"]), len(model["scale"])
        if n not in (1, 2) or m not in (1, 2):
            raise ValueError("expected one or two units and one or two inputs")
        c, g, v = (_vector(model[key], n) for key in ("c", "g", "v"))
        if min(c + g) <= 0:
            raise ValueError("c and g must be positive")
        scale, bias = (_vector(model[key], m) for key in ("scale", "bias"))
        sensory = _edges(model["sensory"], m, n)
        recurrent = _edges(model["recurrent"], n, n)
        state = _vector(initial, n)
        trace = []
        for sample in samples:
            raw = _vector(sample, m)
            mapped = [raw[j] * scale[j] + bias[j] for j in range(m)]
            fixed = [((g[i], v[i]), *_incoming(sensory[i], mapped)) for i in range(n)]
            entry = state
            updates = []
            for _ in range(steps):
                signals = entry if mode == "held" else state
                # Rebind only after evaluating every coordinate of the same step.
                state = [
                    _average(((c[i], state[i]), *fixed[i],
                              *_incoming(recurrent[i], signals)))
                    for i in range(n)
                ]
                updates.append(state)
            trace.append(updates)
        return trace


def _check(condition, message):
    if not condition:
        raise AssertionError(message)


def _close(actual, expected, tolerance=D("1e-85")):
    _check(type(actual) is D and actual.is_finite() and abs(actual - expected) <= tolerance,
           f"expected {expected} within {tolerance}, got {actual}")


def _checks():
    half = D("0.5")
    off = (0, 0, 0, 0)
    plus = (1, 0, 0, 1)
    neutral = (1, 0, 0, 0)
    cell = dict(c=[half], g=[1], v=[0], scale=[1], bias=[0],
                sensory=[[(1, 0, 0, -1)]], recurrent=[[plus]])
    decay = trajectory(cell, [1], [[0]])
    expected = [[[D(5) ** -k] for k in range(1, 7)]]
    _check(decay == expected, "opposing drives should divide by five at every step")
    rescaled = trajectory(dict(cell, c=[3]), [1], [[0]])[0][-1][0]
    _close(rescaled, D("0.6") ** 6)

    # All three maps fix zero. Their derivatives distinguish dependence on entry
    # from repeated dependence on the evolving state. Central differences at
    # 1e-24 allow room for both O(eps**2) error and 96-digit rounding.
    active = dict(cell, sensory=[[(half, 0, 0, -1)]],
                  recurrent=[[(half, 16, 0, 1)]])
    constant = dict(active, recurrent=[[(half, 0, 0, 1)]])
    eps = D("1e-24")
    derivatives = []
    for model, mode, numerator in ((constant, "refresh", 1), (active, "held", 5461),
                                   (active, "refresh", 15625)):
        _check(trajectory(model, [0], [[0]], mode) == [[[0]] * 6], "equilibrium")
        hi, lo = (trajectory(model, [h], [[0]], mode)[0][-1][0] for h in (eps, -eps))
        slope = (hi - lo) / (2 * eps)
        _close(slope, D(numerator) / 4096, D("1e-42"))
        derivatives.append(str(round(slope, 12)))

    # The varying link 1 -> 2 sees 0 then 1/6. It must receive neither a
    # partially updated vector nor a stale entry from the previous sample.
    moving = (1, 6 * D(3).ln(), 0, 1)
    pair = dict(c=[half, half], g=[1, 1], v=[0, 0], scale=[1], bias=[0],
                sensory=[[plus, neutral]], recurrent=[[neutral, moving], [neutral, neutral]])
    a, b, d = D(1) / 6, D(7) / 36, D(10) / 39
    for mirror in (False, True):
        wired = pair
        if mirror:
            wired = dict(pair, sensory=[[neutral, plus]],
                         recurrent=[[neutral, neutral], [moving, neutral]])
        first, second = trajectory(wired, [0, 0], [[0]], steps=2)[0]
        _check(first == [a, a], "simultaneous first step")
        _close(second[int(mirror)], b)
        _close(second[1 - int(mirror)], d)
        held = trajectory(wired, [0, 0], [[0]], "held", 2)[0]
        _check(held[0] == first, "held and refreshed entry must match")
        # Staged arithmetic rounds 1/6 before forming 7/36.
        for coordinate in held[1]:
            _close(coordinate, b)
        split = trajectory(wired, [0, 0], [[0], [0]], "held", 1)
        _check(split == [[first], [second]], "held gates must restart at every sample")
    transposed = dict(pair, recurrent=list(zip(*pair["recurrent"])))
    _check(trajectory(transposed, [0, 0], [[0]], steps=1) == [[[D(1) / 3, D(0)]]],
           "transposed reversal must affect the other destination")

    # Two affine input channels swap rates (3/4,1/4) -> (1/4,3/4).
    # The positive leak level makes the maps (h+1)/2 and h/2.
    log3 = D(3).ln()
    affine = dict(c=[2], g=[1], v=[1], scale=[2, -2], bias=[2, -1],
                  sensory=[[(1, log3, 1, 2)], [(1, -log3, -2, -2)]], recurrent=[[off]])
    blocks = trajectory(affine, [0], [[0, 0], [-1, 1]], steps=2)
    for block, target in zip(blocks, ((8, 12), (6, 3)), strict=True):
        for vector, units in zip(block, target, strict=True):
            _close(vector[0], D(units) / 16)

    # At maximum shape the two destinations have different c, g and v.
    dense = dict(c=[1, 3], g=[2, 1], v=[1, -1], scale=[1, 1], bias=[0, 0],
                 sensory=[[(2, 0, 0, -1), off], [off, (4, 0, 0, 2)]],
                 recurrent=[[off, (2, 0, 0, -1)], [(4, 0, 0, 1), off]])
    _check(trajectory(dense, [1, -1], [[0, 0]], steps=1) == [[[D(4) / 6, -D(1) / 7]]],
           "destination parameters or input dimensions")

    # A caller's tiny exponent range, precision and traps must have no effect.
    empty = dict(cell, c=[1], sensory=[[off]], recurrent=[[off]])
    extremes = dict(empty, sensory=[[(1, -2000, 0, 1)]])
    with localcontext() as outside:
        outside.prec, outside.Emin, outside.Emax = 3, -3, 3
        outside.rounding = ROUND_FLOOR
        for signal in outside.traps:
            outside.traps[signal] = True
        outside.clear_flags()
        before = repr(outside)
        value = trajectory(empty, [0.1], [[0]], steps=1)[0][0][0]
        tails = [trajectory(extremes, [0], [[s]], steps=1)[0][0][0] for s in (1, -1)]
        _check(repr(outside) == before, "decimal context leaked")
    _check(value == D.from_float(0.05), "exact float conversion")
    _check(tails[0] > 0, "lost negative tail")
    _close(tails[0] * (3 + 2 * D(2000).exp()), D(1))
    _close(tails[1], D(1) / 3)

    malformed = [
        (dict(cell, g=[]), [0], [[0]], {}), (dict(cell, v=[0, 1]), [0], [[0]], {}),
        (dict(cell, bias=[]), [0], [[0]], {}), (dict(cell, c=[0]), [0], [[0]], {}),
        (dict(cell, g=[-1]), [0], [[0]], {}), (dict(pair, recurrent=[[plus]]), [0, 0], [[0]], {}),
        (dict(cell, sensory=[[plus, plus]]), [0], [[0]], {}),
        (dict(cell, recurrent=[[(1, 2, 3)]]), [0], [[0]], {}),
        (dict(cell, sensory=[[(-1, 0, 0, 1)]]), [0], [[0]], {}),
        (cell, [], [[0]], {}), (cell, [0], [[0], []], {}),
        (cell, [0], [[D("NaN")]], {}), (cell, [float("inf")], [[0]], {}),
        (cell, [0], [[0]], {"steps": 0}), (cell, [0], [[0]], {"mode": "other"}),
    ]
    for case, (model, initial, samples, options) in enumerate(malformed):
        try:
            trajectory(model, initial, samples, **options)
        except ValueError:
            continue
        raise AssertionError(f"accepted malformed case {case}")
    return dict(precision=_PRECISION, opposing_six=str(decay[0][-1][0]),
                rescaled_six=str(rescaled), derivatives_12dp=derivatives,
                moving_both_orders=True, affine=True, isolated_context=True,
                signed_2000=True, rejected=len(malformed))


if __name__ == "__main__":
    with localcontext(_context()):
        print(json.dumps(_checks(), sort_keys=True))
