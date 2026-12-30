from collections import Counter
from itertools import groupby
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from diagnose131 import primary
from fit131 import controls
from experiment130 import DARK, inputs, pdfium, raster

_, records = controls()
pdf, _, stamps, _ = inputs()
seen = Counter()
lengths = [[], []]
extra = []
with pdfium.PdfDocument(pdf) as doc:
    prev = 0
    for p,i,code,_,_ in primary():
        if p != prev:
            gray = raster(doc, stamps[p-1])
            prev = p
        image = gray.crop(records[p-1]["refs"][i-1][0])
        gaps = []
        lo = 0
        for bit, run in groupby(image.point(DARK).getprojection()[0]):
            hi = lo + len(list(run))
            if not bit and hi-lo >= 15:
                gaps.append((lo, hi))
            lo = hi
        cuts = [(a,b) for a,b in gaps if any(a < x and x+2 <= b for x in (190,325))]
        assert len(cuts)==2 and cuts[0][1]<cuts[1][0]
        for j,(a,b) in enumerate(cuts):
            lengths[j].append(b-a)
        middle = [g for g in gaps if cuts[0][1]<=g[0] and g[1]<=cuts[1][0]]
        if middle:
            extra.append((p,i,code,middle))
        seen[len(middle)] += 1
print("gaps in expected locations", len(lengths[0]), [(min(x),max(x)) for x in lengths])
print("additional internal gaps", seen, extra[:8])
