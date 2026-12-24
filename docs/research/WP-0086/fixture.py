"""Synthetic goods receipts. One numbered shipment per light page and 22 on each dense page."""
from pathlib import Path
from hashlib import sha256
import json

HERE = Path(__file__).resolve().parent
DOC = HERE/"receipts.pdf"
TRUTH = HERE/"truth.json"
CASES = tuple(f"w{i:02d}" for i in range(1,17))
DENSE = CASES[1]
LARGE = (CASES[0], DENSE, CASES[-1])
LABELS = """
London Paris Madrid Boston Denver Seattle Rome Milan Lisbon Sydney Vienna Berlin
Dallas Austin Chicago Warsaw Toronto Dublin Nice Prague Athens Bristol Atlanta Miami
Portland Detroit Memphis Lincoln Phoenix Venice Tampa Albany Tokyo Florence Leeds York
Manchester Oxford Lima Oslo Houston Orlando Naples Calgary Kingston Geneva Perth Liverpool
""".split()

GOODS = (
    "cotton towels", "green apples", "coffee mugs", "folding chairs", "paper cups",
    "red blankets", "garden tools", "small lamps", "wool socks", "wooden toys",
    "school books", "lemon cakes", "black shoes", "blue shirts", "silver spoons",
    "picture frames", "white plates", "glass jars", "fresh oranges", "brown boots",
    "door handles", "desk fans", "metal bowls", "tennis balls",
)
NAMES = "Alice Ben Carla David Ellen Frank Grace Henry Iris Jack Kate Luis".split()
PLACES = (
    "by the side door", "near the office", "at the front desk", "beside the stairs",
    "on the top shelf", "in the store room", "near the counter", "by the main gate",
    "beside the truck", "on the back porch", "inside the hall", "next to the wall",
)


def page(n):
    case = CASES[(n-1)//3]
    large = case in LARGE
    dense = case == DENSE
    w,h = (792,1224) if large else (612,792)
    label = LABELS[n-1]
    lines = [(f"Delivery note {label}",22,48,56)]
    for k in range(22 if dense else 1):
        code = (200+22*(n-4)+k) if dense else 100+n
        goods = GOODS[(n*7+k)%len(GOODS)]
        person = NAMES[(n*5+k)%len(NAMES)]
        place = PLACES[(n*3+k)%len(PLACES)]
        y = 96+50*k
        if large:
            lines.extend([(f"Order {code} included a box of {goods} for the local shop.",17,48,y),
                          (f"{person} left the box {place} and signed the receipt.",17,48,y+20)])
        else:
            lines.append((f"Order {code} brought a box of {goods} for {person}.",17,48,y))
    lines.append((f"End of delivery {label}",17,48,y+(50 if large else 40)))
    return dict(page=n,case=case,label=label,width=w,height=h,lines=lines)


def pdf(pages):
    objects = []
    def obj(b):
        objects.append(b.encode("ascii"))
    obj("<< /Type /Catalog /Pages 2 0 R >>")
    children = " ".join(f"{5+2*j} 0 R" for j in range(len(pages)))
    obj(f"<< /Type /Pages /Kids [{children}] /Count {len(pages)} >>")
    obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    for p in pages:
        w,h = p["width"],p["height"]
        stream = ""
        for words,size,x,y in p["lines"]:
            if any(c in words for c in ("(",")",chr(92))):
                raise ValueError("escape needed")
            font = "H" if size>17 else "F"
            stream += f"BT /{font} {size} Tf {x} {h-y} Td ({words}) Tj ET\n"
        obj(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] "
            f"/Resources << /Font << /F 3 0 R /H 4 0 R >> >> /Contents {len(objects)+2} 0 R >>")
        obj(f"<< /Length {len(stream)} >>\nstream\n{stream}endstream")
    out = b"%PDF-1.4\n"
    offsets = []
    for i,b in enumerate(objects,1):
        offsets.append(len(out))
        out += str(i).encode()+b" 0 obj\n"+b+b"\nendobj\n"
    pos = len(out)
    out += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    return out+f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{pos}\n%%EOF\n".encode()


def material():
    pages = [page(n) for n in range(1,49)]
    return pdf(pages),(json.dumps(pages,indent=2)+"\n").encode()


if __name__=="__main__":
    for path,raw in zip((DOC,TRUTH),material(),strict=True):
        with path.open("xb") as f:
            f.write(raw)
        print(path.name,sha256(raw).hexdigest())
