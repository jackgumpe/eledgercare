"""One predeclared held-out comparison with no selector or retries."""
from functools import lru_cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter_ns

from PIL import Image
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pages134 import assessment, pins, digest, require
from fit134 import historical, load_final, receipt, restore, REFERENCE, state
from evaluate133 import learned, read, recognize
from score134 import ARMS, FORMS, TIMED
from paths133 import parse
from reader130 import LineReader


def models():
    check = receipt()
    original, frozen = historical()
    require(check["pins"] == pins() and check["start"] == state(original)
            and check["locator_state"] == state(frozen)
            and check["previous_varied"] == REFERENCE["varied"]["checkpoint"], "control")
    fits = json.loads((HERE/"fits.json").read_bytes())
    return frozen, dict(old=original, speed=restore(LineReader(), "varied", REFERENCE["varied"]),
                        single=load_final(LineReader(), "single", fits),
                        mixed=load_final(LineReader(), "mixed", fits))


def predict(separator, nets):
    @lru_cache(maxsize=16384)
    def lookup(name, size, raw):
        return read(nets[name], Image.frombytes("L", size, raw))

    trace, entries = [], []
    for m, s in assessment():
        entries.append([m, s.key()])
        im = s.image
        auto = learned(im, separator)
        choices = dict(auto=auto, full=[(l, 0, r, im.height) for l, _, r, _ in auto],
                       line=[(0, 0, *im.size)], tight=list(s.boxes))
        text = {}
        for name in ARMS:
            cache = {}
            for form in FORMS:
                value = recognize(im, choices[form],
                                  lambda crop: lookup(name, crop.size, crop.tobytes()), cache)
                text[name+"."+form] = value
        trace.append(dict(meta=m, truth=s.text, reference=s.boxes, auto=auto, texts=text))
    require(digest(entries) == receipt()["test"], "assessment identity")
    return json.dumps(trace, separators=(",", ":"), allow_nan=False).encode()


def timing(separator, nets):
    sample = [(m["position"], s.image) for m, s in assessment()
              if m["rep"] == 0 and m["template"] == 1 and m["height"] == 36 and m["offset"] == 0]
    require(len(sample) == 120, "timing workload")
    runs = {k: [] for k in TIMED}
    for repeat in range(4):
        for i in range(len(TIMED)):
            key = TIMED[(i+repeat) % len(TIMED)]
            arm, form = key.split(".")
            net = nets[arm]
            start = perf_counter_ns()
            for pos, im in sample:
                if form == "line":
                    text = read(net, im)
                else:
                    boxes = learned(im, separator)
                    text = recognize(im, boxes, lambda crop: read(net, crop), {})
                if text is not None:
                    parse(text, "initial" if pos == "initial" else "any")
            if repeat:
                runs[key].append(perf_counter_ns()-start)
    return dict(pages=30, ns=runs)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    inputs = models()
    with torch.inference_mode():
        if mode in ("predict", "verify"):
            raw = predict(*inputs)
            if mode == "verify":
                require(raw == gzip.decompress((HERE/"traces.json.gz").read_bytes()), "replay")
                print("matched", len(raw), sha256(raw).hexdigest())
            else:
                sys.stdout.buffer.write(gzip.compress(raw, compresslevel=6, mtime=0))
        elif mode == "time":
            print(json.dumps(timing(*inputs), indent=2))
        else:
            raise ValueError("predict, verify or time")
    require(not torch.cuda.is_initialized(), "device")
