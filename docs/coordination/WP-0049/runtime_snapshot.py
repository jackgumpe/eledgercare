"""Collect positive provenance in the same interpreter/environment used for experimental jobs."""
import hashlib
import importlib.util
import json
import os
import sys
import sysconfig
from pathlib import Path

def describe():
    base=Path(sys.base_prefix)
    venv=Path(sys.prefix)
    paths=[("venv_python",Path(sys.executable)),("base_python",Path(sys._base_executable)),("venv_cfg",venv/"pyvenv.cfg")]
    resolved={}
    for name in ("torch","transformers","PIL","safetensors","tokenizers"):
        spec=importlib.util.find_spec(name)
        resolved[name]=None if spec is None else str(spec.origin)
    return {"pid":os.getpid(),"ppid":os.getppid(),"executable":sys.executable,"base_executable":sys._base_executable,
            "prefix":str(venv),"base_prefix":str(base),"version":list(sys.version_info[:3]),"flags":str(sys.flags),
            "dll_platform":sysconfig.get_platform(),"path_ext":os.environ.get("PATHEXT"),"path":os.environ.get("PATH"),
            "selected_hashes":{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths},"module_origins":resolved,
            "cuda_visible_devices":os.environ.get("CUDA_VISIBLE_DEVICES"),"bytecode_disabled":sys.dont_write_bytecode,
            "huggingface_offline":os.environ.get("HF_HUB_OFFLINE"),"transformers_offline":os.environ.get("TRANSFORMERS_OFFLINE")}

if __name__=="__main__":
    print(json.dumps(describe()))
