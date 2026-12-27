"""Linux WP-0098. One fresh history per request, at most one in-flight prefix."""
from hashlib import sha256
import json
import os
from pathlib import Path
import select
import socket
import subprocess
import sys
from time import monotonic_ns as now, thread_time_ns
from types import ModuleType

HERE = Path(__file__).resolve()
LIMIT = 2  # seconds per IPC operation, scan or shutdown. No wait on the model here.
PACKET = 16384


def require(condition, why):
    if not condition:
        raise ValueError(why)


def pinned(name, digest):
    path = HERE.parents[1] / name
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, "host dependency drift")
    module = ModuleType(path.stem)
    module.__file__ = str(path)
    exec(compile(data, str(path), "exec"), vars(module))
    return module


history = pinned("WP-0096/history.py", "7c767e38580eb3f7932e6f60b0310a732618ec0413fc445a070312db76040890")
Rolling = pinned("WP-0084/guard.py", "47a5671c046209713f604ab61b61c48a4a0a1a3797b96c5a5b223b051c32355b").Rolling


def number(x):
    return type(x) is int and 0 <= x < 2**31


def prefix(slot, offset, token):
    require(number(slot) and number(offset) and
            (token is None if offset == 0 else number(token) and token != history.EOS),
            "invalid prefix")


def same(a, b):
    return a == b and all(type(x) is type(y) for x, y in zip(a, b, strict=True))


def compute(state, slot, offset, token):
    begin = now()
    cpu = thread_time_ns()
    if isinstance(state, Rolling):
        ids = sorted(state.push(token)) if offset else []
    else:
        # Exactly one request per instance. Map its private WP-0096 slot to zero.
        ids = state.accept(0, offset, token)[2]
    cpu = thread_time_ns() - cpu
    return [slot, offset, token, ids, begin, now(), cpu]


def put(channel, message):
    packet = json.dumps(message).encode()
    require(len(packet) < PACKET and channel.send(packet) == len(packet), "packet size")


def get(channel):
    packet = channel.recv(PACKET)
    require(0 < len(packet) < PACKET, "missing or truncated packet")
    value = json.loads(packet)
    require(type(value) is list, "packet type")
    return value


def serve(channel, slot):
    channel.settimeout(420)  # outer request limit while waiting for the next prefix
    state = history.History()
    put(channel, ["open", slot, os.getpid(), os.getpgrp()])
    count = 0
    while True:
        item = get(channel)
        if same(item, ["close", slot, count]):
            put(channel, item)
            return
        prefix(*item)
        require(item[:2] == [slot, count], "helper prefix order")
        put(channel, compute(state, *item))
        count += 1


def check_row(arm, slot, row, offset, token, previous):
    prefix(slot, offset, token)
    fields = "arm slot offset token ids send sent begin end cpu guard ready polled available received"
    require(type(row) is dict and set(row) == set(fields.split()) and row["arm"] == arm and
            same([row["slot"], row["offset"], row["token"]], [slot, offset, token]),
            "stale record")
    ids = row["ids"]
    require(type(ids) is list and all(number(i) and i != history.EOS for i in ids)
            and ids == sorted(set(ids)), "ID list")
    send, sent, begin, end, cpu, guard, polled, available, received = times = [
        row[k] for k in "send sent begin end cpu guard polled available received".split()]
    require(all(type(v) is int and v >= 0 for v in times) and
            previous < send <= sent <= polled <= available <= received and
            send <= begin <= end <= received and 0 < guard <= polled and
            cpu <= end - begin, "clock order")
    limit = LIMIT * 10**9
    require(max(sent - send, end - send, cpu, received - polled) <= limit, "scan deadline")
    if arm in ("R", "I"):
        require(send == sent == guard == polled == available and row["ready"] is None,
                "inline timing")
    else:
        require(end <= available and type(row["ready"]) is bool and
                (available == polled if row["ready"] else available > polled) and
                (sent <= guard if arm == "H" else send == guard), "helper timing")


def validate(arm, slot, records, token_ids):
    """Replay the original write set at every prefix, including the EOS decision."""
    require(arm in ("R", "I", "C", "H") and type(records) is list and
            len(records) == len(token_ids) + 1, "decision count")
    native, previous = history.reference(), 0
    for i, row in enumerate(records):
        check_row(arm, slot, row, i, token_ids[i-1] if i else None, previous)
        require(row["ids"] == history.original(native, token_ids[:i]), "native mask")
        previous = row["received"]


class Scan:
    def __init__(self, arm, slot):
        require(arm in ("R", "I", "C", "H") and number(slot), "arm or slot")
        self.arm, self.slot = arm, slot
        self.records, self.lifecycle = [], {}
        self.pending = self.channel = self.proc = None
        self.active = False

    def __enter__(self):
        require(not self.lifecycle, "request reuse")
        self.lifecycle.update(start=now(), pid=None)
        try:
            if self.arm in ("C", "H"):
                self.channel, child = socket.socketpair(type=socket.SOCK_SEQPACKET)
                with child:
                    self.proc = subprocess.Popen(
                        [sys.executable, "-I", "-B", "-S", str(HERE), "helper",
                         str(child.fileno()), str(self.slot)], pass_fds=(child.fileno(),),
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                        env=dict(CUDA_VISIBLE_DEVICES="", HF_HUB_OFFLINE="1",
                                 TRANSFORMERS_OFFLINE="1", LANG="C.UTF-8"))
                self.lifecycle["pid"] = self.proc.pid
                self.channel.settimeout(LIMIT)
                self.poll = select.poll()
                self.poll.register(self.channel, select.POLLIN)
                require(same(get(self.channel), ["open", self.slot, self.proc.pid, os.getpgrp()]),
                        "helper identity")
            else:
                self.state = Rolling(history.WINDOW) if self.arm == "R" else history.History()
            self.lifecycle["opened"] = now()
            self.active = True
            return self
        except BaseException:
            self._cleanup()
            raise

    def _cleanup(self):
        self.active = False
        if self.channel is not None:
            self.channel.close()
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(timeout=LIMIT)
        self.lifecycle["closed"] = now()

    def __exit__(self, exc, *_):
        self.lifecycle["closing"] = now()
        try:
            if exc is None:
                require(self.records and self.pending is None, "unfinished request")
                if self.proc is not None:
                    stop = ["close", self.slot, len(self.records)]
                    put(self.channel, stop)
                    require(same(get(self.channel), stop) and self.proc.wait(timeout=LIMIT) == 0,
                            "helper close")
        finally:
            self._cleanup()

    def _send(self, offset, token, stamp):
        prefix(self.slot, offset, token)
        require(self.active and self.pending is None and offset == len(self.records),
                "outstanding or stale request")
        put(self.channel, [self.slot, offset, token])
        self.pending = (offset, token, stamp, now())

    def early(self, offset, token):
        stamp = now()
        require(self.arm == "H", "early dispatch")
        self._send(offset, token, stamp)

    def guard(self, offset, token):
        guard = now()
        require(self.active and offset == len(self.records), "guard order")
        prefix(self.slot, offset, token)
        if self.channel is None:
            send = sent = polled = available = guard
            ready = None
            response = compute(self.state, self.slot, offset, token)
        else:
            if self.arm == "C":
                self._send(offset, token, guard)
            require(self.pending is not None and self.pending[:2] == (offset, token),
                    "mismatched guard")
            _, _, send, sent = self.pending
            ready = bool(self.poll.poll(0))
            polled = available = now()
            if not ready:
                if not self.poll.poll(LIMIT * 1000):
                    raise TimeoutError("history reply timeout")
                available = now()
            response = get(self.channel)
        require(same(response[:3], [self.slot, offset, token]), "stale reply")
        ids, begin, end, cpu = response[3:]
        row = dict(arm=self.arm, slot=self.slot, offset=offset, token=token, ids=ids,
                   send=send, sent=sent, begin=begin, end=end, cpu=cpu, guard=guard,
                   ready=ready, polled=polled, available=available, received=now())
        check_row(self.arm, self.slot, row, offset, token,
                  self.records[-1]["received"] if self.records else 0)
        self.records.append(row)
        self.pending = None
        return ids.copy()


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "helper":
        raise SystemExit("Only the private Scan helper can run here")
    with socket.socket(fileno=int(sys.argv[2])) as sock:
        serve(sock, int(sys.argv[3]))
