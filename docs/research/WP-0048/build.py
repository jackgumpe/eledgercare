#!/usr/bin/env python3
"""Build and verify Paper-I.pdf and Paper-II.pdf from their Typst sources.

Requires the Python binding typst==0.14.9 and, for verification, PyMuPDF.
The build ignores system fonts, so only the fonts bundled with the Typst
compiler (Libertinus Serif, New Computer Modern Math, DejaVu Sans Mono) can be
embedded.  Each source sets document(date: none), so rebuilding unchanged
sources with the same compiler should give byte-identical PDFs; the script
compiles every paper twice and reports whether the bytes agree.

Usage:
  python build.py [--python PATH] [--preview DIR] [--check-only]

--python PATH   re-run this script under PATH (an interpreter that has the
                typst binding); useful when the invoking interpreter lacks it.
--preview DIR   also render every page to PNG at 110 dpi into DIR.
--check-only    verify existing PDFs without compiling.

Exit status is 0 only if every font is embedded, no raster image is present,
and (when compiling) the rebuild is byte-identical with no compiler warnings.
"""

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = ["Paper-I", "Paper-II"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def compile_once(typst, name, out):
    """Compile one paper; return the compiler's warnings as strings."""
    src = os.path.join(HERE, name + ".typ")
    opts = dict(output=out, root=HERE, font_paths=[], ignore_system_fonts=True)
    if hasattr(typst, "compile_with_warnings"):
        result = typst.compile_with_warnings(src, **opts)
        if isinstance(result, tuple):
            warnings = result[-1]
        elif isinstance(result, list):
            warnings = result
        else:
            warnings = []
        return [str(w) for w in (warnings or [])]
    typst.compile(src, **opts)
    return []


def verify(pdf_path, preview_dir=None):
    import fitz  # PyMuPDF
    doc = fitz.open(pdf_path)
    fonts = {}
    for page in doc:
        for f in page.get_fonts(full=True):
            xref, ext, ftype, basefont = f[0], f[1], f[2], f[3]
            fonts[basefont] = {"type": ftype, "ext": ext, "embedded": ext not in ("", "n/a")}
    text = "".join(page.get_text() for page in doc)
    images = sum(len(page.get_images(full=True)) for page in doc)
    info = {
        "pages": doc.page_count,
        "metadata": {k: v for k, v in doc.metadata.items() if v},
        "fonts": fonts,
        "all_fonts_embedded": all(v["embedded"] for v in fonts.values()),
        "raster_images": images,
        "text_characters": len(text),
        "page_numbers_present": all(str(i + 1) in doc[i].get_text() for i in range(doc.page_count)),
    }
    if preview_dir:
        os.makedirs(preview_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(pdf_path))[0]
        for i, page in enumerate(doc):
            page.get_pixmap(dpi=110).save(os.path.join(preview_dir, f"{base}-p{i + 1:02d}.png"))
    doc.close()
    return info


def main(argv):
    args = list(argv[1:])
    if "--python" in args:
        i = args.index("--python")
        exe = args[i + 1]
        rest = args[:i] + args[i + 2:]
        return subprocess.call([exe, os.path.abspath(__file__)] + rest)
    preview = None
    if "--preview" in args:
        preview = args[args.index("--preview") + 1]
    check_only = "--check-only" in args
    report = {}
    if not check_only:
        import typst
        report["typst_binding"] = getattr(typst, "__version__", "unknown")
    for name in PAPERS:
        pdf = os.path.join(HERE, name + ".pdf")
        entry = {}
        if not check_only:
            entry["compiler_warnings"] = compile_once(typst, name, pdf)
            first = sha256(pdf)
            tmp = pdf + ".rebuild"
            compile_once(typst, name, tmp)
            second = sha256(tmp)
            os.remove(tmp)
            entry["rebuild_identical"] = first == second
        entry["sha256"] = sha256(pdf)
        entry["bytes"] = os.path.getsize(pdf)
        entry.update(verify(pdf, preview))
        report[name] = entry
    report["python"] = sys.version.split()[0]
    print(json.dumps(report, indent=1, sort_keys=True))
    ok = all(report[n]["all_fonts_embedded"] and report[n]["raster_images"] == 0 for n in PAPERS)
    if not check_only:
        ok = ok and all(report[n]["rebuild_identical"] and not report[n]["compiler_warnings"]
                        for n in PAPERS)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
