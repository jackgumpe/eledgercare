"""Deterministic synthetic maintenance log. PDF uses only standard Type 1 fonts."""
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
DOC = HERE/"service-log.pdf"
TRUTH = HERE/"truth.json"
CASES = ("light","dense","large_light","large_dense")
LABELS = "Cedar Maple Willow Oak Birch Aspen Elm Cherry Pine Ash Spruce Walnut".split()
TASKS = (
    ("pump", "checked the seal", "The casing stayed dry throughout the pressure test."),
    ("door", "adjusted the latch", "The door closed firmly after three test cycles."),
    ("motor", "inspected the fan", "The blades turned smoothly with no loose hardware."),
    ("valve", "tightened the nut", "No water appeared along the joint during testing."),
    ("panel", "cleaned the cover", "The new label was visible from the east aisle."),
    ("drain", "removed the grate", "The channel was clear of leaves and fine sand."),
    ("heater", "tested the switch", "The indicator went dark when power was removed."),
    ("vent", "replaced the filter", "The filter was seated evenly inside the frame."),
    ("light", "secured the lens", "The beam covered both steps at the north exit."),
    ("tank", "read the gauge", "The level held steady during the final check."),
    ("gate", "greased the hinge", "The gate moved freely across the full opening."),
    ("belt", "aligned the drive", "The belt ran in the center without slipping."),
)
NAMES = "Alice Ben Carla David Ellen Frank Grace Henry Iris Jack Kate Luis".split()


def page(n):
    case = CASES[(n-1)//3]
    big = case.startswith("large")
    dense = case.endswith("dense")
    w,h = (792,1224) if big else (612,792)
    title = f"Service record {LABELS[n-1]}"
    lines = [(title,22,48,63)]
    # Constant point size and spacing, with an extended canvas on pages 7 through 12.
    for k in range(11 if dense else 1):
        item,action,observation = TASKS[(n*5+k)%12]
        person = NAMES[(n*3+k)%12]
        code = 100+12*n+k
        lines.extend([(f"At {item} {code}, {person} {action}.",15,48,112+57*k),
                      (observation,15,48,132+57*k)])
    lines.append((f"End of record {LABELS[n-1]}",15,48,737 if dense else 197))
    return dict(page=n,case=case,label=LABELS[n-1],width=w,height=h,lines=lines)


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
            font = "H" if size>15 else "F"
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
    pages = [page(n) for n in range(1,13)]
    return pdf(pages),(json.dumps(pages,indent=2)+"\n").encode()


if __name__=="__main__":
    for path,raw in zip((DOC,TRUTH),material(),strict=True):
        with path.open("xb") as f:
            f.write(raw)
        print(path.name,sha256(raw).hexdigest())
