"""Check a grammar boundary on tiny examples. No substitution into a live output."""
import ast
import json
from hashlib import sha256
from pathlib import Path
import re

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
source=(R/"WP-0015/astra/formats.py").read_bytes()
assert sha256(source).hexdigest()=="b832a7ee452f807a01a4acaa4d63fed927241f73b75fc1a47c7ae830ce28c0a6"
node,=[x for x in ast.parse(source).body if isinstance(x,ast.Assign) and
       isinstance(x.targets[0],ast.Name) and x.targets[0].id=="BLOCK"]
grammar=re.compile(ast.literal_eval(node.value.args[0]))
parts=json.loads((C.parent/"WP-0115/pieces.json").read_bytes())["parts"]
scores=json.loads((C/"summary.json").read_bytes())["replays"][0]
assert scores["native"]["token"]==14 and parts["14"]==","
assert scores["native"]["runner"]==201 and parts["201"]=="\n"
assert scores["unrestricted"]["token"]==223 and parts["223"]==" "
start="<BLOCK>text[56,"
end="107, 624, 140]<FORK>"
for token,ok in (("",True),(" ",True),("\n",True),(",",False),("poly",False)):
    text=start+token+end
    m=grammar.fullmatch(text)
    assert bool(m)==ok
    if ok:
        assert m.groups()==("text","56","107","624","140")
    print(repr(text), "accepted" if ok else "invalid")
print("At the recorded prefix the post-mask runner-up is a newline, a viable whitespace character.")
print("These fixed examples imply no model choice or validity of any future continuation.")
