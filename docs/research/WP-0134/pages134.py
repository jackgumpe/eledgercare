"""Sealed synthetic families for the last WP-0130/0133 reader trial."""
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw, ImageFont, features

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "WP-0133"
sys.path[:0] = [str(HERE), str(PREV)]
from synthetic133 import (BATCH, CUT, FIXED, FONTS, GOODS, H, Sample, digest, glyph,
                          require, tight, tile)

ROOT = Path("/usr/share/fonts/truetype")
FILES = {
    "LiberationSans": ("liberation/LiberationSans-Regular.ttf",
                       "4659bc0c58c5028dd488ec928d41d9265db43d9b669fc14ca8b0832daca7b144"),
    "LiberationSerif": ("liberation/LiberationSerif-Regular.ttf",
                        "705903ae1382f0150f115d6f10a30f5b2f3d6ade649c474afe6366c39174fb65"),
    "Ubuntu": ("ubuntu/Ubuntu-R.ttf",
               "28c4c189a44803b1986fd16074187034dc6d94ad35f5e87de13dd0e786b70b73"),
    "DejaVuSans": ("dejavu/DejaVuSans.ttf",
                   "ae7b7855e115a5966d8b1b3f80f254ccc117ec86f9965e202ee2940453837280"),
    "NotoSerif": ("noto/NotoSerif-Regular.ttf",
                  "9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f"),
}
TRAIN = (*FONTS, "LiberationSans", "LiberationSerif")
FRESH = ("Ubuntu", "DejaVuSans", "NotoSerif")
TEST = (*FONTS, *FRESH)
KINDS = ("standard", "varied", "number", "word")
ROUNDS = 80


def pins():
    require(features.version("freetype2") == "2.14.3", "FreeType")
    for path, want in FILES.values():
        require(sha256((ROOT/path).read_bytes()).hexdigest() == want, "font pin")
    require(not set(TRAIN) & set(FRESH), "family separation")
    return dict(freetype=features.version("freetype2"), fonts={k: v[1] for k, v in FILES.items()})


@lru_cache
def local(face):
    return ImageFont.truetype(str(ROOT/FILES[face][0]), 66, layout_engine=ImageFont.Layout.BASIC)


@lru_cache(maxsize=8192)
def raster(word, face):
    if face in FONTS:
        return glyph(word, face)
    font = local(face)
    l, t, r, b = font.getbbox(word)
    canvas = Image.new("L", (r-l+16, b-t+16), 255)
    ImageDraw.Draw(canvas).text((8-l, 8-t), word, font=font, fill=0)
    return tight(canvas)


@lru_cache(maxsize=16384)
def piece(word, face, d, phase):
    number = word.isdigit()
    if face in FONTS and (not number or len(word) == 3):
        return tile(word, face, d, phase)
    src = raster(word, face)
    if number:
        size = (round(2.12*d*len(word)/3), d)
    else:
        scale = 36/raster("Order", face).height
        ceiling = H if any(c in word for c in "gpqy") else 36
        height = 36 if word[0].isupper() else min(ceiling, round(scale*src.height))
        size = round(scale*src.width), height
    if phase:
        src = src.resize((src.width+phase, src.height+phase), Image.Resampling.BILINEAR)
    im = src.resize(size, Image.Resampling.LANCZOS)
    for _ in range(4):
        box = im.point(CUT).getbbox()
        if box == (0, 0, *im.size):
            return im
        require(box, "empty")
        im = im.crop(box).resize(size, Image.Resampling.BILINEAR)
    raise ValueError("empty tile edge")


def sentence(words, face, geometry):
    d, y, before, gap, phase, margin = geometry
    x, boxes, images = 0, [], []
    for i, word in enumerate(words):
        number = word.isdigit()
        im = piece(word, face, d if number else 0, phase)
        if i:
            x += before if number else gap
        bottom = H if any(c in word for c in "gpqy") else 36
        top = y if number else bottom-im.height
        require(0 <= top <= H-im.height, "clipping")
        boxes.append((x, top, x+im.width, top+im.height))
        images.append(im)
        x += im.width
    image = Image.new("L", (x, H), 255)
    for im, box in zip(images, boxes):
        image.paste(im, box)
    require(image.point(CUT).getbbox() == (0, 0, x, H), "tight line")
    return Sample(image, tuple(words), tuple(boxes), margin)


def isolated(text, face, phase):
    im = piece(text, face, 36 if text.isdigit() else 0, phase)
    return Sample(im, (text,), ((0, 0, *im.size),), (0, 0, 0, 0))


def token(rng, length):
    return str(rng.randrange(*{2: (10, 80), 3: (100, 800), 4: (1000, 8000)}[length]))


def training(mixed):
    rng, faces = random.Random(1340), random.Random(1341)
    decks = {name: faces.sample(list(TRAIN)*(ROUNDS//4), ROUNDS) for name in KINDS}
    for n in range(ROUNDS):
        for kind in KINDS:
            face = decks[kind][n] if mixed else TRAIN[0]
            if kind in ("word", "number"):
                label = rng.choice(("Order", "Order", "Order", "Gate", "Dock", "red", "blue",
                                    "at", *GOODS))
                length = rng.choice((2, 3, 3, 3, 3, 3, 4))
                batch = [isolated(token(rng, length) if kind == "number" else label, face,
                                  rng.choice((-1, 0, 1))) for _ in range(BATCH)]
            else:
                good = rng.choice(GOODS)
                marker = rng.choice(("2", "4"))
                template = rng.choice((
                    ("Order", "3", good), ("Order", "3", "Gate", "3", good),
                    ("Gate", "3", "Order", "3", good), ("Order", "3", good, "Dock", "3"),
                    ("red", good, "Order", "3"), ("Dock", "3", "blue", good),
                    ("Order", marker, good, "at", "Gate", "3")))
                geometry = FIXED
                if kind == "varied":
                    d = rng.randint(30, H)
                    geometry = (d, rng.randint(0, H-d), rng.choice((0, 0, 4, 7, 12, 20)),
                                rng.choice((8, 14, 20, 24)), rng.choice((-1, 1)),
                                tuple(rng.randint(0, k) for k in (4, 2, 4, 2)))
                batch = [sentence([token(rng, int(w)) if w.isdigit() else w for w in template],
                                  face, geometry) for _ in range(BATCH)]
            yield kind, face, batch


def layouts():
    # Four four-line pages per block. Three contain IDs and one contains none.
    rng = random.Random(1342)
    for pos, gap, d, y, rep in product(("initial", "moved"), (20, 7, 0), (30, 36),
                                       (0, 8), range(2)):
        numbers = iter(map(str, rng.sample(range(800, 1000), 23)))
        repeated = next(numbers)
        for p, mask in enumerate(("1110", "1010", "0111", "0000")):
            answers = []
            for i, is_id in enumerate(mask):
                good = ("grip", "pump", "gear", "plug")[i]
                color = ("red", "blue")[(i+p+rep) % 2]
                decoy = next(numbers)
                if is_id == "1":
                    expected = repeated if p == 0 and i in (0, 2) else next(numbers)
                    field, other = ["Order", expected], ["Dock" if p == 2 else "Gate", decoy]
                    words = (field+other if pos == "initial" else other+field)+[good, color]
                else:
                    expected = None
                    choice = (p+i+rep) % 4
                    if choice < 2:
                        invalid = str(rng.randrange(80, 100) if not choice else rng.randrange(8000, 10000))
                        field, other = ["Order", invalid], ["Dock", decoy]
                        words = (field+other if pos == "initial" else other+field)+[good, color]
                    elif choice == 2:
                        words = ["Order", color, "Dock", decoy, good]
                    else:
                        words = ["Gate", decoy, color, good, "at", "Dock"]
                answers.append((words, expected))
            yield pos, gap, d, y, rep, p, answers


def assessment():
    page = 0
    for face in TEST:
        for pos, gap, d, y, rep, p, answers in layouts():
            page += 1
            for i, (words, target) in enumerate(answers, 1):
                s = sentence(words, face, (d, y, gap, 20, 0, FIXED[-1]))
                yield dict(page=page, line=i, face=face, position=pos, gap=gap, height=d,
                           offset=y, rep=rep, template=p+1, target=target), s


if __name__ == "__main__":
    pins()
    for mixed in (False, True):
        print(mixed, digest([[s.key() for s in b] for _, _, b in training(mixed)]))
    print(digest([[m, s.key()] for m, s in assessment()]))
