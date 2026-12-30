"""One serial worker under one bounded Linux lease. No side effects when imported."""
import fcntl
import os
from pathlib import Path
import shutil
import signal
import subprocess as sp
import sys
import time
from time import monotonic_ns as now
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD as PREFLIGHT_DIR, GIB, ROOT, publish, read, require, sha
COORD = ROOT / "docs/coordination/WP-0126"

PRIVATE = Path("/home/eledgercare/eLedgerCare-Speed/WP-0126")
LOCK = PRIVATE.parent / "eledgercare-gpu.lock"
VENV = PRIVATE.with_name("WP-0066") / "venv"
RUN = PRIVATE / "series"
RECORD = RUN / "record"
SECOND = 10**9
DISK_FLOOR = 10*GIB
HEADROOM = 256*2**20
RUN_LIMIT = 64*2**20
sys.path.insert(0, str(HERE.parent/"WP-0098"))
from experiment import sources
sys.path.insert(0, str(HERE))
from probe126 import completion, references, PRIOR, PLAN, SCHEDULE, SLOTS, GROUPS, POLICIES, SUITE


def release_check(opening=True):
    def git(*args):
        return sp.check_output(["git", "--no-optional-locks", "-C", ROOT, *args], text=True,
                               timeout=10).strip()
    release = read(COORD / "release.json")
    require(release["coordinator"] == "01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c"
            and release["slots"] == SLOTS and release["series"] == str(RUN)
            and release["preflight"] == sha((PREFLIGHT_DIR / "preflight.json").read_bytes()),
            "release binding")
    require(release["sources"]==sources(),"pinned Linux inputs")
    require(release["rasters"] == sha((PLAN / "rasters.json").read_bytes()), "inputs")
    require(release["references"]==references() and release["groups"]==GROUPS and release["schedule"]==SCHEDULE
            and release["installed"] == sha((PREFLIGHT_DIR / "installed.json").read_bytes()), "schedule")
    require(release["register"]==dict(pdf=sha((PRIOR/"register.pdf").read_bytes()),
            truth=sha((PRIOR/"truth.json").read_bytes()),pages=192,windows=64)
            and release["controls"]==sha((ROOT/"docs/coordination/WP-0098/rasters.json").read_bytes()),
            "long register or historical controls")
    warm = HERE.parent/"WP-0098/evidence/output-0.json"
    require(release["warm_sha256"] == sha(warm.read_bytes()) ==
            "75044bef0af24ff55ee6d61af0adf2362e7b98f02960bcc29db899c21b7d4da4"
            and release["startup"] == ["warm", "cutoff", "fixtures"], "startup control")
    receipt = read(COORD / "source-review.json")
    require(receipt["report"] in {f"docs/agent-reports/eld-owner-probe/WP-0126/{seq}_{day}_review_eld-owner-probe.md"
            for seq in ("001",) for day in ("2026-12-30","2026-12-31")} and
            receipt["report"] in (ROOT/"INDEX.md").read_text(), "source review")
    require(receipt.get("disposition") == "accepted" and receipt["model_requested"]=="claude-opus-5-6" and receipt["effort_requested"]=="xhigh"
            and receipt["metered_models"]==["claude-opus-5-6"] and receipt["status"]=="success",
            "review route")
    require(release["disk"] == dict(floor_bytes=DISK_FLOOR, admission_extra_bytes=HEADROOM,
                                    run_limit_bytes=RUN_LIMIT)
            and release["observed"]["free_disk_bytes"] >= DISK_FLOOR + HEADROOM, "disk release")
    require(receipt["publication"] == release["review"] and receipt["start_revision"] == release["source"]
            and receipt["owner"] == "eld-owner-probe" and receipt["exit"] == 0 and receipt["worktree_clean"]
            and sha((ROOT / receipt["report"]).read_bytes()) == receipt["return_sha256"], "review pin")
    require(git("branch", "--show-current") == "coordination/bootstrap"
            and git("status", "--porcelain", "-uall") == "" and
            git("rev-parse", "HEAD^") == release["integrated"]
            and git("diff", "--name-only", "HEAD^", "HEAD") == "docs/coordination/WP-0126/release.json",
            "release revision")
    for rev in (release["review"], release["source"]):
        git("merge-base", "--is-ancestor", rev, "HEAD")
    require(not git("diff", "--name-only", release["source"], "HEAD", "--", "docs/research",
                    "workers/local_ocr", "docs/evaluation", "docs/coordination/WP-0065", "docs/coordination/WP-0066",
                    "docs/coordination/WP-0067", "docs/coordination/WP-0069", "docs/coordination/WP-0070", "docs/coordination/WP-0023/fixtures", "docs/coordination/WP-0086", "docs/coordination/WP-0087", "docs/coordination/WP-0113", "docs/coordination/WP-0114", "docs/coordination/WP-0115", "docs/coordination/WP-0116", "docs/coordination/WP-0117", "docs/coordination/WP-0118", "docs/coordination/WP-0119", "docs/coordination/WP-0120", "docs/coordination/WP-0121", "docs/coordination/WP-0122", "docs/coordination/WP-0123", "docs/coordination/WP-0124", "docs/coordination/WP-0125", "docs/coordination/WP-0126/rasters.json", "docs/coordination/WP-0126/assignment.md", "docs/coordination/WP-0126/plan.md", "docs/coordination/WP-0126/offline-inputs.sha256", "docs/coordination/WP-0110/compiled.json", "docs/coordination/WP-0109/compiled.json", "docs/coordination/WP-0108/compiled.json", "docs/coordination/WP-0103", "docs/coordination/WP-0098", "research/astra/sources", "AGENTS.md"),
            "source changed after review")
    require(release["from"] <= time.time() < release["until"]-(1400 if opening else 60)
            and release["until"]-release["from"] <= 1800, "lease window")
    return release


def device(release, pid, admission):
    def query(field, spec):
        return sp.check_output(["/usr/bin/nvidia-smi", "--query-"+field+"="+spec,
                                "--format=csv,noheader,nounits"], text=True, timeout=8).strip().splitlines()
    line, = query("gpu", "uuid,name,driver_version,compute_cap,memory.total,memory.free")
    uid, name, driver, cap, total, free = line.split(", ")
    require(dict(uuid_sha256=sha(uid.encode()), name=name, driver=driver, capability=cap,
                 total_mib=int(total)) == release["gpu"], "device change")
    jobs = query("compute-apps", "gpu_uuid,pid,used_gpu_memory")
    require(len(jobs) <= 1, "multiple contexts")
    owned = 0
    for job in jobs:
        gpu, owner, used = job.split(", ")
        require(gpu == uid and pid is not None and int(owner) == pid, "foreign compute")
        owned += int(used)
    if admission:
        require(int(free) >= 10240, "GPU memory floor")
    return uid, dict(mono=now(), free_mib=int(free), owned_mib=owned, compute=len(jobs))


def context(pid):
    """Read-only device and own leader samples. Intervals cannot attribute kernel time."""
    result = {}
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")",1)[1].split()
        cpu = int(state[36])  # processor, field 39. First field here is 3.
        result["cpu"] = cpu
        result["khz"] = int(Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq").read_text())
    except (OSError, ValueError, IndexError):
        pass
    try:
        fields = sp.check_output(["/usr/bin/nvidia-smi",
                    "--query-gpu=clocks.current.sm,temperature.gpu,pstate",
                    "--format=csv,noheader,nounits"], text=True, timeout=3).strip().split(", ")
        result.update(sm_mhz=int(fields[0]),temp_c=int(fields[1]),pstate=fields[2])
    except (OSError,ValueError,IndexError,sp.SubprocessError):
        pass
    return result


def check_disk(free, size, admission):
    require(free >= DISK_FLOOR + (HEADROOM if admission else 0) and size <= RUN_LIMIT, "disk guard")


def sampled_size(path):
    try:
        return path.lstat().st_size
    except FileNotFoundError:
        # Temporary compiler files and publication links can disappear between samples.
        if (path.parent==RECORD and path.suffix==".pending") or (RUN/"S") in path.parents:
            return 0
        raise


def volume(admission=False):
    free = shutil.disk_usage(PRIVATE).free
    size = sum(sampled_size(p) for p in RUN.rglob("*") if not p.is_symlink())
    check_disk(free, size, admission)
    return dict(free=free, bytes=size)


def environment(uid,owner):
    home = RUN / owner
    home.mkdir()
    env = dict(PATH=f"{VENV}/bin:/usr/bin:/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
               HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
               HF_HUB_DISABLE_XET="1", PIP_NO_INDEX="1", CUDA_VISIBLE_DEVICES=uid,
               CUDA_DEVICE_ORDER="PCI_BUS_ID", TOKENIZERS_PARALLELISM="false", PYTHONDONTWRITEBYTECODE="1")
    for key in ("HOME", "XDG_CACHE_HOME", "HF_HOME", "HF_MODULES_CACHE", "TORCH_HOME",
                "TRITON_CACHE_DIR", "CUDA_CACHE_PATH", "TMPDIR"):
        path = home / key.lower()
        path.mkdir()
        env[key] = str(path)
    return env


def indices(kind):
    return [i for i in range(SLOTS) if (RECORD / f"{kind}-{i}.json").exists()]


def deadline(begin, mono, last_start, worker):
    require(mono - begin <= SUITE*SECOND, "suite timeout")
    if last_start is not None:
        require(mono - last_start <= 420*SECOND, "slot or verification timeout")
    else:
        require(mono - worker <= 600*SECOND, "startup timeout")


def current_start(slot, load=read):
    return load(RECORD/f"start-{slot}.json")["mono"]


def completion_deadline(begin, mono, slots, load=read):
    stamp = load(RECORD/f"start-{slots[-1]}.json")
    require(stamp["slot"]==slots[-1],"final slot")
    require(begin<=stamp["mono"]<=mono,"final action")
    deadline(begin, mono, stamp["mono"], begin)


def stop(proc):
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=8)
        except sp.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=12)
        except ProcessLookupError:
            proc.wait(timeout=8)


def supervise(release, lock_fd):
    RUN.mkdir(mode=0o700)
    RECORD.mkdir()
    proc = None
    begin = now()
    status = "interrupted"
    records = []
    try:
        uid, inventory = device(release, None, True)
        publish(RECORD / "opening.json", dict(supervisor=os.getpid(), mono=begin, utc=time.time(),
                gpu=inventory, disk=volume(admission=True), release_sha256=sha((COORD / "release.json").read_bytes())))
        expected=[]
        with (RUN / "log").open("xb") as log:
            for owner in POLICIES:
                uid,ready=device(release,None,True)
                env=environment(uid,owner)
                started=now()
                slots=GROUPS[owner]
                deadline(begin,started,None,started)
                require(time.time()<release["until"]-60,"wall expiry")
                proc=sp.Popen([VENV/"bin/python","-I","-B",HERE/"worker126.py",str(lock_fd),owner],
                    cwd=RUN,env=env,start_new_session=True,stdin=sp.DEVNULL,
                    stdout=log,stderr=sp.STDOUT,pass_fds=(lock_fd,))
                publish(RECORD/f"begin-{owner}.json",dict(pid=proc.pid,mono=started,gpu=ready))
                while proc.poll() is None:
                    _,sample=device(release,proc.pid,False)
                    records.append(dict(sample,owner=owner,**volume(),context=context(proc.pid),observed_ns=now()))
                    attempts=[i for i in slots if (RECORD/f"start-{i}.json").exists()]
                    stamp=current_start(attempts[-1]) if attempts else None
                    if not attempts and (RECORD/"warm-start.json").exists():
                        deadline(begin,now(),read(RECORD/"warm-start.json")["mono"],started)
                    deadline(begin,now(),stamp,started)
                    require(time.time()<release["until"]-60,"wall expiry")
                    require(log.tell()<=16*2**20,"log size")
                    try:
                        proc.wait(timeout=2)
                    except sp.TimeoutExpired:
                        pass
                require(proc.returncode==0,"worker failure "+owner)
                require(log.tell()<=16*2**20,"log size")
                end = read(RECORD/"decision.json")
                require(end==completion(),"paired decision")
                slots = end["slots"]
                expected.extend(slots)
                require(indices("valid")==indices("start")==expected and
                        (RECORD/f"verified-{owner}.json").exists(),
                        "missing verification")
                require(read(RECORD/f"loaded-{owner}.json")["ready_ns"] <=
                        read(RECORD/"warm-start.json")["mono"] <= read(RECORD/"warm-verified.json")["mono"]
                        <= current_start(0) <= started+600*SECOND,
                        "startup time")
                require(any(s["owner"]==owner and s["owned_mib"]>0 for s in records),"no live GPU observation")
                _,retired=device(release,None,False)
                require(not Path("/proc",str(proc.pid)).exists(),"worker still visible")
                volume()
                completion_deadline(begin,now(),slots)
                publish(RECORD/f"exit-{owner}.json",dict(pid=proc.pid,mono=now(),gpu=retired,returncode=0))
            status="complete"
    except BaseException as e:
        status = str(e) if type(e) == RuntimeError else type(e).__name__
        raise
    finally:
        if proc is not None:
            try:
                stop(proc)
            except Exception:
                status = "worker exit unconfirmed"
        attempts = indices("start")
        closed = None
        try:
            _, closed = device(release, None, False)
        except Exception:
            status = "device return unconfirmed"
        if now() - begin > SUITE*SECOND or time.time() >= release["until"]:
            status = "return after deadline"
        publish(RECORD / "observations.json", records)
        publish(RECORD / "terminal.json", dict(status=status, observations=len(records),
                returncode=proc.returncode if proc else None, mono=now(), utc=time.time(),
                attempted=attempts, valid=indices("valid"), not_started=[i for i in range(SLOTS) if i not in attempts],
                released=closed is not None and (proc is None or proc.returncode is not None), gpu=closed))
    return status


if __name__ == "__main__":
    os.umask(0o077)
    require(os.environ.get("CODEX_THREAD_ID") == "01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c", "owner")
    require(RUN.parent.resolve() == RUN.parent and RUN.parent.stat().st_mode & 0o077 == 0, "private root")
    release = release_check()
    volume(admission=True)
    device(release, None, True)
    lock_fd = os.open(LOCK, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        outcome = supervise(release, lock_fd)
    finally:
        os.close(lock_fd)
    print(outcome)
    sys.exit(0 if outcome == "complete" else 1)
