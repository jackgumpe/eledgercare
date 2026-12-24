"""Parse complete native result headers in the new research fixture only."""
import ast
from pathlib import Path
import re
from audit import require, sha
from formats import BLOCK, native_page

HERE = Path(__file__).resolve().parent
TELEMETRY = "6b9e6d942673278e160d083bf3b63cd67d20fafb13ca12e1bdf84094129d51fe"
FORMAT = "b832a7ee452f807a01a4acaa4d63fed927241f73b75fc1a47c7ae830ce28c0a6"


def load_rule():
    # Extract the earlier sensitivity rule without executing the old engine.
    src = (HERE.parent/"WP-0016/engine/g0_telemetry.py").read_bytes()
    fmt = (HERE.parent/"WP-0015/astra/formats.py").read_bytes()
    require(sha(src)==TELEMETRY and sha(fmt)==FORMAT,"historical rule")
    candidates = [n for n in ast.parse(src).body if isinstance(n,ast.Assign)
                  and getattr(n.targets[0],"id",None)=="TITLE_LEVEL_RE"]
    node, = candidates
    return re.compile(ast.literal_eval(node.value.args[0]))


TITLE = load_rule()


def visible_page(raw,points):
    require(raw.startswith("<PAGE>") and raw.count("<PAGE>")==1,"page structure")
    body = raw[6:]
    adapted = TITLE.sub(r"\1",body)
    labels = list(BLOCK.finditer(adapted))
    require(len(labels)==body.count("<BLOCK>")==body.count("<FORK>")>0,"malformed token")
    require(labels[0].start()==0 and all(0<=int(m[2])<int(m[4])<=999 and
            0<=int(m[3])<int(m[5])<=999 for m in labels),"bounding box")
    clean = native_page("<PAGE>"+adapted,points)
    literal = " ".join(BLOCK.sub(" ",adapted).split())
    require(literal==" ".join(clean["text"].split()),"literal transcription")
    require(literal and "<" not in literal and ">" not in literal and
            len(clean["spans"]) == len(labels), "empty payload or residual markup")
    return clean
