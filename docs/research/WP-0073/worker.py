"""Single supervised diagnostic process. Uses only the runtime query from the OCR worker."""
import os
from pathlib import Path
import sys
from time import monotonic_ns as now

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lease import RECORD, RUN, LOCK, device, volume, release_check
from experiment import HERE, ORDERS, exercise, fixture
from audit import COORD, GIB, publish, read, require, sha
from prepare import verify_runtime
from local_ocr.worker import RealTorchRuntime


def setup(pre, uid):
    rt = RealTorchRuntime()
    platform = rt.query_platform()
    import torch
    lock = dict(platform=dict(os="Linux", machine="x86_64", python="3.12.10"),
                cuda=dict(torch_cuda_version_expected="13.0", device_capability=[12, 0],
                          required_arch="sm_120"))
    verify_runtime.verify_platform_and_gpu(lock, platform, uid)
    require(platform["torch"] == pre["runtime"]["packages"]["torch"]
            and torch.cuda.is_bf16_supported(including_emulation=False), "GPU build")
    platform["device_uuid"] = sha(uid.encode())
    platform.update(bf16=True, float32_matmul=torch.get_float32_matmul_precision(),
                    deterministic=torch.are_deterministic_algorithms_enabled(),
                    cudnn=torch.backends.cudnn.version(), benchmark=torch.backends.cudnn.benchmark,
                    cudnn_tf32=torch.backends.cudnn.allow_tf32, matmul_tf32=torch.backends.cuda.matmul.allow_tf32)
    total = torch.cuda.get_device_properties(0).total_memory
    torch.cuda.memory.set_per_process_memory_fraction(2*GIB/total, 0)
    publish(RECORD / "platform.json", platform)
    require(platform == read(HERE.parent / "WP-0072/evidence/platform.json"), "pinned platform")


def main(fd):
    require(os.getpid() == os.getpgrp() and os.path.samestat(os.fstat(fd), LOCK.stat())
            and Path.cwd() == RUN and read(RECORD / "opening.json")["supervisor"] == os.getppid(),
            "supervisor")
    release = release_check()
    uid = os.environ["CUDA_VISIBLE_DEVICES"]
    require(device(release, None, True)[0] == uid, "device identity")
    setup(read(COORD / "preflight.json"), uid)
    import torch
    with torch.no_grad(), torch.autocast(device_type="cuda", enabled=False):
        cases, refs, ident = fixture(torch, "cuda:0")
        require(ident == release["fixture"], "CPU and CUDA inputs")
        torch.cuda.synchronize()
        for j, order in enumerate(ORDERS):
            require(device(release, os.getpid(), False)[1]["compute"] == 1, "worker context")
            volume()
            begin = now()
            publish(RECORD / f"start-{j}.json", dict(mono=begin, order=order))
            for arm in order:
                result = exercise(arm, cases[arm], refs, j == 0, torch.cuda.synchronize)
                publish(RECORD / f"pass-{j}-{arm}.json", result)
            peak = torch.cuda.max_memory_reserved()
            require(peak <= 2*GIB and now()-begin < 45*10**9, "peak or round deadline")
            publish(RECORD / f"valid-{j}.json", dict(mono=now(), peak=peak))
        publish(RECORD / "verified.json", dict(mono=now(), fixture=ident, orders=ORDERS))


if __name__ == "__main__":
    try:
        main(int(sys.argv[1]))
    except BaseException as err:
        publish(RECORD / "failure.json", dict(kind=type(err).__name__, mono=now(),
                reason=str(err)[:140] if type(err) == RuntimeError else None))
        raise
