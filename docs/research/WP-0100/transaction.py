"""One transactional two-position step, surrounded by the pinned singleton generator."""
from contextlib import contextmanager
from copy import copy
import hashlib
from types import SimpleNamespace


def check(ok, what):
    if not ok:
        raise RuntimeError(what)


def fork_cache(left):
    # Transformers DynamicCache appends out of place with cat. Dictionaries and lists
    # are mutable. Duplicate their structure, sharing only immutable tensor storage.
    right = copy(left)
    right.key_cache = left.key_cache.copy()
    right.value_cache = left.value_cache.copy()
    right._dash_idx_k = left._dash_idx_k.copy()
    right._uocr_pg = left._uocr_pg.copy()
    right._page_rope_state = {i: v.copy() for i, v in left._page_rope_state.items()}
    return right


def seed_layer(left, right, i):
    right.key_cache[i] = left.key_cache[i]
    right.value_cache[i] = left.value_cache[i]
    right._dash_idx_k[i] = left._dash_idx_k[i]
    right._page_rope_state[i] = left._page_rope_state[i].copy()


def set_inputs(att, ids, allowed):
    att._sparse_source_input_ids = ids
    att._main_rope_pos_2d = None
    att._dash_dec_allow = allowed
    att._sparse_block_indices_cache = None


def one(x, j):
    import torch
    return x[:, j:j+1].clone(memory_format=torch.contiguous_format)


def dual(body, left, token, pos, draft, allow, request, observe):
    """Normalize the two positions together. Keep attention, experts and vocabulary
    projection at width one. Do not use the checkpoint's width-two prefill path.
    """
    import torch

    depth = len(body.layers)
    check(depth == 12 and left.get_seq_length() == pos.item(), "pair entry")
    other = torch.full_like(token, draft)
    pair = body.get_input_embeddings()(torch.cat((token, other), dim=1))
    mask = allow(body.layers[0].self_attn.indexer, token, left)
    second = copy(request)
    second.calls += depth
    second.engines, second.refresh = [], []
    right = None
    for i, layer in enumerate(body.layers):
        att = layer.self_attn
        norm = layer.input_layernorm(pair)
        outputs = []
        for j in (0, 1):
            if j:
                # Layer zero now has length p+1. Only then derive the second mask.
                if i == 0:
                    right = fork_cache(left)
                    mask2 = allow(att.indexer, other, right)
                else:
                    seed_layer(left, right, i)
                second.engines.append(copy(request.engines[i]))
                second.refresh.append(request.refresh[i].copy())
            branch = right if j else left
            set_inputs(att, other if j else token, mask2 if j else mask)
            observe(j, second if j else request)
            result = att(hidden_states=one(norm, j), attention_mask=None,
                         position_ids=pos+1 if j else pos, past_key_value=branch,
                         output_attentions=False, use_cache=True)
            check(result[2] is branch and branch.get_seq_length(i) == int(pos.item()) + 1 + j,
                  "attention append")
            outputs.append(result[0])
        pair = pair + torch.cat(outputs, dim=1)
        norm = layer.post_attention_layernorm(pair)
        pair = pair + torch.cat([layer.mlp(one(norm, j)) for j in (0, 1)], dim=1)
    out = body.norm(pair)
    check(second.calls == request.calls + depth, "paired summaries")
    return (one(out, 0), left, request, token, mask), (one(out, 1), right, second, other, mask2)


def install_boundary(body, boundary):
    hidden, cache, _, token, mask = boundary
    for layer in body.layers:
        set_inputs(layer.self_attn, token, mask)
    return SimpleNamespace(last_hidden_state=hidden, past_key_values=cache)


@contextmanager
def replace(obj, name, fn):
    space = obj if isinstance(obj, dict) else vars(obj)
    had = name in space
    before = space.get(name)
    space[name] = fn
    try:
        yield
        check(space.get(name) is fn, "replacement changed")
    finally:
        if had:
            space[name] = before
        else:
            del space[name]


def stamp(*values):
    """Hash shape, type and logical bytes. Do not log vectors or tensors."""
    import torch
    h = hashlib.sha256()
    for x in values:
        if torch.is_tensor(x):
            raw = x.detach().reshape(-1).clone(memory_format=torch.contiguous_format).view(torch.uint8).cpu().numpy().tobytes()
            h.update(str((str(x.dtype), tuple(x.shape), len(raw))).encode())
            h.update(raw)
        else:
            check(type(x) in (int, bool, type(None)), "unobserved type")
            h.update(repr(x).encode())
        h.update(b"\x00")
    return h.hexdigest()


SAMPLE = (68, 69, 70, 71, 72, 141, 142, 143, 209, 210)


def snapshot(cache, request, ids, mask, hidden):
    length = cache.get_seq_length()
    check(length == cache._seen_tokens and len(cache.key_cache) == len(cache.value_cache) ==
          len(cache._dash_idx_k) == len(cache._page_rope_state) == 12, "boundary depth")
    pg = cache._uocr_pg
    layers = []
    for i, engine in enumerate(request.engines):
        k, v, index = cache.key_cache[i], cache.value_cache[i], cache._dash_idx_k[i]
        coord = cache._page_rope_state[i]
        check(k.shape[2] == v.shape[2] == index.shape[1] == length, "split history")
        layers.append(dict(kv=stamp(k, v), router=stamp(index),
                           page=int(coord["page"].item()), token=int(coord["tok"].item()),
                           rotary=stamp(coord["page"], coord["tok"], coord["pf_cnt"], coord["n_pg"]),
                           summary=stamp(*engine.table), builds=engine.builds,
                           refreshed=request.refresh[i][-1]))
    check(len(layers) == 12 and request.calls == 12*(length-827), "snapshot step")
    return dict(length=length, state=layers, layout=stamp(pg["bmin"], pg["bmax"], pg["pp"],
                pg["mcum"], ids, mask), markers=int(pg["mcum"].item()),
                blocks=mask.nonzero()[:, 1].tolist(), hidden=stamp(hidden))


def first_difference(a, b, path=""):
    if type(a) is not type(b):
        return path
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return path + "/fields"
        keys = sorted(a)
    elif isinstance(a, list):
        if len(a) != len(b):
            return path + "/length"
        keys = range(len(a))
    else:
        return None if a == b else path
    for key in keys:
        miss = first_difference(a[key], b[key], path+"/"+str(key))
        if miss is not None:
            return miss
    return None
