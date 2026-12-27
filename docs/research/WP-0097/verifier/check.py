"""Read source and reconstruct boundary cases from WP-0092. No model code executes."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "research/astra/sources"
SAVED = ROOT / "docs/research/WP-0092/evidence"


def check(ok, what):
    if not ok:
        raise ValueError(what)


def pinned(path, digest):
    data = path.read_bytes()
    check(sha256(data).hexdigest() == digest, str(path))
    return data.decode()


def main():
    u = pinned(SOURCE / "hf-modeling_unlimitedocr.py.txt",
               "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f")
    d = pinned(SOURCE / "hf-modeling_deepseekv2.py.txt",
               "24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2")
    b = pinned(SOURCE / "hf-_sparse_base_impl.py.txt",
               "86da9c5638704bb9338575040568a97b3e10820bbeb426f51c07e866f3423ccd")
    for name, src, lines in (("U", u, (499, 512, 1167)), ("D", d, (233, 237, 444, 516)),
                             ("B", b, (1457, 2542, 2543))):
        for n in lines:
            print(name, n, src.splitlines()[n - 1].strip())

    row = json.loads(pinned(SAVED / "output-25.json",
                            "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf"))
    trace = json.loads(pinned(SAVED / "trace-25.json",
                              "52d58603d84362750f7ddd8b97c832c29dff160dff76303cc7f293e79a98ecc8"))
    x, w = row["token_ids"], row["witness"]
    page, image, eos = 128827, 128815, 1
    prompt, layout = w["prompt_ids"], w["prefill_layout"]
    s, n = len(prompt), len(x)
    check(row["case"] == trace["case"] == "w09" and trace["mode"] == "P" and
          trace["slot"] == 25 and row["native_match"] and row["stop"] == "stop" and
          row["expected"] == row["pages"] == x.count(page) == 3 and
          (s, n, w["eos"]) == (827, 210, eos) and image not in x and eos not in x, "record")
    check(prompt == [0] + ([page] + [image] * 273) * 3 + [37460, 4366, 76466, 16] and
          layout["pp"] == layout["mcum"] == [3], "prompt")
    decisions = x + [eos]
    check([(i, v) for _, v, i in trace["choices"]] == list(enumerate(decisions)), "terminal")
    refresh = [s] + [p for p in range(s + 1, s + n) if p % 32 == 0]
    check(len(trace["layers"]) == 12 and all(layer["positions"] == refresh
          for layer in trace["layers"]), "refresh")
    check(row["kwargs"]["page_count_guard"] and row["kwargs"]["max_page_tokens"] > n and
          all(r["block"] == 32 and r["local"] == 128 and r["image"] for r in w["router"]),
          "settings")

    def state(history):
        # Only for this prompt and 1..3 response markers. Last input already consumed.
        count = history.count(page)
        check(1 <= count <= 3, "page range")
        p = s + len(history) - 1
        lo, hi = layout["bmin"][0], layout["bmax"][0]
        blocks = tuple(i for i, (a, b) in enumerate(zip(lo, hi, strict=True))
                       if a >= 0 and a <= count - 1 <= b and i <= p // 32 - 4)
        check(blocks, "no fallback expected")
        # 274 prompt positions per image page, including the prompt page marker.
        return (p, p // 32 + 1, count, 274 + history[::-1].index(page), blocks, count < 3)

    states = [None] + [state(x[:t]) for t in range(1, n + 1)]
    pairs = range(1, n)
    widths = [t for t in pairs if states[t][1] != states[t+1][1]]
    pages = [t for t in pairs if states[t][2] != states[t+1][2]]
    check(widths == [p - s for p in refresh[1:]] and pages == [70, 141], "boundaries")
    print("overlapping two-decision starts", len(pairs), "width changes", widths, "pages", pages)
    for t in (69, 70, 71, 141, 142, 209, 210):
        print("t", t, "input", x[t-1], "choice", decisions[t],
              "position width page token eligible_blocks eos_masked", states[t])
    check(decisions[68:72] == [40673, 201, page, 128828] and
          decisions[208:] == [11120, 64839, eos], "choices")
    check(states[70] == (896, 29, 1, 343, tuple(range(9)), True) and
          states[71] == (897, 29, 2, 274, tuple(range(8, 18)), True), "page switch")
    check(states[141][-1] and not states[142][-1], "EOS unlock")
    wrong = state(x[:69] + [page])
    check(wrong[:2] == states[70][:2] and wrong[2:5] == states[71][2:5], "rejection witness")
    print("wrong marker instead of 201 at t=69", wrong)


if __name__ == "__main__":
    main()
