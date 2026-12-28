"""Repeat a causal proposal throughout the native generator. No saved targets enter this module."""
from contextlib import ExitStack
import inspect
from pathlib import Path
import sys

from design import PROMPT as START, MAX_STEPS, check, digest
sys.path.append(str(Path(__file__).resolve().parent.parent/"WP-0101"))
from proposal import propose
from time import monotonic_ns
sys.path.append(str(Path(__file__).resolve().parent.parent/"WP-0100"))
from transaction import dual, install_boundary, replace, snapshot, stamp


from checked import checked_dual


def run(model, request, ds, bank, generate, arm, sample, prompt):
    """Use the original prompt, generation loop, guards, vocabulary head and callbacks."""
    import torch
    from chronology import Clock
    body = model.model
    native = body.forward
    gen = inspect.unwrap(model._uocr_generate)
    env = gen.__globals__
    decode = ds._dash_decode_forward.__globals__
    repeat, page = env["_uocr_no_repeat_ngram"], env["_uocr_page_count_guard"]
    make_streamer = env["TextStreamer"]
    select = decode["_infer_route_select"]
    timer = Clock(dict(gen=gen.__code__, prepare=env["_uocr_build_inputs"].__code__))
    physical = [0]*12
    steps = []
    feeds, ends, prefills, rounds = [], [], [], []
    audit = bool(sample)
    check(arm in ("A", "P", "C"), "arm")
    position_checks = []
    first_put = []
    stages = {}
    verdicts = []
    hidden_rows = []
    pending = None
    trace = {}
    ctx = {}
    router_ids = request.index.copy()

    def stream(*args, **kwargs):
        obj = make_streamer(*args, **kwargs)
        put0, end0 = obj.put, obj.end

        def put(ids):
            if not feeds:
                first_put.append(monotonic_ns())
            feeds.extend(ids.tolist())
            return put0(ids)

        def end():
            ends.append(len(feeds))
            return end0()
        obj.put, obj.end = put, end
        return obj

    def project(router, h, pe):
        i = router_ids[id(router)]
        check(h.shape == (1, 1, 1280) and h.dtype == torch.bfloat16
              and len(pe) == 2 and all(x.shape == (1, 1, 128) for x in pe)
              and torch.cuda.current_stream() == bank.stream, "router layout")
        if not physical[i]:
            # WP-0091's slot 1 selects one private side stream. Fresh Study per request.
            bank.capture(i, router, (h, *pe), 1)
        physical[i] += 1
        query, key = bank.graphs[i].run(router, h, pe)
        ctx["i"] = i
        if ctx["sample"]:
            ctx["routes"][i] = dict(qk=stamp(query, key))
        return query, key

    def score(router, q, k, pos, width):
        i = router_ids[id(router)]
        check(i == ctx["i"], "router pairing")
        result = ctx["request"].score(router, q, k, pos, width)
        if ctx["sample"]:
            ctx["routes"][i].update(width=width, scores=stamp(result, pos))
        return result

    def route(scores, candidate, p):
        out = select(scores, candidate, p)
        if ctx["sample"]:
            ctx["routes"][ctx["i"]].update(selection=stamp(candidate, *out))
        return out

    def observe(j, active):
        ctx.update(sample=t+j in sample, request=active, routes=routing[j])

    def boundary(h, past, req, ids, mask, routes):
        check(all(set(row) == {"qk", "scores", "width", "selection"} for row in routes),
              "incomplete route")
        return dict(snapshot(past, req, ids, mask, h), routes=routes)

    def retain(out, ids, routes):
        if audit:
            hidden_rows.append(stamp(out.last_hidden_state))
        if t in sample:
            att = body.layers[0].self_attn
            check(all(layer.self_attn._dash_dec_allow is att._dash_dec_allow
                      and layer.self_attn._sparse_source_input_ids is ids
                      and layer.self_attn._sparse_block_indices_cache is None
                      for layer in body.layers), "retained inputs")
            trace[str(t)] = boundary(out.last_hidden_state, out.past_key_values, request, ids,
                                     att._dash_dec_allow, routes)
        return out

    t = -1
    routing = None

    def call(**kwargs):
        nonlocal pending, t, routing
        ids, past, pos = (kwargs[k] for k in ("input_ids", "past_key_values", "position_ids"))
        t += 1
        if t == 0:
            check(ids.shape == (1, START) and past.get_seq_length() == 0
                  and ids[0].tolist() == prompt, "prefill once")
            out = native(**kwargs)
            prefills.append(past.get_seq_length())
            return out
        check(1 <= t <= MAX_STEPS and ids.shape == (1,1) and pos.shape == (1,1)
              and (p := pos.item()) == past.get_seq_length() == START+t-1
              and len(feeds) == t and ids.item() == feeds[-1], "native position")
        if pending is not None:
            check(t == rounds[-1][0]+1, "late branch")
            if feeds[-1] == rounds[-1][3]:
                h, cache, accepted, token, mask = pending
                request.engines, request.refresh = accepted.engines, accepted.refresh
                request.calls = accepted.calls
                out = install_boundary(body, (h,cache,request,ids,mask))
                pending = None
                verdicts.append("hit")
                retain(out, ids, routing[1])
                if t in sample:
                    check(digest(trace[str(t)]) == stages[str(t)], "changed staged row")
                return out
            # A correction can start another attempt immediately.
            pending = None
            verdicts.append("miss")
        routing = [[{} for _ in range(12)] for _ in range(2)]
        proposal = propose(feeds, 1) if arm != "A" else [t,0,None,None]
        rounds.append(proposal)
        draft = proposal[-1]
        if draft is None:
            verdicts.append("single")
            observe(0, request)
            out = native(**kwargs)
        else:
            check(draft != 1 and proposal[0] == t, "invalid guess")
            if arm == "C":
                first, pending = checked_dual(body, past, ids, pos, draft, env["_uocr_dash_decode_allow"],
                                              request, observe, p, position_checks if audit else None)
            else:
                first, pending = dual(body, past, ids, pos, draft, env["_uocr_dash_decode_allow"],
                                      request, observe)
            if t+1 in sample:
                stages[str(t+1)] = digest(boundary(*pending, routing[1]))
            out = install_boundary(body, first)
        return retain(out, ids, routing[0])

    def pre(logits, history, *args):
        check(t == len(steps) == len(history) and history == feeds and not ends, "repeat guard order")
        steps.append(dict(raw=stamp(logits) if audit else None))
        return repeat(logits, history, *args)

    def post(logits, history, *args):
        check(len(steps) == len(history)+1 and len(steps[-1]) == 1, "page guard order")
        final = page(logits, history, *args)
        steps[-1].update(masked=stamp(final) if audit else None, guard=args[-1].copy())
        return final

    try:
        with ExitStack() as stack:
            for scope, name, wrapper in [
                (decode, "_router_qk", project), (decode, "_block_scores_infer", score),
                (decode, "_infer_route_select", route), (env, "TextStreamer", stream),
                (env, "_uocr_no_repeat_ngram", pre), (env, "_uocr_page_count_guard", post),
                (body, "forward", call)]:
                stack.enter_context(replace(scope, name, wrapper))
            with timer:
                raw, count, _, memory = generate()
        if pending is not None:
            check(t == rounds[-1][0] and timer.choices[-1][1] == 1, "unresolved speculative state")
            verdicts.append("first-stop")
            pending = None
        counts = [g.count for g in bank.graphs]
        check(physical == counts and len(set(counts)) == 1, "physical visits")
    finally:
        bank.dispose()
    choices = [r[1] for r in timer.choices]
    check([r[2] for r in timer.choices] == list(range(len(choices))) and
          len(choices) == len(steps) and choices == feeds+[1] and ends == [count] and
          count == len(feeds) == t and prefills == [START] and bank.empty(),
          "callback or terminal state")
    extra = verdicts.count("miss")+verdicts.count("first-stop")
    check(physical == [t+extra]*12 and request.calls == t*12 and len(rounds)==len(verdicts),
          "physical vs committed")
    import hashlib
    kept = dict(rows=trace, choices=choices, scores=steps, hidden=hidden_rows,
                text=hashlib.sha256(raw.encode()).hexdigest(), streamed=feeds,
                end=ends, prefill=prefills, refresh=request.refresh)
    check(len(first_put) == 1, "first callback")
    return dict(position_checks=position_checks, first_put=first_put[0], retained=kept, rounds=rounds, verdicts=verdicts, staged=stages, graph_calls=counts,
                peak=memory["cuda_max_reserved_bytes"])
