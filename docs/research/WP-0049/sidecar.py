"""Packet-owned FP32 low-rank output-head sidecar and the single fixed supervised recipe.

Fitted scores:  s(h) = float(W h) + (alpha/r) * B (A float(h)),  h = N(x^L) the native post-norm feature,
W the frozen bf16 native lm_head, A in R^{r x d}, B in R^{V x r}, both FP32. B = 0 at theta0, so the
fitted head returns float(W h) + 0 and the greedy winner is unchanged. Only (A, B) are trainable; the
backbone, vision encoder and W are frozen and the features are detached, so autograd through
s(h) gives the exact gradient of the teacher-forced loss with respect to (A, B).
"""
import math

RECIPE = {
    "schema": "wp49-recipe/1",
    "parameterisation": "lm_head low-rank FP32 sidecar on detached native post-norm features",
    "rank": 16, "alpha": 16.0, "init_seed": 49, "A_init": "normal(0, 1/d) from torch.Generator(cpu).manual_seed(49)",
    "B_init": "zeros",
    "objective": "L = sum_f (1/F) mean_{D in f} [sum_t lam_t CE_t / sum_t lam_t]; lam=4 field value, 0 box coordinate, 1 other incl. EOS",
    "batch": "full batch: all training documents every update (deterministic, no sampling)",
    "optimizer": "AdamW betas (0.9, 0.999) eps 1e-8 weight_decay 0.0 foreach False",
    "lr": 5e-3, "lr_min_ratio": 0.1, "warmup_updates": 2, "updates": 16, "clip_norm": 1.0,
    "schedule": "eta_k = lr*k/warmup for k<=warmup; else lr_min + (lr-lr_min)*(1+cos(pi*(k-warmup)/(updates-warmup)))/2",
    "checkpoint_grid": [8, 16],
    "selector": "max validation equal-family exact-field rate, stock arm, free running; ties -> earliest; loss reported beside",
    "token_chunk": 256,
}


def lr_at(k, r=RECIPE):
    lr, w, n = r["lr"], r["warmup_updates"], r["updates"]
    if k <= w:
        return lr * k / w
    lo = lr * r["lr_min_ratio"]
    return lo + (lr - lo) * (1 + math.cos(math.pi * (k - w) / (n - w))) / 2


def build(torch):
    nn = torch.nn

    class HeadSidecar(nn.Module):
        """Drop-in replacement for model.lm_head. Returns FP32 scores; the native loop's .float() is a no-op.
        With A is None it is a pure probe whose scores equal float(W h)."""

        def __init__(self, base, A=None, B=None, alpha=RECIPE["alpha"], capture=False):
            super().__init__()
            self.base = base
            self.A = None if A is None else nn.Parameter(A)
            self.B = None if B is None else nn.Parameter(B)
            self.scale = None if A is None else alpha / A.shape[0]
            self.capture = capture
            self.last = None

        @property
        def weight(self):
            return self.base.weight

        def delta(self, h):
            return (h.float() @ self.A.t()) @ self.B.t() * self.scale

        def forward(self, h):
            out = self.base(h).float()
            if self.A is not None:
                out = out + self.delta(h)
            if self.capture:
                self.last = out
            return out

    return HeadSidecar


def init_params(torch, d, vocab, device, r=RECIPE):
    g = torch.Generator(device="cpu").manual_seed(r["init_seed"])
    A = torch.randn(r["rank"], d, generator=g, dtype=torch.float32) / math.sqrt(d)
    B = torch.zeros(vocab, r["rank"], dtype=torch.float32)
    return A.to(device), B.to(device)


def tensor_sha(torch, t):
    import hashlib
    return hashlib.sha256(t.detach().to("cpu").contiguous().reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()


def save(torch, path, A, B, meta):
    from safetensors.torch import save_file
    from common import sha256_file
    save_file({"A": A.detach().to("cpu").contiguous(), "B": B.detach().to("cpu").contiguous()}, str(path),
              metadata={k: str(v) for k, v in meta.items()})
    return sha256_file(path)


def load(torch, path, expected_sha, device):
    from safetensors.torch import load_file
    from common import sha256_file
    got = sha256_file(path)
    if got != expected_sha:
        raise RuntimeError(f"sidecar checksum {got} != {expected_sha}")
    t = load_file(str(path))
    return t["A"].to(device), t["B"].to(device)


def doc_loss(torch, head, h, y, w, chunk=RECIPE["token_chunk"]):
    """Weighted mean CE of one document under head (a HeadSidecar). h [T,d] bf16, y [T] long, w [T] fp32."""
    F = torch.nn.functional
    total = h.new_zeros((), dtype=torch.float32)
    for s in range(0, h.shape[0], chunk):
        logits = head(h[s:s + chunk])
        ce = F.cross_entropy(logits, y[s:s + chunk], reduction="none")
        total = total + (ce * w[s:s + chunk]).sum()
    return total / w.sum()


def fit(torch, base, docs, device, on_checkpoint, r=RECIPE, log=None):
    """docs: list of {family, h, y, w} already on device. Returns per-update receipts.
    on_checkpoint(k, A, B) is called at the checkpoint grid."""
    Head = build(torch)
    A0, B0 = init_params(torch, base.weight.shape[1], base.weight.shape[0], device, r)
    head = Head(base, A0.clone(), B0.clone(), r["alpha"])
    params = [head.A, head.B]
    opt = torch.optim.AdamW(params, lr=r["lr"], betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0, foreach=False)
    fams = {}
    for d in docs:
        fams.setdefault(d["family"], []).append(d)
    receipts = {"A0_sha256": tensor_sha(torch, A0), "B0_sha256": tensor_sha(torch, B0), "families": sorted(fams),
                "documents": len(docs), "updates": []}
    for k in range(1, r["updates"] + 1):
        for g in opt.param_groups:
            g["lr"] = lr_at(k, r)
        opt.zero_grad(set_to_none=True)
        loss_value = 0.0
        for fam, items in sorted(fams.items()):
            for d in items:
                part = doc_loss(torch, head, d["h"], d["y"], d["w"]) * (1.0 / len(fams)) / len(items)
                part.backward()
                loss_value += float(part.detach())
        gA = float(head.A.grad.norm()) if head.A.grad is not None else 0.0
        gB = float(head.B.grad.norm()) if head.B.grad is not None else 0.0
        total = float(torch.nn.utils.clip_grad_norm_(params, r["clip_norm"]))
        if not math.isfinite(total) or (k == 1 and not gB > 0.0):
            raise RuntimeError(f"invalid gradient at update {k}: |gA|={gA} |gB|={gB} total={total}")
        opt.step()
        rec = {"k": k, "lr": lr_at(k, r), "loss_before_step": loss_value, "grad_norm_A": gA, "grad_norm_B": gB,
               "grad_norm_total_preclip": total, "A_norm": float(head.A.detach().norm()),
               "B_norm": float(head.B.detach().norm()),
               "A_change_norm": float((head.A.detach() - A0).norm()), "B_change_norm": float(head.B.detach().norm())}
        receipts["updates"].append(rec)
        if log:
            log(rec)
        if k in r["checkpoint_grid"]:
            on_checkpoint(k, head.A.detach().clone(), head.B.detach().clone())
    st = opt.state
    receipts["adam_state"] = [{"step": float(st[p]["step"]) if "step" in st[p] else None,
                               "exp_avg_norm": float(st[p]["exp_avg"].norm()),
                               "exp_avg_sq_norm": float(st[p]["exp_avg_sq"].norm())} for p in params]
    return receipts
