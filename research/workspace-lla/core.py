"""Workspace 2.0 experiment. Pure checks shared by workload profiles, no dispatch."""
import hashlib
import json
import re


class Invalid(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Invalid(message)


def fields(item, names):
    need(type(item) is dict and item.keys() == set(names.split()), "missing or unknown fields")


def text(value):
    need(type(value) is str and 0 < len(value.strip()) <= 640 and value.isprintable(),
         "expected short, printable text")


def label(value):
    need(type(value) is str and re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}", value),
         "invalid identifier")


def pin(value, size=64):
    need(type(value) is str and len(value) == size and re.fullmatch("[0-9a-f]+", value),
         "invalid revision or digest")


def count(value, minimum=0):
    need(type(value) is int and minimum <= value <= 1_000_000_000, "invalid count")
    return value


def digest(item):
    data = json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(data.encode("ascii")).hexdigest()


def unique(pairs):
    data = {}
    for key, value in pairs:
        need(key not in data, "duplicate JSON key")
        data[key] = value
    return data


def decode(data):
    need(len(data) <= 65536, "input exceeds 64 KiB")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=lambda _: need(False, "non-finite number"))
    except (ValueError, RecursionError) as error:
        raise Invalid("invalid JSON") from error


def team(ticket, roles, ceiling):
    fields(ticket, "module packet generation revision study authors panel spent")
    label(ticket["packet"])
    count(ticket["generation"], 1)
    pin(ticket["revision"], 40)
    authors, panel = ticket["authors"], ticket["panel"]
    need(type(authors) is list and 1 <= len(authors) <= ceiling, "missing authors or over cap")
    fields(panel, " ".join(roles))
    for person in authors + list(panel.values()):
        fields(person, "principal session route")
        for value in person.values():
            label(value)
    for key in ("principal", "session"):
        ids = [p[key].casefold() for p in authors + list(panel.values())]
        need(len(ids) == len(set(ids)), "overlapping author or reviewer " + key)
    # spent excludes the current reserved panel and includes prior failed attempts.
    spent = count(ticket["spent"], len(authors))
    need(spent + len(roles) <= ceiling, "review capacity exceeded")
    return ceiling - spent - len(roles)


def reconcile(inbox, panel, binding):
    need(type(inbox) is list and len(inbox) <= 16, "invalid return count")
    receipts, quarantined = {}, 0
    for event in inbox:
        fields(event, "seat session binding verdict evidence check")
        seat = event["seat"]
        label(seat)
        if (seat not in panel or event["session"] != panel[seat]["session"]
                or event["binding"] != binding):
            quarantined += 1
            continue
        need(event["verdict"] in ("support", "challenge", "unknown"), "invalid return")
        text(event["check"])
        pin(event["evidence"])
        need(event == receipts.get(seat, event), "conflicting returns")
        receipts[seat] = event
    return receipts, quarantined


def assess(card, profile, policy_hash):
    """The host selects a trusted profile. The card cannot select or import one."""
    fields(card, "ticket returns")
    task = card["ticket"]
    need(isinstance(task, dict) and task.get("module") == profile.MODULE, "wrong module")
    study = task.get("study")
    fields(study, "question baseline falsifier reopen inputs parent mode observation")
    for key in ("question", "baseline", "falsifier", "reopen"):
        text(study[key])
    pin(study["inputs"])
    if study["parent"] is not None:
        pin(study["parent"])
    finding, actions, roles = profile.evaluate(study)
    remaining = team(task, roles, profile.CAP)
    binding = digest({"policy": policy_hash, "ticket": task})
    reviews, quarantined = reconcile(card["returns"], task["panel"], binding)
    wait = sorted(set(roles) - reviews.keys())
    dissent = {r: e["check"] for r, e in sorted(reviews.items()) if e["verdict"] != "support"}
    if quarantined:
        state = "hold for quarantined returns"
    elif dissent:
        state = "hold for reconciliation"
    elif not roles:
        state = "exploration only"
    elif wait:
        state = "await independent checks"
    else:
        state = "return to chair"
    record_id = digest({"binding": binding, "reviews": reviews})
    return dict(binding=binding, record_id=record_id, quarantined=quarantined,
                state=state, finding=finding,
                next_checks=actions, reopen=study["reopen"],
                unreserved_turns=remaining, awaiting=wait, objections=dissent,
                effects=[], authority="advisory only")
