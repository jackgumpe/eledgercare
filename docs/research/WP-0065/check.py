"""Offline discrete witnesses. No runtime, model imports, GPU or timing."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json
import subprocess

ROOT = Path(__file__).resolve().parents[3]
PINS = json.loads((ROOT / "docs/coordination/WP-0065/inputs.json").read_bytes())


def require(ok, why):
    if not ok:
        raise ValueError(why)


def routing(p, image, block=32, local=4):
    # Inclusive absolute key positions. Enumerate blocks independently of the bound.
    last = {k // block: k for k in range(p + 1)}
    excluded = set(range(p // block - local + 1, p // block + 1))
    remote = set(last) - excluded
    return len(last), remote, remote & image or remote, max((last[k] for k in remote), default=None)


def step(state, marker, counts):
    page, token = state
    if marker:
        page = min(page + 1, len(counts) - 1)
        return page, counts[max(page, 0)]
    return page, token + 1


def timing(costs, deadlines):
    require(len(costs) == len(deadlines) > 0 and sorted(deadlines) == deadlines, "order")
    require(all(type(n) is int and n >= 0 for n in costs + deadlines), "domain")
    total = stall = 0
    for cost, due in zip(costs, deadlines):
        total += cost
        stall = max(stall, total - due)
    return total, stall


def main():
    for name, expected in PINS["git_objects"].items():
        oid = subprocess.check_output(["git", "rev-parse", PINS["base"] + ":" + name],
                                      cwd=ROOT, text=True).strip()
        require(oid == expected, name)
    for name, expected in PINS["pdf_sha256"].items():
        require(sha256((ROOT / name).read_bytes()).hexdigest() == expected, name)
    src = ROOT / "research/astra/sources"
    cfg = json.loads((src / "hf-config.json.txt").read_bytes())
    sp = cfg["sparse_attention_config"]
    require((sp["sparse_block_size"], sp["sparse_local_block"], sp["dash_stage0"],
             sp["dash_topk_blocks"], sp["sparse_index_dim"], sp["dash_image_only"]) ==
            (32, 4, "head_cls", 12, 128, True), "checkpoint geometry")
    historical = json.loads((ROOT / "docs/research/WP-0058/page/window-001.json").read_bytes())
    require((historical["prompt_len"], historical["visual_tokens"],
             len(historical["window_token_ids"])) == (279, 273, 363), "historical input")
    require([i for i, x in enumerate(historical["window_token_ids"])
             if x == sp["page_token_id"]] == [0], "marker")
    image = set(range(9))
    require(all({k // 32 for k in range(offset, offset + 273)} == image
                for offset in range(7)), "image span")
    checks = {}
    for p in range(1024):
        width, remote, keep, end = routing(p, image)
        require(remote == set(range(max(0, p // 32 - 3))), "remote bound")
        require(end is None or end <= p - 97, "lag")
        if p % 32:
            require((width, remote, keep, end) == routing(p - 1, image), "same-block scope")
        if p in (127, 128, 479, 480, 481, 510, 511, 512):
            checks[p] = dict(width=width, last=end, accepted=sorted(keep),
                             rank=min(width, 16), padding=32 * width - (p + 1))
    require(checks[480]["last"] == 383 and checks[479]["width"] == 15, "tightness")
    require(routing(480, {15})[2] == set(range(12)), "fallback when no eligible image")
    # One revealing new block. Uniform, identical rows in each block make
    # their weighted mean the row itself, independently of the head vector.
    def projected_scores(p):
        width, remote, _, _ = routing(p, set())
        return tuple(int(c == 11) if c in remote else None for c in range(width))
    require(projected_scores(479)[11] is None and projected_scores(480)[11] == 1,
            "newly remote column")
    require(projected_scores(480) == projected_scores(481), "unchanged query fixture")
    require(383 > 480 - 128 and 383 <= 511 - 128, "local overlap disappears")
    # Counterexample to inferring the final candidate mask from the block index alone.
    require(routing(480, {2})[2] != routing(481, {3})[2], "changed page")
    require(routing(159, {1, 2})[2] == {0} and routing(160, {1, 2})[2] == {1},
            "fixed image set, changed members with equal counts")
    require(routing(199, {1, 2})[2] == {1, 2} and routing(200, {3})[2] == {0, 1, 2},
            "page transition inside one width")
    counts = (1, 274, 276)
    require(step((2, 280), True, counts) == (2, 276), "clamped marker reset")
    for markers in product((False, True), repeat=6):
        state = (0, 4)
        for i, marker in enumerate(markers):
            private = step(state, marker, counts)
            page, token = state
            page = min(page + int(marker), len(counts) - 1)
            token = counts[page] if marker else token + 1
            require(private == (page, token), "transition")
            state = private
    require(timing([3, 7], [4, 9]) == (10, 1), "single miss")
    require(timing([5, 2], [2, 5]) == (7, 3), "propagated stall")
    require(max(10, 12) - max(6, 12) == 0, "masked advance")
    hist = range(279, 642)
    require(len({p // 32 for p in hist}) == 13, "block count")
    return dict(boundaries=checks, marker_sequences=64, positions=1024,
                hypothetical_refreshes=13 * 12, hypothetical_hits=(len(hist) - 13) * 12,
                measured_linux_pages=0)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
