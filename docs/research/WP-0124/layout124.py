"""Five matched three-page placements, scored by the unchanged WP-0118 functions."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


_source = Path(__file__).resolve().parents[1] / "WP-0118" / "layout118.py"
_spec = spec_from_file_location("paired_layout118", _source)
_old = module_from_spec(_spec)
_spec.loader.exec_module(_old)
reference = _old.reference
assess = _old.assess

# Case, common left, common first baseline, Maple first baseline (following orders).
_PLAN = (
    ("near",        72, 256, 256),
    ("far",         72, 256, 516),
    ("inset_near", 132, 316, 316),
    ("inset_far",  132, 316, 596),
    ("offset",      72, 256, 516),
)
CASES = tuple(row[0] for row in _PLAN)


def material():
    """Return PDF bytes and fifteen fresh truth rows, one-based in CASES order."""
    pages = []
    labels = (("Cedar", 701, 702, 96), ("Maple", 701, 703, 126), ("Pine", 704, 705, 96))
    for case, left, base, maple in _PLAN:
        for label, first, second, y in labels:
            x2 = 132 if label == "Maple" and case == "offset" else left
            y2 = maple if label == "Maple" else base
            lines = [[f"Delivery note {label}", 22, 48, 56]]
            for code, x, baseline in ((first, 48, y), (second, x2, y2)):
                for i, text in enumerate(_old.fixture113._order(code, True)):
                    lines.append([text, 17, x, baseline + 20*i])
            lines.append([f"End of delivery {label}", 17, 48, 696])
            pages.append(dict(page=len(pages)+1, case=case, label=label,
                              width=792, height=1224, lines=lines))
    return _old.fixture113._pdf(pages), pages
