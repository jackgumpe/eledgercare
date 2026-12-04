"""WP-0050 CPU tests: invented toy pages and constructed rows only. Run:
    python -B -m unittest discover -s docs/research/WP-0050/tests -v      (CUDA_VISIBLE_DEVICES=-1)"""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import w50  # noqa: E402
import located as L  # noqa: E402
import controls as K  # noqa: E402
import runner as R  # noqa: E402

PAGES = [f"p{i}" for i in range(1, 7)]


def cohort(override=None, drop=()):
    """6 toy pages x 8 arms: perfect output everywhere unless overridden {(page, ck, arm): row}."""
    rows = {}
    for p in PAGES:
        for ck in w50.CHECKPOINTS:
            for arm in w50.ARMS:
                if (p, ck, arm) in drop:
                    continue
                r = K.row(K.PERFECT, page=p, ck="theta0-stock" if ck == "theta0" else "fitted", arm=arm)
                rows[(p, ck, arm)] = r
    rows.update(override or {})
    truth = {"pages": {p: copy.deepcopy(K.TOY) for p in PAGES}}
    return rows, truth


class Pinning(unittest.TestCase):
    def test_wp49_tree_pinned(self):
        w50.wp49(check_tree=True)
        self.assertEqual(w50.git("rev-parse", f"{w50.BASE}:docs/research/WP-0049"), w50.WP49_TREE)

    def test_imports_are_wp49_modules(self):
        import scorer
        import depth
        self.assertEqual(Path(scorer.__file__).resolve().parent, w50.WP49_DIR.resolve())
        self.assertEqual(depth.SELECTORS["field-v1"][:20], "decode call k is sel")


class Rotation(unittest.TestCase):
    def test_williams_balance(self):
        for col in range(4):
            self.assertEqual(sorted(r[col] for r in w50.WILLIAMS), [0, 1, 2, 3])
        pairs = [(r[i], r[i + 1]) for r in w50.WILLIAMS for i in range(3)]
        self.assertEqual(len(set(pairs)), 12)

    def test_unit_schedules(self):
        firsts = []
        for i in range(6):
            s = w50.rotation(i)
            self.assertEqual(len(s), 8)
            self.assertEqual(len(set(s)), 8)
            self.assertEqual(s, w50.rotation(i))
            firsts.append(s[0][0])
            self.assertEqual({c for c, _ in s[:4]}, {s[0][0]})
        self.assertEqual(firsts.count("theta0"), 3)


class Controls(unittest.TestCase):
    def test_all_controls(self):
        res = K.run_all()
        failed = {k: v for k, v in res.items() if not v["pass"]}
        self.assertEqual(failed, {})
        self.assertGreaterEqual(len(res), 13)


class Truth(unittest.TestCase):
    def test_valid_and_invalid(self):
        good = {"pages": {"t": copy.deepcopy(K.TOY)}}
        self.assertTrue(L.check_truth(good)["ok"])
        for mutate, code in ((lambda p: p["items"][1].update(box=[100, 100, 230, 120]), "label_value_overlap:Reference"),
                             (lambda p: p["items"][0].update(role="title"), "role:C1"),
                             (lambda p: p["items"][2].update(box=[220, 100, 1200, 120]), "box:V1"),
                             (lambda p: p["fields"]["Amount"].update(value_id="D1"), "field_value:Amount"),
                             (lambda p: p["items"][2].update(text=" QX "), "text:V1")):
            bad = copy.deepcopy(good)
            mutate(bad["pages"]["t"])
            r = L.check_truth(bad)
            self.assertFalse(r["ok"])
            self.assertIn(code, r["pages"]["t"]["errors"])

    def test_raster_grounding(self):
        w50.ensure_site()
        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)

            def render(extra=None, name="a.png"):
                im = Image.new("RGB", (999, 999), "white")
                dr = ImageDraw.Draw(im)
                for i in K.TOY["items"]:
                    x0, y0, x1, y1 = i["box"]
                    dr.rectangle([x0 + 3, y0 + 3, x1 - 4, y1 - 4], fill="black")
                if extra:
                    dr.rectangle(extra, fill="black")
                im.save(d / name)
                (d / "pages.json").write_text(json.dumps({"pages": [{"id": "t", "image": name,
                                                                     "sha256": w50.sha256_file(d / name)}]}))
            truth = {"pages": {"t": copy.deepcopy(K.TOY)}}
            render()
            self.assertTrue(L.check_truth(truth, d)["ok"])
            render(extra=[800, 800, 830, 820], name="b.png")
            self.assertIn("undeclared_ink_component", L.check_truth(truth, d)["pages"]["t"]["errors"])
            render(extra=[315, 105, 340, 115], name="c.png")       # ink crossing V1's right edge
            self.assertIn("clipped_component", L.check_truth(truth, d)["pages"]["t"]["errors"])
            render(extra=[0, 600, 999, 601], name="e.png")         # a 2 px rule is not text
            r = L.check_truth(truth, d)["pages"]["t"]
            self.assertEqual(r["errors"], [])
            self.assertEqual(r["raster"]["rule_like"], 1)


class Contrasts(unittest.TestCase):
    def test_denominators_and_failures(self):
        rows, truth = cohort(drop={("p2", "fitted", "repeat")})
        res = L.compute(rows, truth, PAGES)
        for c in res["contrasts"].values():
            self.assertEqual((c["field_denominator"], c["page_denominator"]), (12, 6))
        c = res["contrasts"]["fitted_duplicate__fitted_repeat"]
        self.assertEqual(c["transitions"]["e2e"]["C>F"], 2)
        self.assertEqual(c["transitions"]["termination"]["stop>missing_row"], 1)
        self.assertEqual(res["present"], 47)
        self.assertNotIn("observe", json.dumps(list(L.CONTRASTS)))

    def test_events_and_recheck_priority(self):
        wrong = K.page_raw(K.blk(K.B["L1"], "Reference"), K.blk(K.B["V1"], "QX-O001"),
                           K.blk(K.B["L2"], "Amount"), K.blk(K.B["V2"], "77.10"))
        capped = K.page_raw(K.blk(K.B["L1"], "Reference"))
        over = {("p3", "fitted", "duplicate"): K.row(wrong, page="p3", ck="fitted", arm="duplicate"),
                ("p2", "theta0", "duplicate"): K.row(capped, "length", "length", page="p2", arm="duplicate")}
        rows, truth = cohort(over)
        res = L.compute(rows, truth, PAGES)
        ev = res["contrasts"]["fitted_duplicate__fitted_repeat"]["events"]
        self.assertEqual(ev.get("corrected_misread_unique"), 1)
        self.assertEqual(L.select_recheck(res, PAGES), {"page_id": "p3", "priority": 1,
                                                        "reason": "wrong_to_correct_same_location_dup_to_repeat"})
        rows2, _ = cohort({k: v for k, v in over.items() if k[0] == "p2"})
        self.assertEqual(L.select_recheck(L.compute(rows2, truth, PAGES), PAGES)["priority"], 3)
        rows3, _ = cohort()
        self.assertEqual(L.select_recheck(L.compute(rows3, truth, PAGES), PAGES),
                         {"page_id": "p1", "priority": 4, "reason": "first_family"})

    def test_public_redaction(self):
        rows, truth = cohort()
        res = L.compute(rows, truth, PAGES)
        text = json.dumps(L.public(res, PAGES, truth))
        for lit in ("QX-0001", "77.10", "99.99", "Toy Header", "p1"):
            self.assertNotIn(lit, text)

    def test_load_rows_refuses_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.jsonl", Path(d) / "b.jsonl"
            r = K.row(K.PERFECT, page="p1", arm="stock")
            w = dict(r, label="warmup")
            a.write_text(json.dumps(w) + "\n" + json.dumps(r) + "\n")
            b.write_text(json.dumps(r) + "\n")
            rows, warm = L.load_rows([a], "P")
            self.assertEqual((len(rows), warm), (1, 1))
            with self.assertRaises(ValueError):
                L.load_rows([a, b], "P")

    def test_recheck_comparison(self):
        rows, truth = cohort()
        rc = {k: dict(v, label="RC") for k, v in rows.items() if k[0] == "p1"}
        rc[("p1", "theta0", "repeat")] = dict(rc[("p1", "theta0", "repeat")], token_ids=[9])
        res = L.compare_recheck(rows, rc, truth)
        self.assertEqual(len(res), 8)
        self.assertFalse(res["p1|theta0|repeat"]["tokens_equal"])
        self.assertTrue(res["p1|fitted|stock"]["codes_equal"])


class FakeWorker:
    def __init__(self, fail_at=None):
        self.calls, self.fail_at, self.passes = [], fail_at, 0

    def call(self, page, arm, ckpt, warm=True, selector=None, label="", position=None):
        self.passes += 1
        if position is not None and position == self.fail_at:
            raise RuntimeError("device free reserve")
        self.calls.append((page["id"], ckpt["name"], arm, selector, label, position))
        return {"status": "ok", "token_ids_sha256": "x", "label": label, "schedule_position": position}


class Execution(unittest.TestCase):
    def plan(self, index=1):
        return {"label": "P", "schedule": [{"position": i, "checkpoint": c, "arm": a}
                                           for i, (c, a) in enumerate(w50.rotation(index))]}

    def test_order_selector_and_journal(self):
        with tempfile.TemporaryDirectory() as d:
            j = R.Journal(Path(d) / "journal.jsonl")
            w = FakeWorker()
            ck = {"theta0": {"name": "theta0-stock"}, "fitted": {"name": "fitted"}}
            R.execute(self.plan(1), w, {"warm": {"id": "T2-p0"}, "unit": {"id": "u"}}, ck, j)
            j.close()
            self.assertEqual(w.calls[0][:3], ("T2-p0", "theta0-stock", "stock"))
            self.assertEqual(w.calls[0][4], "warmup")
            got = [(c[1], c[2]) for c in w.calls[1:]]
            want = [("theta0-stock" if c == "theta0" else "fitted", a) for c, a in w50.rotation(1)]
            self.assertEqual(got, want)
            self.assertTrue(all((c[3] is None) == (c[2] == "stock") for c in w.calls[1:]))
            ev = [json.loads(x) for x in (Path(d) / "journal.jsonl").read_text().splitlines()]
            self.assertEqual(len(ev), 18)

    def test_abort_then_resume_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            unit = Path(d) / "run" / "unit"
            unit.mkdir(parents=True)
            j = R.Journal(unit / "journal.jsonl")
            w = FakeWorker(fail_at=5)
            ck = {"theta0": {"name": "theta0-stock"}, "fitted": {"name": "fitted"}}
            plan = self.plan(0)
            with self.assertRaises(RuntimeError):
                R.execute(plan, w, {"warm": {"id": "T2-p0"}, "unit": {"id": "u"}}, ck, j)
            j.close()
            raw = [{"label": "P", "schedule_position": c[5]} for c in w.calls[1:]]
            raw.insert(2, {"label": "P", "schedule_position": 99, "status": "error"})
            (unit / "raw.jsonl").write_text("".join(json.dumps(r) + "\n" for r in raw))
            prior = dict(plan, resume=None)
            sched, meta = R.resume_suffix(prior, Path(d) / "run")
            self.assertEqual([s["position"] for s in sched], [5, 6, 7])
            self.assertEqual(meta["interrupted_positions"], [5])
            self.assertEqual(meta["completed_positions"], [0, 1, 2, 3, 4, 99])
            chained = dict(plan, schedule=sched, resume=meta)
            unit2 = Path(d) / "run-resume-01" / "unit"
            unit2.mkdir(parents=True)
            (unit2 / "raw.jsonl").write_text(json.dumps({"label": "P", "schedule_position": 5}) + "\n")
            sched2, _ = R.resume_suffix(chained, Path(d) / "run-resume-01")
            self.assertEqual([s["position"] for s in sched2], [6, 7])

    def test_png_and_fresh_spec(self):
        w50.ensure_site()
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            pages = []
            for i in range(6):
                name = f"x{i}.png"
                Image.new("RGBA" if i == 5 else "RGB", (40, 30), "white").save(d / name)
                pages.append({"id": f"o{i}", "image": name, "sha256": w50.sha256_file(d / name)})
            (d / "pages.json").write_text(json.dumps({"pages": pages}))
            self.assertEqual(R.png_header(d / "x0.png"), (40, 30, 8, 2))
            spec = R.fresh_spec("o2", d)
            self.assertEqual((spec["index"], spec["png"]), (2, [40, 30]))
            with self.assertRaises(ValueError):
                R.fresh_spec("o5", d)
            pages[1]["sha256"] = "0" * 64
            (d / "pages.json").write_text(json.dumps({"pages": pages}))
            with self.assertRaises(ValueError):
                R.fresh_spec("o1", d)

    def test_ledger_charges_unfinished(self):
        with tempfile.TemporaryDirectory() as d:
            for name, passes, done in (("a", 9, True), ("b", 9, False)):
                p = Path(d) / name
                (p / "unit").mkdir(parents=True)
                (p / "plan.json").write_text(json.dumps({"phase": "primary", "phase_limits": {"passes": passes}}))
                if done:
                    (p / "unit" / "unit.json").write_text(json.dumps({"passes": 4}))
            self.assertEqual(R.ledger(d)[0], 13)


if __name__ == "__main__":
    unittest.main()
