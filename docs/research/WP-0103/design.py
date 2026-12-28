"""Whole-window exactness precedes any low-overhead comparison."""
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
INPUT = {
    "w09": (25, "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf"),
    "w02": (18, "a6fd2ec34a2180cda7d1059289bcf18b86fe2ac05cf1495a3bdb46a11e9d42a3"),
}
SAMPLE = {
    "w09": (1, 13, 14, 52, 53, 68, 69, 70, 71, 72, 73, 74, 141, 142, 143, 209, 210),
    "w02": (1, 13, 14, 67, 68, 69, 70, 71, 959, 960, 961, 1023, 1024, 1025, 1919, 1920,
            1921, 2047, 2048, 2049, 2877, 2878),
}
# A serial, P original one-follower predictor, C same predictor with checked host position.
# Each nonzero block compares three complete requests. No other treatment is varied.
AUDIT = [[case, arm, 0] for case in INPUT for arm in "AAPC"]
ORDERS = ("APC", "CPA", "ACP", "PCA")
BLOCKS = [[case, order] for case in INPUT for order in ORDERS]
SCHEDULE = AUDIT + [[case, arm, n] for n, (case, order) in enumerate(BLOCKS, 1) for arm in order]
SLOTS = len(SCHEDULE)
GROUPS = {"S": list(range(SLOTS))}
POLICIES = "S"
SUITE = 3600
PROMPT = 827
MAX_STEPS = 4096  # Diagnostic stop only. Never used to pick a draft.


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def reference(case):
    slot, digest = INPUT[case]
    data = (HERE.parent/f"WP-0092/evidence/output-{slot}.json").read_bytes()
    check(sha256(data).hexdigest()==digest,"saved input")
    result = json.loads(data)
    kw = result["kwargs"]
    check(result["case"]==case and result["witness"]["eos"]==1
          and len(result["witness"]["prompt_ids"])==PROMPT and result["stop"]=="stop"
          and result["count"] < MAX_STEPS and kw["max_new_tokens"] > MAX_STEPS+2
          and kw["max_length"] > PROMPT+MAX_STEPS+2, "budget or fixture")
    return result


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",",":"), allow_nan=False).encode()).hexdigest()
