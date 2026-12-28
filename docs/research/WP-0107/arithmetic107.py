"""Disposable singleton arithmetic probes for WP-0107. No model inputs or clocks.

Both arms use the same all-ones vectors and BF16 matrices. The returned words
are in probe order, independent of the turn in which each output was tested.
Only the original twelve probes contribute to panel12. A match here is a
description of stored words, never proof of a reduction or conversion order.
"""

from array import array
import base64
import json
import sys
import zlib

import torch
import triton

import slot


ROUTE = (3, 63, 4, 1, 0, 2)  # WP-0105 forced-one, expert 4 in slot 2
ARMS = ("native", "grid")
GROUPS = (12, 3, 4, 1, 2)  # model, high columns, conversion, witness, single terms
PANEL = {
    "L": "000101100010", "Rev": "111010011101", "Tree": "111111010101",
    "C16": "111101000110", "C32": "111111000111", "S16": "100100100000",
    "S32": "100100110100", "Far32": "000000110000", "S64": "110110000101",
    "S128": "110110010111", "Exact": "111111111111",
}


def _probes(k):
    """Sparse zero-based columns in WP-0106 study and decision order."""
    a, b, t = -11/256, -2**-13, -3 * 2**-31
    rows = [{0: a, 1: b, h: t, h+1: t} for h in (2, 32, 128)]
    rows += [{0: t, 1: t, 2: a, 3: b}, {0: a, 1: b, 47: t, 48: t}]
    triples = [(0, 128, 1), (0, 33, 32), (95, 15, 127), (1, 0, 2),
               (16, 0, 17), (63, 255, 128), (32, 0, 48),
               (0, 256, 1), (512, 0, 768), (k//2, 0, k//2+1)]
    rows += [{i: 2**26, j: 1, l: -2**26} for i, j, l in triples]
    rows += [{0: s*x, 1: s*2**-8} for s in (1, -1) for x in (1, 1+2**-7)]
    rows += [{0: 1, 128: -2**-27, 256: -1, 384: -176/4096, 512: -1/8192}]
    rows += [{k-1: 1}, {k-1: -1}]
    return torch.tensor([[row.get(i, 0) for i in range(k)] for row in rows],
                        dtype=torch.bfloat16, device="cpu")


def _rotation(n, direction):
    # Within each group probe p = t + output (mod size).
    # The inverse t = p - output preserves the output's identity.
    column = torch.arange(n, device="cpu")
    offset = 0
    groups = []
    for size in GROUPS:
        row = torch.arange(size, device="cpu")[:, None]
        groups.append(offset + (row + direction * column) % size)
        offset += size
    return torch.cat(groups)


def _unrotate(turns):
    index = _rotation(turns.size(-1), -1)[None, None, :, None, :]
    return turns.gather(2, index.expand_as(turns))


def _observe(device, k):
    down = k == 896
    n = 1280 if down else 896
    bank = torch.zeros((64, n, k), device=device, dtype=torch.bfloat16)
    x = torch.ones((1, 6, k) if down else (1, k), device=device, dtype=torch.bfloat16)
    ids = torch.tensor([ROUTE], device=device, dtype=torch.int64)
    probes = _probes(k).to(device)
    rotation = _rotation(n, 1).to(device)
    words = torch.empty((2, 2, sum(GROUPS), 6, n), device=device, dtype=torch.int16)
    for repeat in range(2):
        for turn in range(sum(GROUPS)):
            matrix = probes.index_select(0, rotation[turn])
            for expert in ROUTE:
                bank[expert].copy_(matrix)
            # Fixed fixture IDs only. Preserve one independent [1,K] native call
            # per expert, even for the down shape with slot-specific inputs.
            native = torch.cat([torch.nn.functional.linear(
                x[0, j:j+1] if down else x, bank[e]) for j, e in enumerate(ROUTE)])
            grid = slot._linear(bank, x, ids, down)[0]
            for arm, result in enumerate((native, grid)):
                if result.shape != (6, n) or result.dtype != torch.bfloat16:
                    raise RuntimeError("invalid projection output")
                words[arm, repeat, turn].copy_(result.view(torch.int16))
    # One blocking read per shape. All writes use the caller's stream.
    return _unrotate(words.cpu())


def _summary(x):
    """One arm of unsigned word values, indexed by repeat, probe, slot, output."""
    stable = (x[0, :12] == x[1, :12]).all(0)
    counts = {}
    for name, code in PANEL.items():
        expected = [0xbd30 + int(c) if i < 5 else 0x3f80 * int(c)
                    for i, c in enumerate(code)]
        target = torch.tensor(expected, device="cpu")[:, None, None]
        counts[name] = int((stable & (x[0, :12] == target).all(0)).sum())
    counts["unknown"] = int(stable.sum()) - sum(counts.values())
    counts["unstable"] = int((~stable).sum())

    # Per probe, retain unexpected words (including negative zero) in the raw
    # evidence. For conversion and single-term controls only one word qualifies.
    cast = [0x3f80, 0x3f82, 0xbf80, 0xbf82]
    lo = [0xbd30]*5 + [0]*10 + cast + [0xbd30, 0x3f80, 0xbf80]
    hi = [0xbd31]*5 + [0x3f80]*10 + cast + [0xbd31, 0x3f80, 0xbf80]
    a, b = torch.tensor([lo, hi], device="cpu")[:, :, None, None]
    return dict(
        panel12=counts,  # slot-output positions across both repeats
        off_code=((x != a) & (x != b)).sum((0, 2, 3)).tolist(),
        repeat_changes=(x[0] != x[1]).sum((1, 2)).tolist(),
        slot_variation=(x != x[:, :, :1]).any(2).sum((0, 2)).tolist(),
        output_variation=(x != x[..., :1]).any(3).sum((0, 2)).tolist(),
    )


def _record(words):
    payload = array("h", words.flatten().tolist())
    if sys.byteorder != "little":
        payload.byteswap()
    raw = base64.b64encode(zlib.compress(payload.tobytes())).decode("ascii")
    x = words.to(torch.int32) & 65535
    summary = {name: _summary(arm) for name, arm in zip(ARMS, x, strict=True)}
    summary["word_mismatches"] = (x[0] != x[1]).sum((0, 2, 3)).tolist()
    return dict(shape=list(words.shape), words=raw, summary=summary)


@torch.inference_mode()
def run(device):
    device = torch.device(device)
    if device.type != "cuda" or device.index not in (None, torch.cuda.current_device()):
        raise ValueError("requires the current CUDA device")
    if not isinstance(slot._matvec, triton.JITFunction):
        raise RuntimeError("requires the frozen Triton JIT grid")
    result = dict(route=list(ROUTE), arms=list(ARMS), groups=list(GROUPS),
                  axes=["arm", "repeat", "probe", "slot", "output"],
                  encoding="bf16-le+zlib+base64", widths={})
    for k in (1280, 896):
        result["widths"][str(k)] = _record(_observe(device, k))
    if len(json.dumps(result)) >= 2**20:
        raise RuntimeError("arithmetic evidence exceeds 1 MiB")
    return result
