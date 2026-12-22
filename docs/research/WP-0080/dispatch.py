"""Private single-token expert schedule. No modification to checkpoint files."""
from contextlib import contextmanager
import inspect
from types import MethodType

from audit import require
import bench


def selected(ids):
    order = sorted(ids)
    require(len(order) == 6 and 0 <= order[0] and order[-1] < 64
            and len(set(order)) == 6, "invalid expert IDs")
    return order


def six(self, x, topk_ids, topk_weight):
    """B alone. Same no_grad decorator as native inference at installation."""
    torch = bench.torch
    idxs = topk_ids.view(-1).argsort()
    sorted_tokens = x[idxs // topk_ids.shape[1]]
    order = selected(topk_ids.cpu().numpy()[0].tolist())
    outputs = []
    for rank, expert_id in enumerate(order):
        expert = self.experts[expert_id]
        outputs.append(expert(sorted_tokens[rank:rank+1]))
    outs = torch.cat(outputs, dim=0)
    new_x = torch.empty_like(outs)
    new_x[idxs] = outs
    final_out = (
        new_x.view(*topk_ids.shape, -1)
        .type(topk_weight.dtype)
        .mul_(topk_weight.unsqueeze(dim=-1))
        .sum(dim=1)
        .type(new_x.dtype)
    )
    return final_out


def candidates(layers, device):
    """Reject unsupported configurations before the first comparison."""
    torch = bench.torch
    require(len(layers) == 12, "layer count")
    modules = tuple(layer.mlp for layer in layers[1:])
    require(not hasattr(layers[0].mlp, "moe_infer") and len(set(modules)) == 11,
            "dense first layer")
    cls = type(modules[0])
    body = inspect.unwrap(cls.moe_infer)
    require(body.__qualname__ == "DeepseekV2MoE.moe_infer" and
            body.__globals__["torch"] is torch and body.__code__.co_firstlineno == 750,
            "native dispatch")
    for module in modules:
        require(type(module) is cls and module.ep_size == 1 and module.ep_rank == 0
                and module.experts_per_rank == len(module.experts) == 64
                and module.gate.topk_method == "greedy" and module.gate.top_k == 6
                and module.gate.scoring_func == "softmax" and not module.training
                and not module.gate.training and module.gate.weight.device == device
                and module.gate.weight.shape == (64, 1280)
                and module.shared_experts is not None and "moe_infer" not in vars(module),
                "expert configuration")
    return modules


@contextmanager
def schedule(modules, arm, device, probe=None, *, prompt=279, steps=222):
    """One native prefill. Never substitute a fallback for a tested visit."""
    require(arm in ("A", "B") and len(modules) == 11, "arm")
    torch = bench.torch
    native = type(modules[0]).moe_infer
    compact = torch.no_grad()(six)
    chosen = native if arm == "A" else compact
    count = 0

    def route(self, x, topk_ids, topk_weight):
        nonlocal count
        step, layer = divmod(count, 11)
        rows = 1 if step else prompt
        require(step <= steps and self is modules[layer] and not self.training
                and self.ep_size == 1 and self.ep_rank == 0
                and x.shape == (rows, 1280) and x.dtype == torch.bfloat16
                and topk_ids.shape == topk_weight.shape == (rows, 6)
                and topk_ids.dtype == torch.int64 and topk_weight.dtype == torch.float32
                and topk_ids.device == topk_weight.device == x.device == device, "MoE scope")
        count += 1
        if not step:
            return native(self, x, topk_ids, topk_weight)
        if probe is None:
            return chosen(self, x, topk_ids, topk_weight)
        with probe.capture(self, step-1, layer):
            return chosen(self, x, topk_ids, topk_weight)

    installed = []
    receipt = {}
    try:
        for module in modules:
            require("moe_infer" not in vars(module) and module.moe_infer.__func__ is native,
                    "dirty dispatch entry")
            module.moe_infer = MethodType(route, module)
            installed.append(module)
        yield receipt
        require(count == (steps+1)*11 and
                all(m.moe_infer.__func__ is route for m in modules), "dispatch coverage")
        receipt.update(arm=arm, prefill=11, visits=count-11)
    finally:
        for module in installed:
            del module.moe_infer
        require(all("moe_infer" not in vars(m) and m.moe_infer.__func__ is native
                    for m in installed), "dispatch restoration")
        receipt["restored"] = True
