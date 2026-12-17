"""WP-0063 eld-owner-probe offline record checks. Python 3.12 stdlib only, no model, no device.

Reads pinned blobs from the archive commit through `git show`, so working-tree edits cannot
change the inputs. Run from the repository root:

    python -I -B docs/research/WP-0063/claude/record_checks.py

Checks
  R1  WP-0056 device-busy proxy per ordinary row (mean nvidia-smi utilization x outer wall).
  R2  WP-0056 thread CPU / wall, kernel share, and GetThreadTimes tick quantization.
  R3  WP-0056 adjacent-row page-time differences (order of execution).
  R4  WP-0055 row order, explicit observer costs and the residual B-A difference.
  R5  Model source copies against the pinned manifest git blob SHA-1 values.
"""
import hashlib
import json
import statistics as st
import subprocess

ARCH = "287db652faf967524798ed21b44e5fc6cc62688f"
W56 = "docs/research/WP-0056/evidence/"
W55 = "docs/research/WP-0055/evidence/"
TICK = 1 / 64          # 15.625 ms, the default Windows clock tick


def raw(path):
    return subprocess.run(["git", "show", f"{ARCH}:{path}"], capture_output=True, check=True).stdout


def blob(path):
    return json.loads(raw(path))


def r1_r2_r3():
    samples = blob(W56 + "gpu-samples.json")
    rows = {r["row"]: r for r in blob(W56 + "summary.json")["rows"]}
    marks = [(7, 8), (9, 10), (11, 12), (13, 14), (15, 16), (17, 18)]
    print("R1/R2  row  wall_s  n  util_mean  busy_s  other_s  ms/token  thr_cpu/wall  kern_share  tick_ok  utils")
    walls = []
    for i, (s, e) in enumerate(marks, 1):
        name = f"0{i}-A{i}"
        a = blob(W56 + f"progress/{s:02d}-{name}-start.json")["ns"]
        b = blob(W56 + f"progress/{e:02d}-{name}-end.json")["ns"]
        u = [x["utilization_pct"] for x in samples if x["query_begin_ns"] >= a and x["query_end_ns"] <= b]
        r = rows[name]
        wall = r["outer_ns"] / 1e9
        walls.append(wall)
        c = r["cpu_delta_s"]
        thr = c["thread_user_s"] + c["thread_kernel_s"]
        tick_ok = all(abs(v / TICK - round(v / TICK)) < 1e-9 for v in c.values())
        m = st.mean(u)
        print(f"       {name} {wall:7.3f} {len(u):2d} {m:8.3f} {m / 100 * wall:7.3f} {wall * (1 - m / 100):7.3f}"
              f" {wall / r['tokens'] * 1e3:8.2f} {thr / wall:12.3f} {c['thread_kernel_s'] / thr:10.3f} {tick_ok!s:>7}  {u}")
    print("R3     adjacent differences (s, fraction of earlier row)")
    for i in range(1, len(walls)):
        d = walls[i] - walls[i - 1]
        print(f"       A{i}->A{i + 1} {d:+.3f} {d / walls[i - 1]:+.4f}")


def r4():
    print("R4     WP-0055 row order and clocks")
    for name in ("01-A1", "02-B1", "03-B2", "04-A2"):
        w = blob(W55 + f"{name}/window-001.json")
        m = w["clock_marks_ns"]
        line = f"       {name} native_ms={w['native_infer_ms']} post_first_ms={(m['generate_end'] - m['first_token']) / 1e6:.1f}"
        if "B" in name:
            o = blob(W55 + f"{name}/observer.json")
            win = (o["window"]["end_ns"] - o["window"]["start_ns"]) / 1e6
            line += (f" window_ms={win:.1f} start_ms={o['window']['profiler_start_cost_ns'] / 1e6:.1f}"
                     f" stop_ms={o['window']['profiler_stop_cost_ns'] / 1e6:.1f}"
                     f" export_ms={(o.get('trace') or {}).get('export_ns', 0) / 1e6:.1f}")
        print(line)


def r5():
    manifest = blob("workers/local_ocr/manifests/model-files.json")
    print("R5     model source copies vs manifest git_blob_sha1")
    for f in manifest["files"]:
        name = "research/astra/sources/hf-" + f["path"].rsplit("/", 1)[-1] + ".txt"
        try:
            data = raw(name)
        except subprocess.CalledProcessError:
            if f["path"].endswith((".py", ".json")):
                print(f"       {f['path']}: not in tree")
            continue
        sha1 = hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()
        print(f"       {f['path']}: {'match' if sha1 == f['git_blob_sha1'] else 'MISMATCH'}")


if __name__ == "__main__":
    r1_r2_r3()
    r4()
    r5()
