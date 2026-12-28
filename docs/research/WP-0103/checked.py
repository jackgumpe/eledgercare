"""Position reuse for the pair only. All device arithmetic stays in the original order."""
from copy import copy
from transaction import check, fork_cache, seed_layer, one, set_inputs


def capture(samples, pos):
    # Independent copies. A reference to pos would lose a transient change.
    samples.append(pos.detach().clone())


def checked_dual(body, left, token, pos, draft, allow, request, observe, p, records):
    """Normalize the two positions together. Keep attention, experts and vocabulary
    projection at width one. Do not use the checkpoint's width-two prefill path.
    """
    import torch

    depth = len(body.layers)
    samples = [] if records is not None else None
    if samples is not None:
        capture(samples, pos)
    check(depth == 12 and left.get_seq_length() == p, "pair entry")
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
            if samples is not None:
                capture(samples, pos)
            check(result[2] is branch and branch.get_seq_length(i) == p + 1 + j,
                  "attention append")
            outputs.append(result[0])
        pair = pair + torch.cat(outputs, dim=1)
        norm = layer.post_attention_layernorm(pair)
        pair = pair + torch.cat([layer.mlp(one(norm, j)) for j in (0, 1)], dim=1)
    out = body.norm(pair)
    check(second.calls == request.calls + depth, "paired summaries")
    if samples is not None:
        values = torch.stack(samples).reshape(-1).tolist()
        check(values == [p]*25, "position changed inside pair")
        records.append(values)
    return (one(out, 0), left, request, token, mask), (one(out, 1), right, second, other, mask2)
