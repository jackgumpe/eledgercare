"""Run the reserved WP-0056 child under the existing ordinary-user GPU-job supervisor."""
from pathlib import Path
import importlib.util
import json
import os
import subprocess
import time
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "WP-0049"
PRIVATE = Path.home() / "eLedgerCare-Speed/WP-0056"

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
    plan = json.loads(path.read_bytes())
    if "--out" in plan.get("argv", []):
        output = Path(plan["argv"][plan["argv"].index("--out")+1]).resolve()
        if output.parent != PRIVATE/"native":
            raise ValueError("Native output outside packet")
        sys.path.insert(0, str(HERE.parents[2]/"docs/research/WP-0014/eld-latency-author"))
        from probe import isolated_env
        def env_for(directory, gpu):
            env = isolated_env(output)
            env["PATHEXT"] = runner.machine_pathext()
            return env

        original_smi = runner.smi
        extended = {}
        def smi(options):
            if options == ["--query-gpu=uuid,memory.used,memory.free,utilization.gpu"]:
                begin = time.perf_counter_ns()
                fields = ["clocks.current.graphics","clocks.current.memory","temperature.gpu","power.draw"]
                result = original_smi([options[0]+","+ ",".join(fields)])
                extended.update(query_begin_ns=begin, query_end_ns=time.perf_counter_ns(),
                                **dict(zip(fields, result[0][4:])))
                return [r[:4] for r in result]
            return original_smi(options)
        runner.smi = smi
        sample_gpu = runner.sample
        def sample_with_deadline():
            markers = sorted((output/"progress").glob("*.json"))
            if markers:
                mark = json.loads(markers[-1].read_bytes())
                if mark.get("phase") == "start" and mark.get("limit_s"):
                    elapsed = (time.perf_counter_ns() - mark["ns"]) / 1e9
                    if elapsed >= mark["limit_s"]:
                        raise TimeoutError("Active warm page exceeded the assigned 120 seconds")
            if time.time() >= 1796571420:  # 2026-12-06 15:37:00 UTC
                raise TimeoutError("WP-0056 hardware cutoff")
            reading = sample_gpu()
            reading.update(extended)
            return reading
        runner.sample = sample_with_deadline

        if plan["kind"] == "cpu-preflight":
            directory = PRIVATE/"runs"/path.stem
            directory.mkdir()
            receipt = {"start":runner.now(),"launched":False,"exit":None}
            try:
                receipt["supervisor_token"] = runner.token_state()
                if receipt["supervisor_token"] != {"integrity_rid":8192,"elevated":False,"effective_admin":False}:
                    raise ValueError("Require ordinary user")
                env = env_for(directory, False)
                receipt["runtime"] = runtime(env, directory)
                for pin in plan["pins"]:
                    if runner.digest(Path(pin["path"])) != pin["sha256"]:
                        raise ValueError("CPU preflight pin mismatch")
                with (directory/"stdout").open("xb") as out, (directory/"stderr").open("xb") as err:
                    receipt["launched"] = True
                    receipt["exit"] = subprocess.run(plan["argv"],cwd=plan["cwd"],env=env,stdout=out,stderr=err,
                        stdin=subprocess.DEVNULL,timeout=plan["seconds"],creationflags=subprocess.CREATE_NO_WINDOW).returncode
                return receipt["exit"]
            except Exception as exc:
                receipt["error"] = repr(exc)
                return 3
            finally:
                receipt["end"] = runner.now()
                (directory/"receipt.json").write_text(json.dumps(receipt), encoding="utf8")
    runner.HERE,runner.runtime,runner.env_for = HERE,runtime,env_for
    return runner.run(path)

if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
