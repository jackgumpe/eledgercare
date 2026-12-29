"""Deterministic synthetic goods register in the WP-0086 page style."""

from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE / "register.pdf"
TRUTH = HERE / "truth.json"
CASES = tuple(f"w{i:02d}" for i in range(1, 65))
DENSE = ("w02", "w23", "w42", "w62")
EXPANDED = ("w01", "w16", "w17", "w32", "w33", "w48", "w49", "w64")
LARGE = tuple(case for case in CASES if case in DENSE or case in EXPANDED)

# Each label occurs in exactly one header and its matching footer.
LABELS = """
Acorn Anchor Apple Arch Arrow Ash Aspen Atlas Autumn Baker Bamboo Barn Bay Beach Bear Bell
Berry Birch Bloom Boat Bolt Book Brook Brush Camel Cedar Cherry Cloud Clover Coast Copper Crane
Crown Daisy Dawn Delta Dove Eagle Earth Elm Ember Falcon Fern Field Finch Flame Flint Flower
Forest Fox Frost Garden Globe Goose Grape Grass Grove Harbor Hawk Hazel Hill Honey Horse Island
Jade Lake Lantern Lark Leaf Lemon Lily Lion Lotus Maple Meadow Mint Moon Moss Ocean Olive
Orchid Owl Palm Panda Park Peach Pearl Pine Plum Pond Poppy Quartz Rain Raven Reef Ridge
River Robin Rose Ruby Sage Sand Seal Shell Sky Snow Star Stone Storm Sun Swan Tiger
Tree Valley Wave Whale Willow Wind Wolf Wood Zebra Bridge Beacon Beaver Bird Breeze Cabin Canyon
Castle Cave Cliff Comet Creek Crystal Deer Desert Diamond Dolphin Dragon Duck Dune Echo Farm Feather
Fig Fire Fish Fountain Galaxy Glacier Goat Glass Grain Hope Heron Holly Ice Ivy Jasmine Kite
Lagoon Lava Lime Lynx Marble Mist Mountain Oak Oasis Opal Otter Parrot Pepper Petal Piano Planet
Prairie Rainbow Reed Rock Salmon Shadow Shore Spark Spring Spruce Summit Sunset Thunder Turtle Walnut Winter
""".split()

COLORS = "red blue green gold pink brown yellow white black gray orange purple silver cream navy teal tan violet coral".split()
GOODS = """
napkins scarves gloves caps ribbons folders cards pens bags mats sheets buttons coats
hats aprons masks skirts vests belts socks pencils bottles towels
""".split()
PEOPLE = "Anna Brian Carol Daniel Eva Felix Gina Harry Julia Kevin Laura Mark Nora Oscar Paula Ryan Sarah".split()
PLACES = (
    "by the side door", "near the office", "at the front desk", "beside the stairs",
    "on the top shelf", "in the store room", "near the counter", "by the main gate",
    "beside the truck", "on the back porch", "inside the hall", "next to the wall",
    "at the front door", "in the loading area", "under the table", "near the ramp",
    "inside the office", "by the back door", "in the mail room", "on the front porch",
    "at the service desk", "near the lift", "under the stairs", "by the window",
    "on the bottom shelf", "near the entrance", "beside the cart", "in the lobby",
    "next to the bench",
)


def _repetitions():
    """Map a repeated (page, order position) to its first occurrence, all one-based."""
    repeat = {}
    for quarter, case in enumerate(DENSE):
        first = 3 * int(case[1:]) - 2
        position = 4 + 5 * quarter
        repeat[first, position+1] = first, position
        repeat[first+2, 1] = first+1, 22
    # Four ordinary boundaries and the three expanded boundaries between quarters.
    for window in (5, 21, 37, 53, 16, 32, 48):
        repeat[3*window+1, 1] = 3*window, 1
    return repeat


def _order(code, large):
    # Coprime periods 19*23 and 17*29 exceed the 429 distinct orders.
    i = code - 300
    goods = f"{COLORS[i % len(COLORS)]} {GOODS[i % len(GOODS)]}"
    person = PEOPLE[i % len(PEOPLE)]
    if large:
        place = PLACES[i % len(PLACES)]
        return (f"Order {code} included a box of {goods} for the local shop.",
                f"{person} left the box {place} and signed the receipt.")
    return (f"Order {code} brought a box of {goods} for {person}.",)


def _pages():
    repeat, codes = _repetitions(), {}
    next_code = 300
    for n, label in enumerate(LABELS, 1):
        case = CASES[(n-1)//3]
        large = case in LARGE
        width, height = (792, 1224) if large else (612, 792)
        lines = [[f"Delivery note {label}", 22, 48, 56]]
        for pos in range(1, 23 if case in DENSE else 2):
            if (n, pos) in repeat:
                code = codes[repeat[n, pos]]
            else:
                code = next_code
                next_code += 1
            codes[n, pos] = code
            y = 96 + 50*(pos-1)
            for j, words in enumerate(_order(code, large)):
                lines.append([words, 17, 48, y + 20*j])
        lines.append([f"End of delivery {label}", 17, 48, y + (50 if large else 40)])
        yield dict(page=n, case=case, label=label, width=width, height=height, lines=lines)


def _pdf(pages):
    # WP-0086 base fonts and coordinates. No date, random object IDs or host fonts.
    kids = " ".join(f"{5+2*j} 0 R" for j in range(len(pages)))
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    ]
    for p in pages:
        w, h = p["width"], p["height"]
        stream = ""
        for words, size, x, y in p["lines"]:
            if any(c in words for c in "()\\"):
                raise ValueError("unescaped PDF string")
            face = "H" if size == 22 else "F"
            stream += f"BT /{face} {size} Tf {x} {h-y} Td ({words}) Tj ET\n"
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] "
                       f"/Resources << /Font << /F 3 0 R /H 4 0 R >> >> /Contents {len(objects)+2} 0 R >>")
        objects.append(f"<< /Length {len(stream)} >>\nstream\n{stream}endstream")
    data = bytearray(b"%PDF-1.4\n")
    refs = ["0000000000 65535 f "]
    for i, obj in enumerate(objects, 1):
        refs.append(f"{len(data):010d} 00000 n ")
        data.extend(f"{i} 0 obj\n{obj}\nendobj\n".encode("ascii"))
    offset = len(data)
    data.extend(f"xref\n0 {len(refs)}\n".encode("ascii"))
    data.extend(("\n".join(refs) + "\n").encode("ascii"))
    data.extend(f"trailer\n<< /Size {len(refs)} /Root 1 0 R >>\nstartxref\n{offset}\n%%EOF\n".encode("ascii"))
    return bytes(data)


def material():
    pages = list(_pages())
    return _pdf(pages), (json.dumps(pages, indent=2) + "\n").encode("ascii")


if __name__ == "__main__":
    for path, raw in zip((DOC, TRUTH), material(), strict=True):
        with path.open("xb") as file:
            file.write(raw)
        print(path.name, sha256(raw).hexdigest())
