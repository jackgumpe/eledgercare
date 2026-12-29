"""Make the local companion using only checksum-verified archived window lengths."""
import json
from hashlib import sha256
from pathlib import Path
local=Path(__file__).resolve().parent
root=local.parents[2]
archive=root/'docs/research/WP-0086/evidence'
d=(archive/'document-0.json').read_bytes()
assert sha256(d).hexdigest()=='3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396'
sizes=[]
for i,h in enumerate(json.loads(d)['outputs'],1):
    b=(archive/f'output-{i}.json').read_bytes()
    assert sha256(b).hexdigest()==h
    sizes.append(len(json.loads(b)['token_ids']))
assert len(sizes)==16 and sum(sizes)==6105
body=(local/'explorer.template').read_text()
assert body.count('DATASET')==body.count('STUDYPIN')==1
out=body.replace('DATASET',json.dumps(sizes)).replace('STUDYPIN','6ca3c01d7d50405d3406e67fad326ce52c8fa16d')
(root/'docs/research/WP-0112/explorer.html').write_text(out)
