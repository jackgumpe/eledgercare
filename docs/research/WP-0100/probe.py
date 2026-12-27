"""Instrumentation and delayed publication for the frozen, single-request diagnostic."""
from contextlib import ExitStack
import inspect
from transaction import SAMPLE, check, dual, install_boundary, replace, snapshot, stamp

START = 827
N = 210


def run(model, request, ds, bank, generate, target, draft, reference):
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
    feeds, ends, prefills, passed = [], [], [], []
    staged = {}
    pending = None
    trace = {}
    ctx = {}
    router_ids = request.index.copy()

    def stream(*args, **kwargs):
        obj = make_streamer(*args, **kwargs)
        put0, end0 = obj.put, obj.end

        def put(ids):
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
        ctx.update(sample=t+j in SAMPLE or j == 1, request=active, routes=routing[j])

    def boundary(h, past, req, ids, mask, routes):
        check(all(set(row) == {"qk", "scores", "width", "selection"} for row in routes),
              "incomplete route")
        return dict(snapshot(past, req, ids, mask, h), routes=routes)

    t = -1
    routing = None

    def call(**kwargs):
        nonlocal pending, t, routing
        ids, past, pos = (kwargs[k] for k in ("input_ids", "past_key_values", "position_ids"))
        t += 1
        if t == 0:
            check(ids.shape == (1, START) and past.get_seq_length() == 0
                  and ids[0].tolist() == reference["witness"]["prompt_ids"], "prefill once")
            out = native(**kwargs)
            prefills.append(past.get_seq_length())
            return out
        check(1 <= t <= N and ids.shape == (1, 1) and pos.shape == (1, 1)
              and pos.item() == past.get_seq_length() == START+t-1
              and ids.item() == feeds[-1] and len(feeds) == t, "native next position")
        routing = [[{} for _ in range(12)] for j in range(2)]
        if pending is not None:
            check(t == target+1, "late branch")
            if ids.item() == draft:
                _, _, accepted, _, _ = pending
                request.engines, request.refresh = accepted.engines, accepted.refresh
                request.calls = accepted.calls
                out = install_boundary(body, pending)
                check(boundary(out.last_hidden_state, out.past_key_values, request, ids,
                               pending[4], staged["routes"]) == staged, "commit bytes")
                trace[t] = staged
                passed.append("accepted")
                pending = None
                return out
            passed.append("discarded")
            pending = None
        if t == target:
            a, pending = dual(body, past, ids, pos, draft, env["_uocr_dash_decode_allow"],
                              request, observe)
            staged.update(boundary(*pending, routing[1]))
            out = install_boundary(body, a)
        else:
            observe(0, request)
            out = native(**kwargs)
        if t in SAMPLE:
            att = body.layers[0].self_attn
            check(all(layer.self_attn._dash_dec_allow is att._dash_dec_allow
                      and layer.self_attn._sparse_source_input_ids is ids
                      and layer.self_attn._sparse_block_indices_cache is None
                      for layer in body.layers), "retained module inputs")
            trace[t] = boundary(out.last_hidden_state, out.past_key_values, request, ids,
                                att._dash_dec_allow, routing[0])
        return out

    def pre(logits, history, *args):
        check(t == len(steps) == len(history) and history == feeds and not ends, "repeat guard order")
        steps.append(dict(raw=stamp(logits)))
        return repeat(logits, history, *args)

    def post(logits, history, *args):
        check(len(steps) == len(history)+1 and len(steps[-1]) == 1, "page guard order")
        final = page(logits, history, *args)
        steps[-1].update(masked=stamp(final), guard=args[-1].copy())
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
            check(t == target and timer.choices[-1][1] == 1, "unresolved speculative state")
            passed.append("first-stop")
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
    check(physical == [t+int(passed in (["discarded"], ["first-stop"]))]*12 and
          request.calls == t*12, "physical vs committed")
    import hashlib
    retained = dict(rows={str(k): v for k, v in trace.items()}, choices=choices, scores=steps,
                    text=hashlib.sha256(raw.encode()).hexdigest(), streamed=feeds,
                    end=ends, prefill=prefills)
    return dict(retained=retained, staged=staged, action=passed, graph_calls=counts,
                peak=memory["cuda_max_reserved_bytes"])
