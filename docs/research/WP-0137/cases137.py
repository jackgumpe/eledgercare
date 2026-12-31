"""Fixed, untrained examples for the WP-0137 tests and study."""

from math import log


def scalar(slope=16.0):
    return {
        "c": [0.5], "g": [1.0], "v": [0.0],
        "scale": [1.0], "bias": [0.0],
        "sensory": [[[0.5, 4.0, 0.0, -1.0]]],
        "recurrent": [[[0.5, float(slope), 0.0, 1.0]]],
    }


def cancellation(c=0.5):
    m = scalar(0.0)
    m["c"][0] = c
    m["sensory"][0][0][:2] = [1.0, 0.0]
    m["recurrent"][0][0][0] = 1.0
    return m


def pair(mirror=False):
    # Permute both axes, and the destination axis of the sensory row.
    drive = int(mirror)
    m = {
        "c": [0.5, 0.5], "g": [1.0, 1.0], "v": [0.0, 0.0],
        "scale": [1.0], "bias": [0.0],
        "sensory": [[[1.0, 0.0, 0.0, float(i == drive)] for i in range(2)]],
        "recurrent": [[[1.0, 0.0, 0.0, 0.0] for i in range(2)] for j in range(2)],
    }
    m["recurrent"][drive][1 - drive] = [1.0, 6 * log(3), 0.0, 1.0]
    return m


def asymmetric():
    return ({
        "c": [1.8, 2.3], "g": [0.7, 0.35], "v": [0.09, -0.17],
        "scale": [0.83, -1.15], "bias": [-0.03, 0.18],
        "sensory": [
            [[0.8, 2.6, 0.1, 0.8], [0.5, -3.1, 0.12, -0.7]],
            [[0.4, -1.8, -0.2, 0.5], [0.9, 2.1, 0.02, 1.2]],
        ],
        "recurrent": [
            [[0.6, -1.35, 0.14, 0.72], [0.72, 3.9, 0.15, 0.84]],
            [[0.91, 2.1, -0.01, -0.65], [0.52, 0.75, 0.03, -0.28]],
        ],
    }, [0.11, -0.19], [[0.8, -0.6], [-0.36, 0.58], [0.17, -0.11]])


# A literal constant recurrent gate has slope zero. The other two share weights.
RULES = (("constant", 0, "refresh", 1), ("held", 16, "held", 5461),
         ("refresh", 16, "refresh", 15625))
