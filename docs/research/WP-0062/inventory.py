"""Read own collectors with QueryAllTracesW; expose only identity and the four consecutive ULONGs."""
import ctypes as ct
from ctypes import wintypes as wt
import uuid
from telemetry import Props


def counter(api):
    value = ct.c_longlong()
    if not api(ct.byref(value)):
        raise OSError("QPC unavailable")
    return value.value


def tick():
    return counter(ct.windll.kernel32.QueryPerformanceCounter)


def frequency():
    return counter(ct.windll.kernel32.QueryPerformanceFrequency)


def inventory(instance):
    size = ct.sizeof(Props)
    capacity = 256
    buffers = [ct.create_string_buffer(size + 8192) for _ in range(capacity)]
    pointers = (ct.POINTER(Props) * capacity)()
    for i, buf in enumerate(buffers):
        p = Props.from_buffer(buf)
        p.header.size = len(buf)
        p.name_offset = size
        p.file_offset = size + 4096
        pointers[i] = ct.pointer(p)
    count = wt.ULONG()
    start = tick()
    rc = ct.windll.advapi32.QueryAllTracesW(pointers, capacity, ct.byref(count))
    end = tick()
    if rc or count.value > capacity:
        raise OSError(rc, "QueryAllTracesW")
    rows = {}
    foreign_wpr = 0
    for i in range(count.value):
        p = pointers[i].contents
        buf = buffers[i]
        name = ct.wstring_at(ct.addressof(buf) + p.name_offset)
        if not name.lower().startswith("wpr_initiated_" + instance.lower() + "_"):
            foreign_wpr += name.lower().startswith("wpr_initiated")
            continue
        fields = (Props.events_lost, Props.buffers_written, Props.log_buffers_lost, Props.rt_buffers_lost)
        offsets = [field.offset for field in fields]
        if offsets != list(range(88, 104, 4)) or ct.sizeof(wt.ULONG) != 4:
            raise RuntimeError("unexpected native counter layout")
        rows[name] = dict(session_id=p.header.context, guid=str(uuid.UUID(bytes_le=bytes(p.header.guid))),
                          dwords_le_hex=bytes(buf[offsets[0]:offsets[-1]+4]).hex())
    return dict(lo=start, hi=end, rows=rows, foreign_wpr=foreign_wpr)
