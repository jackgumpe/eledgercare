"""Record the observed fragments only. Requires the pinned tokenizer on disk."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tokenizers import Tokenizer

path=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/"research"
receipt=json.loads((root/"WP-0113/fragments.json").read_bytes())
digest=sha256(path.read_bytes()).hexdigest()
assert digest==receipt["sha256"]=="c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"
decoder=Tokenizer.from_file(str(path))
parts={}
for packet in ("WP-0114","WP-0115"):
    for w in (2,23,42,62):
        row=json.loads((root/packet/f"evidence/output-w{w:02}.json").read_bytes())
        ids=row["token_ids"]
        for k in set(ids):
            part=decoder.decode([k],skip_special_tokens=False)
            if str(k) in receipt["parts"]:
                assert part==receipt["parts"][str(k)]
            parts[str(k)]=part
        assert decoder.decode(ids,skip_special_tokens=False)==row["raw"]=="".join(parts[str(k)] for k in ids)
print(json.dumps(dict(sha256=digest,parts=parts),sort_keys=True,indent=2))
