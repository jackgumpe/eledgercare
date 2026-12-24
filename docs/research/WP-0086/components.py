"""Choose the two decode changes independently. A never replaces the decode function."""
from contextlib import contextmanager
from types import FunctionType
import inspect
from audit import require
import reuse


@contextmanager
def activate(ds, watch, arm, path, original, start, length, binding):
    stock, scores, select, attend = original
    cached = arm in ("B","R")
    ordered = arm in ("B","E")
    require(arm in ("W","A","R","E","B") and (path is not None)==ordered and
            not binding and stock.__globals__ is vars(ds), "component entry")
    if ordered:
        # Verify the actual private chain, including the omission in the threshold bytecode.
        private = inspect.unwrap(path.select).__globals__["_entmax15"]
        fwd = private.__globals__["_Entmax15"].forward
        require(private is path.weight and path.skip and
                fwd.__globals__["_entmax_threshold_and_support"] is path.threshold and
                "sort" not in path.threshold.__code__.co_names, "ordered selector")
    with reuse.install(ds,watch,cached,original,start,length) as request:
        require(cached==(request is not None), "score path")
        # The older combined wrapper couples both changes. E needs private globals
        # but must use the original scores and must never instantiate a cache.
        if arm=="E":
            require(stock.__closure__ is None and stock.__defaults__ is None, "decode shape")
            ds._dash_decode_forward = FunctionType(stock.__code__,dict(vars(ds)),stock.__name__)
        try:
            forward = ds._dash_decode_forward
            env = forward.__globals__
            if ordered:
                require(env is not vars(ds) and env["_infer_route_select"] is select,"private globals")
                env["_infer_route_select"] = path.select

            def observe():
                scorer = env["_block_scores_infer"]
                saved = scorer is not scores
                skipped = env["_infer_route_select"] is not select
                require(ds._dash_decode_forward is forward and forward.__code__ is stock.__code__ and
                        ds._infer_route_select is select and ds._block_scores_infer is scores and
                        ds._decode_attend is attend and (saved,skipped)==(cached,ordered)
                        and (not saved or inspect.unwrap(scorer)==request.score)
                        and (not skipped or env["_infer_route_select"] is path.select), "arm binding")
                binding.append({(False,False):"A",(True,False):"R",(False,True):"E",(True,True):"B"}[
                               saved,skipped])
            observe()
            yield request
            observe()
        finally:
            if arm=="E":
                ds._dash_decode_forward = stock
