"""WP-0124 rule I. The caller consumes the first eligible event, even on abstention."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_spec = spec_from_file_location("watch123", Path(__file__).resolve().parents[1] /
                                "WP-0123/watch123.py")
watch123 = module_from_spec(_spec)
_spec.loader.exec_module(watch123)


def eligible(first):
    """Same opportunity as G, before any alarm or replay."""
    return watch123.watch("G", first)


def choose(first, candidate):
    """Return one of two unmodified probe123 records from the same decision."""
    if not eligible(first) or candidate is None:
        return first
    for field in ("position", "prefix", "raw", "repeat", "page", "earlier"):
        if candidate[field] != first[field]:
            raise ValueError(f"horizontal candidate disagrees on {field}")
    if (watch123.success("G", candidate)
            and candidate["decision"]["choice"] != first["decision"]["choice"]):
        return candidate
    return first
