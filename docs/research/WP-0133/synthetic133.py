"""Synthetic WP-0133 sentences. No input images, weights or OCR needed."""
from contextlib import closing
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import sys

import pypdfium2 as pdfium
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0131")]
from strips131 import CUT, _pdf, digest, reader, require, tight

H = 46
BATCH, GROUPS = 8, 256
FONTS = ("Helvetica-Bold", "Times-Roman")
GOODS = ("gear", "plug", "pump", "pipe", "gray", "spring", "grip", "peg")
GAPS = {"normal": 20, "narrow": 7, "zero": 0}


@dataclass
class Sample:
    image: Image.Image
    words: tuple
    boxes: tuple
    margin: tuple

    @property
    def text(self):
        return " ".join(self.words)

    def read_input(self):
        left, top, right, bottom = self.margin
        if not any(self.margin):
            return self.image
        canvas = Image.new("L", (left+self.image.width+right, top+H+bottom), 255)
        canvas.paste(self.image, (left, top))
        return canvas

    def key(self):
        return [self.text, self.image.size, self.boxes, self.margin,
                sha256(self.image.tobytes()).hexdigest()]


@lru_cache(maxsize=2048)
def glyph(word, face):
    data = _pdf([dict(width=220, height=48, lines=[[word, 22, 6, 33]])])
    name = b"/Helvetica-Bold"
    require(face in FONTS and data.count(name) == 1, "font key")
    raw = data.replace(name, ("/"+face).encode().ljust(len(name)))
    require(len(raw) == len(data), "font offsets")
    with pdfium.PdfDocument(raw) as doc, closing(doc[0]) as p, closing(
            p.render(scale=3, grayscale=True)) as bm:
        return tight(bm.to_pil().convert("L"))


@lru_cache(maxsize=6144)
def tile(word, face, height, phase):
    src = glyph(word, face)
    if word.isdigit():
        size = (round(2.12*height), height)
    else:
        scale = 36 / glyph("Order", face).height
        height = 36 if word[0].isupper() and word != "Bay" else min(H if any(c in word for c in "gpqy") else 36,
                                                                  round(scale*src.height))
        size = (round(scale*src.width), height)
    if phase:
        src = src.resize((src.width+phase, src.height+phase), Image.Resampling.BILINEAR)
    im = src.resize(size, Image.Resampling.LANCZOS)
    # Match every sample's outside support to its slot. No added ink.
    for _ in range(3):
        box = im.point(CUT).getbbox()
        if box == (0, 0, *im.size):
            return im
        require(box, "empty token")
        im = im.crop(box).resize(size, Image.Resampling.BILINEAR)
    raise ValueError("tile does not fill support")


# height, y, gap immediately before each number, other gap, resampling, margins
FIXED = (36, 0, 20, 20, 0, (0, 0, 0, 0))


def compose(words, geometry=FIXED, face=FONTS[0]):
    d, y, pre, gap, phase, margin = geometry
    boxes, ims, x = [], [], 0
    for i, word in enumerate(words):
        number = word.isdigit()
        im = tile(word, face, d if number else 0, phase)
        if i:
            x += pre if number else gap
        descender = any(c in word for c in "gpqy")
        top = y if number else (H if descender else 36)-im.height
        require(0 <= top <= H-im.height, "vertical clipping")
        boxes.append((x, top, x+im.width, top+im.height))
        ims.append(im)
        x += im.width
    out = Image.new("L", (x, H), 255)
    for im, box in zip(ims, boxes):
        out.paste(im, box)
    require(out.point(CUT).getbbox() == (0, 0, x, H), "line support")
    return Sample(out, tuple(words), tuple(boxes), margin)


def training(varied):
    texts, offsets = random.Random(133), random.Random(134)
    for index in range(GROUPS):
        good, color = texts.choice(GOODS), texts.choice(("red", "blue", "tan", "green"))
        template = texts.choice((
            ("Order", "#", color, good), ("Order", "#", good, "Gate", "#"),
            ("Dock", "#", "Order", "#", good), (color, good, "Order", "#"),
            ("Order", "#", good), ("Order", "#", "at", "Bay", "#", good),
            ("Gate", "#", color, good), ("Order", good, "Dock", "#")))
        geometry = FIXED
        if varied and index % 2:
            d = offsets.randint(30, H)
            geometry = (d, offsets.randint(0, H-d), offsets.choice((0, 0, 4, 7, 12, 20)),
                        offsets.choice((8, 14, 20, 24)), offsets.choice((-1, 1)),
                        tuple(offsets.randint(0, cap) for cap in (4, 2, 4, 2)))
        batch = []
        for _ in range(BATCH):
            words = [str(texts.randrange(100, 800)) if w == "#" else w for w in template]
            batch.append(compose(words, geometry))
        yield batch


def templates(position, replica):
    # Four logical pages. All templates are held out. IDs repeat across lines.
    pages = (
        (("811", "843"), ("844", "886"), ("811", "892"), (None, "857")),
        (("909", "812"), (None, "901"), ("872", "998"), (None, "845")),
        ((None, "875"), ("999", "898"), ("801", "923"), ("955", "804")),
        ((None, "835"), (None, "988"), (None, "934"), (None, "854")))
    def recode(code):
        if not code or not replica:
            return code
        # Bijections on the reserved 800..999 block, reused across all conditions.
        return str(800 + ((int(code)-800)*[1, 37, 91][replica]+[0, 79, 151][replica]) % 200)

    for number, page in enumerate(pages):
        lines = []
        for i, (target, decoy) in enumerate(page):
            target, decoy = recode(target), recode(decoy)
            good = ("gear", "spring", "plug", "pump")[i]
            if target:
                anchor = ["Order", target]
                distractor = ["Gate", decoy] if number != 1 else ["Dock", decoy]
                words = (anchor + distractor if position == "initial" else distractor + anchor)
                words += ["red" if number == 0 else "tan", good]
            else:
                words = (["Order", "blue", good, "Gate", decoy] if i % 2 else
                         ["Gate", decoy, good, "at", "Dock"])
            lines.append((target, words))
        yield lines


def assessment():
    page = 0
    for face, position, gap, height, offset, replica in product(
            FONTS, ("initial", "moved"), GAPS, (36, 30), (0, 8), range(3)):
        geometry = (height, offset, GAPS[gap], 20, 0, FIXED[-1])
        for index, lines in enumerate(templates(position, replica), 1):
            page += 1
            for line, (target, words) in enumerate(lines, 1):
                yield (dict(page=page, line=line, target=target, font=face,
                            position=position, gap=gap, height=height, offset=offset,
                            template=index, replica=replica), compose(words, geometry, face))


if __name__ == "__main__":
    for condition in (False, True):
        print(condition, digest([[s.key() for s in batch] for batch in training(condition)]))
    print("assessment", digest([[meta, s.key()] for meta, s in assessment()]))
