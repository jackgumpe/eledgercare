"""Positive CPU checks for the declared Baidu runtime. The child only reports its own startup state."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def identity_only():
    import psutil
    process=psutil.Process()
    return {"pid":process.pid,"ppid":process.ppid(),"exe":process.exe(),"create_time":process.create_time()}


def main(candidate):
    sys.path.insert(0,str(candidate/"docs/research/WP-0049"))
    import gate
    import sidecar
    import torch
    from common import VENV_PYTHON
    assert os.environ["CUDA_VISIBLE_DEVICES"]=="-1" and not torch.cuda.is_initialized()
    examples={}
    binary={"bf16":(torch.bfloat16,bytes.fromhex("803f0080c0bf")),"fp32":(torch.float32,bytes.fromhex("0000803f000000800000c0bf"))}
    for name,(dtype,raw) in binary.items():
        x=torch.tensor([1.,-0.,-1.5],dtype=dtype,device="cpu")
        actual=sidecar.tensor_sha(torch,x)
        assert actual==hashlib.sha256(raw).hexdigest()
        examples[name]=actual
    with tempfile.TemporaryDirectory(dir=os.environ["TEMP"]) as tmp:
        env=gate.child_env(Path(tmp));env["CUDA_VISIBLE_DEVICES"]="-1"
        keys=("CUBLAS_WORKSPACE_CONFIG","OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","TOKENIZERS_PARALLELISM")
        expected=(":4096:8","1","1","1","false")
        assert tuple(env[k] for k in keys)==expected and env["PATHEXT"]==os.environ["PATHEXT"]
        with subprocess.Popen([str(VENV_PYTHON),"-B","-s",__file__,"--identity"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env) as p:
            info=json.loads(p.stdout.readline())
            try:
                root,desc=gate.snapshot_tree(p.pid)
                interp=gate.base_interpreter();owned,rejected=gate.classify(root,desc,interp)
                ok,reason=gate.verify_worker_identity(info,owned,interp)
                assert ok and not rejected and info["ppid"]==p.pid and root["ppid"]==os.getpid(),reason
                observed={"supervisor":os.getpid(),"returned":p.pid,"interpreter":info["pid"],"parent":info["ppid"],"verified":ok}
            finally:
                p.stdin.write("done\n");p.stdin.flush();p.wait(timeout=20)
        return {"hashes":examples,"CUDA_initialized":torch.cuda.is_initialized(),"processes":observed,"environment":{k:env[k] for k in keys},"pathext":env["PATHEXT"]}

if __name__=="__main__":
    if sys.argv[1]=="--identity":
        print(json.dumps(identity_only()),flush=True);sys.stdin.readline()
    else:print(json.dumps(main(Path(sys.argv[1]))))
