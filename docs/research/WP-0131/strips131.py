"""Independent synthetic strings. No archived lines, transcripts or model weights."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import random
import string
import sys

import pypdfium2 as pdfium
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0130"), str(HERE.parent / "WP-0113")]
from fixture113 import _pdf
import reader130 as reader

SEED = 131
TRAIN = 12288
N = 128
TYPES = ("digits", "mixed", "words")
ALPH = string.ascii_lowercase
CUT = [255] * 128 + [0] * 128


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def sample(rng, kind):
    def token(letters, lo, hi):
        return "".join(rng.choices(letters, k=rng.randint(lo, hi)))

    if kind == "digits":
        s = token(string.digits, 3, 7)
        j = rng.randrange(len(s))
        return s[:j] + s[j] + s[j:]  # always includes a pair
    if kind == "mixed":
        return token(string.ascii_uppercase, 1, 4) + rng.choice(("", " ")) + token(string.digits, 3, 6)
    a, b = token(ALPH, 2, 7), token(ALPH, 2, 7)
    if rng.random() < .6:
        a = a.capitalize()
    if rng.random() < .25:
        b = b.capitalize()
    return a + " " + b + ("." if rng.random() < .25 else "")


def make(count, seed):
    rng = random.Random(seed)
    seen = set()
    rows = []
    for i in range(count):
        kind = (TYPES + ("words", "words"))[i % 5] if count == TRAIN else TYPES[i // N]
        label = sample(rng, kind)
        while label in seen:
            label = sample(rng, kind)
        seen.add(label)
        rows.append((kind, label, rng.choice((17, 17, 17, 22)),
                     rng.randrange(6, 12), rng.randrange(28, 35)))
    return rows


def splits():
    train = make(TRAIN, SEED)
    # Deterministic rejection of any training collisions before rendering.
    excluded = {s for _, s, *_ in train}
    probes = []
    rng = random.Random(SEED + 2)
    for kind, label, *args in make(len(TYPES)*N, SEED + 1):
        while label in excluded:
            label = sample(rng, kind)
        excluded.add(label)
        probes.append((kind, label, *args))
    require(len(excluded) == TRAIN + N * len(TYPES), "duplicate string")
    return train, probes


def tight(gray):
    box = gray.point(CUT).getbbox()
    require(box and min(box[:2]) > 0 and box[2] < gray.width and box[3] < gray.height,
            "canvas boundary")
    return gray.crop(box)


def render(rows):
    for start in range(0, len(rows), 128):
        batch = rows[start:start+128]
        pages = [dict(width=408, height=48, lines=[[s, size, x, y]])
                 for _, s, size, x, y in batch]
        with pdfium.PdfDocument(_pdf(pages)) as doc:
            for j in range(len(batch)):
                with closing(doc[j]) as p, closing(p.render(scale=300/72, grayscale=True)) as bm:
                    crop = tight(bm.to_pil().convert("L"))
                yield crop


def train_data(rows):
    from collections import defaultdict
    buckets = defaultdict(list)
    pixels = sha256()
    for (_, label, *_), im in zip(rows, render(rows), strict=True):
        x = reader.prepare(im)
        t = x.size(2) // 4
        require(t >= reader.minimum(label), "impossible training target")
        buckets[t].append((label, x))
        pixels.update(x.numpy().tobytes())
    return buckets, dict(rows=len(rows), labels=digest(rows), pixels=pixels.hexdigest(),
                         buckets=len(buckets), frames=[min(buckets), max(buckets)])


def perturb(strip):
    canvas = ImageOps.expand(strip, border=24, fill=255)
    tilted = canvas.rotate(1, resample=Image.Resampling.BILINEAR, expand=True, fillcolor=255)
    return {"tight": strip, "margin": ImageOps.expand(strip, border=4, fill=255),
            "tilt": tight(tilted)}
