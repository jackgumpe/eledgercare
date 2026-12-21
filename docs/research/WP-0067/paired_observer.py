"""Read-only native witnesses. All tensor reads by the observer follow the call."""
import inspect
import json
import os
from pathlib import Path
import sys

from prepare import require, sha, verify_runtime
from local_ocr import observer


def module_check(model_dir):
    return verify_runtime.verify_loaded_module_cache(Path(os.environ["HF_MODULES_CACHE"]), model_dir,
                                                     sys.modules)


def weights(model, model_dir):
    import torch
    from safetensors import safe_open

    index = json.loads((model_dir / "model.safetensors.index.json").read_bytes())["weight_map"]
    actual = dict(model.named_parameters())
    require(not any(m.training for m in model.modules()), "training mode")
    require(all(v.device == torch.device("cuda:0") and v.dtype == torch.bfloat16
                for v in actual.values()), "device or precision")
    require(set(index) - {"model.vision_model.embeddings.position_ids"} == set(actual), "parameter names")
    names = {f"model.layers.{i}.self_attn.dash_router.{leaf}" for i in range(12)
             for leaf in ("head_cls", "q_proj.weight", "q_norm.weight", "k_proj.weight", "k_norm.weight")}
    for group in (index, actual):
        require({k for k in group if ".dash_router." in k} == names, "router keys")
    digests = {}
    for shard in sorted(set(index.values())):
        with safe_open(model_dir / shard, framework="pt", device="cpu") as reader:
            for name in sorted(k for k in names if index[k] == shard):
                ref = reader.get_tensor(name)
                got = actual[name].detach().cpu().contiguous()
                require(got.dtype == ref.dtype and torch.equal(got.view(torch.uint8), ref.view(torch.uint8)),
                        "router weight " + name)
                digests[name] = sha(got.view(torch.uint8).numpy().tobytes())
    return dict(parameters=len(actual), state_entries=len(index), routers=digests)


class Witness(observer.InferenceMonitor):
    def __init__(self, model):
        prefix = type(model).__module__.rsplit(".", 1)[0] + "."
        targets = observer.resolve_monitoring_targets(sys.modules, prefix=prefix)
        uocr = sys.modules[prefix + "modeling_unlimitedocr"]
        ds = sys.modules[prefix + "modeling_deepseekv2"]
        self.layers = [layer.self_attn for layer in model.model.layers]
        require([layer.layer_idx for layer in self.layers] == list(range(12)), "layer IDs")
        self.router = {id(layer.dash_router): layer.layer_idx for layer in self.layers}
        att = self.layers[0]
        for fn in (uocr._uocr_no_repeat_ngram, uocr._uocr_page_count_guard, uocr._uocr_dash_decode_allow,
                   ds._dash_decode_forward, ds._block_scores_infer, ds._decode_attend, ds._dash_indexer_rope,
                   att._main_rope_coords, att.indexer._page_rope_bail):
            code = inspect.unwrap(fn).__code__
            targets[code] = observer.TargetSpec(fn.__module__, fn.__qualname__, code.co_name)
        super().__init__(targets)
        self.num = dict(ngram=0, page=0, layout=0, bail=0, returned=0, triton_ok=0)
        self.counts = {k: [0]*12 for k in ("decode", "coords", "indexer", "scores", "attend")}
        self.config = [None]*12
        self.prefill = []
        self.decoding = []
        self.layout = None
        self.prompt_ids = []
        self.eos = None
        self.initialize_pairing()

    def initialize_pairing(self):
        self.active = None
        self.pending = None

    def _on_start(self, code, offset):
        super()._on_start(code, offset)
        role = self.targets[code].role
        loc = sys._getframe(1).f_locals
        if role == "_uocr_no_repeat_ngram":
            self.num["ngram"] += 1
        elif role == "_uocr_page_count_guard":
            self.num["page"] += 1
            self.eos = loc["eos_id"]
        elif role == "_page_rope_bail":
            self.num["bail"] += 1
        elif role == "_dash_decode_forward":
            i = loc["self"].layer_idx
            require(self.active is None and self.pending is None, "nested decode")
            self.active = i
            self.counts["decode"][i] += 1
        elif role == "_dash_indexer_rope":
            i = loc["self"].layer_idx
            idx = loc["idx"]
            if (loc["coords"] is not None and idx.rotary_emb_2d is not None
                    and loc["router"].index_dim == idx.head_dim == 128):
                self.counts["indexer"][i] += 1
        elif role == "_block_scores_infer":
            r = loc["router"]
            i = self.router[id(r)]
            cfg = dict(r._infer_params, stage=r.stage0, block=r.block_size, local=r.local_window,
                       image=r.image_only, index_dim=r.index_dim)
            if self.config[i] is None:
                self.config[i] = cfg
            require(cfg == self.config[i], "router settings changed")
            self.counts["scores"][i] += 1
            length = loc["idx_k"].shape[1]
            require(loc["nblk"] == (length + 31)//32, "index width")
            if loc["idx_q"].shape[1] > 1:
                self.prefill.append((i, length, loc["q_pos"]))
            else:
                # torch.no_grad inserts a wrapper. Join callee arguments by layer and invocation.
                require(self.active == i and self.pending is None, "unpaired score")
                self.pending = (i, length, loc["q_pos"])
        elif role == "_decode_attend":
            require(self.pending is not None, "attention without score")
            i, length, query = self.pending
            require(self.active == i and loc["k_all"].shape[2] == length and loc["q_pos"] is query,
                    "attention position or key count")
            self.decoding.append(self.pending)
            self.pending = None
            self.counts["attend"][i] += 1

    def _on_return(self, code, offset, retval):
        super()._on_return(code, offset, retval)
        spec = self.targets[code]
        if spec.role == "_dash_decode_forward":
            i = sys._getframe(1).f_locals["self"].layer_idx
            require(self.active == i and self.pending is None and
                    self.counts["decode"][i] == self.counts["attend"][i], "incomplete decode")
            self.active = None
        elif spec.role == "triton_attempt" and retval is not None:
            self.num["triton_ok"] += 1
        elif spec.capture == "native_result":
            self.num["returned"] += 1
            self.prompt_ids = list(retval["prompt_token_ids"])
        elif spec.role == "_main_rope_coords" and retval is not None:
            self.counts["coords"][sys._getframe(1).f_locals["self"].layer_idx] += 1
        elif spec.role == "_uocr_dash_decode_allow":
            self.num["layout"] += 1
            loc = sys._getframe(1).f_locals
            if loc["input_ids"].shape[1] > 1:
                # Decode replaces mcum with a new tensor. Keep only the initial references.
                self.layout = dict(loc["cache"]._uocr_pg)

    def finish(self):
        import torch
        require(self.active is None and self.pending is None, "unfinished decode")
        p = len(self.prompt_ids)
        pre = [v.reshape(-1).tolist() == list(range(p)) and length == p
               for _, length, v in self.prefill]
        positions = torch.stack([v.reshape(()) for _, _, v in self.decoding]).tolist() if self.decoding else []
        valid = [i == j % 12 and pos == p + j//12 and pos == length - 1
                 for j, ((i, length, _), pos) in enumerate(zip(self.decoding, positions, strict=True))]
        layout = {k: v.tolist() for k, v in (self.layout or {}).items()}
        return dict(self.num, forwards=self.forward_progress, tripwire=self.tripwire_hits,
                    prompt_ids=self.prompt_ids, layers=self.counts, router=self.config,
                    prefill_ids=[i for i, _, _ in self.prefill], prefill_ok=all(pre), prefill_layout=layout,
                    decode_positions_checked=len(valid), decode_positions_ok=all(valid), eos=self.eos,
                    triton=self.triton_starts, triton_none=self.triton_none_returns,
                    handled=self.triton_handled_exceptions, dense=self.dense_starts)
