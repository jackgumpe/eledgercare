"""Offline LLA desk. Read one case on stdin, emit advice on stdout."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core
import guard
import policy
import witness


def fingerprint():
    files = ("core.py", "guard.py", "lla.py", "policy.py", "witness.py", "MODULE.md")
    return core.digest({n: sha256((HERE / n).read_bytes()).hexdigest() for n in files})


def evaluate(command, data, version):
    if command == "plan":
        return policy.plan(data)
    if command == "sketch":
        core.fields(data, "idea risk test")
        for line in data.values():
            core.text(line)
        return dict(sketch=core.digest(data), state="untested", first_check=data["test"], effects=[])
    if command == "lineage":
        core.fields(data, "original child")
        first = core.assess(data["original"], policy, version)
        child = core.assess(data["child"], policy, version)
        old, new = (data[k]["ticket"] for k in ("original", "child"))
        core.need(new["study"]["parent"] == first["record_id"], "child does not cite original")
        core.need(old["study"]["parent"] is None, "one linked alternative per exercise")
        core.need(old["packet"] == new["packet"] and new["generation"] > old["generation"],
                  "wrong successor")
        for who in new["panel"].values():
            for key in ("principal", "session"):
                core.need(all(who[key].casefold() != p[key].casefold() for p in old["authors"]),
                          "original author cannot review child")
        # Parent checks stay charged whether returned, timed out, or still reserved.
        # A continuing author can sketch both ideas within one already counted turn.
        def writers(ticket):
            return {(p["principal"].casefold(), p["session"].casefold())
                    for p in ticket["authors"]}

        inherited = old["spent"] + len(old["panel"])
        added = len(writers(new) - writers(old))
        core.need(new["spent"] >= inherited + added, "child omitted prior or new commitments")
        return dict(original=first, child=child, committed=new["spent"] + len(new["panel"]),
                    effects=[])
    core.need(command == "check", "unknown command")
    outcome = core.assess(data, policy, version)
    core.need(data["ticket"]["study"]["parent"] is None, "linked study requires lineage")
    return outcome


def main(args):
    if len(args) != 1 or args[0] not in ("demo", "plan", "sketch", "check", "lineage", "probe"):
        print("Usage: python3 -I -B lla.py demo|plan|sketch|check|lineage|probe", file=sys.stderr)
        return 2
    command = args[0]
    try:
        version = fingerprint()
        if command == "demo":
            cases = {k: (HERE / "examples" / (k + ".json")).read_bytes()
                     for k in ("sketch", "plan", "work", "readiness", "exact", "redesign")}
        guard.confine()
    except (OSError, RuntimeError, ValueError, MemoryError):
        print("STOP. Required trusted files or process restrictions unavailable.", file=sys.stderr)
        return 3
    try:
        if command == "demo":
            output = {name: evaluate(name if name in ("sketch", "plan") else "check",
                                     core.decode(raw), version) for name, raw in cases.items()}
            output["page_transition_drill"] = witness.demonstrate()
        elif command == "probe":
            output = guard.probe()
        else:
            output = evaluate(command, core.decode(sys.stdin.buffer.read(65537)), version)
        print(json.dumps(output, sort_keys=True, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, MemoryError, RecursionError) as error:
        print("HOLD.", str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
