"""CPU-only, untrained convolutional line reader. Width comes from the crop."""
from PIL import Image
import torch
from torch import nn
from torch.nn import functional as F

HEIGHT, MAX_WIDTH = 32, 4096
BLANK = 0
ALPHABET = "".join(chr(i) for i in range(32, 127))
CLASSES = len(ALPHABET) + 1


def encode(text):
    if not isinstance(text, str) or any(c not in ALPHABET for c in text):
        raise ValueError("expected printable ASCII text")
    return [ord(c) - 31 for c in text]


def _frames(ids):
    return len(ids) + sum(a == b for a, b in zip(ids, ids[1:]))


def minimum(text):
    return _frames(encode(text))


def decode(path):
    """Merge adjacent identical IDs before dropping blanks. Preserve spaces."""
    if not isinstance(path, (list, tuple)):
        raise ValueError("expected a path of integer IDs")
    previous = BLANK
    result = []
    for token in path:
        if type(token) is not int or not 0 <= token < CLASSES:
            raise ValueError("invalid path ID")
        if token != previous and token != BLANK:
            result.append(ALPHABET[token-1])
        previous = token
    return "".join(result)


def prepare(image):
    """Scale by height, then pad on the right with white. White is zero ink."""
    if not isinstance(image, Image.Image) or image.mode != "L" or min(image.size) < 1:
        raise ValueError("expected a nonempty Pillow L crop")
    width = (HEIGHT * image.width + image.height - 1) // image.height
    extra = (-width) % 4
    if width + extra > MAX_WIDTH:
        raise ValueError("strip exceeds 4096 columns at height 32")
    if image.getextrema()[0] >= 128:
        raise ValueError("crop contains no dark ink")
    with image.resize((width, HEIGHT), Image.Resampling.BILINEAR) as resized:
        pixels = torch.frombuffer(bytearray(resized.tobytes()), dtype=torch.uint8)
    ink = (255 - pixels.to(torch.float32)).reshape(1, HEIGHT, width) / 255
    return F.pad(ink, (0, extra), value=0.0)


def _conv(inputs, outputs, kernel, stride, padding):
    return nn.Sequential(nn.Conv2d(inputs, outputs, kernel, stride, padding, bias=False),
                         nn.BatchNorm2d(outputs), nn.ReLU())


class _Context(nn.Module):
    """A residual block on the time axis, with fixed left and right context."""
    def __init__(self, dilation):
        super().__init__()
        def conv():
            return nn.Conv1d(64, 64, 3, padding=dilation, dilation=dilation, bias=False)
        self.branch = nn.Sequential(conv(), nn.BatchNorm1d(64), nn.ReLU(),
                                    conv(), nn.BatchNorm1d(64))

    def forward(self, x):
        return F.relu(x + self.branch(x))


class LineReader(nn.Module):
    """[B,1,32,W] normalized ink to [W/4,B,96] unnormalized scores."""
    def __init__(self):
        super().__init__()
        self.visual = nn.Sequential(_conv(1, 16, 3, 2, 1),
                                    _conv(16, 32, 3, 2, 1),
                                    _conv(32, 48, 3, (2, 1), 1),
                                    _conv(48, 64, (4, 1), 1, 0))
        self.context = nn.Sequential(_Context(1), _Context(2))
        self.classifier = nn.Conv1d(64, CLASSES, 1)
        self.eval()  # Keep BN running buffers fixed even during gradient checks.

    def forward(self, x):
        if (not isinstance(x, torch.Tensor) or x.device.type != "cpu" or x.dtype != torch.float32
                or x.ndim != 4 or x.size(0) < 1 or x.shape[1:3] != (1, HEIGHT)
                or not 4 <= x.size(3) <= MAX_WIDTH or x.size(3) % 4):
            raise ValueError("expected CPU float32 [B,1,32,W], 4 <= W <= 4096 in steps of four")
        low, high = torch.aminmax(x.detach())
        if not (low >= 0 and high <= 1):
            raise ValueError("ink must be finite and in [0,1]")
        features = self.visual(x).squeeze(2)
        scores = self.classifier(self.context(features))
        return scores.permute(2, 0, 1).contiguous()


def loss(logits, texts, lengths):
    """Mean of per-line CTC negative log likelihoods normalized by target length."""
    if (not isinstance(logits, torch.Tensor) or logits.device.type != "cpu"
            or logits.dtype not in (torch.float32, torch.float64)
            or logits.ndim != 3 or logits.size(2) != CLASSES
            or not 1 <= logits.size(0) <= MAX_WIDTH//4 or logits.size(1) < 1):
        raise ValueError("expected CPU floating logits [T,B,96] with 1 <= T <= 1024")
    frames, batch, _ = logits.shape
    if isinstance(lengths, torch.Tensor):
        if (lengths.device.type != "cpu" or lengths.ndim != 1
                or lengths.dtype not in (torch.int32, torch.int64)):
            raise ValueError("expected a CPU vector of integer frame counts")
        lengths = lengths.tolist()
    if (not isinstance(texts, (list, tuple)) or not isinstance(lengths, (list, tuple))
            or len(texts) != batch or len(lengths) != batch
            or any(type(n) is not int or not 1 <= n <= frames for n in lengths)):
        raise ValueError("expected one target and valid frame count per strip")
    labels = [encode(s) for s in texts]
    for i, (ids, n) in enumerate(zip(labels, lengths)):
        required = _frames(ids)
        if required > n:
            raise ValueError(f"impossible alignment at batch index {i}: need {required} frames, got {n}")
    if not torch.isfinite(logits).all():
        raise ValueError("nonfinite logits")
    targets = torch.tensor([k for ids in labels for k in ids], dtype=torch.long, device="cpu")
    result = F.ctc_loss(logits.log_softmax(2), targets, lengths, [len(row) for row in labels],
                        blank=BLANK, reduction="mean", zero_infinity=False)
    if not torch.isfinite(result):
        raise ValueError("nonfinite CTC loss")
    return result
