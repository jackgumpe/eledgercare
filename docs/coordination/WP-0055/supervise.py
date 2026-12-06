"""Run the reserved WP-0055 child under the existing ordinary-user GPU-job supervisor."""
from pathlib import Path
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "WP-0049"
PRIVATE = Path.home() / "eLedgerCare-Speed/WP-0055"

def main(plan_path):
    path = plan_path.resolve()
    if path.parent != PRIVATE/"coord/plans":
        raise ValueError("Unreserved plan")
    spec = importlib.util.spec_from_file_location("bounded_gpu_job", PREVIOUS/"supervise.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    runner.PRIVATE = PRIVATE
    baseline_runtime = runner.runtime
    def runtime(env, directory):
        runner.HERE = PREVIOUS
        try:
            return baseline_runtime(env, directory)
        finally:
            runner.HERE = HERE
    baseline_env = runner.env_for
    def env_for(directory, gpu):
        env = baseline_env(directory, gpu)
        # Match WP-0015 stock: no forced cuBLAS workspace, deterministic override or CPU thread cap.
        for name in ("CUBLAS_WORKSPACE_CONFIG","OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","TOKENIZERS_PARALLELISM"):
            env.pop(name,None)
        env.update(VIRTUAL_ENV=str(runner.Q0),HF_HUB_DISABLE_PROGRESS_BARS="1")
        return env
    runner.HERE,runner.runtime,runner.env_for = HERE,runtime,env_for
    return runner.run(path)

if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
