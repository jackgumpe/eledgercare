"""CPU tests. No weights, real request or device access."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design import SCHEDULE
from judgment import judge, positions
from transaction import SAMPLE, check, dual, first_difference, fork_cache, replace, seed_layer


def controls():
    left = NS(key_cache=[1], value_cache=[2], _uocr_pg={"mcum":4},
              _page_rope_state={0:{"page":1}}, _dash_idx_k={0:3})
    right = fork_cache(left)
    right._uocr_pg["mcum"] += 1
    right._page_rope_state[0]["page"] = 2
    right.key_cache[0], right.value_cache[0], right._dash_idx_k[0] = 7, 8, 9
    check(left._uocr_pg == {"mcum":4} and left._page_rope_state[0]["page"] == 1, "mutable alias")
    seed_layer(left, right, 0)
    check((right.key_cache, right.value_cache, right._dash_idx_k) == ([1], [2], {0:3}), "seed")
    try:
        with replace(left, "forward", 4), replace(left._uocr_pg, "mcum", -1):
            raise LookupError()
    except LookupError:
        check(not hasattr(left, "forward") and left._uocr_pg["mcum"] == 4, "failure cleanup")
    check(first_difference([{"value": 0}], [{"value": 1}]) == "/0/value", "sensitivity")
    source = HERE.parent/"WP-0092/evidence/output-25.json"
    from hashlib import sha256
    check(sha256(source.read_bytes()).hexdigest() ==
          "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf", "w09")
    ref = json.loads(source.read_bytes())
    ids = ref["token_ids"]
    for name, t, draft in SCHEDULE:
        action = [] if not t else (["first-stop"] if t == 210 else
                                   ["accepted"] if ids[t] == draft else ["discarded"])
        work = positions(t, action)
        n = 211 if name in ("miss-marker", "first-stop") else 210
        for i in range(12):
            got = [pos for layer, pos in work if layer == i]
            want = list(range(827,1037))
            if n == 211:
                want.insert(t, 827+t)
            check(got == want, "physical key positions")
    check(len(SCHEDULE) == 9 and set(SAMPLE) == {68,69,70,71,72,141,142,143,209,210}, "design")
    print("w09, nine schedules, 108 layer histories, alias separation and exception cleanup passed")


def tensor_test():
    import torch
    from transformers.cache_utils import DynamicCache
    from transaction import stamp
    torch.set_num_threads(1)
    check(not torch.cuda.is_initialized(), "device")
    table = torch.arange(100, dtype=torch.float32).reshape(10, 10)

    def allow(index, ids, cache):
        cache._uocr_pg["mcum"] += int(ids.item() == 9)
        return cache.get_seq_length()+1

    class Attention:
        indexer = None

        def __init__(self, i):
            self.i = i

        def __call__(self, hidden_states, past_key_value, position_ids, **kw):
            cache, i = past_key_value, self.i
            pos = int(position_ids.item())
            check(cache.get_seq_length(i) == pos == self._dash_dec_allow-1, "mask width")
            key = hidden_states.reshape(1, 1, 1, 10)
            cache.update(key, key+1, i)
            cache._dash_idx_k[i] = torch.cat((cache._dash_idx_k[i], hidden_states), dim=1)
            cache._page_rope_state[i]["page"] += int(self._sparse_source_input_ids.item() == 9)
            active = selected[0]
            check(active.calls == (pos-2)*12+i, "summary order")
            active.calls += 1
            active.engines[i].table = pos
            active.refresh[i].append(pos)
            return (hidden_states/2, None, cache, None)

    def norm(x):
        return x/4
    body = NS(layers=[NS(self_attn=Attention(i), input_layernorm=norm,
                          post_attention_layernorm=norm, mlp=norm) for i in range(12)],
              get_input_embeddings=lambda: lambda ids: table[ids], norm=norm)
    selected = [None]
    def visit(j, req):
        selected[0] = req
    digests = []
    for draft in [3,9]:
        left = DynamicCache()
        left._uocr_pg = {"mcum":4}
        left._dash_idx_k, left._page_rope_state = {}, {}
        for i in range(12):
            x = torch.zeros(1,1,2,10)
            left.update(x,x,i)
            left._dash_idx_k[i] = x[:,0]
            left._page_rope_state[i] = {"page":1}
        req = NS(calls=0, engines=[NS(table=None) for _ in range(12)], refresh=[[] for _ in range(12)])
        a, b = dual(body, left, torch.tensor([[2]]), torch.tensor([[2]]), draft, allow, req, visit)
        for j,(h,c,r,token,mask) in enumerate((a,b)):
            serial = table[2 if j == 0 else draft]
            for i in range(12):
                after = serial + norm(serial)/2
                serial = after + norm(norm(after))
                check(c.get_seq_length(i) == c._dash_idx_k[i].shape[1] == 3+j, "length")
                check(c._page_rope_state[i]["page"] == 1+int(j and draft == 9), "page")
                check(r.refresh[i] == [2,3][:j+1] and r.engines[i].table == 2+j, "summary")
            check(torch.equal(norm(serial), h.reshape(10)), "arithmetic")
        digests.append(stamp(a[0], *a[1].key_cache, *a[1].value_cache, *a[1]._dash_idx_k.values()))
    check(digests[0] == digests[1] and not torch.cuda.is_initialized(), "causal independence")
    print("CPU DynamicCache, two drafts, both boundaries, 12 layers and retained tensors passed")


if __name__ == "__main__":
    controls()
    if sys.argv[1:] == ["--cpu"]:
        tensor_test()
