"""A decorator regression and the frozen WP-0066 offline checks. CPU only."""
import functools
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace as Obj

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0066"
sys.path[:0] = [str(HERE), str(OLD)]
from audit import require
from paired_observer import Witness, observer
import control_lease


def entry_check():
    spec = importlib.util.spec_from_file_location("current_stock", HERE / "stock.py")
    current = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(current)
    require(current.Witness is Witness and Path(inspect.getfile(Witness)).resolve() == HERE / "paired_observer.py",
            "observer identity")
    require(current.release_check is control_lease.release_check and control_lease.HERE == HERE
            and current.PRIVATE.name == "WP-0067" and current.COORD.name == "WP-0066"
            and control_lease.COORD.name == "WP-0067", "runner identity")


def wrapped(fn):
    @functools.wraps(fn)
    def context(*args, **kwargs):
        return fn(*args, **kwargs)
    return context


def exercise(cls, decorator, fault=None):
    router = Obj(_infer_params={}, stage0="head_cls", block_size=32, local_window=128,
                 image_only=True, index_dim=128)
    layer = Obj(layer_idx=4)

    @decorator
    def _block_scores_infer(router, idx_q, idx_k, q_pos, nblk):
        return 1

    @decorator
    def _decode_attend(q, k_all, v_all, topi, bias, valid, q_pos, block_size, local_window, scale):
        return 2

    def _dash_decode_forward(self, position_ids):
        S = 33
        key = Obj(shape=(1, S, 128))
        q = Obj(shape=(1, 1, 128))
        keys = Obj(shape=(1, 16, S + int(fault == "length"), 128))
        if fault != "no score":
            _block_scores_infer(router, q, key, position_ids, 1 if fault == "width" else 2)
        if fault == "duplicate":
            _block_scores_infer(router, q, key, position_ids, 2)
        if fault != "no attention":
            pos = object() if fault == "identity" else position_ids
            _decode_attend(q, keys, keys, None, None, None, pos, 32, 128, 1.)

    targets = {inspect.unwrap(fn).__code__: observer.TargetSpec("", fn.__name__, fn.__name__)
               for fn in (_block_scores_infer, _decode_attend, _dash_decode_forward)}
    watch = object.__new__(cls)
    observer.InferenceMonitor.__init__(watch, targets)
    watch.router = {id(router): 6 if fault == "layer" else 4}
    watch.config = [None]*12
    watch.counts = {k: [0]*12 for k in ("attend", "scores", "decode")}
    watch.decoding = []
    if cls is Witness:
        watch.initialize_pairing()
    pos = object()
    with watch:
        _dash_decode_forward(layer, pos)
        _dash_decode_forward(layer, pos)
    require(watch.decoding == [(4, 33, pos)]*2, "two complete event pairs")


def main():
    entry_check()
    subprocess.run([sys.executable, "-I", "-B", OLD / "check.py"], check=True)
    spec = importlib.util.spec_from_file_location("old_observer", OLD / "observe.py")
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    decorators = [wrapped, lambda fn: wrapped(wrapped(fn))]
    if sys.argv[1:] == ["--torch-cpu"]:
        require(os.environ.get("CUDA_VISIBLE_DEVICES") == "", "devices must be hidden")
        import torch
        decorators.append(torch.no_grad())
    failures = 0
    exercise(Witness, lambda fn: fn)
    for wrapper in decorators:
        try:
            exercise(old.Witness, wrapper)
        except KeyError as err:
            require(err.args == ("self",), "different failure")
        else:
            raise AssertionError("old defect not reproduced")
        exercise(Witness, wrapper)
        for fault in ("layer", "length", "identity", "no score", "no attention", "duplicate", "width"):
            try:
                exercise(Witness, wrapper, fault)
            except RuntimeError:
                failures += 1
            else:
                raise AssertionError(fault)
    if "torch" in sys.modules:
        require(not torch.cuda.is_initialized(), "device initialized")
    print(json.dumps(dict(original_failures=len(decorators), accepted_paths=1+len(decorators),
                          rejected_faults=failures, actual_no_grad=len(decorators)==3)))


if __name__ == "__main__":
    main()
