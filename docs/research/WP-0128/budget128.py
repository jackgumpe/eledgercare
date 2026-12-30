"""WP-0128. CPU arithmetic and historical records only. No model imports or device access."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MIB, GIB = 2**20, 2**30
PAGE, BLOCK, FORK = 128827, 128828, 128829  # WP-0124 cross124.py
TAGS = {PAGE: "<PAGE>", BLOCK: "<BLOCK>", FORK: "<FORK>"}
DENSE = {"w02", "w23", "w42", "w62"}
CAP = 12 * GIB


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load(path, digest):
    data = (ROOT / path).read_bytes()
    check(sha256(data).hexdigest() == digest, path)
    return json.loads(data)


def split(ids):
    """Count slots after a field opener until the next marker. Delimiters cost slots."""
    content = False
    inside = 0
    for token in ids:
        if token in TAGS:
            content = token == FORK
        elif content:
            inside += 1
    return len(ids) - inside, inside


def pressure():
    # Published Stock raw diagnostic. No text, positions or token IDs edited.
    digest = sha256()
    tags = Counter()
    counts = {"dense": [0, 0], "ordinary": [0, 0]}
    for i in range(64):
        data = (HERE.parent / "WP-0113/raw-evidence" / f"output-0-{i}.json").read_bytes()
        digest.update(sha256(data).digest())
        r = json.loads(data)
        check(r["case"] == f"w{i+1:02d}", "window identity")
        ids = r["token_ids"]
        check(r["count"] == len(ids), "length")
        marks = [t for t in ids if t in TAGS]
        tags.update(marks)
        printed = re.findall(r"<(?:PAGE|BLOCK|FORK)>", r["raw"])
        check([TAGS[t] for t in marks] == printed and marks.count(PAGE) == 3, "tag projection")
        group = counts["dense" if r["case"] in DENSE else "ordinary"]
        outside, inside = split(ids)
        group[0] += outside
        group[1] += inside
    check(digest.hexdigest() == "fcb56cbcd4fbffec50819a8e3ff2feb093c3f30a944e98b118130ee172ba8b68",
          "archived raw windows")
    check(tags == {PAGE: 192, BLOCK: 830, FORK: 828}, "tag totals")
    check(counts == {"dense": [4386, 7176], "ordinary": [8820, 4183]}, "stratification")
    counts["all"] = [sum(chunk) for chunk in zip(*counts.values())]
    check(split([PAGE, BLOCK, 0, BLOCK, FORK, 7, 8, PAGE]) == (6, 2), "orphan")
    check(split([PAGE, BLOCK, FORK, BLOCK, FORK]) == (5, 0), "empty")
    return counts


def kv(batch, layers, heads, steps, head_dim, size):
    return 2 * batch * layers * heads * steps * head_dim * size


def line_budget():
    # 16 crops, 128 horizontal positions, 96 classes, FP32. All scores live.
    logits = 16 * 128 * 96 * 4
    scores = 8 * (512 * 384)**2 * 2
    check(logits == 3 * MIB // 4 and scores == 576 * GIB, "spatial cases")
    truth = load("docs/research/WP-0113/truth.json",
                 "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae")
    widths = [len(s) + sum(a == b for a, b in zip(s, s[1:]))
              for page in truth for s, *_ in page["lines"]]
    hist = Counter(widths)
    check(len(widths) == 1116 and max(widths) == 65 and hist[65] == 1, "CTC development support")
    check(2*64-1 == 127 and 2*65-1 > 128, "uniform repeated labels")
    return dict(required_frames=dict(sorted(hist.items())), logits_MiB=logits / MIB,
                global_attention_scores_GiB=scores / GIB)


def comparison(fraction_time, fraction_slots, remove, added):
    # Proposed counterfactual under identical mean per-decode-step cost.
    check(all(0 <= x <= 1 for x in (fraction_time, fraction_slots, remove)) and added >= 0, "bounds")
    return 1 - fraction_time * fraction_slots * remove + added


def main():
    config = load("research/astra/sources/hf-config.json.txt",
                  "607d130a70d5af5a35329aa237acd68651f45504c62cc7ced981066f4e781126")
    c = config["language_config"]
    d = config["sparse_attention_config"]
    check((c["num_hidden_layers"], c["num_key_value_heads"], c["v_head_dim"],
           c["n_routed_experts"], c["num_experts_per_tok"], c["n_shared_experts"],
           c["use_mla"], d["per_page_image_tokens"], d["sparse_attention_freq"]) ==
          (12, 10, 128, 64, 6, 2, False, 273, [1] * 12), "checkpoint")
    tree = load("research/astra/sources/hf-tree.json",
                "db32c1dfb07ac147ed1aa70d148821d40022d407345ebaffeaca7f2366f213ab")
    stored = sum(p["size"] for p in tree if p["path"].endswith(".safetensors"))
    check(stored == 6_688_305_576, "file lengths")
    original = load("docs/coordination/WP-0113/summary.json",
                    "ed9035376257654b2c41a6916c3201cfde4dcae5a125e9c42ffbce9bf2117279")
    trials = original["passes"]
    check([t["arm"] for t in trials] == ["stock", "all", "all", "stock"], "history")
    peak = max(t["peak_reserved"] for t in trials)
    check(peak == 11824 * MIB and original["worker_peak_mib"] == 12186, "different memory measures")
    check(all(t["banks"]["bank_bytes"] == 4620 * MIB for t in trials[1:3]), "banks")
    check(CAP - peak == 464 * MIB and 250_000_000 * 2 > CAP - peak, "add-on example")
    check(kv(1, 12, 10, 8192, 128, 2) == 480 * MIB, "hypothetical full cache")
    check(kv(1, 12, 2, 8192, 128, 2) == 96 * MIB, "hypothetical grouped cache")
    check(900_000_000 * 16 > CAP and 100_000_000 * 16 < CAP, "training floors")
    counts = pressure()
    line = line_budget()
    # Keep the interactive reader's two data tables bound to these records.
    html = (HERE / "explore.html").read_text()
    for name, expected in [("records", counts), ("distribution", line["required_frames"])]:
        literal, = re.findall(r"^const " + name + r"=(.+);$", html, flags=re.M)
        check(json.loads(literal) == json.loads(json.dumps(expected)), "calculator " + name)
    f = counts["all"][0] / sum(counts["all"])
    fast, slow = [comparison(0.7, f, 0.8, h) for h in (0.1, 0.35)]
    check(fast < 1 < slow and math.isclose(slow - fast, .25), "overhead reversal")
    check(comparison(0, f, 1, 0) == 1, "zero decode cost")
    # Zero observed failures on n independent samples. No claim about this register.
    n = math.ceil(math.log(.05) / math.log(.99))
    check(n == 299 and .99**n < .05 < .99**(n-1), "independent unit example")
    print(json.dumps(dict(historical_prefix_and_field_slots=counts, historical_reserve_margin_MiB=464,
                          scenario_time_ratios=[fast, slow], line=line,
                          illustrative_train_GiB={str(m):m*1_000_000*16/GIB for m in [100, 300, 900, 1200]},
                          hypothetical_independent_units=n), indent=2))


if __name__ == "__main__":
    main()
