"""Pure watch decisions on certified event dictionaries. No masks or replay state."""

_RETRY = {"F": "second", "T": "second", "R": "horizontal", "G": "horizontal"}


def native(e):
    """A single displaced LF at the old selector's viable text-box comma."""
    d, parts = e["decision"], e["parts"]
    return (d["reason"] == "viable_native" and e["displaced"] is True
            and d["free"] == 223 and 223 in d["blocked"]
            and d["native"] == d["choice"] == 201 and 201 not in d["blocked"]
            and type(d["rank"]) is int and d["rank"] == 1
            and parts.get("223") == " " and parts.get("201") == "\n")


def watch(arm, e):
    """Eligibility at stage zero only. The caller consumes the first eligible event."""
    if arm == "A":
        return False
    if arm not in _RETRY:
        raise ValueError("unknown watch arm")
    d = e["decision"]
    # Preserve WP-0122 probe122.whitespace, including non-LF whitespace edits.
    edited = (d["reason"] == "legal_survivor" and d["native"] != d["choice"] and
              e["parts"][str(d["choice"])].isspace())
    return edited or (arm in ("T", "G") and native(e))


def retry(arm):
    """Mode at the replayed fork only. A has no retry mode."""
    if arm not in _RETRY:
        raise ValueError("arm has no retry")
    return _RETRY[arm]


def success(arm, candidate):
    """Check the selector's retry certificate and an actual change from native."""
    if arm == "A" or candidate is None:
        return False
    d = candidate["decision"]
    return d["reason"] == retry(arm) + "_survivor" and d["choice"] != d["native"]
