"""Preregistered development controls on constructed toy pages and constructed raw rows (invented strings
only; no fresh or predecessor page, image or output is read). Each control states the outcome the
analysis must produce; `located.py selftest` and tests/test_wp50.py run them."""
import copy

import located as L

TOY = {"width": 999, "height": 999, "stratum": "toy", "family": "toy",   # 999 px: native units == pixels
       "items": [{"id": "C1", "role": "content", "owner": None, "text": "Toy Header", "box": [100, 20, 400, 50]},
                 {"id": "L1", "role": "label", "owner": "Reference", "text": "Reference", "box": [100, 100, 200, 120]},
                 {"id": "V1", "role": "value", "owner": "Reference", "text": "QX-0001", "box": [220, 100, 320, 120]},
                 {"id": "L2", "role": "label", "owner": "Amount", "text": "Amount", "box": [100, 200, 200, 220]},
                 {"id": "V2", "role": "value", "owner": "Amount", "text": "77.10", "box": [220, 200, 320, 220]},
                 {"id": "D1", "role": "distractor", "owner": "Amount", "text": "99.99", "box": [600, 200, 700, 220]}],
       "fields": {"Reference": {"label_id": "L1", "value_id": "V1"}, "Amount": {"label_id": "L2", "value_id": "V2"}}}


def blk(box, text, kind="text"):
    return "<BLOCK>%s[%d, %d, %d, %d]<FORK>%s\n" % (kind, *box, text)


def page_raw(*blocks):
    return "<PAGE>" + "".join(blocks)


def row(raw, status="ok", finish="stop", page="toy", ck="theta0-stock", arm="stock", label="P"):
    return {"schema": "wp49-raw/2", "page_id": page, "checkpoint": ck, "arm": arm, "label": label, "status": status,
            "finish_reason": finish, "raw_text": raw, "token_ids": [1, 2] if raw is not None else None,
            "n_tokens": 2, "model_forward_calls": 3, "final_block_calls": 3, "wall_s": 1.0}


B = {i["id"]: i["box"] for i in TOY["items"]}
T = {i["id"]: i["text"] for i in TOY["items"]}
PERFECT = page_raw(*(blk(B[k], T[k]) for k in ("C1", "L1", "V1", "L2", "V2", "D1")))


def view(raw, status="ok", finish="stop", page=TOY):
    rec = L.analyse_row(row(raw, status, finish), page)
    return rec, {f: L.field_view(rec, f) for f in L.FIELDS}


def c_perfect():
    rec, v = view(PERFECT)
    a = rec["authoritative"]
    ok = all(v[f]["cls"] == "exact" and v[f]["code"] == "C" and v[f]["strict"] for f in L.FIELDS) and a["covered_total"] == 6
    return ok, {f: (v[f]["cls"], v[f]["code"], v[f]["region"]) for f in L.FIELDS} | {"covered": a["covered_total"]}


def c_inline_merged_label_value():
    raw = page_raw(blk(B["C1"], T["C1"]), blk([100, 100, 320, 120], "Reference: QX-0001"),
                   blk([100, 200, 320, 220], "Amount 77.10"), blk(B["D1"], T["D1"]))
    _, v = view(raw)
    ok = all(v[f]["cls"] == "exact" and v[f]["kind"] == "anchored" and v[f]["strict"] for f in L.FIELDS)
    return ok, {f: (v[f]["cls"], v[f]["kind"], v[f]["region"]) for f in L.FIELDS}


def c_same_value_elsewhere():
    page = copy.deepcopy(TOY)
    next(i for i in page["items"] if i["id"] == "D1")["text"] = "77.10"
    raw = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], T["V1"]), blk(B["L2"], T["L2"]), blk(B["D1"], "77.10"))
    _, v = view(raw, page=page)
    a = v["Amount"]
    ok = a["code"] == "C" and a["region"] == "distractor" and not a["strict"] and a["cls"] == "missing"
    return ok, {"Amount": (a["cls"], a["code"], a["region"], a["strict"])}


def c_wrong_owner_both_read():
    raw = page_raw(blk(B["L1"], "Amount"), blk(B["V1"], T["V1"]), blk(B["L2"], "Reference"), blk(B["V2"], T["V2"]))
    _, v = view(raw)
    ok = all(v[f]["cls"] == "exact" and v[f]["code"] == "X" and v[f]["region"] == "wrong_owner" for f in L.FIELDS)
    return ok, {f: (v[f]["cls"], v[f]["code"], v[f]["region"]) for f in L.FIELDS}


def c_missing_boxes():
    raw = "<PAGE>Reference\nQX-0001\nAmount\n77.10\n"
    _, v = view(raw)
    ok = all(v[f]["cls"] == "nonspatial" and v[f]["code"] == "C" and v[f]["region"] == "nonspatial" and not v[f]["strict"]
             for f in L.FIELDS)
    return ok, {f: (v[f]["cls"], v[f]["code"], v[f]["region"]) for f in L.FIELDS}


def c_spatial_tie():
    diff = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], "QX-0001"), blk(B["V1"], "QX-0007"))
    same = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], "QX-0001"), blk(B["V1"], "QX-0001"))
    _, a = view(diff)
    _, b = view(same)
    ok = (a["Reference"]["cls"] == "ambiguous" and b["Reference"]["cls"] == "exact" and not b["Reference"]["unique"]
          and b["Reference"]["code"] == "C")   # one label sighting; frozen B2 takes the first right block
    return ok, {"different": a["Reference"]["cls"], "identical": (b["Reference"]["cls"], b["Reference"]["unique"]),
                "identical_bind": b["Reference"]["code"]}


def c_multi_item_merge():
    anchored = page_raw(blk([100, 200, 700, 220], "Amount 77.10  99.99"))
    unanchored = page_raw(blk([100, 200, 700, 220], "77.10 99.99 Amt"))
    _, a = view(anchored)
    _, b = view(unanchored)
    ok = (a["Amount"]["cls"] == "exact" and a["Amount"]["kind"] == "anchored_merged"
          and b["Amount"]["cls"] == "exact_merged" and a["Amount"]["region"] == "merged_multi")
    return ok, {"anchored": (a["Amount"]["cls"], a["Amount"]["kind"], a["Amount"]["region"]),
                "unanchored": b["Amount"]["cls"]}


def c_cap_with_visible_prefix():
    raw = PERFECT[:PERFECT.index(T["V2"]) + 2]   # final element truncated mid-literal
    rec, v = view(raw, status="length", finish="length")
    d = rec["diagnostic_prefix"]["fields"]
    ok = (rec["termination"] == "cap" and all(v[f]["code"] == "F" and v[f]["cls"] == "F" for f in L.FIELDS)
          and d["Reference"]["value"]["cls"] == "exact" and d["Amount"]["value"]["cls"] == "truncated_prefix")
    return ok, {"termination": rec["termination"], "prefix": {f: d[f]["value"]["cls"] for f in L.FIELDS}}


def c_stop_with_omission():
    raw = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], T["V1"]), blk(B["L2"], T["L2"]))
    rec, v = view(raw)
    a = rec["authoritative"]
    ok = (rec["termination"] == "stop" and v["Amount"]["cls"] == "missing" and v["Amount"]["code"] == "A"
          and a["covered_total"] == 3 and v["Reference"]["cls"] == "exact")
    return ok, {"Amount": (v["Amount"]["cls"], v["Amount"]["code"], v["Amount"]["abstain"]), "covered": a["covered_total"]}


def c_correction_vs_newly_present():
    wrong = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], "QX-O001"))
    absent = page_raw(blk(B["L1"], T["L1"]))
    exact = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], T["V1"]))
    r_w, v_w = view(wrong)
    r_a, v_a = view(absent)
    r_e, v_e = view(exact)
    e1 = L.pair_events(v_w["Reference"], v_e["Reference"], r_w, r_e, "Reference")
    e2 = L.pair_events(v_a["Reference"], v_e["Reference"], r_a, r_e, "Reference")
    ok = ("corrected_misread_unique" in e1 and "newly_present" not in e1 and "newly_present" in e2
          and "corrected_misread" not in e2 and v_w["Reference"]["wrong_kind"] == "glyph")
    return ok, {"wrong_to_exact": sorted(e1), "absent_to_exact": sorted(e2), "wrong_kind": v_w["Reference"]["wrong_kind"]}


def c_capped_to_stopped():
    cap_raw = page_raw(blk(B["L1"], T["L1"]), blk(B["V1"], T["V1"]), blk(B["L2"], T["L2"]))
    r_c, v_c = view(cap_raw, status="length", finish="length")
    r_s, v_s = view(PERFECT)
    e_amt = L.pair_events(v_c["Amount"], v_s["Amount"], r_c, r_s, "Amount")
    e_ref = L.pair_events(v_c["Reference"], v_s["Reference"], r_c, r_s, "Reference")
    ok = ("added_after_truncation" in e_amt and "exact_after_truncation_prefix_had_exact" in e_ref
          and "corrected_misread" not in e_amt and "recovered_termination" in e_ref)
    return ok, {"Amount": sorted(e_amt), "Reference": sorted(e_ref)}


def c_wrong_kinds():
    out = {}
    for name, text in (("glyph", "QX-0O01"), ("whole", "ZZZZZZZZ"), ("other_item", "Toy Header")):
        _, v = view(page_raw(blk(B["V1"], text)))
        out[name] = v["Reference"]["wrong_kind"]
    return out == {"glyph": "glyph", "whole": "whole", "other_item": "other_item"}, out


def c_geometry():
    px = L.to_px([0, 0, 999, 999], 1700, 2200)
    lb = L.to_px([0, 0, 999, 999], 1700, 2200, "letterbox")
    mid = L.to_px([499, 499, 500, 500], 1700, 2200)
    ok = (px == [0, 0, 1700, 2200] and abs(lb[1]) < 1e-9 and lb[0] < 0 and lb[2] > 1700
          and abs(mid[0] - 499 * 1700 / 999) < 1e-9 and L.elements("<BLOCK>text[5, 9, 4, 20]<FORK>x")[0]["flag"] == "box_invalid"
          and L.elements("<BLOCK>title<LEVEL2><BBOX>[1, 2, 3, 4]<FORK>x")[0]["box"] == [1, 2, 3, 4])
    return ok, {"native_draw_full": px, "letterbox_full": [round(v, 2) for v in lb]}


CONTROLS = {k[2:]: v for k, v in globals().items() if k.startswith("c_") and callable(v)}


def run_all():
    out = {}
    for name, fn in CONTROLS.items():
        try:
            ok, obs = fn()
            out[name] = {"pass": bool(ok), "observed": obs}
        except Exception as exc:  # a crashing control is a failed control, reported
            out[name] = {"pass": False, "observed": repr(exc)}
    return out
