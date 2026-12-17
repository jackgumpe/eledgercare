"""Independent offline stdlib verification of WP-0063 CPU-time bounds.

Reads pinned WP-0056 raw clock/CPU records, the WP-0015 dense reference,
and docs/coordination/WP-0063/inputs.json inside the local checkout.
Computes exact rational (fractions.Fraction) nested intervals, identity
checks, single-row and coupled cumulative-reading bounds across
epsilon in {0, 1/64, 0.1, 1, 1.5} s, critical thresholds, infeasibility
checks, constructive tightness witnesses, and counterexamples.

Offline CPU-only Python 3.12 stdlib. Run with `python -B`.
"""
from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

EXPECTED_RESERVATION = "88192834986a58f837c948a0dd66df49367a7d6d"
EXPECTED_ARCHIVE = "287db652faf967524798ed21b44e5fc6cc62688f"
EXPECTED_WP56_CANDIDATE = "4ea37b302544de47595ce5aa4073a8d33fd456ee"

MEASURED_ROWS = ("01-A1", "02-A2", "03-A3", "04-A4", "05-A5", "06-A6")
ALL_ROWS = ("00-warmup",) + MEASURED_ROWS
REF_REL = "docs/research/WP-0015/carbon-evidence/carbon-dense-ab/segment-01-native/02-dense-native"
INPUTS_REL = "docs/coordination/WP-0063/inputs.json"
WP56_REL = "docs/research/WP-0056/evidence"
WP55_OBS_REL = "docs/research/WP-0055/evidence/observations.json"

CPU_FIELDS = ("process_user_s", "process_kernel_s", "thread_user_s", "thread_kernel_s")
RAW_PARITY_KEYS = (
    "page",
    "points",
    "rgb_sha256",
    "width",
    "height",
    "source_sha256",
    "raw_output",
    "token_ids",
    "token_classes",
    "token_count",
)
EPS_LIST = (Fraction(0), Fraction(1, 10), Fraction(1), Fraction(3, 2))
TICK = Fraction(1, 64)
NS = 1_000_000_000


def fmt_dec(val: Fraction, places: int = 7) -> str:
    """Format an exact Fraction rounded half-up to `places` decimal digits."""
    sign = "-" if val < 0 else ""
    a = abs(val)
    scale = 10**places
    q, r = divmod(a.numerator * scale, a.denominator)
    if 2 * r >= a.denominator:
        q += 1
    whole, frac = divmod(q, scale)
    if places == 0:
        return f"{sign}{whole}"
    return f"{sign}{whole}.{frac:0{places}d}"


def fmt_pct(val: Fraction, places: int = 4) -> str:
    return fmt_dec(val * 100, places)


def fmt_ms(val: Fraction, places: int = 4) -> str:
    return fmt_dec(val * 1000, places)


def f_obj(val: Fraction, places: int = 7) -> dict[str, str]:
    return {"exact": f"{val.numerator}/{val.denominator}", "dec": fmt_dec(val, places)}


def is_strict_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_out(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args],
        stderr=subprocess.STDOUT,
        text=True,
    ).strip()


def load_json_exact(path: Path) -> Any:
    return json.loads(path.read_bytes().decode("utf-8"), parse_float=Decimal)


def dec_to_frac(d: Decimal | int) -> Fraction:
    return Fraction(d) if isinstance(d, int) else Fraction(str(d))


# ------------------------------------------------------------ exact LP solver
def solve_lp_min(
    c: list[Fraction],
    a_ub: list[list[Fraction]],
    b_ub: list[Fraction],
) -> tuple[str, Fraction | None, list[Fraction] | None, list[Fraction] | None]:
    """Exact two-phase simplex (Bland's rule) for min c^T x s.t. A x <= b, x >= 0.

    Returns (status, obj, x, y) where dual y >= 0 satisfies A^T y + c >= 0
    and -b^T y == obj when status == 'optimal'.
    """
    m = len(b_ub)
    n = len(c)
    cols = n + m
    arts: list[int] = []
    basis: list[int] = []
    prepared = []
    for i in range(m):
        bi = Fraction(b_ub[i])
        ai = [Fraction(v) for v in a_ub[i]]
        if bi >= 0:
            prepared.append((ai, i, Fraction(1), -1, bi))
            basis.append(n + i)
        else:
            art = cols + len(arts)
            arts.append(art)
            prepared.append(([-v for v in ai], i, Fraction(-1), art, -bi))
            basis.append(art)
    tot = cols + len(arts)
    tab = [[Fraction(0)] * (tot + 1) for _ in range(m + 1)]
    for i, (ai, si, sgn, art, rhs) in enumerate(prepared):
        row = tab[i]
        for j, v in enumerate(ai):
            if v:
                row[j] = v
        row[n + si] = sgn
        if art >= 0:
            row[art] = Fraction(1)
        row[tot] = rhs

    def pivot(r: int, col: int) -> None:
        row_r = tab[r]
        inv = Fraction(1) / row_r[col]
        for j in range(tot + 1):
            if row_r[j]:
                row_r[j] *= inv
        for i in range(m + 1):
            if i == r:
                continue
            row_i = tab[i]
            fac = row_i[col]
            if fac:
                for j in range(tot + 1):
                    if row_r[j]:
                        row_i[j] -= fac * row_r[j]
        basis[r] = col

    def run_simplex(limit: int) -> str:
        obj_row = tab[m]
        while True:
            enter = -1
            for j in range(limit):
                if obj_row[j] < 0:
                    enter = j
                    break
            if enter == -1:
                return "optimal"
            leave = -1
            best: Fraction | None = None
            for i in range(m):
                a_ie = tab[i][enter]
                if a_ie > 0:
                    ratio = tab[i][tot] / a_ie
                    if leave == -1 or ratio < best or (ratio == best and basis[i] < basis[leave]):
                        best = ratio
                        leave = i
            if leave == -1:
                return "unbounded"
            pivot(leave, enter)

    if arts:
        for art in arts:
            tab[m][art] = Fraction(1)
        for i in range(m):
            if basis[i] >= cols:
                for j in range(tot + 1):
                    if tab[i][j]:
                        tab[m][j] -= tab[i][j]
        st = run_simplex(tot)
        assert st == "optimal"
        if -tab[m][tot] > 0:
            return "infeasible", None, None, None
        for i in range(m):
            if basis[i] >= cols:
                for j in range(cols):
                    if tab[i][j] != 0:
                        pivot(i, j)
                        break

    tab[m] = [Fraction(0)] * (tot + 1)
    for j in range(n):
        tab[m][j] = Fraction(c[j])
    for i in range(m):
        cb = tab[m][basis[i]] if basis[i] < cols else Fraction(0)
        if cb:
            row_i = tab[i]
            for j in range(tot + 1):
                if row_i[j]:
                    tab[m][j] -= cb * row_i[j]
    st = run_simplex(cols)
    if st != "optimal":
        return st, None, None, None
    x = [Fraction(0)] * n
    for i in range(m):
        if basis[i] < n:
            x[basis[i]] = tab[i][tot]
    y = [tab[m][n + i] for i in range(m)]
    return "optimal", -tab[m][tot], x, y


def verify_lp_certificate(
    c: list[Fraction],
    a_ub: list[list[Fraction]],
    b_ub: list[Fraction],
    obj: Fraction,
    x: list[Fraction],
    y: list[Fraction],
) -> None:
    n = len(c)
    m = len(b_ub)
    assert all(v >= 0 for v in x), "primal negativity"
    for i in range(m):
        lhs = sum(a_ub[i][j] * x[j] for j in range(n))
        assert lhs <= b_ub[i], f"primal constraint {i} violated"
    assert sum(c[j] * x[j] for j in range(n)) == obj, "primal objective mismatch"
    assert all(v >= 0 for v in y), "dual negativity"
    for j in range(n):
        rc = sum(a_ub[i][j] * y[i] for i in range(m)) + c[j]
        assert rc >= 0, f"dual constraint {j} violated"
    assert -sum(b_ub[i] * y[i] for i in range(m)) == obj, "strong duality mismatch"


# ------------------------------------------------------------ single-row math
def row_bounds(bracket_m: Fraction, decode_d: Fraction, c_hat: Fraction, delta: Fraction) -> dict[str, Any]:
    """Exact single-row projection of the CPU-bound polytope onto x in [t1, t2]."""
    if delta < 0:
        raise ValueError("delta must be nonnegative")
    if decode_d < 0 or bracket_m < decode_d:
        return {"structural_valid": False, "feasible": False, "reason": "non_nested_bracket"}
    comp_k = bracket_m - decode_d
    delta_min = max(Fraction(0), -c_hat, c_hat - bracket_m)
    feasible = delta >= delta_min
    lo = max(Fraction(0), c_hat - delta - comp_k)
    hi = min(decode_d, c_hat + delta)
    assert feasible == (lo <= hi)
    if not feasible:
        reason = "exceeds_bracket_cap" if c_hat > bracket_m + delta else "below_zero_cap"
        return {
            "structural_valid": True,
            "feasible": False,
            "reason": reason,
            "delta_min": delta_min,
            "raw_lo": lo,
            "raw_hi": hi,
        }
    return {
        "structural_valid": True,
        "feasible": True,
        "delta_min": delta_min,
        "lo": lo,
        "hi": hi,
        "width": hi - lo,
        "n_min": decode_d - hi,
        "n_max": decode_d - lo,
        "lo_share": (lo / decode_d) if decode_d > 0 else None,
        "hi_share": (hi / decode_d) if decode_d > 0 else None,
        "outside_cpu_min": max(Fraction(0), c_hat - delta - decode_d),
    }


def construct_single_row_witnesses(
    ms: Fraction,
    sb: Fraction,
    t1: Fraction,
    t2: Fraction,
    se: Fraction,
    me: Fraction,
    c_hat: Fraction,
    delta: Fraction,
) -> tuple[dict[str, Fraction], dict[str, Fraction]]:
    """Construct and verify exact feasible witnesses for L(delta) and U(delta)."""
    bracket_m = me - ms
    decode_d = t2 - t1
    comp_k = bracket_m - decode_d
    bnd = row_bounds(bracket_m, decode_d, c_hat, delta)
    assert bnd["feasible"], "cannot witness infeasible instance"
    lo, hi = bnd["lo"], bnd["hi"]

    p_max = t1 - ms
    q_max = me - t2
    assert p_max + q_max == comp_k

    # Lower witness: set t_b = ms, t_a = me so full complement K is available.
    c_lo_tot = max(Fraction(0), c_hat - delta)
    out_lo = c_lo_tot - lo
    x_pre_lo = min(out_lo, p_max)
    x_post_lo = out_lo - x_pre_lo
    w_lo = {
        "t_b": ms,
        "t_a": me,
        "x_pre": x_pre_lo,
        "x": lo,
        "x_post": x_post_lo,
        "c_true": c_lo_tot,
        "err": c_hat - c_lo_tot,
    }

    # Upper witness: set t_b = ms, t_a = me; absorb any overflow c_hat - delta - D outside.
    c_hi_tot = max(hi, c_hat - delta)
    if c_hi_tot > c_hat + delta:
        c_hi_tot = c_hat + delta
    out_hi = c_hi_tot - hi
    x_pre_hi = min(out_hi, p_max)
    x_post_hi = out_hi - x_pre_hi
    w_hi = {
        "t_b": ms,
        "t_a": me,
        "x_pre": x_pre_hi,
        "x": hi,
        "x_post": x_post_hi,
        "c_true": c_hi_tot,
        "err": c_hat - c_hi_tot,
    }

    for w in (w_lo, w_hi):
        assert ms <= w["t_b"] <= sb
        assert se <= w["t_a"] <= me
        assert Fraction(0) <= w["x_pre"] <= t1 - w["t_b"]
        assert Fraction(0) <= w["x"] <= t2 - t1
        assert Fraction(0) <= w["x_post"] <= w["t_a"] - t2
        assert w["x_pre"] + w["x"] + w["x_post"] == w["c_true"]
        assert abs(c_hat - w["c_true"]) <= delta
        assert w["err"] == c_hat - w["c_true"]
    return w_lo, w_hi


# ------------------------------------------------------------ coupled LP
def build_coupled_lp(recs: list[dict[str, Any]], eps: Fraction) -> tuple[list[list[Fraction]], list[Fraction]]:
    """Build exact coupled cumulative-reading LP (M2c) for an ordered list of rows.

    Variables (5 * k, all >= 0):
      0..k-1       u_b[i] = t_b[i] - ms[i] in [0, sb[i] - ms[i]]
      k..2k-1      u_a[i] = t_a[i] - se[i] in [0, me[i] - se[i]]
      2k..3k-1     e_b[i] = C_b[i] - (Chat_b[i] - eps) in [0, 2*eps]
      3k..4k-1     e_a[i] = C_a[i] - (Chat_a[i] - eps) in [0, 2*eps]
      4k..5k-1     x[i] in [0, D[i]]
    """
    k = len(recs)
    nvars = 5 * k
    a_ub: list[list[Fraction]] = []
    b_ub: list[Fraction] = []

    def add(terms: list[tuple[int, int]], rhs: Fraction) -> None:
        row = [Fraction(0)] * nvars
        for idx, coef in terms:
            row[idx] += coef
        a_ub.append(row)
        b_ub.append(rhs)

    for i, r in enumerate(recs):
        ub, ua, eb, ea, xi = i, k + i, 2 * k + i, 3 * k + i, 4 * k + i
        add([(ub, 1)], r["sb"] - r["ms"])
        add([(ua, 1)], r["me"] - r["se"])
        add([(eb, 1)], 2 * eps)
        add([(ea, 1)], 2 * eps)
        add([(xi, 1)], r["D"])
        # C_a[i] - C_b[i] - x[i] >= 0
        add([(ea, -1), (eb, 1), (xi, 1)], r["chat_tot"])
        # C_a[i] - C_b[i] - x[i] <= t_a[i] - t_b[i] - D[i]
        add([(ea, 1), (eb, -1), (xi, -1), (ua, -1), (ub, 1)], (r["se"] - r["ms"] - r["D"]) - r["chat_tot"])
    for i in range(k - 1):
        r0, r1 = recs[i], recs[i + 1]
        ub1, ua0, eb1, ea0 = i + 1, k + i, 2 * k + i + 1, 3 * k + i
        gap_c = r1["cb_tot"] - r0["ca_tot"]
        # C_b[i+1] - C_a[i] >= 0
        add([(eb1, -1), (ea0, 1)], gap_c)
        # C_b[i+1] - C_a[i] <= t_b[i+1] - t_a[i]
        add([(eb1, 1), (ea0, -1), (ub1, -1), (ua0, 1)], (r1["ms"] - r0["se"]) - gap_c)
    return a_ub, b_ub


def solve_coupled_obj(
    recs: list[dict[str, Any]],
    eps: Fraction,
    x_weights: list[Fraction],
) -> tuple[Fraction, Fraction]:
    """Return exact verified (min, max) of sum_i x_weights[i] * x[i]."""
    k = len(recs)
    a_ub, b_ub = build_coupled_lp(recs, eps)
    c_min = [Fraction(0)] * (4 * k) + list(x_weights)
    st1, o1, x1, y1 = solve_lp_min(c_min, a_ub, b_ub)
    assert st1 == "optimal" and o1 is not None and x1 is not None and y1 is not None
    verify_lp_certificate(c_min, a_ub, b_ub, o1, x1, y1)
    c_max = [-v for v in c_min]
    st2, o2, x2, y2 = solve_lp_min(c_max, a_ub, b_ub)
    assert st2 == "optimal" and o2 is not None and x2 is not None and y2 is not None
    verify_lp_certificate(c_max, a_ub, b_ub, o2, x2, y2)
    return o1, -o2


# ------------------------------------------------------------ data loading
def load_wp56_row(base: Path, name: str, start_seq: int) -> dict[str, Any]:
    ps_obj = load_json_exact(base / f"progress/{start_seq:02d}-{name}-start.json")
    pe_obj = load_json_exact(base / f"progress/{start_seq + 1:02d}-{name}-end.json")
    call = load_json_exact(base / f"rows/{name}.call.json")
    win = load_json_exact(base / f"rows/{name}/window-001.json")
    raw = load_json_exact(base / f"rows/{name}/raw-001.json")
    page = load_json_exact(base / f"rows/{name}/page-001.json")
    pred = load_json_exact(base / f"rows/{name}/prediction.json")
    cpu = load_json_exact(base / f"cpu/{name}.cpu.json")
    cpu_float = json.loads((base / f"cpu/{name}.cpu.json").read_bytes().decode("utf-8"))
    marks = win["clock_marks_ns"]

    def ns_f(v: int) -> Fraction:
        assert is_strict_int(v)
        return Fraction(v, NS)

    chain_ns = [
        ("prog_start", ps_obj["ns"]),
        ("sync_begin", call["sync_begin_ns"]),
        ("page_begin", call["page_begin_ns"]),
        ("engine_begin", win["engine_begin_ns"]),
        ("build_inputs_start", marks["build_inputs_start"]),
        ("build_inputs_end", marks["build_inputs_end"]),
        ("generate_start", marks["generate_start"]),
        ("vision_start_start", marks["vision_start_start"]),
        ("vision_start_end", marks["vision_start_end"]),
        ("vision_end_start", marks["vision_end_start"]),
        ("vision_end_end", marks["vision_end_end"]),
        ("first_token", marks["first_token"]),
        ("last_token", marks["last_token"]),
        ("generate_end", marks["generate_end"]),
        ("engine_end", win["engine_end_ns"]),
        ("page_end", call["page_end_ns"]),
        ("sync_end", call["sync_end_ns"]),
        ("prog_end", pe_obj["ns"]),
    ]

    ms = ns_f(ps_obj["ns"])
    sb = ns_f(call["sync_begin_ns"])
    pb = ns_f(call["page_begin_ns"])
    eb = ns_f(win["engine_begin_ns"])
    gs = ns_f(marks["generate_start"])
    t1 = ns_f(marks["first_token"])
    tl = ns_f(marks["last_token"])
    t2 = ns_f(marks["generate_end"])
    ee = ns_f(win["engine_end_ns"])
    pe = ns_f(call["page_end_ns"])
    se = ns_f(call["sync_end_ns"])
    me = ns_f(pe_obj["ns"])

    cb_u = dec_to_frac(cpu["before"]["thread_user_s"])
    cb_k = dec_to_frac(cpu["before"]["thread_kernel_s"])
    ca_u = dec_to_frac(cpu["after"]["thread_user_s"])
    ca_k = dec_to_frac(cpu["after"]["thread_kernel_s"])
    pb_u = dec_to_frac(cpu["before"]["process_user_s"])
    pb_k = dec_to_frac(cpu["before"]["process_kernel_s"])
    pa_u = dec_to_frac(cpu["after"]["process_user_s"])
    pa_k = dec_to_frac(cpu["after"]["process_kernel_s"])

    du = ca_u - cb_u
    dk = ca_k - cb_k
    dt = du + dk
    pu = pa_u - pb_u
    pk = pa_k - pb_k
    dp = pu + pk

    return {
        "row": name,
        "ps_obj": ps_obj,
        "pe_obj": pe_obj,
        "call": call,
        "win": win,
        "raw": raw,
        "page": page,
        "pred": pred,
        "cpu": cpu,
        "cpu_float": cpu_float,
        "chain_ns": chain_ns,
        "ms": ms,
        "sb": sb,
        "pb": pb,
        "eb": eb,
        "gs": gs,
        "t1": t1,
        "tl": tl,
        "t2": t2,
        "ee": ee,
        "pe": pe,
        "se": se,
        "me": me,
        "M": me - ms,
        "O": se - sb,
        "D": t2 - t1,
        "K": (me - ms) - (t2 - t1),
        "K_out": (se - sb) - (t2 - t1),
        "L_lead": sb - ms,
        "L_pre": t1 - sb,
        "R_post": se - t2,
        "R_tail": me - se,
        "cb_u": cb_u,
        "cb_k": cb_k,
        "ca_u": ca_u,
        "ca_k": ca_k,
        "cb_tot": cb_u + cb_k,
        "ca_tot": ca_u + ca_k,
        "du": du,
        "dk": dk,
        "chat_tot": dt,
        "pu": pu,
        "pk": pk,
        "phat_tot": dp,
        "other_u": pu - du,
        "other_k": pk - dk,
        "other_tot": dp - dt,
    }


def run_all(root: Path, check_git: bool = True) -> tuple[dict[str, Any], str]:
    out: dict[str, Any] = {}
    lines: list[str] = []

    def say(s: str = "") -> None:
        lines.append(s)

    base = root / WP56_REL
    inputs = load_json_exact(root / INPUTS_REL)
    summary = load_json_exact(base / "summary.json")
    preflight = load_json_exact(base / "suite-preflight.json")
    ref_dir = root / REF_REL
    ref_win = load_json_exact(ref_dir / "window-001.json")
    ref_raw = load_json_exact(ref_dir / "raw-001.json")
    ref_page = load_json_exact(ref_dir / "page-001.json")

    say("WP-0063 independent bounds and counterexample verification")
    say(f"Python {sys.version.split()[0]} (stdlib only, dont_write_bytecode={sys.flags.dont_write_bytecode})")
    say("")

    # 1. Pins and digests
    assert inputs["archive"] == EXPECTED_ARCHIVE
    assert summary["candidate"] == EXPECTED_WP56_CANDIDATE
    pin_info: dict[str, Any] = {"git_checked": check_git, "archive": EXPECTED_ARCHIVE}
    if check_git:
        head = git_out(root, "rev-parse", "HEAD")
        branch = git_out(root, "rev-parse", "--abbrev-ref", "HEAD")
        for sec in ("git_objects", "ordinary"):
            for rel, exp in inputs[sec].items():
                assert git_out(root, "rev-parse", f"HEAD:{rel}") == exp, f"HEAD mismatch {rel}"
                assert git_out(root, "rev-parse", f"{EXPECTED_ARCHIVE}:{rel}") == exp, f"archive mismatch {rel}"
                if sec == "ordinary":
                    assert git_out(root, "hash-object", rel) == exp, f"worktree mismatch {rel}"
        diff_stock = git_out(root, "diff", EXPECTED_WP56_CANDIDATE, "HEAD", "--", "docs/research/WP-0056/stock.py")
        assert diff_stock == "", "stock.py differs from WP-0056 candidate"
        pin_info.update(
            head=head,
            branch=branch,
            head_matches_reservation=(head == EXPECTED_RESERVATION),
            git_objects_verified=len(inputs["git_objects"]),
            ordinary_verified=len(inputs["ordinary"]),
            stock_matches_candidate=True,
        )
    sha_checked = 0
    for rel, exp in summary["raw_artifact_sha256"].items():
        assert sha256_file(base / rel) == exp, f"summary sha256 mismatch {rel}"
        sha_checked += 1
    for name, exp in preflight["harness_sha256"].items():
        assert sha256_file(root / "docs/research/WP-0055/harness" / name) == exp, f"harness sha mismatch {name}"
    for rel, exp in preflight["reused_sha256"].items():
        assert sha256_file(root / rel) == exp, f"reused sha mismatch {rel}"
    pin_info["summary_sha256_verified"] = sha_checked
    pin_info["harness_sha256_verified"] = len(preflight["harness_sha256"])
    pin_info["reused_sha256_verified"] = len(preflight["reused_sha256"])
    out["pins"] = pin_info

    say("[1] Pins and digests")
    if check_git:
        say(f"  branch={pin_info['branch']} head={pin_info['head']} matches_reservation={pin_info['head_matches_reservation']}")
        say(f"  git_objects={pin_info['git_objects_verified']} ordinary={pin_info['ordinary_verified']} mismatches=0 stock_matches_candidate=True")
    say(f"  summary_sha256={sha_checked} harness_sha256={pin_info['harness_sha256_verified']} reused_sha256={pin_info['reused_sha256_verified']} mismatches=0")
    say("")

    # 2. Load rows, identity, 64 Hz ticks, nested clocks
    all_recs = [load_wp56_row(base, name, 5 + 2 * i) for i, name in enumerate(ALL_ROWS)]
    warmup = all_recs[0]
    recs = all_recs[1:]
    suite_end = load_json_exact(base / "progress/19-suite-end.json")

    tick_count = 0
    for r in all_recs:
        assert r["ps_obj"]["pid"] == r["pe_obj"]["pid"] == r["cpu"]["pid"] == 23024
        assert r["ps_obj"]["tid"] == r["pe_obj"]["tid"] == r["cpu"]["tid"] == 28840
        for side in ("before", "after"):
            for fld in CPU_FIELDS:
                fr = dec_to_frac(r["cpu"][side][fld])
                assert (fr * 64).denominator == 1, f"not 1/64 multiple {r['row']} {side} {fld}"
                ticks = int(fr * 64)
                assert (ticks * 156250) * 1e-7 == r["cpu_float"][side][fld], "binary64 roundtrip mismatch"
                tick_count += 1
        # Exact accounting identities
        assert r["M"] == r["D"] + r["K"]
        assert r["K"] == r["K_out"] + r["L_lead"] + r["R_tail"]
        assert r["chat_tot"] == r["du"] + r["dk"]
        assert r["phat_tot"] == r["chat_tot"] + r["other_tot"]
        assert r["other_tot"] == r["other_u"] + r["other_k"]
        # 18-point timestamp chain and 100 ns grid
        for lbl, ts in r["chain_ns"]:
            assert ts % 100 == 0, f"not 100 ns grid {r['row']} {lbl}"
        for (l0, v0), (l1, v1) in zip(r["chain_ns"], r["chain_ns"][1:]):
            assert v0 < v1, f"non-increasing {r['row']} {l0} {l1}"
        # Duration-only nesting
        clk = r["call"]["clocks"]
        m = r["win"]["clock_marks_ns"]
        assert dec_to_frac(clk["outer_sync_s"]) == r["O"]
        assert dec_to_frac(clk["inner_page_sync_s"]) == r["pe"] - r["pb"]
        assert dec_to_frac(clk["engine_s"]) == r["ee"] - r["eb"]
        assert dec_to_frac(clk["post_first_s"]) == r["D"]
        assert dec_to_frac(clk["first_token_after_generate_start_s"]) == r["t1"] - r["gs"]
        assert dec_to_frac(clk["native_infer_s"]) == Fraction(r["win"]["native_infer_ms"], 1000)
        gen_s = r["t2"] - r["gs"]
        assert r["D"] < gen_s < dec_to_frac(clk["native_infer_s"]) < (r["ee"] - r["eb"])
        assert (r["ee"] - r["eb"]) < dec_to_frac(clk["page_elapsed_s"]) < (r["pe"] - r["pb"]) < r["O"] < r["M"]
        assert r["win"]["vram"] == {"cuda_max_allocated_bytes": 7293321728 if r["row"] == "00-warmup" else 7293326848,
                                    "cuda_max_reserved_bytes": 7480541184}

    assert suite_end["ns"] % 100 == 0 and suite_end["pid"] == 23024
    for r0, r1 in zip(all_recs, all_recs[1:]):
        assert r0["me"] < r1["ms"]
        assert r0["ca_u"] <= r1["cb_u"] and r0["ca_k"] <= r1["cb_k"]
    assert all_recs[-1]["me"] < Fraction(suite_end["ns"], NS)

    # Measured-row parity and summary.json match
    sum_by_row = {entry["row"]: entry for entry in summary["rows"]}
    for r in recs:
        win, raw, page, pred, call = r["win"], r["raw"], r["page"], r["pred"], r["call"]
        assert win["window_token_ids"] == ref_win["window_token_ids"] and len(win["window_token_ids"]) == 363
        assert win["raw_output"] == ref_win["raw_output"]
        assert win["finish_reason"] == "stop"
        assert win["num_pages_out"] == win["expected_pages"] == 1
        assert win["prompt_len"] == 279 and win["visual_tokens"] == 273 and win["forward_count"] == 364
        assert win["kernel_path"] == "triton_import_failed_dense_fallback"
        assert (win["triton_starts"], win["triton_none_returns"], win["dense_starts"]) == (12, 12, 12)
        assert win["wp55_common_calls"] == {"ngram_guard": 364, "page_guard": 364, "stream_put": 363}
        assert win["native_call_kwargs"] == ref_win["native_call_kwargs"] and win["prompt"] == ref_win["prompt"]
        assert page == ref_page and pred == {"source_sha256": ref_win["source_sha256"], "pages": [ref_page]}
        assert all(raw[k] == ref_raw[k] for k in RAW_PARITY_KEYS)
        assert call["arm"] == "A" and call["observed"] is False and call["status"] == "completed" and call["error"] is None
        assert call["tool3_before"] is None and call["tool4_before"] is None
        assert call["tool3_after"] is None and call["tool4_after"] is None
        assert call["dash_infer_on_after"] is False
        assert call["reserved_before_native_bytes"] == 7480541184 == call["reserved_after_native_bytes"]
        sr = sum_by_row[r["row"]]
        assert Fraction(sr["outer_ns"], NS) == r["O"]
        assert Fraction(sr["post_first_ns"], NS) == r["D"]
        assert dec_to_frac(sr["cpu_delta_s"]["thread_user_s"]) == r["du"]
        assert dec_to_frac(sr["cpu_delta_s"]["thread_kernel_s"]) == r["dk"]
        assert dec_to_frac(sr["cpu_delta_s"]["process_user_s"]) == r["pu"]
        assert dec_to_frac(sr["cpu_delta_s"]["process_kernel_s"]) == r["pk"]

    min_o = min(r["O"] for r in recs)
    max_o = max(r["O"] for r in recs)
    assert Fraction(summary["min_ns"], NS) == min_o
    assert Fraction(summary["span_ns"], NS) == max_o - min_o
    assert 20 * (max_o - min_o) > min_o

    out["identity"] = {
        "pid": 23024,
        "tid": 28840,
        "measured_rows_exact_parity": 6,
        "cpu_readings_exact_1_over_64_and_binary64": tick_count,
        "all_timestamps_100ns_grid": True,
        "strict_18_point_nesting_all_rows": True,
        "cross_row_monotonic": True,
        "summary_json_reconciled": True,
        "tokens": 363,
        "forwards": 364,
        "prompt_len": 279,
        "visual_tokens": 273,
        "peak_reserved_bytes": 7480541184,
        "peak_allocated_bytes_measured": 7293326848,
        "guard_calls": {"ngram_guard": 364, "page_guard": 364, "stream_put": 363},
    }

    say("[2] Identity and raw intervals")
    say(f"  pid=23024 tid=28840 parity=6/6 exact_1/64_readings={tick_count}/56 100ns_grid=True nesting=18/18")
    say("  row     M_s         O_s         D_s         K_s        K_out_s    M-O_ms   u_s        k_s        c_hat_s    p_hat_s    other_s   M-c_hat_s")
    row_table = []
    for r in recs:
        say(
            f"  {r['row']}  {fmt_dec(r['M'],7)}  {fmt_dec(r['O'],7)}  {fmt_dec(r['D'],7)}  "
            f"{fmt_dec(r['K'],7)}  {fmt_dec(r['K_out'],7)}  {fmt_ms(r['M']-r['O'],4)}  "
            f"{fmt_dec(r['du'],6)}  {fmt_dec(r['dk'],6)}  {fmt_dec(r['chat_tot'],6)}  "
            f"{fmt_dec(r['phat_tot'],6)}  {fmt_dec(r['other_tot'],6)}  {fmt_dec(r['M']-r['chat_tot'],7)}"
        )
        time_s = dec_to_frac(r["win"]["time_s"])
        gen_s = r["t2"] - r["gs"]
        row_table.append({
            "row": r["row"],
            "M": f_obj(r["M"]),
            "O": f_obj(r["O"]),
            "D": f_obj(r["D"]),
            "K": f_obj(r["K"]),
            "K_out": f_obj(r["K_out"]),
            "M_minus_O": f_obj(r["M"] - r["O"]),
            "L_lead": f_obj(r["L_lead"]),
            "sb_to_eb": f_obj(r["eb"] - r["sb"]),
            "eb_to_gs": f_obj(r["gs"] - r["eb"]),
            "gs_to_t1": f_obj(r["t1"] - r["gs"]),
            "t1_to_tl": f_obj(r["tl"] - r["t1"]),
            "tl_to_t2": f_obj(r["t2"] - r["tl"]),
            "t2_to_se": f_obj(r["R_post"]),
            "R_tail": f_obj(r["R_tail"]),
            "gen_s": f_obj(gen_s),
            "model_time_s_minus_gen_s": f_obj(time_s - gen_s),
            "du": f_obj(r["du"], 6),
            "dk": f_obj(r["dk"], 6),
            "chat_tot": f_obj(r["chat_tot"], 6),
            "pu": f_obj(r["pu"], 6),
            "pk": f_obj(r["pk"], 6),
            "phat_tot": f_obj(r["phat_tot"], 6),
            "other_u": f_obj(r["other_u"], 6),
            "other_k": f_obj(r["other_k"], 6),
            "other_tot": f_obj(r["other_tot"], 6),
            "M_minus_chat": f_obj(r["M"] - r["chat_tot"]),
            "O_minus_chat": f_obj(r["O"] - r["chat_tot"]),
            "D_minus_chat": f_obj(r["D"] - r["chat_tot"]),
        })
    out["rows"] = row_table

    say("  Sub-segments of K and D (s):")
    say("  row     L_lead     sb->eb     eb->gs     gs->t1     t1->tl      tl->t2     t2->se     R_tail     time_s-gen_ms")
    for r in recs:
        tdiff = dec_to_frac(r["win"]["time_s"]) - (r["t2"] - r["gs"])
        say(
            f"  {r['row']}  {fmt_dec(r['L_lead'],7)}  {fmt_dec(r['eb']-r['sb'],7)}  "
            f"{fmt_dec(r['gs']-r['eb'],7)}  {fmt_dec(r['t1']-r['gs'],7)}  "
            f"{fmt_dec(r['tl']-r['t1'],7)}  {fmt_dec(r['t2']-r['tl'],7)}  "
            f"{fmt_dec(r['R_post'],7)}  {fmt_dec(r['R_tail'],7)}  {fmt_ms(tdiff,3)}"
        )

    gaps = []
    say("  Inter-row gaps (ms):")
    for r0, r1 in zip(all_recs, all_recs[1:]):
        g_me_ms = r1["ms"] - r0["me"]
        g_se_sb = r1["sb"] - r0["se"]
        g_dc = r1["cb_tot"] - r0["ca_tot"]
        g_dp = (dec_to_frac(r1["cpu"]["before"]["process_user_s"]) + dec_to_frac(r1["cpu"]["before"]["process_kernel_s"])) - (
            dec_to_frac(r0["cpu"]["after"]["process_user_s"]) + dec_to_frac(r0["cpu"]["after"]["process_kernel_s"])
        )
        gaps.append({
            "pair": f"{r0['row']}->{r1['row']}",
            "me_to_ms_ms": fmt_ms(g_me_ms, 4),
            "se_to_sb_ms": fmt_ms(g_se_sb, 4),
            "thread_dC_ms": fmt_ms(g_dc, 4),
            "process_dP_ms": fmt_ms(g_dp, 4),
        })
        say(f"    {r0['row']}->{r1['row']}  me->ms={fmt_ms(g_me_ms,4)}  se->sb={fmt_ms(g_se_sb,4)}  dC_thr={fmt_ms(g_dc,4)}  dC_proc={fmt_ms(g_dp,4)}")
    out["inter_row_gaps"] = gaps
    say("")

    # 3. Single-row bounds and sensitivity (M1, M2u, M4) + invalid O comparison
    say("[3] Single-row bounds and error sensitivity")
    sens: dict[str, Any] = {}
    for model_name, mult in (("M1", 1), ("M2u", 2), ("M4", 4)):
        sens[model_name] = {}
        say(f"  Model {model_name} (delta = {mult} * eps)")
        for eps in (Fraction(0), TICK, Fraction(1, 10), Fraction(1), Fraction(3, 2)):
            delta = mult * eps
            ekey = "1/64" if eps == TICK else fmt_dec(eps, 1 if eps.denominator != 1 else 0)
            entry_rows = []
            for r in recs:
                b = row_bounds(r["M"], r["D"], r["chat_tot"], delta)
                assert b["feasible"]
                entry_rows.append({
                    "row": r["row"],
                    "lo": f_obj(b["lo"]),
                    "hi": f_obj(b["hi"]),
                    "width": f_obj(b["width"]),
                    "n_min": f_obj(b["n_min"]),
                    "n_max": f_obj(b["n_max"]),
                    "lo_pct": fmt_pct(b["lo_share"], 4),
                    "hi_pct": fmt_pct(b["hi_share"], 4),
                    "outside_cpu_min": f_obj(b["outside_cpu_min"]),
                })
            sens[model_name][ekey] = entry_rows
            if eps in EPS_LIST:
                r1, r6 = entry_rows[0], entry_rows[5]
                say(
                    f"    eps={ekey:>3} delta={fmt_dec(delta,1):>3}  "
                    f"A1=[{r1['lo']['dec']}, {r1['hi']['dec']}] ({r1['lo_pct']}%..{r1['hi_pct']}%)  "
                    f"A6=[{r6['lo']['dec']}, {r6['hi']['dec']}] ({r6['lo_pct']}%..{r6['hi_pct']}%)  "
                    f"A6_N_max={r6['n_max']['dec']}"
                )
    out["single_row_sensitivity"] = sens

    say("  Full 6-row bounds at delta=0 (valid M bracket vs invalid O bracket):")
    for r in recs:
        bm = row_bounds(r["M"], r["D"], r["chat_tot"], Fraction(0))
        bo = row_bounds(r["O"], r["D"], r["chat_tot"], Fraction(0))
        bias = bo["lo"] - bm["lo"]
        say(
            f"    {r['row']}  L={fmt_dec(bm['lo'],7)}  U={fmt_dec(bm['hi'],7)}  "
            f"share=[{fmt_pct(bm['lo_share'],4)}%, {fmt_pct(bm['hi_share'],4)}%]  "
            f"N=[{fmt_dec(bm['n_min'],7)}, {fmt_dec(bm['n_max'],7)}]  "
            f"out_min={fmt_dec(bm['outside_cpu_min'],7)}  O_bias_ms={fmt_ms(bias,4)}"
        )

    # Separate user and kernel single-row bounds at delta=0
    uk_out = {}
    for r in recs:
        bu = row_bounds(r["M"], r["D"], r["du"], Fraction(0))
        bk = row_bounds(r["M"], r["D"], r["dk"], Fraction(0))
        uk_out[r["row"]] = {
            "user_lo": f_obj(bu["lo"]),
            "user_hi": f_obj(bu["hi"]),
            "kern_lo": f_obj(bk["lo"]),
            "kern_hi": f_obj(bk["hi"]),
        }
    out["user_kernel_delta0"] = uk_out
    say("")

    # 4. Coupled cumulative-reading LP (M2c) + M4c (= M2c at 2*eps)
    say("[4] Coupled cumulative-reading LP (M2c, exact primal-dual verified)")
    m2c_out: dict[str, Any] = {}
    w_mean = [Fraction(1, 5)] * 5 + [Fraction(-1)]
    for eps in (Fraction(0), TICK, Fraction(1, 10), Fraction(1), Fraction(3, 2), Fraction(2), Fraction(3)):
        ekey = "1/64" if eps == TICK else fmt_dec(eps, 1 if eps.denominator != 1 else 0)
        indiv = {}
        for i, r in enumerate(recs):
            w = [Fraction(1 if j == i else 0) for j in range(6)]
            lo, hi = solve_coupled_obj(recs, eps, w)
            bu = row_bounds(r["M"], r["D"], r["chat_tot"], 2 * eps)
            indiv[r["row"]] = {
                "lo": f_obj(lo),
                "hi": f_obj(hi),
                "tighter_lo_than_M2u_ms": fmt_ms(lo - bu["lo"], 4),
                "tighter_hi_than_M2u_ms": fmt_ms(bu["hi"] - hi, 4),
            }
        m_lo, m_hi = solve_coupled_obj(recs, eps, w_mean)
        pairs_i6 = {}
        for i in range(5):
            w = [Fraction(1 if j == i else (-1 if j == 5 else 0)) for j in range(6)]
            plo, phi = solve_coupled_obj(recs, eps, w)
            pairs_i6[f"{recs[i]['row']}-06-A6"] = {"lo": f_obj(plo), "hi": f_obj(phi)}
        # Verify including 00-warmup does not alter mean5-x6 or A1
        w_mean_7 = [Fraction(0)] + w_mean
        w_a1_7 = [Fraction(0), Fraction(1)] + [Fraction(0)] * 5
        m7_lo, m7_hi = solve_coupled_obj(all_recs, eps, w_mean_7)
        a7_lo, a7_hi = solve_coupled_obj(all_recs, eps, w_a1_7)
        assert (m7_lo, m7_hi) == (m_lo, m_hi), f"warmup tightened mean5-x6 at eps={ekey}"
        assert (a7_lo, a7_hi) == (Fraction(indiv["01-A1"]["lo"]["exact"]), Fraction(indiv["01-A1"]["hi"]["exact"]))
        m2c_out[ekey] = {
            "rows": indiv,
            "mean5_minus_x6": {"lo": f_obj(m_lo), "hi": f_obj(m_hi)},
            "pairs_minus_x6": pairs_i6,
            "warmup_invariant": True,
        }
        say(
            f"  eps={ekey:>4}  mean5-x6=[{fmt_dec(m_lo,7)}, {fmt_dec(m_hi,7)}]  "
            f"A1-x6_lo={pairs_i6['01-A1-06-A6']['lo']['dec']}  "
            f"A1_lo_gain_ms={indiv['01-A1']['tighter_lo_than_M2u_ms']}  warmup_invariant=True"
        )
    # Check joint A1 + A2 tightening at eps=0
    s12_lo, _ = solve_coupled_obj(recs, Fraction(0), [Fraction(1), Fraction(1), Fraction(0), Fraction(0), Fraction(0), Fraction(0)])
    u12_lo = (recs[0]["chat_tot"] - recs[0]["K"]) + (recs[1]["chat_tot"] - recs[1]["K"])
    s12_gain = s12_lo - u12_lo
    assert s12_gain == (recs[1]["cb_tot"] - recs[0]["ca_tot"]) - (recs[1]["ms"] - recs[0]["me"])
    m2c_out["joint_A1_A2_gain_eps0_ms"] = fmt_ms(s12_gain, 4)
    out["M2c_coupled"] = m2c_out
    say(f"  joint A1+A2 lower-bound gain over uncoupled at eps=0: {fmt_ms(s12_gain, 4)} ms")
    say("")

    # 5. First five vs sixth contrast and critical thresholds
    say("[5] First five vs sixth contrast and critical thresholds")
    def mean(xs: list[Fraction]) -> Fraction:
        return sum(xs) / len(xs)

    def median_odd(xs: list[Fraction]) -> Fraction:
        s = sorted(xs)
        return s[len(s) // 2]

    raw_contrast = {}
    for label, fn in (
        ("M", lambda r: r["M"]),
        ("O", lambda r: r["O"]),
        ("D", lambda r: r["D"]),
        ("K", lambda r: r["K"]),
        ("K_out", lambda r: r["K_out"]),
        ("du", lambda r: r["du"]),
        ("dk", lambda r: r["dk"]),
        ("dt", lambda r: r["chat_tot"]),
        ("dp", lambda r: r["phat_tot"]),
        ("other_tot", lambda r: r["other_tot"]),
        ("other_u", lambda r: r["other_u"]),
        ("other_k", lambda r: r["other_k"]),
        ("M_minus_dt", lambda r: r["M"] - r["chat_tot"]),
        ("kern_share", lambda r: r["dk"] / r["chat_tot"]),
    ):
        v5 = [fn(r) for r in recs[:5]]
        v6 = fn(recs[5])
        m5 = mean(v5)
        med5 = median_odd(v5)
        lo5, hi5 = min(v5), max(v5)
        diff = v6 - m5
        rel = diff / m5
        raw_contrast[label] = {
            "mean5": f_obj(m5),
            "median5": f_obj(med5),
            "min5": f_obj(lo5),
            "max5": f_obj(hi5),
            "r6": f_obj(v6),
            "r6_minus_mean5": f_obj(diff),
            "r6_minus_min5": f_obj(v6 - lo5),
            "r6_minus_max5": f_obj(v6 - hi5),
            "rel_vs_mean5_pct": fmt_pct(rel, 4),
        }
        say(
            f"  {label:<10} mean5={fmt_dec(m5,7)} med5={fmt_dec(med5,7)} "
            f"[{fmt_dec(lo5,7)}, {fmt_dec(hi5,7)}] r6={fmt_dec(v6,7)} "
            f"r6-mean5={fmt_dec(diff,7)} ({fmt_pct(rel,3)}%)"
        )

    spread_o5 = (max(r["O"] for r in recs[:5]) - min(r["O"] for r in recs[:5])) / min(r["O"] for r in recs[:5])
    spread_o6 = (max_o - min_o) / min_o
    spread_d5 = (max(r["D"] for r in recs[:5]) - min(r["D"] for r in recs[:5])) / min(r["D"] for r in recs[:5])
    spread_d6 = (max(r["D"] for r in recs) - min(r["D"] for r in recs)) / min(r["D"] for r in recs)
    out["spreads"] = {
        "O_first5_pct": fmt_pct(spread_o5, 6),
        "O_all6_pct": fmt_pct(spread_o6, 6),
        "D_first5_pct": fmt_pct(spread_d5, 6),
        "D_all6_pct": fmt_pct(spread_d6, 6),
    }
    say(f"  spreads  O5={fmt_pct(spread_o5,6)}%  O6={fmt_pct(spread_o6,6)}%  D5={fmt_pct(spread_d5,6)}%  D6={fmt_pct(spread_d6,6)}%")

    mean5_d = mean([r["D"] for r in recs[:5]])
    d6 = recs[5]["D"]
    wall_drop = mean5_d - d6
    contrast_models: dict[str, Any] = {}
    say("  Bounded (mean5(x) - x6) and min5_lo - x6_hi across models:")
    for model_name, mult in (("M1", 1), ("M2u", 2), ("M4", 4)):
        contrast_models[model_name] = {}
        for eps in EPS_LIST:
            ekey = fmt_dec(eps, 1 if eps.denominator != 1 else 0)
            delta = mult * eps
            bs = [row_bounds(r["M"], r["D"], r["chat_tot"], delta) for r in recs]
            m5_lo = mean([b["lo"] for b in bs[:5]])
            m5_hi = mean([b["hi"] for b in bs[:5]])
            c_lo = m5_lo - bs[5]["hi"]
            c_hi = m5_hi - bs[5]["lo"]
            min_pair_lo = min(b["lo"] - bs[5]["hi"] for b in bs[:5])
            contrast_models[model_name][ekey] = {
                "mean5_x_lo": f_obj(m5_lo),
                "mean5_x_hi": f_obj(m5_hi),
                "diff_lo": f_obj(c_lo),
                "diff_hi": f_obj(c_hi),
                "share_of_wall_drop_lo_pct": fmt_pct(c_lo / wall_drop, 4),
                "share_of_wall_drop_hi_pct": fmt_pct(c_hi / wall_drop, 4),
                "min_pair_diff_lo": f_obj(min_pair_lo),
                "non_cpu_diff_lo": f_obj(wall_drop - c_hi),
                "non_cpu_diff_hi": f_obj(wall_drop - c_lo),
            }
            say(
                f"    {model_name:<3} eps={ekey:>3}  diff=[{fmt_dec(c_lo,7)}, {fmt_dec(c_hi,7)}]  "
                f"wall_drop_share=[{fmt_pct(c_lo/wall_drop,2)}%, {fmt_pct(c_hi/wall_drop,2)}%]  "
                f"min_pair_lo={fmt_dec(min_pair_lo,7)}"
            )
    contrast_models["M2c"] = {}
    contrast_models["M4c"] = {}
    for eps in EPS_LIST:
        ekey = fmt_dec(eps, 1 if eps.denominator != 1 else 0)
        for cname, scale in (("M2c", 1), ("M4c", 2)):
            se = eps * scale
            skey = fmt_dec(se, 1 if se.denominator != 1 else 0)
            entry = m2c_out[skey] if skey in m2c_out else None
            if entry is not None:
                c_lo = Fraction(entry["mean5_minus_x6"]["lo"]["exact"])
                c_hi = Fraction(entry["mean5_minus_x6"]["hi"]["exact"])
                min_pair_lo = min(Fraction(v["lo"]["exact"]) for v in entry["pairs_minus_x6"].values())
            else:
                c_lo, c_hi = solve_coupled_obj(recs, se, w_mean)
                min_pair_lo = min(
                    solve_coupled_obj(recs, se, [Fraction(1 if j == i else (-1 if j == 5 else 0)) for j in range(6)])[0]
                    for i in range(5)
                )
            contrast_models[cname][ekey] = {
                "diff_lo": f_obj(c_lo),
                "diff_hi": f_obj(c_hi),
                "share_of_wall_drop_lo_pct": fmt_pct(c_lo / wall_drop, 4),
                "share_of_wall_drop_hi_pct": fmt_pct(c_hi / wall_drop, 4),
                "min_pair_diff_lo": f_obj(min_pair_lo),
            }
            say(
                f"    {cname:<3} eps={ekey:>3}  diff=[{fmt_dec(c_lo,7)}, {fmt_dec(c_hi,7)}]  "
                f"wall_drop_share=[{fmt_pct(c_lo/wall_drop,2)}%, {fmt_pct(c_hi/wall_drop,2)}%]  "
                f"min_pair_lo={fmt_dec(min_pair_lo,7)}"
            )
    out["raw_contrast"] = raw_contrast
    out["bounded_contrast"] = contrast_models

    # Critical thresholds
    l0 = [r["chat_tot"] - r["K"] for r in recs]
    ml0 = mean(l0[:5])
    d_eq_pairs = {recs[i]["row"]: l0[i] - d6 for i in range(5)}
    d_eq_mean = ml0 - d6
    d_half_mean = d_eq_mean - wall_drop / 2
    d_5pct_mean = d_eq_mean - mean5_d / 20
    # Exact M2c zero-drop threshold: sum(D[:5]) + (Ca[4] - Cb[0] - 2*eps) - (me[4] - ms[0]) == 5 * D[5]
    tel5_base = sum(r["D"] for r in recs[:5]) + (recs[4]["ca_tot"] - recs[0]["cb_tot"]) - (recs[4]["me"] - recs[0]["ms"])
    eps_m2c_zero = (tel5_base - 5 * d6) / 2
    check_lo_zero, _ = solve_coupled_obj(recs, eps_m2c_zero, w_mean)
    assert check_lo_zero == 0, f"M2c zero threshold mismatch: {check_lo_zero}"
    # Check user-only and kernel-only zero-drop (uncoupled, delta_u or delta_k)
    du_zero = (mean([r["du"] - r["K"] for r in recs[:5]]) - recs[5]["du"]) / 2
    dk_zero = (mean([r["dk"] - r["K"] for r in recs[:5]]) - recs[5]["dk"]) / 2
    # Check M2c A1-x6 zero-drop threshold (A1_lo gains 10.0539 ms over uncoupled)
    a1_gain = (recs[1]["cb_tot"] - recs[0]["ca_tot"]) - (recs[1]["sb"] - recs[0]["me"])
    eps_m2c_a1_zero = (d_eq_pairs["01-A1"] + a1_gain) / 2
    chk_a1, _ = solve_coupled_obj(recs, eps_m2c_a1_zero, [Fraction(1), Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(-1)])
    assert chk_a1 == 0

    thresholds = {
        "upper_cap_saturation_delta": {r["row"]: f_obj(max(Fraction(0), r["D"] - r["chat_tot"])) for r in recs},
        "zero_lower_bound_delta": {r["row"]: f_obj(l0[i]) for i, r in enumerate(recs)},
        "pair_zero_cpu_drop_delta": {k: f_obj(v) for k, v in d_eq_pairs.items()},
        "mean5_zero_cpu_drop_delta": f_obj(d_eq_mean),
        "mean5_zero_cpu_drop_M2u_eps": f_obj(d_eq_mean / 2),
        "mean5_zero_cpu_drop_M4_eps": f_obj(d_eq_mean / 4),
        "mean5_zero_cpu_drop_M2c_eps": f_obj(eps_m2c_zero),
        "A1_vs_A6_zero_cpu_drop_M2c_eps": f_obj(eps_m2c_a1_zero),
        "A1_M2c_permanent_gain_ms": fmt_ms(a1_gain, 4),
        "mean5_half_non_cpu_delta": f_obj(d_half_mean),
        "mean5_half_non_cpu_M2u_eps": f_obj(d_half_mean / 2),
        "mean5_half_non_cpu_M4_eps": f_obj(d_half_mean / 4),
        "mean5_below_5pct_D_delta": f_obj(d_5pct_mean),
        "mean5_user_only_zero_delta": f_obj(du_zero),
        "mean5_kern_only_zero_delta": f_obj(dk_zero),
        "leave_one_out_min_one_sided_p": "1/6",
    }
    out["thresholds"] = thresholds
    say("  Critical thresholds (s):")
    say(f"    A1 vs A6 zero drop: delta={fmt_dec(d_eq_pairs['01-A1'],7)}  M2u_eps={fmt_dec(d_eq_pairs['01-A1']/2,7)}  M4_eps={fmt_dec(d_eq_pairs['01-A1']/4,7)}  M2c_eps={fmt_dec(eps_m2c_a1_zero,7)}")
    say(f"    mean5 vs A6 zero drop: delta={fmt_dec(d_eq_mean,7)}  M2u_eps={fmt_dec(d_eq_mean/2,7)}  M4_eps={fmt_dec(d_eq_mean/4,7)}  M2c_eps={fmt_dec(eps_m2c_zero,7)}")
    say(f"    mean5 >=50% non-CPU: delta={fmt_dec(d_half_mean,7)}  M2u_eps={fmt_dec(d_half_mean/2,7)}  M4_eps={fmt_dec(d_half_mean/4,7)}")
    say(f"    mean5 <=5% mean5(D): delta={fmt_dec(d_5pct_mean,7)}  user_only_zero_delta={fmt_dec(du_zero,7)}  kern_only_zero_delta={fmt_dec(dk_zero,7)}")
    say(f"    A1 permanent M2c gain: {fmt_ms(a1_gain,4)} ms")
    say("")

    # 6. Infeasibility tests (real + synthetic)
    say("[6] Infeasibility tests")
    infeas: dict[str, Any] = {}
    assert all(row_bounds(r["M"], r["D"], r["chat_tot"], Fraction(0))["feasible"] for r in all_recs)
    proc_excess = {}
    for r in recs:
        bp0 = row_bounds(r["M"], r["D"], r["phat_tot"], Fraction(0))
        assert not bp0["feasible"] and bp0["reason"] == "exceeds_bracket_cap"
        proc_excess[r["row"]] = f_obj(bp0["delta_min"])
    infeas["real_thread_all_7_feasible_at_0"] = True
    infeas["real_process_single_thread_cap_delta_min"] = proc_excess
    infeas["real_process_infeasible_at_0_1"] = sum(
        not row_bounds(r["M"], r["D"], r["phat_tot"], Fraction(1, 10))["feasible"] for r in recs
    )
    say(f"  real thread records (incl warmup) feasible at delta=0: True")
    say(f"  real process records under single-thread cap infeasible at delta=0: 6/6, at delta=0.1: {infeas['real_process_infeasible_at_0_1']}/6")
    for r in recs:
        say(f"    {r['row']}  p_hat - M = {proc_excess[r['row']]['dec']} s")

    # Synthetic 1: upper cap breach
    for d, exp in ((Fraction(0), False), (Fraction(1, 10), False), (Fraction(49, 100), False), (Fraction(1, 2), True), (Fraction(1), True)):
        b = row_bounds(Fraction(10), Fraction(8), Fraction(21, 2), d)
        assert b["feasible"] == exp
    bs_hi = row_bounds(Fraction(10), Fraction(8), Fraction(21, 2), Fraction(1, 2))
    assert bs_hi["lo"] == bs_hi["hi"] == Fraction(8)
    # Synthetic 2: negative CPU breach
    for d, exp in ((Fraction(0), False), (Fraction(1, 10), False), (Fraction(3, 10), True), (Fraction(1), True)):
        b = row_bounds(Fraction(10), Fraction(8), Fraction(-3, 10), d)
        assert b["feasible"] == exp
    bs_lo = row_bounds(Fraction(10), Fraction(8), Fraction(-3, 10), Fraction(3, 10))
    assert bs_lo["lo"] == bs_lo["hi"] == Fraction(0)
    # Synthetic 3: non-nested clock
    b_nn = row_bounds(Fraction(10), Fraction(11), Fraction(5), Fraction(0))
    assert not b_nn["structural_valid"] and not b_nn["feasible"]
    # Synthetic 4a/4b: joint cross-row infeasibility with individually feasible rows
    def make_syn_row(t0: Fraction, cb: Fraction, ca: Fraction) -> dict[str, Any]:
        return {
            "ms": t0, "sb": t0 + Fraction(1, 1000), "t1": t0 + Fraction(1),
            "t2": t0 + Fraction(9), "se": t0 + Fraction(999, 1000) + Fraction(9),
            "me": t0 + Fraction(10), "D": Fraction(8),
            "cb_tot": cb, "ca_tot": ca, "chat_tot": ca - cb,
        }
    syn_r1 = make_syn_row(Fraction(0), Fraction(0), Fraction(5))
    syn_r2_pos = make_syn_row(Fraction(10018, 1000), Fraction(505, 100), Fraction(1005, 100))
    # max gap se1 -> sb2 = 10.019 - 9.999 = 0.020 s; gap jump = 0.050 s -> need 2*eps >= 0.030 => eps >= 0.015
    assert syn_r2_pos["sb"] - syn_r1["se"] == Fraction(2, 100)
    for eps, exp in ((Fraction(0), "infeasible"), (Fraction(14, 1000), "infeasible"), (Fraction(15, 1000), "optimal")):
        a_u, b_u = build_coupled_lp([syn_r1, syn_r2_pos], eps)
        st, _, _, _ = solve_lp_min([Fraction(0)] * 10, a_u, b_u)
        assert st == exp, f"syn4a eps={eps} got {st}"
    syn_r2_neg = make_syn_row(Fraction(10018, 1000), Fraction(495, 100), Fraction(995, 100))
    # negative gap jump -0.050 s -> need 2*eps >= 0.050 => eps >= 0.025
    for eps, exp in ((Fraction(0), "infeasible"), (Fraction(24, 1000), "infeasible"), (Fraction(25, 1000), "optimal")):
        a_u, b_u = build_coupled_lp([syn_r1, syn_r2_neg], eps)
        st, _, _, _ = solve_lp_min([Fraction(0)] * 10, a_u, b_u)
        assert st == exp, f"syn4b eps={eps} got {st}"
    # Synthetic 5: O-bracket spurious infeasibility vs M-bracket feasibility
    assert not row_bounds(Fraction(10), Fraction(9), Fraction(1003, 100), Fraction(0))["feasible"]
    b_m_ok = row_bounds(Fraction(1004, 100), Fraction(9), Fraction(1003, 100), Fraction(0))
    assert b_m_ok["feasible"] and b_m_ok["lo"] == Fraction(899, 100) and b_m_ok["hi"] == Fraction(9)
    # Synthetic 6: fixing t_{1,a} = t_{1,me} and t_{2,b} = t_{2,ms} on real A1->A2
    r1_pin = dict(recs[0], se=recs[0]["me"])
    r2_pin = dict(recs[1], sb=recs[1]["ms"])
    eps_pin = ((recs[1]["cb_tot"] - recs[0]["ca_tot"]) - (recs[1]["ms"] - recs[0]["me"])) / 2
    assert eps_pin == Fraction(135307, 20_000_000)
    a_p0, b_p0 = build_coupled_lp([r1_pin, r2_pin], eps_pin - Fraction(1, 10**9))
    assert solve_lp_min([Fraction(0)] * 10, a_p0, b_p0)[0] == "infeasible"
    a_p1, b_p1 = build_coupled_lp([r1_pin, r2_pin], eps_pin)
    assert solve_lp_min([Fraction(0)] * 10, a_p1, b_p1)[0] == "optimal"
    infeas["synthetic_passed"] = 6
    infeas["pinned_A1_A2_gap_min_eps_ms"] = fmt_ms(eps_pin, 5)
    out["infeasibility"] = infeas
    say(f"  synthetic infeasibility cases passed: 6/6 (pinned A1->A2 min eps = {fmt_ms(eps_pin,5)} ms)")
    say("")

    # 7. Tightness witnesses
    say("[7] Tightness witness verification")
    test_deltas = (
        Fraction(0), TICK, Fraction(1, 10), Fraction(1, 5), Fraction(2, 5),
        Fraction(1), Fraction(3, 2), Fraction(2), Fraction(3), Fraction(4), Fraction(6),
    )
    real_witnesses = 0
    for r in recs:
        for d in test_deltas:
            construct_single_row_witnesses(r["ms"], r["sb"], r["t1"], r["t2"], r["se"], r["me"], r["chat_tot"], d)
            real_witnesses += 2
    # All 7 synthetic regime corners
    corners = [
        ("both_inner", Fraction(10), Fraction(8), Fraction(5), Fraction(1), Fraction(2), Fraction(6)),
        ("lo_clamped_0", Fraction(10), Fraction(8), Fraction(2), Fraction(1), Fraction(0), Fraction(3)),
        ("hi_clamped_D_no_overflow", Fraction(10), Fraction(8), Fraction(7), Fraction(2), Fraction(3), Fraction(8)),
        ("hi_clamped_D_with_overflow", Fraction(10), Fraction(8), Fraction(9), Fraction(1, 2), Fraction(13, 2), Fraction(8)),
        ("trivial_full_0_D", Fraction(10), Fraction(4), Fraction(5), Fraction(6), Fraction(0), Fraction(4)),
        ("singleton_D", Fraction(10), Fraction(8), Fraction(21, 2), Fraction(1, 2), Fraction(8), Fraction(8)),
        ("singleton_0", Fraction(10), Fraction(8), Fraction(-3, 10), Fraction(3, 10), Fraction(0), Fraction(0)),
    ]
    for name, bm, bd, ch, d, exp_lo, exp_hi in corners:
        b = row_bounds(bm, bd, ch, d)
        assert b["feasible"] and b["lo"] == exp_lo and b["hi"] == exp_hi, f"corner {name}"
        construct_single_row_witnesses(
            Fraction(0), Fraction(0), Fraction(0), bd, bm, bm, ch, d
        )
    out["tightness"] = {
        "real_endpoint_witnesses_verified": real_witnesses,
        "synthetic_corner_regimes_verified": len(corners),
        "m2c_primal_dual_verified": True,
    }
    say(f"  real endpoint witnesses verified: {real_witnesses}/{real_witnesses}  synthetic corners: {len(corners)}/{len(corners)}  M2c primal-dual: True")
    say("")

    # 8. Counterexamples
    say("[8] Counterexamples")
    ces: dict[str, Any] = {}
    # CE1a: spin-wait vs productive CPU work matching exact 01-A1 with x1 = 46 s
    r1 = recs[0]
    x1_ce = Fraction(46)
    rem_out = r1["chat_tot"] - x1_ce
    assert Fraction(0) < rem_out < r1["K"] and Fraction(0) < x1_ce < r1["D"]
    prod_a, spin_a = Fraction(45), Fraction(1)
    prod_b, spin_b = Fraction(4), Fraction(42)
    assert prod_a + spin_a == prod_b + spin_b == x1_ce
    # Cutting productive work by 50%: model A saves 22.5 s; model B overlaps behind 42 s device -> 0 s
    save_a = prod_a / 2
    save_b = Fraction(0)
    ces["CE1a_spin_vs_work"] = {
        "x1_s": "46",
        "model_A_save_50pct_prod_s": fmt_dec(save_a, 3),
        "model_B_save_50pct_prod_s": fmt_dec(save_b, 3),
        "x1_share_pct": fmt_pct(x1_ce / r1["D"], 4),
    }
    # CE1b: frequency shift vs instruction reduction (46 s -> 40 s)
    cycles = Fraction(92)  # 9.2e10 cycles in units of 1e9
    f_slow, f_fast = Fraction(2), Fraction(23, 10)  # 2.0 GHz -> 2.3 GHz (+15%)
    assert cycles / f_slow == Fraction(46) and cycles / f_fast == Fraction(40)
    assert Fraction(80) / f_slow == Fraction(40)
    ces["CE1b_freq_vs_instructions"] = {
        "freq_shift_pct": fmt_pct((f_fast - f_slow) / f_slow, 2),
        "instr_drop_pct": fmt_pct((Fraction(80) - cycles) / cycles, 4),
    }
    # CE2: O-bracket violation on all 6 real rows
    o_viols = {}
    for i, r in enumerate(recs):
        bo_lo = r["chat_tot"] - r["K_out"]
        if i == 0:
            # Even with M2c A1->A2 coupling at eps=0, x1 can reach 45.8869833 < bo_lo
            x_ach = Fraction(m2c_out["0"]["rows"]["01-A1"]["lo"]["exact"])
        else:
            x_ach = r["chat_tot"] - r["K"]
        viol = bo_lo - x_ach
        assert viol > 0
        o_viols[r["row"]] = fmt_ms(viol, 4)
    ces["CE2_outer_bracket_violation_ms"] = o_viols
    # CE3a: WP-0056 actual 6 same-arm calls paired into 3 consecutive pairs
    pairs_o = [(recs[0]["O"], recs[1]["O"]), (recs[2]["O"], recs[3]["O"]), (recs[4]["O"], recs[5]["O"])]
    pairs_d = [(recs[0]["D"], recs[1]["D"]), (recs[2]["D"], recs[3]["D"]), (recs[4]["D"], recs[5]["D"])]
    flips_o = []
    exceed_o = 0
    exceed_d = 0
    for s in itertools.product((1, -1), repeat=3):
        do_ = [si * (b - a) for si, (a, b) in zip(s, pairs_o)]
        ao_ = [a if si == 1 else b for si, (a, b) in zip(s, pairs_o)]
        md_o, ma_o = mean(do_), mean(ao_)
        hit_o = 20 * abs(md_o) > ma_o
        exceed_o += int(hit_o)
        dd_ = [si * (b - a) for si, (a, b) in zip(s, pairs_d)]
        ad_ = [a if si == 1 else b for si, (a, b) in zip(s, pairs_d)]
        exceed_d += int(20 * abs(mean(dd_)) > mean(ad_))
        lbl = ",".join("AB" if si == 1 else "BA" for si in s)
        flips_o.append({"order": lbl, "mean_diff_s": fmt_dec(md_o, 7), "pct_mean_A": fmt_pct(md_o / ma_o, 4), "exceeds_5pct": hit_o})
    assert exceed_o == 6
    ces["CE3a_wp56_null_3pairs"] = {"exceed_5pct_O": exceed_o, "exceed_5pct_D": exceed_d, "total": 8, "flips_O": flips_o}
    # CE3b: 6-pair balanced AB,BA,AB,BA,AB,BA with tau=0 period-4 regime vs step-shift masking tau=-2.4 s
    seq_p4 = [Fraction(48), Fraction(40), Fraction(40), Fraction(48)] * 3
    ord_6 = [1, -1, 1, -1, 1, -1]
    diffs_p4 = [si * (seq_p4[2 * k + 1] - seq_p4[2 * k]) for k, si in enumerate(ord_6)]
    assert diffs_p4 == [Fraction(-8)] * 6
    step = recs[4]["O"] - recs[5]["O"]  # 7.5445429 s (A5 - A6)
    base6 = [Fraction(48)] * 12
    # Place step drop (-7.5445429) on call 12 (which is A in pair 6 BA) with true tau = -2.4 s on B
    tau = Fraction(-12, 5)
    diffs_mask = []
    for k, si in enumerate(ord_6):
        y0 = base6[2 * k] + (tau if si == -1 else Fraction(0))
        y1 = base6[2 * k + 1] + (tau if si == 1 else Fraction(0)) - (step if k == 5 else Fraction(0))
        diffs_mask.append(si * (y1 - y0))
    mean_mask = mean(diffs_mask)
    assert mean_mask == tau + step / 6 and 20 * abs(mean_mask) < Fraction(48)
    # CE3c: 6-pair unbalanced AB with tau=0 and WP-0055 linear drift
    obs55 = load_json_exact(root / WP55_OBS_REL)
    wp55_o = {a["row"]: Fraction(a["clock_ns"]["sync_end_ns"] - a["clock_ns"]["sync_begin_ns"], NS) for a in obs55["assignments"]}
    slope55 = (wp55_o["04-A2"] - wp55_o["01-A1"]) / 3
    a_vals_6 = [wp55_o["01-A1"] + 2 * k * slope55 for k in range(6)]
    b_vals_6 = [wp55_o["01-A1"] + (2 * k + 1) * slope55 for k in range(6)]
    # Start at WP-0056 mean5 O with one-step WP-0055 slope for relative comparison
    drift_pct_a1 = slope55 / wp55_o["01-A1"]
    drift_pct_mean_a = slope55 / mean(a_vals_6)
    assert all(b - a == slope55 for a, b in zip(a_vals_6, b_vals_6))
    # CE3d: WP-0055 exact ABBA mean vs concave (quadratic) drift at tau=0
    abba_mean = ((wp55_o["02-B1"] - wp55_o["01-A1"]) + (wp55_o["03-B2"] - wp55_o["04-A2"])) / 2
    abba_mean_a = (wp55_o["01-A1"] + wp55_o["04-A2"]) / 2
    lin55 = [wp55_o["01-A1"] + k * slope55 for k in range(4)]
    quad_null = [lin55[0], lin55[1] + abba_mean, lin55[2] + abba_mean, lin55[3]]
    assert ((quad_null[1] - quad_null[0]) + (quad_null[2] - quad_null[3])) / 2 == abba_mean
    ces["CE3b_6pair_balanced"] = {
        "period4_null_diff_s": "-8",
        "period4_null_pct": "-16.6667",
        "period4_sign_flip_p": "2/64",
        "step_mask_step_s": fmt_dec(step, 7),
        "step_mask_true_tau_s": "-2.4000000",
        "step_mask_observed_mean_s": fmt_dec(mean_mask, 7),
        "step_mask_observed_pct": fmt_pct(mean_mask / Fraction(48), 4),
    }
    ces["CE3c_unbalanced_drift"] = {
        "wp55_slope_s_per_call": fmt_dec(slope55, 7),
        "pct_of_A1": fmt_pct(drift_pct_a1, 4),
        "pct_of_6pair_mean_A": fmt_pct(drift_pct_mean_a, 4),
    }
    ces["CE3d_wp55_abba"] = {
        "A1": f_obj(wp55_o["01-A1"]),
        "B1": f_obj(wp55_o["02-B1"]),
        "B2": f_obj(wp55_o["03-B2"]),
        "A2": f_obj(wp55_o["04-A2"]),
        "AB_diff": f_obj(wp55_o["02-B1"] - wp55_o["01-A1"]),
        "BA_diff": f_obj(wp55_o["03-B2"] - wp55_o["04-A2"]),
        "abba_mean_s": f_obj(abba_mean),
        "abba_pct_mean_A": fmt_pct(abba_mean / abba_mean_a, 4),
        "aa_spread_pct": fmt_pct((wp55_o["04-A2"] - wp55_o["01-A1"]) / wp55_o["01-A1"], 4),
        "reproduced_by_linear_plus_bump_at_tau0": True,
    }
    # CE3e: CPU-vs-wall sign reversal in a pair, and equal-O hiding D shift
    assert (Fraction(43) - Fraction(46) == Fraction(-3)) and ((Fraction(43) + Fraction(5)) - (Fraction(46) + Fraction(1)) == Fraction(1))
    assert (Fraction(40) + Fraction(10) == Fraction(42) + Fraction(8))
    # CE4: 64 Hz tick sampling bias over 40 s (2560 ticks)
    n_ticks = 40 * 64
    burst = Fraction(1, 1000)
    true_cpu = n_ticks * burst
    charged_straddle = n_ticks * TICK
    charged_interior = Fraction(0)
    assert true_cpu == Fraction(64, 25) and charged_straddle == Fraction(40)
    # Minimal explicit 1 ms bursts straddling k ticks to test 96 ticks -> 1.404 s excess
    ces["CE4_tick_sampling"] = {
        "ticks": n_ticks,
        "burst_ms": "1",
        "true_cpu_s": fmt_dec(true_cpu, 4),
        "charged_straddle_s": fmt_dec(charged_straddle, 4),
        "charged_interior_s": "0.0000",
        "err_straddle_s": fmt_dec(charged_straddle - true_cpu, 4),
        "err_interior_s": fmt_dec(charged_interior - true_cpu, 4),
    }
    out["counterexamples"] = ces
    say(f"  CE1a spin vs work: A saves {fmt_dec(save_a,1)} s, B saves {fmt_dec(save_b,1)} s from identical x1=46 s")
    say(f"  CE1b freq vs instr: +15.00% freq or -13.0435% cycles both yield 46 -> 40 s")
    say(f"  CE2 O-bracket violation (ms): {o_viols}")
    say(f"  CE3a WP-0056 null 3-pair flips exceeding 5%: O={exceed_o}/8 D={exceed_d}/8")
    say(f"  CE3b 6-pair balanced period-4 null = -8 s (-16.67%) 6/6; step-masked tau=-2.4 s -> {fmt_dec(mean_mask,4)} s ({fmt_pct(mean_mask/48,2)}%)")
    say(f"  CE3c 6-pair unbalanced AB drift (WP-0055 slope {fmt_dec(slope55,4)} s/call): +{fmt_pct(drift_pct_a1,2)}% of A1, +{fmt_pct(drift_pct_mean_a,2)}% of mean A")
    say(f"  CE3d WP-0055 ABBA mean = +{fmt_dec(abba_mean,4)} s (+{fmt_pct(abba_mean/abba_mean_a,3)}%), matched by linear+bump at tau=0")
    say(f"  CE4 64 Hz tick sampling (40 s, 1 ms/tick): true=2.5600 s, straddle=40.0000 s, interior=0.0000 s")
    say("")
    say("ALL CHECKS PASSED")
    return out, "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--no-git", action="store_true")
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-txt", type=Path)
    args = parser.parse_args()
    data, text = run_all(args.root.resolve(), check_git=not args.no_git)
    if args.out_json is not None:
        args.out_json.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    if args.out_txt is not None:
        args.out_txt.write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
