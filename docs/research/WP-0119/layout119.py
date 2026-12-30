"""Wider matched order spacing with the WP-0118 registration contract."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


# Use the closed scorer in place. Never patch its constants or the import path.
_source = Path(__file__).resolve().parents[1] / "WP-0118" / "layout118.py"
_spec = spec_from_file_location("paired_layout118", _source)
_previous = module_from_spec(_spec)
_spec.loader.exec_module(_previous)

FOLLOWING_Y = 226
SHIFT = _previous.SHIFT
TOLERANCE = _previous.TOLERANCE
reference = _previous.reference


def material():
    """Return PDF bytes and six independent truth rows in paired page order."""
    _, pages = _previous.material()
    for row in pages:
        lines = row["lines"]
        y = FOLLOWING_Y + (SHIFT if row["page"] == 5 else 0)
        lines[3][3], lines[4][3] = y, y + 20
        lines[5][3] = 526
    return _previous.fixture113._pdf(pages), pages


def assess(row, spans):
    """Keep every prior registration decision. Recenter the top diagnostic only."""
    result = _previous.assess(row, spans)
    box = result["rows"][2]["observed"]
    if box is not None:
        result["following_band"] = "other"
        for label, baseline in (("aligned", FOLLOWING_Y), ("moved", FOLLOWING_Y + SHIFT)):
            top = baseline - 0.8*17  # same nominal body ascent as reference()
            if abs(round(box[1] - top, 3)) <= TOLERANCE[1]:
                result["following_band"] = label
                break
    return result
