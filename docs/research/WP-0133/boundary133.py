"""WP-0133 CPU boundary classifier. The caller owns batching, fitting and crop limits."""
from itertools import product

import numpy as np
from PIL import Image
import torch
from torch import nn


def _pixels(image):
    if not isinstance(image, Image.Image) or image.mode != "L":
        raise ValueError("expected a grayscale PIL L line")
    if not (0 < image.height <= 512 and 0 < image.width <= 8192):
        raise ValueError("expected 1..512 rows and 1..8192 columns")
    return np.asarray(image)


def features(image):
    """Return [33,W] on CPU and ordered occupied columns. Preserve original width."""
    gray = _pixels(image)
    height, width = gray.shape
    ink = gray < 128
    cols = np.flatnonzero(ink.any(axis=0)).tolist()
    # Work in 1/32-row units. Each band has length H, even for H < 32.
    rows = 32 * np.arange(height)
    bands = height * np.arange(32)[:, None]
    overlap = np.minimum(rows + 32, bands + height) - np.maximum(rows, bands)
    area = np.maximum(overlap, 0).astype(np.float32)
    x = np.zeros((33, width), dtype=np.float32)
    x[:32] = (area @ (255 - gray).astype(np.float32)) / (255 * height)
    x[32, 1:] = np.any(ink[:, :-1] & ink[:, 1:], axis=0)
    return torch.from_numpy(x), cols


class Boundary(nn.Module):
    """Matched trainable states. Only the raw contact term changes between arms."""

    def __init__(self, contact=True):
        super().__init__()
        if type(contact) is not bool:
            raise ValueError("contact must be boolean")
        self.contact = contact
        cpu = dict(device="cpu", dtype=torch.float32)
        self.layers = nn.ModuleList(
            nn.Conv1d(32, 32, 3, dilation=d, padding=d, **cpu)
            for d in (1, 2, 4, 8, 16, 32, 64)
        )
        self.head = nn.Conv1d(32, 1, 1, **cpu)
        self.beta = nn.Parameter(torch.zeros((), **cpu))

    def forward(self, x):
        """Return [B,W] logits. Batch by exact width and supervise only cols[1:]."""
        if (not isinstance(x, torch.Tensor) or x.device.type != "cpu"
                or x.dtype != torch.float32 or x.ndim != 3 or x.shape[1] != 33
                or not x.shape[0] or not 0 < x.shape[2] <= 8192
                or not torch.isfinite(x).all()):
            raise ValueError("expected finite CPU float32 [B,33,W]")
        h = x[:, :32]
        for layer in self.layers:
            h = torch.relu(layer(h))
        return self.head(h).squeeze(1) + (self.beta * int(self.contact)) * x[:, 32]


def _check_cols(cols):
    if (not isinstance(cols, (list, tuple))
            or any(type(c) is not int or c < 0 for c in cols)
            or any(a >= b for a, b in zip(cols, cols[1:]))):
        raise ValueError("expected strictly increasing nonnegative integer columns")


def targets(cols, boxes):
    """Label changes in owner across occupied columns in left-to-right order."""
    _check_cols(cols)
    if not isinstance(boxes, (tuple, list)):
        raise ValueError("expected a sequence of word boxes")
    stop = previous_right = 0
    labels = []
    for box in boxes:
        if (not isinstance(box, (list, tuple)) or len(box) != 4
                or any(type(v) is not int for v in box)):
            raise ValueError("expected integer half-open word rectangles")
        left, top, right, bottom = box
        if not (previous_right <= left < right and 0 <= top < bottom):
            raise ValueError("word bounds must be valid and x-disjoint in order")
        start = stop
        while stop < len(cols) and cols[stop] < right:
            if cols[stop] < left:
                raise ValueError("unassigned occupied column")
            if stop:
                labels.append(int(stop == start))
            stop += 1
        if start == stop:
            raise ValueError("word has no occupied column")
        previous_right = right
    if stop != len(cols):
        raise ValueError("unassigned occupied column")
    return labels


def decode(image, cols, logits):
    """Emit tight xyxy rectangles, no label access, no cut at zero."""
    ink = _pixels(image) < 128
    _check_cols(cols)
    if list(cols) != np.flatnonzero(ink.any(axis=0)).tolist():
        raise ValueError("column support disagrees with image")
    if (not isinstance(logits, torch.Tensor) or logits.device.type != "cpu"
            or not logits.is_floating_point() or logits.shape != (image.width,)
            or not torch.isfinite(logits).all()):
        raise ValueError("expected finite floating CPU logits of shape [W]")
    if not cols:
        return []
    cuts = (logits.detach() > 0).tolist()
    ends = [i for i in range(1, len(cols)) if cuts[cols[i]]] + [len(cols)]
    start = 0
    boxes = []
    for stop in ends:
        left, right = cols[start], cols[stop-1] + 1
        rows = np.flatnonzero(ink[:, left:right].any(axis=1))
        boxes.append((left, int(rows[0]), right, int(rows[-1]) + 1))
        start = stop
    return boxes


def _geometry_checks():
    from fractions import Fraction

    # Independent integration of a dark unit row over 32 equal bands.
    for height in (1, 3, 31, 32, 33, 65, 512):
        row = height // 2
        line = Image.new("L", (4, height), 255)
        for col, value in enumerate((0, 127, 128, 0)):
            line.putpixel((col, row), value)
        x, cols = features(line)
        assert cols == [0, 1, 3] and x[32].tolist() == [0, 1, 0, 0]
        assert x.dtype == torch.float32 and x.device.type == "cpu" and x.shape == (33, 4)
        band = Fraction(height, 32)
        for i in range(32):
            length = max(0, min(row+1, (i+1)*band) - max(row, i*band))
            for c, darkness in enumerate((255, 128, 127, 255)):
                assert abs(x[i, c].item() - float(length / band * darkness / 255)) < 1e-7
    print("fractional pooling and 127/128 ink threshold passed")

    count = 0
    for support in product((0, 1), repeat=5):
        line = Image.new("L", (5, 3), 255)
        for c, bit in enumerate(support):
            if bit:
                line.putpixel((c, c % 3), 0)
        _, cols = features(line)
        for flags in product((0, 1), repeat=max(0, len(cols)-1)):
            logits = torch.ones(5)  # positive on whitespace and first ink
            for c, flag in zip(cols[1:], flags, strict=True):
                logits[c] = flag  # zero must join
            boxes = decode(line, cols, logits)
            assert targets(cols, boxes) == list(flags)
            assert len(boxes) == int(bool(cols)) + sum(flags)
            assert all(type(v) is int for box in boxes for v in box)
            for left, top, right, bottom in boxes:
                rows = [c % 3 for c in cols if left <= c < right]
                assert (top, bottom) == (min(rows), max(rows)+1)
                assert left in cols and right-1 in cols
            count += 1
    assert count == 122
    print("ownership and decoding round trips including empty support", count)


def _network_checks():
    def sample(height, r, s):
        line = Image.new("L", (4, height), 255)
        for y in range(height):
            line.putpixel((0, y), 0)
            line.putpixel((3, y), 0)
        line.putpixel((1, r), 0)
        line.putpixel((2, s), 0)
        return features(line)[0]

    for height, row, other in ((64, 30, 31), (128, 60, 63)):
        joined, split = sample(height, row, row), sample(height, row, other)
        assert torch.equal(joined[:32], split[:32])
        assert joined[32].tolist() == [0, 1, 1, 1] and split[32].tolist() == [0, 1, 0, 1]
    assert torch.equal(sample(128, 60, 61), sample(128, 60, 63))
    print("two pooled collisions distinguished, diagonal collision remains")

    torch.manual_seed(133)
    on = Boundary()
    torch.manual_seed(133)
    off = Boundary(contact=False)
    state = {k: v.clone() for k, v in on.state_dict().items()}
    assert sum(p.numel() for p in on.parameters()) == 21762
    x = torch.stack((joined, split))
    assert on(x).shape == (2, 4) and torch.equal(on(x), off(x))
    assert on(torch.zeros(1, 33, 1)).shape == (1, 1)
    # A functional parameter substitution tests expressibility without an update.
    params = {"beta": torch.tensor(-2.), "head.weight": torch.zeros_like(on.head.weight),
              "head.bias": torch.ones_like(on.head.bias)}
    for net in (on, off):
        out = torch.func.functional_call(net, params, (x,))
        expected = 1 - 2*x[:, 32] if net.contact else torch.ones_like(out)
        assert torch.equal(out, expected)
        logits = net(x)
        labels = torch.tensor([[0., 0., 0.], [0., 1., 0.]])
        loss = nn.functional.binary_cross_entropy_with_logits(logits[:, 1:], labels)
        loss.backward()
        assert torch.isfinite(loss)
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in net.parameters())
        assert net.layers[0].weight.grad.abs().sum() > 0
        derivative = ((logits[:, 1:].detach().sigmoid() - labels) * x[:, 32, 1:]).mean()
        assert derivative > 0
        torch.testing.assert_close(net.beta.grad, derivative * int(net.contact))
        assert state.keys() == net.state_dict().keys()
        assert all(torch.equal(state[k], v) for k, v in net.state_dict().items())
    print("matched 21762 parameters, analytic beta gradients, unchanged states")


def _rejection_checks():
    line = Image.new("L", (2, 2), 0)
    box = (0, 0, 1, 2)
    for fn, args in (
        (features, (line.convert("RGB"),)),
        (targets, ([0, 1], [box])),
        (targets, ([0], [box, (1, 0, 2, 2)])),
        (targets, ([0, 1], [box, (0, 1, 2, 2)])),
        (targets, ([0, 0], [box])),
        (targets, ([0, 2], [(1, 0, 3, 2)])),
        (targets, ([0], [(0, 1, 1, 1)])),
        (decode, (line, [0], torch.zeros(2))),
        (decode, (line, [0, 1], torch.zeros(2, 1))),
        (decode, (line, [0, 1], torch.tensor([0., float("nan")]))),
        (Boundary(), (torch.zeros(1, 32, 2),)),
        (Boundary(), (torch.zeros(1, 33, 2, dtype=torch.float64),)),
    ):
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    print("malformed geometry, input and logits rejected")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    _geometry_checks()
    _network_checks()
    _rejection_checks()
