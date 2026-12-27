"""A compact, offline reader for the physical and committed histories."""
from design import SCHEDULE, SLOTS
from transaction import first_difference, SAMPLE, check


def positions(target, action):
    visits = []
    for t in range(1, 211):
        if action == ["accepted"] and t == target + 1:
            continue
        for i in range(12):
            for j in range(2 if t == target else 1):
                visits.append((i, 826+t+j))
    return visits


def judge(slot, result, baseline, reference):
    _, target, draft = SCHEDULE[slot]
    a = result["retained"]
    ids = reference["token_ids"]
    if a["choices"] != ids+[1] or a["streamed"] != ids or a["text"] != reference["raw_sha256"]:
        return "reference output"
    if slot:
        bad = first_difference(baseline, a)
        if bad is not None:
            return "retained"+bad
    if (len(a["scores"]) != 211 or a["end"] != [210] or a["prefill"] != [827]
            or set(a["rows"]) != set(map(str, SAMPLE))):
        return "scope"
    for step in SAMPLE:
        r = a["rows"][str(step)]
        expected_page = ids[:step].count(128827)
        expected_offset = 274+ids[:step][::-1].index(128827)
        if (r["length"] != 827+step or r["markers"] != 3+expected_page
                or len(r["state"]) != 12 or len(r["routes"]) != 12
                or any((layer["page"], layer["token"]) != (expected_page, expected_offset)
                       for layer in r["state"])
                or any(route["width"] != 1+(826+step)//32 for route in r["routes"])):
            return "boundary "+str(step)
    action = [] if not target else (["first-stop"] if target == 210 else
                                   ["accepted"] if draft == ids[target] else ["discarded"])
    if result["action"] != action or bool(result["staged"]) != bool(target):
        return "decision"
    n = 210+int(action in (["discarded"], ["first-stop"]))
    if result["graph_calls"] != [n]*12 or result["observed_positions"] != n*12:
        return "accounting"
    if action == ["accepted"] and result["staged"] != a["rows"][str(target+1)]:
        return "unverified staged row"
    if action == ["discarded"]:
        wrong = result["staged"]
        if (wrong["length"] != 897 or wrong["markers"] != 5
                or any((x["page"], x["token"]) != (2, 274) for x in wrong["state"])
                or wrong["blocks"] != list(range(8, 18))
                or a["rows"]["70"]["blocks"] != list(range(9))):
            return "missing negative witness"
    return None


def status(slot, issue):
    return ("inconclusive" if slot < 2 else "difference") if issue else "pass"


def replay(folder, reference):
    import json
    from hashlib import sha256
    def read(name):
        return json.loads((folder/name).read_bytes())
    end = read("decision.json")
    terminal = read("terminal.json")
    count = end["completed"]
    check(terminal["status"] == "complete" and terminal["released"]
          and terminal["attempted"] == terminal["valid"] == list(range(count))
          and 1 <= count <= SLOTS, "unclean run")
    control = None
    for slot in range(count):
        name = f"trial-{slot}.json"
        trial = read(name)
        receipt = read(f"valid-{slot}.json")
        check(sha256((folder/name).read_bytes()).hexdigest() == receipt["sha256"]
              and receipt["slot"] == slot and trial["peak"] <= 12*2**30, "receipt")
        issue = judge(slot, trial, control, reference)
        check(issue == receipt["difference"] and (issue is None or slot == count-1), "finding")
        if slot == 0:
            control = trial["retained"]
        print(SCHEDULE[slot][0], trial["action"], trial["graph_calls"][0], issue or "matched")
    check(end == dict(completed=count, status=status(count-1, issue), difference=issue)
          and (issue is not None or count == SLOTS), "incomplete decision")
    print(end)
