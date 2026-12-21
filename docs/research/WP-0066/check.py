"""Offline guard and PEP 669 checks, no checkpoint or device, no file creation."""
import copy
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import (DENSE, PDFS, IMAGE, PAGE, encode, native_page, path_of, protocol, require,
                   sha, summary, validate)
from lease import SECOND, deadline
from observe import Witness, observer


def reject(fn, *args):
    try:
        fn(*args)
    except RuntimeError:
        return
    raise AssertionError("fail-open")


def example():
    source = dict(source_sha256=PDFS[DENSE], page=1, dpi=300, points=[612, 792])
    pre = dict(rasters={DENSE: source}, prompt=protocol.PROMPT, kwargs=protocol.build_call_kwargs(1))
    text = "<PAGE>test"
    ids = [0, PAGE]+[IMAGE]*273+[65]
    w = dict(returned=1, eos=1, tripwire=[], forwards=3, page=3, layout=3, ngram=3,
             prompt_ids=ids, prefill_ids=list(range(12)), prefill_ok=True, decode_positions_ok=True,
             decode_positions_checked=24, bail=0, triton=12, triton_ok=12, triton_none=0, handled=0, dense=0,
             prefill_layout=dict(bmin=[[0]*9], bmax=[[0]*9], mcum=[1], pp=[1]),
             layers=dict(decode=[2]*12, coords=[3]*12, indexer=[3]*12, scores=[3]*12, attend=[2]*12),
             router=[dict(idx_scale=128/(128**.5), floor=.0001, sigma=1., K=12, topm=16, stage="head_cls",
                          block=32, local=128, image=True, index_dim=128)]*12)
    row = dict(raw=text, raw_sha256=sha(text.encode()), page=native_page(text, source["points"]),
               count=2, token_ids=[PAGE, 42], native_match=True, stop="stop", pages=1, expected=1,
               witness=w, raster=source, prompt=pre["prompt"], kwargs=pre["kwargs"])
    return pre, row


def callbacks():
    # Verify that this interpreter supplies the callee and caller to start and return hooks.
    def _decode_attend(k_all, q_pos):
        return 1

    def _main_rope_coords(self):
        return 1

    class Layer:
        layer_idx = 4

        def exercise(self):
            S = 7
            position_ids = object()
            keys = type("K", (), dict(shape=(1, 1, S)))()
            _decode_attend(keys, position_ids)
            _main_rope_coords(self)

    def forbidden():
        raise AssertionError("executed")

    watch = object.__new__(Witness)
    targets = {fn.__code__: observer.TargetSpec("", fn.__name__, fn.__name__, fn is forbidden)
               for fn in (_decode_attend, _main_rope_coords, forbidden)}
    observer.InferenceMonitor.__init__(watch, targets)
    watch.counts = dict(attend=[0]*12, coords=[0]*12)
    try:
        with watch:
            Layer().exercise()
            forbidden()
    except observer.SafetyTripwire:
        pass
    require(watch.counts["attend"][4] == watch.counts["coords"][4] == 1
            and watch.tripwire_hits == ["forbidden"], "PEP 669")


def check():
    callbacks()
    pre, row = example()
    require(validate(row, pre, 1) == "triton", "valid reading")
    witness = row["witness"]
    dense = dict(witness, triton_ok=0, triton_none=12, handled=12, dense=12)
    require(path_of(dense) == "dense_after_import_error", "fallback")
    reject(path_of, dict(dense, triton_none=11))
    bad = {"ngram": 2, "page": 2, "forwards": 2, "decode_positions_ok": False,
           "prefill_layout": {}, "tripwire": ["save"], "router": [], "layers": {},
           "bail": 1, "decode_positions_checked": 23, "eos": 2, "returned": 2}
    for k, v in bad.items():
        reject(validate, dict(row, witness=dict(witness, **{k: v})), pre, 1)
    for k, v in dict(raw="wrong", stop="length", token_ids=[PAGE, PAGE], native_match=False,
                     pages=2, expected=2, kwargs={}, page={}, prompt="", count=3).items():
        reject(validate, dict(row, **{k: v}), pre, 1)
    changed = copy.deepcopy(row)
    changed["token_ids"][1] += 1
    one, two = map(lambda x: sha(encode(x)), (row, changed))
    require(summary([10]*6, [one]*6)["repeatable"], "stable")
    require(not summary([10]*6, [one]+[two]*5)["repeatable"], "mismatch")
    require(summary([10]*5+[11], [one]*6)["unstable"], "unstable")
    require(not summary([20]*5+[21], [one]*6)["unstable"], "threshold")
    require("median_ns" not in summary([10]*5, [one]*5), "incomplete")
    for elapsed, start in ((601, None), (802, 441*SECOND), (2401, 2390*SECOND)):
        reject(deadline, 0, elapsed*SECOND, start)
    require("torch" not in sys.modules and "transformers" not in sys.modules, "import boundary")
    print(json.dumps(dict(bad_records=22, mixed_kernel=1, clocks=3, series=5, paths=2,
                          callback_frames=True, tripwire=True, device_calls=0)))


if __name__ == "__main__":
    check()
