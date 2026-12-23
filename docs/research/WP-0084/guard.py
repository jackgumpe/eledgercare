"""CPU-only extract of the decision before any device mask is applied."""
import ast
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from queue import SimpleQueue
from threading import Event, Thread

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    "research/astra/sources/hf-modeling_unlimitedocr.py.txt":
        "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f",
    "workers/local_ocr/local_ocr/protocol.py":
        "bb81b91fea085c46e5297f874b2df7a50c960456664b447414f61be1f7686b6e",
    "docs/research/WP-0074/evidence/output-3.json":
        "210d7efa471b372a41f0ac9ded0feb18a686a7403ef3548d3efbcc049e6ea59d",
    "docs/research/WP-0074/evidence/output-5.json":
        "4ffd9cbfa783ebb5c32845309fe58f9417f2ac6a993d1d3b676ae21a5713e32c",
}
K = 35


def need(ok,why):
    if not ok:
        raise ValueError(why)


def pinned():
    items = []
    for path,digest in PINS.items():
        data = (ROOT/path).read_bytes()
        need(sha256(data).hexdigest()==digest,path)
        items.append(data)
    return items


def load():
    src,protocol,a,b = pinned()
    env = {}
    node, = [f for f in ast.parse(src).body if isinstance(f,ast.FunctionDef)
             and f.name=="_uocr_no_repeat_ngram"]
    exec(compile(ast.Module([node],type_ignores=[]),next(iter(PINS)),"exec"),env)
    need(b'"no_repeat_ngram_size": 35' in protocol and b'"ngram_whitelist_token_ids": None' in protocol
         and b'1024 if page_count > 1 else 128' in protocol,"guard profile")
    order,inspection = json.loads(a)["token_ids"],json.loads(b)["token_ids"]
    need(len(order)==222 and len(inspection)==210,"archived streams")
    # Astra /001 stress. Each continuation is fresh and respects all prior bans.
    stress = [x for i in range(8,68) for x in (*([7]*34),i)]
    return env[node.name],dict(order=(order,128),inspection=(inspection,1024),stress=(stress,1024))


class Capture:
    """The pinned function only writes these distinct indices. No logits or model run."""
    def __init__(self):
        self.value = frozenset()

    def __setitem__(self,keys,val):
        need(val==float("-inf") and len(keys)==len(set(keys)) and not self.value,"unexpected edit")
        self.value = frozenset(keys)


class Rolling:
    def __init__(self,width,k=K,seed=()):
        need(width>=k>=2,"unsupported profile")
        self.cap = width-k+1
        self.n = k-1
        need(len(seed)<=self.n,'initial history')
        self.tail = tuple(seed)
        self.fifo = deque()
        self.follow = {}

    def push(self,x):
        tail = self.tail
        if len(tail)<self.n:
            self.tail = tail+(x,)
            return frozenset()
        if len(self.fifo)==self.cap:
            old,y = self.fifo.popleft()
            d = self.follow[old]
            d[y] -= 1
            if not d[y]:
                del d[y]
                if not d:
                    del self.follow[old]
        d = self.follow.setdefault(tail,{})
        d[x] = d.get(x,0)+1
        self.fifo.append((tail,x))
        self.tail = tail[1:]+(x,)
        return frozenset(self.follow.get(self.tail,()))


class Mailbox:
    """One outstanding immutable ID, exactly one reply. Private to one stream."""
    def __init__(self,width,seed=()):
        self.work = SimpleQueue()
        self.ready = Event()
        self.outstanding = self.closed = False
        self.worker = Thread(target=self._run,args=(width,tuple(seed)),daemon=True)
        self.worker.start()

    def _run(self,width,seed):
        index = Rolling(width,seed=seed)
        while True:
            x = self.work.get()
            if x is None:
                return
            try:
                self.reply = index.push(x)
            except BaseException as exc:
                self.reply = exc
            self.ready.set()

    def send(self,x):
        need(not self.closed and not self.outstanding and type(x) is int,"ownership")
        self.outstanding = True
        self.work.put(x)

    def receive(self):
        need(not self.closed and self.outstanding and self.ready.wait(5),"missing reply")
        value = self.reply
        self.ready.clear()
        self.outstanding = False
        if isinstance(value,BaseException):
            raise value
        return value

    def close(self):
        need(not self.closed,"closed already")
        self.closed = True
        self.work.put(None)
        self.worker.join(5)
        need(not self.worker.is_alive(),"helper still alive")
