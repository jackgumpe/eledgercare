"""Own one bounded local model process and record its runtime and resource observations."""
import csv
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time
import winreg
from contextlib import nullcontext

BASE = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PRIVATE = Path.home()/"eLedgerCare-Speed/WP-0049"
Q0 = Path.home()/"eLedgerCare-Q0/WP-0005/venv"
PYTHON = Q0/"Scripts/python.exe"
UUID = "GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
GIB = 1<<30
sys.path.insert(0,str(BASE/"docs/coordination/WP-0047"))
from limited_runner import token_state
sys.path.insert(0,str(BASE/"docs/research/WP-0043"))
from limits import device_lock, job, job_member

sys.path.insert(0,str(HERE))
from resident_identity import observe, same_resident

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def digest(p):
    with p.open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()

def smi(options):
    args=[str(Path(os.environ["SystemRoot"])/"System32/nvidia-smi.exe"),*options,"--format=csv,noheader,nounits"]
    out=sp.check_output(args,text=True,timeout=12,creationflags=sp.CREATE_NO_WINDOW)
    return list(csv.reader(out.splitlines(),skipinitialspace=True))

def sample():
    g=smi(["--query-gpu=uuid,memory.used,memory.free,utilization.gpu"])
    if len(g)!=1 or g[0][0]!=UUID:raise ValueError("device identity")
    p=smi(["--query-compute-apps=pid,process_name"])
    return {"utc":now(),"used_MiB":int(g[0][1]),"free_MiB":int(g[0][2]),"utilization_pct":int(g[0][3]),"contexts":{row[0]:Path(row[1]).name for row in p if len(row)==2},"identities":{pid:observe(pid,name) for pid,name in p}}

def machine_pathext():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment") as key:
        return winreg.QueryValueEx(key,"PATHEXT")[0]

def env_for(directory,gpu):
    names=("SystemRoot","windir","OS","ComSpec","NUMBER_OF_PROCESSORS","PROCESSOR_ARCHITECTURE","USERPROFILE","LOCALAPPDATA","APPDATA","SYSTEMDRIVE","ProgramFiles")
    env={n:os.environ[n] for n in names if n in os.environ}
    windows=Path(os.environ["SystemRoot"])
    cache=PRIVATE/"runs"/"cache";cache.mkdir(exist_ok=True)
    temp=directory/"tmp";temp.mkdir()
    env.update(PATH=os.pathsep.join(map(str,(PYTHON.parent,Path(sys.base_prefix),windows/"System32",windows))),PATHEXT=machine_pathext(),
               TMP=str(temp),TEMP=str(temp),PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1",PYTHONHASHSEED="0",PYTHONUNBUFFERED="1",
               PYTHONUTF8="1",PYTHONIOENCODING="utf-8",HF_HOME=str(cache/"hf"),HF_MODULES_CACHE=str(cache/"modules"),
               HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_XET="1",
               CUDA_DEVICE_ORDER="PCI_BUS_ID",CUDA_VISIBLE_DEVICES=UUID if gpu else "-1",CUDA_CACHE_PATH=str(cache/"cuda"),
               CUBLAS_WORKSPACE_CONFIG=":4096:8",TORCH_HOME=str(cache/"torch"),TORCHINDUCTOR_CACHE_DIR=str(cache/"inductor"),
               TRITON_CACHE_DIR=str(cache/"triton"),XDG_CACHE_HOME=str(cache/"xdg"),PIP_NO_INDEX="1",OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false")
    return env

def runtime(env,root):
    cmd=[str(PYTHON),"-B",str(HERE/"runtime_snapshot.py")]
    with sp.Popen(cmd,env=env,cwd=root,stdout=sp.PIPE,stderr=sp.PIPE,text=True,creationflags=sp.CREATE_NO_WINDOW) as proc:
        stdout,stderr=proc.communicate(timeout=40)
        if proc.returncode:raise RuntimeError("runtime metadata exit "+str(proc.returncode)+": "+stderr[-240:])
        data=json.loads(stdout)
        data["supervisor_pid"]=os.getpid()
        data["returned_process_pid"]=proc.pid
        data["observed_route"]=("direct" if data["pid"]==proc.pid and data["ppid"]==os.getpid() else
                                "venv-launcher-to-interpreter" if data["ppid"]==proc.pid else "unresolved")
        if data["observed_route"]=="unresolved":raise ValueError("unable to join metadata process to owned launch")
    assert data["version"]==[3,12,10] and Path(data["prefix"])==Q0 and Path(data["executable"])==PYTHON
    assert data["path_ext"]==env["PATHEXT"] and data["path"]==env["PATH"] and data["bytecode_disabled"]
    assert all(p and Path(p).is_relative_to(Q0/"Lib/site-packages") for p in data["module_origins"].values())
    pins=json.loads((HERE/"input-fingerprints.json").read_bytes())["libraries"]
    for k,n in (("venv_python","venv/Scripts/python.exe"),("base_python","base/python.exe"),("venv_cfg","venv/pyvenv.cfg")):
        assert data["selected_hashes"][k]==pins[n]["sha256"]
    return data

def run(path):
    path=path.resolve()
    assert path.parent==PRIVATE/"coord"/"plans"
    plan=json.loads(path.read_bytes())
    directory=PRIVATE/"runs"/path.stem
    directory.mkdir()
    report={"start":now(),"plan_sha256":digest(path),"kind":plan["kind"],"launched":False,"exit":None}
    t=time.monotonic()
    try:
        report["supervisor_token"]=token_state()
        if report["supervisor_token"]!={"integrity_rid":8192,"elevated":False,"effective_admin":False}:
            raise RuntimeError("ordinary interactive user required")
        gpu=plan["kind"]=="gpu"
        env=env_for(directory,gpu)
        report["supervisor_pathext"]=os.environ.get("PATHEXT");report["registry_pathext"]=env["PATHEXT"]
        report["runtime"]=runtime(env,directory)
        if plan["kind"]=="resident-census":
            reading=sample()
            report["passive_device_census"]=reading
            report["exit"]=0
            return 0
        if plan["kind"]=="receipt-controls":
            candidate=BASE.parent/"eledgercare-worktrees/w049-native"
            actual=sp.check_output([str(Path(os.environ["ProgramFiles"])/"Git/cmd/git.exe"),"rev-parse","HEAD"],cwd=candidate,text=True,creationflags=sp.CREATE_NO_WINDOW).strip()
            assert actual==plan["candidate"]
            cmd=[str(PYTHON),"-B","-s",str(HERE/"runtime_controls.py"),str(candidate)]
            ret=sp.run(cmd,cwd=candidate,env=env,text=True,capture_output=True,timeout=65,creationflags=sp.CREATE_NO_WINDOW)
            (directory/"cpu-stderr.txt").write_text(ret.stderr,encoding="utf8")
            if ret.returncode:raise RuntimeError("CPU receipt controls exited "+str(ret.returncode))
            report["cpu_checks"]=json.loads(ret.stdout)
        if not gpu:
            report.update(exit=0,status="runtime provenance verified")
            return 0
        release=HERE/"leases"/(path.stem+".json")
        if not release.is_file():raise RuntimeError("no matching lease")
        lease=json.loads(release.read_bytes())
        assert lease["plan_sha256"]==report["plan_sha256"] and lease["uuid"]==UUID
        expires=dt.datetime.fromisoformat(lease["expires_utc"]).timestamp()
        cwd=Path(plan["cwd"]);cmd=plan["argv"]
        assert Path(cmd[0])==PYTHON and time.time()<expires
        head=sp.check_output([str(Path(os.environ["ProgramFiles"])/"Git/cmd/git.exe"),"rev-parse","HEAD"],cwd=cwd,text=True,creationflags=sp.CREATE_NO_WINDOW).strip()
        assert head==lease["worktree_commit"]
        for pin in plan.get("pins",[]):
            assert digest(Path(pin["path"]))==pin["sha256"],"frozen input/source digest mismatch"
        with device_lock(PRIVATE.parent/(UUID+".lock")):
            start=sample();report["initial_device"]=start
            if start["free_MiB"]<lease["start_free_MiB"] or shutil.disk_usage(directory).free<3*GIB:
                raise RuntimeError("initial headroom")
            allowed={str(v["pid"]):v for v in lease["observed_contexts"]}
            if any(not same_resident(allowed.get(pid),origin) for pid,origin in start["identities"].items()):
                raise RuntimeError("unclassified resident device client")
            with (directory/"stdout").open("xb") as o,(directory/"stderr").open("xb") as e,(directory/"telemetry.jsonl").open("x",encoding="utf8") as telemetry:
                p=sp.Popen(cmd,cwd=cwd,env=env,stdin=sp.DEVNULL,stdout=o,stderr=e,creationflags=sp.CREATE_NO_WINDOW|4)
                report.update(launched=True,pid=p.pid)
                try:
                    with job(p,lease["host_commit_GiB"]*GIB) as handle:
                        while p.poll() is None:
                            reading=sample()
                            telemetry.write(json.dumps(reading)+"\n")
                            telemetry.flush()
                            for pid,name in reading["contexts"].items():
                                if same_resident(allowed.get(pid),reading["identities"][pid]):
                                    continue
                                try:
                                    if job_member(int(pid),handle):
                                        continue
                                except OSError as exc:
                                    report["offending_sample"]=reading
                                    report["unadmitted_context"]=observe(pid,name,details=True)
                                    raise RuntimeError(f"device client membership unavailable: {pid} {name}") from exc
                                report["offending_sample"]=reading
                                report["unadmitted_context"]=observe(pid,name,details=True)
                                raise RuntimeError(f"other compute client encountered: {pid} {name}")
                            if time.time()>expires or time.monotonic()-t>plan["seconds"]:raise TimeoutError("lease ceiling")
                            if reading["free_MiB"]<2048 or shutil.disk_usage(directory).free<2*GIB:raise RuntimeError("remaining memory/disk ceiling")
                            time.sleep(2)
                        report["exit"]=p.returncode
                finally:
                    if p.poll() is None:p.kill()
                    p.wait(timeout=20)
            report["final_device"]=sample()
        return report["exit"]
    except Exception as exc:
        report["error"]=type(exc).__name__+": "+str(exc)
        return 3
    finally:
        report["end"]=now();report["elapsed_s"]=time.monotonic()-t
        with (directory/"receipt.json").open("x",encoding="utf8") as f:json.dump(report,f,indent=2)

if __name__=="__main__":raise SystemExit(run(Path(sys.argv[1])))
