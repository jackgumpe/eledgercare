"""Stage-independent Linux byte checks. Standard library only until raster preparation."""
from pathlib import Path
import hashlib
import json
import os
import sys
import stat
import tomllib
from urllib.parse import urlsplit
from importlib import metadata

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORKER = ROOT / "workers/local_ocr"
sys.path[:0] = [str(WORKER), str(HERE.parent / "WP-0015/astra")]
from local_ocr import protocol, verify_runtime

PIN = "0df07bc60abf6937c917040bced32afabd7e4d11bafc0bd99902abca610a81be"
SOURCE = "c1c324c36e27f57c3c4ac4a1462984fbe586ad43ab82af3a2883bb7eac4c0d54"
MANIFEST, _ = verify_runtime.load_json_checked(protocol.MODEL_MANIFEST_PATH, PIN, "checkpoint")
PDFS = json.loads((ROOT / "docs/coordination/WP-0065/inputs.json").read_bytes())["pdf_sha256"]
DENSE, WARM = [next(k for k in PDFS if k.endswith(name)) for name in ("dense/source.pdf", "/A.pdf")]


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_model(model, notice):
    require(protocol.compute_worker_source_sha256() == SOURCE, "worker source")
    verify_runtime.normalize_and_verify_model_dir(str(model), str(notice), MANIFEST)
    verify_runtime.verify_model_sources_ast_safety(model)


def snapshot(model, notice):
    rows = {}
    for group, base in (("files", model), ("notices", notice)):
        require(base.resolve() == base and base.is_dir(), "unstable path")
        names = {item["path"] for item in MANIFEST[group]}
        require({p.name for p in base.iterdir()} == names, "unexpected file set")
        for p in [base] + [base / name for name in sorted(names)]:
            s = p.lstat()
            require((stat.S_ISDIR if p == base else stat.S_ISREG)(s.st_mode), "non-regular object")
            rows[(group, p.name)] = (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    return rows


def runtime():
    versions = {}
    for dist in metadata.distributions():
        name = verify_runtime.canonical_dist_name(dist.metadata["Name"])
        require(name not in versions and dist.locate_file("").resolve().is_relative_to(Path(sys.prefix)),
                "duplicate or external distribution")
        versions[name] = dist.version
    return dict(python=sys.version, executable_sha256=sha(Path(sys.executable).read_bytes()),
                packages=dict(sorted(versions.items())))


def pinned_runtime():
    import platform
    require(platform.machine() == "x86_64" and sys.implementation.name == "cpython", "Linux build")
    lock = HERE / "pylock.toml"
    packages = {}
    for package in tomllib.loads(lock.read_text())["packages"]:
        wheel, = package["wheels"]
        url = urlsplit(wheel["url"])
        require(url.scheme == "https" and url.hostname in {"files.pythonhosted.org", "download-r2.pytorch.org"}
                and url.path.endswith(".whl") and len(bytes.fromhex(wheel["hashes"]["sha256"])) == 32, "artifact")
        require(package["name"] not in packages, "duplicate package")
        packages[package["name"]] = package["version"]
    result = runtime()
    require(packages == result["packages"], "installed closure differs")
    return dict(result, lock_sha256=sha(lock.read_bytes()))


def render(src):
    import pypdfium2 as pdfium
    path = ROOT / src
    data = path.read_bytes()
    require(sha(data) == PDFS[src], "pdf mismatch")
    with pdfium.PdfDocument(data) as doc:
        require(len(doc) == 1, "page count")
        page = doc[0]
        try:
            points = list(page.get_size())
            bm = page.render(scale=protocol.RENDER_SCALE)
            try:
                image = bm.to_pil().convert("RGB")
            finally:
                bm.close()
        finally:
            page.close()
    require(image.mode == "RGB" and 0 < min(image.size) <= max(image.size) <= 6000, "raster")
    return image, dict(source=src, source_sha256=PDFS[src], page=1, points=points,
                       width=image.width, height=image.height, dpi=300, rgb_sha256=sha(image.tobytes()),
                       renderer=str(pdfium.version.PDFIUM_INFO))


def prepare(model, notice):
    require(sys.flags.isolated and sys.dont_write_bytecode and sys.platform == "linux", "interpreter")
    require(sys.version_info[:3] == (3, 12, 10), "CPython version")
    before = snapshot(model, notice)
    check_model(model, notice)
    record = dict(runtime=pinned_runtime(), checkpoint=MANIFEST["revision"], manifest_sha256=PIN,
                  worker_sha256=SOURCE, prompt=protocol.PROMPT, kwargs=protocol.build_call_kwargs(1), rasters={})
    for name in [WARM, DENSE]:
        image, raster = render(name)
        record["rasters"][name] = raster
        image.close()
    require("torch" not in sys.modules and "transformers" not in sys.modules, "unexpected import")
    require(before == snapshot(model, notice), "model namespace changed")
    return record


if __name__ == "__main__":
    print(json.dumps(prepare(*map(Path, sys.argv[1:])), indent=2))
