"""Bind emitted down code to the reviewed specialization. No device calls on import."""
from hashlib import sha256
import json
from pathlib import Path
import sys


def instructions(ptx):
    # Keep the full program through the kernel's closing brace. Omit compiler debug
    # annotations, addresses and file tables that depend on absolute checkout paths.
    lines = []
    for line in ptx.splitlines():
        s = " ".join(line.split("//",1)[0].split())
        if s.startswith(".section .debug") or s.startswith(".section .nv_debug"):
            break
        if s and not s.startswith((".file", ".loc", "$L__")):
            lines.append(" ".join(s.split()))
    code = "\n".join(lines)
    if "/home/" in code or "/tmp/" in code or "ret;" not in code or code.count(".entry ")!=1:
        raise ValueError("incomplete or path-dependent PTX")
    return code


def describe(kernel):
    import down110
    asm = kernel.asm
    ptx = asm["ptx"]
    code = instructions(ptx)
    return dict(ptx=code, sha256=sha256(code.encode()).hexdigest(),
                cubin=sha256(asm["cubin"]).hexdigest(),
                inspection=down110.inspect_ptx(ptx),
                warps=kernel.metadata.num_warps, shared=kernel.metadata.shared)


def verified(info):
    return (info["inspection"]["passed"] is True and
            info["sha256"] == sha256(info["ptx"].encode()).hexdigest() and
            ".target sm_120" in info["ptx"] and info["warps"] == 1 and
            len(info["cubin"])==64 and info["shared"]>=0)


def conforms(offline, arms):
    if not verified(offline) or [a["rows"] for a in arms]!=[1,2]:
        return False
    return all(a["wrong"]==0 and a["observed"]==[16256,-16512][:a["rows"]]
               and verified(a["compiled"]) and a["compiled"]["ptx"]==offline["ptx"]
               and a["compiled"]["cubin"]==arms[0]["compiled"]["cubin"] for a in arms)


if __name__=="__main__":
    import os
    assert os.environ["CUDA_VISIBLE_DEVICES"]==""
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import down110, torch
    code = describe(down110.compile_offline())
    assert verified(code) and not torch.cuda.is_initialized()
    print(json.dumps(code,indent=2,sort_keys=True))
