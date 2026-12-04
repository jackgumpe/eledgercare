"""Read the immutable native checkpoint, Q0 runtime and selected native libraries."""
import hashlib
import json
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
Q0 = Path.home() / "eLedgerCare-Q0/WP-0005"
MODEL = Q0 / "models/Unlimited_OCR_2_04809669"
VENV = Q0 / "venv"
SITE = VENV / "Lib/site-packages"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory():
    reference = json.loads((ROOT / "docs/coordination/WP-0043/native-inputs.json").read_bytes())
    groups = {}
    for group, folder in (("model_objects_read_via_sha256", MODEL), ("runtime_sources", SITE)):
        observed = {}
        for name, pin in reference[group].items():
            path = folder / name
            actual = digest(path)
            observed[name] = {"bytes": path.stat().st_size, "sha256": actual, "agrees": actual == pin["sha256"]}
        groups[group] = observed
    groups["checkpoint_revision"] = reference["pinned_model_revision"]
    groups["extra_model_members"] = sorted(p.name for p in MODEL.iterdir() if p.is_file() and p.name not in reference["model_objects_read_via_sha256"])
    files = [VENV / "pyvenv.cfg", VENV / "Scripts/python.exe", *sorted(SITE.glob("*.pth"))]
    bases = [("venv",VENV),("base",Path(sys.base_prefix))]
    libs = [*SITE.glob("torch/_C*.pyd"), *SITE.glob("torch/lib/torch_cuda.dll"), *SITE.glob("torch/lib/torch_cpu.dll"), *SITE.glob("safetensors/*.pyd"), *SITE.glob("tokenizers/*.pyd")]
    files += libs + [Path(sys.base_prefix)/"python.exe", Path(sys.base_prefix)/"python312.dll"]
    groups["libraries"] = {alias+"/"+p.relative_to(base).as_posix(): {"bytes":p.stat().st_size,"sha256":digest(p)} for p in files for alias,base in bases if p.is_relative_to(base)}
    groups["distributions"] = {}
    wanted = {"torch","torchvision","transformers","safetensors","pillow","tokenizers","numpy","einops","huggingface-hub","triton-windows"}
    for pkg in metadata.distributions(path=[str(SITE)]):
        name=pkg.metadata["Name"].lower().replace("_","-")
        if name in wanted:
            groups["distributions"][name]={"version":pkg.version,"metadata_sha256":digest(pkg._path/'METADATA'), "record_sha256":digest(pkg._path/'RECORD')}
    return groups


if __name__=="__main__":
    dest=Path(sys.argv[1]); result=inventory()
    with dest.open("x",encoding="utf-8", newline="\n") as f:
        json.dump(result,f,indent=2,sort_keys=True); f.write("\n")
    for key in ("model_objects_read_via_sha256","runtime_sources"):
        total=len(result[key]);matched=sum(v["agrees"] for v in result[key].values())
        print(key,matched,"/",total)
        if matched!=total:raise SystemExit(2)
