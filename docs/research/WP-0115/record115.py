"""Keep returned records even if their content or call counts fail admission."""
from rules115 import evaluate, need, reference_path


def retain(directory,row,out,tap,inputs):
    from raw113 import source
    from audit import publish, encode

    case = f"w{row[0]:02}"
    try:
        out["parsed"] = source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"] = None
    h = publish(directory/f"output-{case}.json",out)
    trace = tap.snapshot()
    obs = publish(directory/f"scores-{case}.json",trace)
    # Both records are durable before any of the following acceptance gates.
    if row[0]==2:
        need(encode(out)==reference_path(row).read_bytes(),"control differs from Stock")
    source.validate(out,case,inputs)
    tap.verify(out["count"])
    return h,obs,evaluate(row,out["token_ids"],trace)
