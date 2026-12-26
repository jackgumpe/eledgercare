"""Exercise only host-side repeat suppression, with recorded synthetic token history."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SAVED = HERE.parent / "WP-0092/evidence"
SOURCE = HERE.parents[2] / "research/astra/sources/hf-modeling_unlimitedocr.py.txt"
MODEL_TEXT = "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f"
DOCUMENT = "3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396"
WIDTH, WINDOW, EOS = 35, 1024, 1


def guard(test, why):
    if not test:
        raise ValueError(why)


def reference():
    # Compile only the single pinned Python history function. No module import,
    # weights, framework, tensor operations, logit values or model invocation.
    data = SOURCE.read_bytes()
    guard(sha256(data).hexdigest() == MODEL_TEXT, "source drift")
    scope = {}
    exec(compile("\n".join(data.decode().splitlines()[607:623]), str(SOURCE), "exec"), scope)
    return scope["_uocr_no_repeat_ngram"]


class WriteSet:
    """Capture only indices of the one allowed write, without supplying scores."""
    def __init__(self):
        self.ids = None

    def __setitem__(self, indices, value):
        guard(self.ids is None and type(indices) is list and value == -float("inf"), "write")
        self.ids = sorted(indices)


def original(fn, history):
    target = WriteSet()
    guard(fn(target, history, WIDTH, WINDOW, set()) is target, "reference output")
    return target.ids or []


def banned(recent):
    if len(recent) < WIDTH:
        return []
    prefix = recent[-(WIDTH - 1):]
    return sorted({recent[i + WIDTH - 1] for i in range(len(recent) - WIDTH + 1)
                   if recent[i:i + WIDTH - 1] == prefix})


class History:
    def __init__(self):
        self.slot, self.offset, self.tail = -1, -1, []

    def accept(self, slot, offset, token):
        if offset == 0:
            guard(slot == self.slot + 1 and token is None, "reset order")
            self.slot, self.tail = slot, []
        else:
            guard(slot == self.slot and offset == self.offset + 1 and
                  type(token) is int and token >= 0 and token != EOS, "history order")
            self.tail = (self.tail + [token])[-WINDOW:]
        self.offset = offset
        return [slot, offset, banned(self.tail)]


def receive(slot, offset, reply):
    a, b, ids = reply
    guard((a, b) == (slot, offset), "stale response")
    return ids


def serve():
    state = History()
    for line in sys.stdin:
        print(json.dumps(state.accept(*json.loads(line))), flush=True)


def controls(helper, fn):
    # Repeated 34-token contexts must mask continuations even though the
    # historical register happens to exercise only empty writes.
    prefix = list(range(100, 134))
    edge = prefix + [777] + [8] * (WINDOW - 35 - len(prefix)) + prefix
    cases = [(prefix, []), (prefix + [777] + prefix, [777]),
             (prefix + [777] + prefix + [888] + prefix, [777, 888]),
             (prefix + [777] + prefix + [777] + prefix, [777]),
             (edge, [777]), (edge[:35] + [8] + edge[35:], []),
             ([9] * (WINDOW + 6), [9]), ([], [])]
    count = positive = 0
    for number, (ids, expected) in enumerate(cases, 16):
        for k in range(len(ids) + 1):
            token = ids[k - 1] if k else None
            helper.stdin.write(json.dumps([number, k, token]) + "\n")
            helper.stdin.flush()
            got = receive(number, k, json.loads(helper.stdout.readline()))
            guard(got == original(fn, ids[:k]), "constructed prefix")
            count += 1
            positive += bool(got)
        guard(got == expected, "hand-checked final mask")
    return dict(cases=len(cases), steps=count, masked_steps=positive)


def replay():
    fn = reference()
    joined = (SAVED / "document-1.json").read_bytes()
    guard(sha256(joined).hexdigest() == DOCUMENT, "wrong document")
    manifest = json.loads(joined)
    guard(len(manifest["outputs"]) == 16, "window count")
    digest, rows, pages = sha256(), [], []
    with subprocess.Popen([sys.executable, "-I", "-B", "-S", str(Path(__file__).resolve()),
                           "helper"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as helper:
        try:
            for number, expected in enumerate(manifest["outputs"]):
                slot = 17 + number
                payload = (SAVED / f"output-{slot}.json").read_bytes()
                guard(sha256(payload).hexdigest() == expected, "window changed")
                row = json.loads(payload)
                pages.extend(row["parsed"])
                trace = json.loads((SAVED / f"trace-{slot}.json").read_bytes())
                ids, kw, witness = row["token_ids"], row["kwargs"], row["witness"]
                guard((kw["no_repeat_ngram_size"], kw["ngram_window"],
                       kw["ngram_whitelist_token_ids"], kw["temperature"],
                       kw["page_count_guard"]) == (WIDTH, WINDOW, None, 0, True), "settings")
                guard(row["native_match"] and row["stop"] == "stop" and row["count"] == len(ids)
                      and witness["ngram"] == witness["page"] == len(ids) + 1
                      and witness["eos"] == EOS and EOS not in ids, "terminal")
                guard(trace["slot"] == slot and trace["mode"] == "P" and
                      trace["case"] == row["case"] and trace["reset"] and trace["restored"]
                      and [[v, i] for _, v, i in trace["choices"]] ==
                      [[v, i] for i, v in enumerate(ids + [EOS])], "choice linkage")
                scanned, hits, writes = 0, 0, 0
                history = []
                for k in range(len(ids) + 1):
                    token = history[-1] if k else None
                    helper.stdin.write(json.dumps([number, k, token]) + "\n")
                    helper.stdin.flush()
                    want = original(fn, history)
                    got = receive(number, k, json.loads(helper.stdout.readline()))
                    guard(got == want, "mask mismatch")
                    digest.update((json.dumps([number, k, got]) + "\n").encode())
                    scanned += max(0, min(k, WINDOW) - WIDTH + 1)
                    hits += bool(got)
                    writes += len(got)
                    if k < len(ids):
                        history.append(ids[k])
                rows.append(dict(case=row["case"], steps=len(ids) + 1, spans=scanned,
                                 masked_steps=hits, masked_ids=writes))
            examples = controls(helper, fn)
            helper.stdin.close()
            guard(helper.wait(timeout=10) == 0, "helper failure")
        finally:
            if helper.poll() is None:
                helper.kill()
    guard(pages == manifest["pages"], "page join")
    totals = {key: sum(row[key] for row in rows)
              for key in ("steps", "spans", "masked_steps", "masked_ids")}
    guard(totals["steps"] == 6121, "population")
    return {"controls": examples, "windows": rows, "total": totals, "plan_sha256": digest.hexdigest()}


if __name__ == "__main__":
    if sys.argv[1:] == ["helper"]:
        serve()
    elif not sys.argv[1:]:
        print(json.dumps(replay(), sort_keys=True, indent=2))
    else:
        raise SystemExit("no options")
