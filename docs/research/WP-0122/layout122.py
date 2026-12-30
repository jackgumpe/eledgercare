"""Four prospective three-page fixtures using the unmodified WP-0118 scorer."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


_source = Path(__file__).resolve().parents[1] / "WP-0118" / "layout118.py"
_spec = spec_from_file_location("paired_layout118", _source)
_old = module_from_spec(_spec)
_spec.loader.exec_module(_old)
assess = _old.assess
reference = _old.reference

# Case, common following-order left, Maple following-order first baseline (points).
_PLAN = (("near", 48, 276), ("far", 48, 576),
         ("inset_near", 108, 276), ("inset_far", 108, 576))
CASES = tuple(case for case, _, _ in _PLAN)


def material():
    """Return PDF bytes and twelve truth rows, one-based in CASES order."""
    pages = []
    labels = (("Cedar", 701, 702, 96), ("Maple", 701, 703, 126), ("Pine", 704, 705, 96))
    for case, left, maple_y in _PLAN:
        for label, first, second, y in labels:
            next_y = maple_y if label == "Maple" else 276
            lines = [[f"Delivery note {label}", 22, 48, 56]]
            for code, x, baseline in ((first, 48, y), (second, left, next_y)):
                for i, text in enumerate(_old.fixture113._order(code, True)):
                    lines.append([text, 17, x, baseline + 20*i])
            lines.append([f"End of delivery {label}", 17, 48, 696])
            pages.append(dict(page=len(pages)+1, case=case, label=label,
                              width=792, height=1224, lines=lines))
    return _old.fixture113._pdf(pages), pages
