"""Final-block duplicate / output-fed repeat controller for the native Baidu decoder (Paper I, Def. 3).

The native decode step calls DeepseekV2DecoderLayer.forward for layer L-1 = 11 with the current token's
final-block input a_t. Under _INFER the layer's attention (_dash_decode_forward) writes exactly three
cache slots, each by *reassignment* (never in place):
    cache.key_cache[11], cache.value_cache[11]   <- torch.cat(old, new)      (DynamicCache.update)
    cache._dash_idx_k[11]                         <- torch.cat(old, new)      (router index keys)
    cache._page_rope_state[11]['page'|'tok']      <- torch.where(...)         (_main_rope_coords)
DynamicCache._seen_tokens advances only for layer 0. Holding references to the old objects is therefore
a complete zero-copy private snapshot cp(C^L_{<t}); restoring the references discards a branch's
writes. The MoE gate and experts hold no mutable state in eval. Everything the second call reads
(position_ids, _sparse_source_input_ids, _dash_dec_allow, router params) is set before the layer runs
and is unchanged between the calls.

Arms at a selected decode position (P1-P3 of Paper I):
  observe    Q=1: the stock call, recording its committed entry digests (stock observer, no change)
  duplicate  Q=2: call(a_t) on the snapshot; restore; call(a_t) again; commit branch b*=1
  repeat     Q=2: call(a_t) on the snapshot; restore; call(h0) with h0 the first call's block output;
             commit (token from N(h1), kappa1). Invalid second branch -> commit the stock tuple (rollback).
Unselected positions and prefill always take the single stock call.
"""
import hashlib
import re

SELECTORS = {
    "fixed-1-2": "decode calls with index k in {1, 2} (k = 0 consumes the first generated token)",
    "field-v1": ("decode call k is selected iff the decoded text of the last 32 committed generated tokens "
                 "contains a case-insensitive whole-word 'Reference' or 'Amount', and the text s after the last "
                 "such occurrence satisfies count('\\n') + count('</td>') <= 1 and len(s) <= 64"),
}
LABEL_RE = re.compile(r"\b(Reference|Amount)\b", re.I)


def select_fixed(k, history_text):
    return k in (1, 2)


def select_field(k, history_text):
    last = None
    for m in LABEL_RE.finditer(history_text):
        last = m
    if last is None:
        return False
    s = history_text[last.end():]
    return s.count("\n") + s.count("</td>") <= 1 and len(s) <= 64


SELECT = {"fixed-1-2": select_fixed, "field-v1": select_field}


class FinalBlockController:
    """Installs an instance-level forward on the final decoder layer. Never used by the pure stock arm."""

    def __init__(self, torch, model, decode, arm, selector, probe=None, norm=None):
        assert arm in ("observe", "duplicate", "repeat")
        self.torch, self.model, self.decode, self.arm = torch, model, decode, arm
        self.selector_name, self.selector = selector, SELECT[selector]
        self.layer = model.model.layers[-1]
        self.li = self.layer.self_attn.layer_idx
        # probe: the installed lm_head (a capturing HeadSidecar). The native guards edit its returned FP32
        # tensor in place before argmax, so at the next decode call probe.last holds the deciding scores.
        self.probe, self.norm = probe, norm
        self.reset()

    def reset(self):
        self.calls = 0                 # physical final-block calls (all positions, prefill included)
        self.decode_calls = 0
        self.history = []
        self.records = []
        self.rollbacks = 0
        self.prefills = 0
        self.pending = None

    def _deciding(self, chosen):
        """Attach post-guard deciding-score facts of the pending selected position."""
        rec, self.pending = self.pending, None
        if rec is None or self.probe is None or self.probe.last is None:
            return
        s = self.probe.last.reshape(-1)
        finite = self.torch.isfinite(s)
        top = self.torch.topk(s, 2)
        win = int(self.torch.argmax(s))
        margin = float(top.values[0] - top.values[1])
        rec["deciding"] = {"win": win, "chosen": chosen, "win_is_chosen": win == chosen,
                           "top1": float(top.values[0]), "margin": margin if margin != float("inf") else None,
                           "single_allowed": margin == float("inf"),
                           "n_finite": int(finite.sum()), "n_masked": int((~finite).sum())}

    def install(self):
        if "forward" in self.layer.__dict__:
            raise RuntimeError("final layer already wrapped")
        self._orig = self.layer.forward
        self._installed = self._forward          # keep the one bound-method object that is installed
        self.layer.forward = self._installed

    def remove(self):
        """Uninstall; afterwards the layer's forward is the class method again (verified)."""
        if self.layer.__dict__.get("forward") is self._installed:
            del self.layer.__dict__["forward"]
        if "forward" in self.layer.__dict__:
            raise RuntimeError("final layer wrapper not removed")

    # --- state snapshot ---------------------------------------------------------------------------
    def snapshot(self, cache):
        li = self.li
        rope = getattr(cache, "_page_rope_state", None)
        return {"k": cache.key_cache[li], "v": cache.value_cache[li],
                "idx": cache._dash_idx_k[li] if li in getattr(cache, "_dash_idx_k", {}) else None,
                "rope": dict(rope[li]) if rope and li in rope else None}

    def restore(self, cache, snap):
        li = self.li
        cache.key_cache[li], cache.value_cache[li] = snap["k"], snap["v"]
        if snap["idx"] is not None:
            cache._dash_idx_k[li] = snap["idx"]
        if snap["rope"] is not None:
            cache._page_rope_state[li].clear()
            cache._page_rope_state[li].update(snap["rope"])

    def _dig(self, t):
        return hashlib.sha256(t.detach().to("cpu").contiguous().view(self.torch.uint8).numpy().tobytes()).hexdigest()

    def entry(self, cache):
        """Digests of the newest committed layer-L entry (K/V/index slot) and controller rope state."""
        li = self.li
        rope = getattr(cache, "_page_rope_state", {}) or {}
        st = rope.get(li)
        return {"len": int(cache.key_cache[li].shape[-2]),
                "k": self._dig(cache.key_cache[li][..., -1:, :]), "v": self._dig(cache.value_cache[li][..., -1:, :]),
                "idx": self._dig(cache._dash_idx_k[li][:, -1:]) if li in getattr(cache, "_dash_idx_k", {}) else None,
                "rope": None if st is None else [int(st["tok"].reshape(-1)[0]), int(st["page"].reshape(-1)[0])]}

    def _raw(self, h):
        """Raw (pre-guard) winner and margin of a branch output, without disturbing probe.last."""
        if self.probe is None or self.norm is None:
            return None
        cap, self.probe.capture = self.probe.capture, False
        try:
            s = self.probe(self.norm(h))[0, -1].float()
        finally:
            self.probe.capture = cap
        top = self.torch.topk(s, 2)
        return {"win": int(top.indices[0]), "margin": float(top.values[0] - top.values[1])}

    def finish(self, token_ids, finish_reason):
        """Close the last pending selected position after the native loop returned."""
        if self.pending is not None:
            k = self.pending["k"]
            chosen = token_ids[k + 1] if k + 1 < len(token_ids) else (1 if finish_reason == "stop" else None)
            self._deciding(chosen)

    # --- the wrapped forward ------------------------------------------------------------------------
    def _forward(self, hidden_states, *args, **kwargs):
        cache = kwargs.get("past_key_value")
        if hidden_states.shape[1] != 1 or cache is None:
            self.prefills += 1
            self.history, self.decode_calls = [], 0
            self.calls += 1
            return self._orig(hidden_states, *args, **kwargs)
        k = self.decode_calls
        self.decode_calls += 1
        tok = int(self.layer.self_attn._sparse_source_input_ids[0, -1])
        if self.pending is not None:
            self._deciding(tok)
        self.history.append(tok)
        text = self.decode(self.history[-32:])
        if not self.selector(k, text):
            self.calls += 1
            return self._orig(hidden_states, *args, **kwargs)
        rec = {"k": k, "token_in": tok, "pos": int(kwargs["position_ids"].reshape(-1)[0])
               if kwargs.get("position_ids") is not None else None}
        if self.arm == "observe":
            self.calls += 1
            out = self._orig(hidden_states, *args, **kwargs)
            rec.update(committed=self.entry(cache), h=self._dig(out[0]), q=1)
            self.records.append(rec)
            self.pending = rec
            return out
        pre = self.snapshot(cache)
        pre_len = int(pre["k"].shape[-2])
        pre_tail = (self._dig(pre["k"][..., -1:, :]), self._dig(pre["v"][..., -1:, :]))
        self.calls += 1
        out0 = self._orig(hidden_states, *args, **kwargs)
        e0, post0 = self.entry(cache), self.snapshot(cache)
        self.restore(cache, pre)
        # Cache alias check: branch 0 wrote new storage and left the snapshot's bytes untouched.
        alias_ok = (post0["k"].data_ptr() != pre["k"].data_ptr() and post0["v"].data_ptr() != pre["v"].data_ptr()
                    and int(cache.key_cache[self.li].shape[-2]) == pre_len
                    and (self._dig(pre["k"][..., -1:, :]), self._dig(pre["v"][..., -1:, :])) == pre_tail)
        arg = hidden_states if self.arm == "duplicate" else out0[0]
        valid, err = True, None
        try:
            self.calls += 1
            out1 = self._orig(arg, *args, **kwargs)
            valid = bool(self.torch.isfinite(out1[0]).all())
        except Exception as exc:  # P3: an invalid branch rolls back to the stock tuple
            valid, err, out1 = False, repr(exc)[:200], None
        if not valid:
            self.restore(cache, post0)
            self.rollbacks += 1
            rec.update(q=2, rollback=True, error=err, committed=self.entry(cache), branch0=e0)
            self.records.append(rec)
            self.pending = rec
            return out0
        e1 = self.entry(cache)
        rec.update(q=2, rollback=False, alias_restored=alias_ok, committed=e1, branch0=e0,
                   h0=self._dig(out0[0]), h1=self._dig(out1[0]), committed_len_delta=e1["len"] - pre_len)
        if self.arm == "duplicate":
            rec["branch_equal"] = rec["h0"] == rec["h1"] and e0 == e1
        raw0, raw1 = self._raw(out0[0]), self._raw(out1[0])
        if raw0 is not None:
            rec.update(raw0=raw0, raw1=raw1)
        self.records.append(rec)
        self.pending = rec
        return out1

    def summary(self):
        sel = len(self.records)
        out = {"arm": self.arm, "selector": self.selector_name, "final_block_calls": self.calls,
               "decode_calls": self.decode_calls, "prefills": self.prefills, "n_selected": sel,
               "rollbacks": self.rollbacks, "selected": self.records,
               "calls_identity": self.calls == self.prefills + self.decode_calls + (sel if self.arm != "observe" else 0)}
        if self.arm == "duplicate":
            out["branch_equal_all"] = all(r.get("branch_equal") for r in self.records)
        if self.arm != "observe":
            out["one_entry_per_position"] = all(r.get("committed_len_delta", 1) == 1 for r in self.records if not r.get("rollback"))
            out["alias_restored_all"] = all(r.get("alias_restored", True) for r in self.records)
        return out
