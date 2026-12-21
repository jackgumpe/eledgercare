// Single-use, process-local CUPTI activity collector. No performance counters.
#include <cupti.h>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <mutex>

namespace {
constexpr size_t capacity = 800000;
constexpr size_t chunk = 8u << 20;
struct Row {
    uint64_t kind, start, end, lane, detail, corr, aux;
};
static_assert(sizeof(Row) == 7 * sizeof(uint64_t));
Row rows[capacity];
size_t used;
std::mutex guard;
std::atomic<unsigned> outstanding{0};
std::atomic<int> fault{0};
int enabled = 0;
bool started = false;
constexpr CUpti_ActivityKind kinds[] = {CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL,
    CUPTI_ACTIVITY_KIND_MEMCPY, CUPTI_ACTIVITY_KIND_MEMSET,
    CUPTI_ACTIVITY_KIND_RUNTIME, CUPTI_ACTIVITY_KIND_DRIVER};

void fail(int x) {
    int clean = 0;
    fault.compare_exchange_strong(clean, x);
}

uint64_t CUPTIAPI stamp() {
    timespec v{};
    if (clock_gettime(CLOCK_MONOTONIC, &v)) fail(-1);
    return static_cast<uint64_t>(v.tv_sec) * 1000000000ULL + v.tv_nsec;
}

void CUPTIAPI request(uint8_t **data, size_t *size, size_t *maximum) {
    *maximum = 0;
    *data = nullptr;
    *size = 0;
    if (++outstanding <= 16) *data = static_cast<uint8_t*>(std::malloc(chunk));
    if (*data) *size = chunk;
    else {
        --outstanding;
        fail(-2);
    }
}

void collect(const CUpti_Activity *p) {
    if (used >= capacity) { fail(-3); return; }
    if (p->kind == kinds[0]) {
        auto a = reinterpret_cast<const CUpti_ActivityKernel10*>(p);
        rows[used++] = {1, a->start, a->end, a->streamId, 0, a->correlationId, a->deviceId};
    } else if (p->kind == kinds[1]) {
        auto a = reinterpret_cast<const CUpti_ActivityMemcpy6*>(p);
        rows[used++] = {2, a->start, a->end, a->streamId, a->bytes, a->correlationId, a->copyKind};
    } else if (p->kind == kinds[2]) {
        auto a = reinterpret_cast<const CUpti_ActivityMemset4*>(p);
        rows[used++] = {3, a->start, a->end, a->streamId, a->bytes, a->correlationId, a->deviceId};
    } else if (p->kind == kinds[3] || p->kind == kinds[4]) {
        auto a = reinterpret_cast<const CUpti_ActivityAPI*>(p);
        rows[used++] = {p->kind == kinds[3] ? 4u : 5u, a->start, a->end, a->threadId,
                        a->cbid, a->correlationId, a->returnValue};
    }
}

void drops(CUcontext ctx, uint32_t stream) {
    size_t n = 0;
    auto rc = cuptiActivityGetNumDroppedRecords(ctx, stream, &n);
    if (rc != CUPTI_SUCCESS) fail(rc);
    if (n) fail(-4);
}

void CUPTIAPI done(CUcontext ctx, uint32_t stream, uint8_t *data, size_t, size_t valid) {
    if (valid) {
        std::lock_guard<std::mutex> lock(guard);
        CUpti_Activity *p = nullptr;
        CUptiResult rc;
        while ((rc = cuptiActivityGetNextRecord(data, valid, &p)) == CUPTI_SUCCESS) collect(p);
        if (rc != CUPTI_ERROR_MAX_LIMIT_REACHED) fail(rc);
    }
    drops(ctx, stream);
    std::free(data);
    --outstanding;
}

void check(CUptiResult rc) {
    if (rc != CUPTI_SUCCESS) fail(rc);
}
} // namespace

extern "C" int stop_trace() {
    while (enabled > 0) check(cuptiActivityDisable(kinds[--enabled]));
    // Called after native greedy selection. Flush complete records only.
    check(cuptiActivityFlushAll(0));
    drops(nullptr, 0);
    check(cuptiGetLastError());
    return fault.load();
}

extern "C" int start_trace() {
    if (started) return -5;
    started = true;
    check(cuptiActivityRegisterTimestampCallback(stamp));
    check(cuptiSetThreadIdType(CUPTI_ACTIVITY_THREAD_ID_TYPE_SYSTEM));
    check(cuptiActivityRegisterCallbacks(request, done));
    for (auto kind : kinds) {
        if (fault.load()) break;
        auto rc = cuptiActivityEnable(kind);
        if (rc == CUPTI_SUCCESS) ++enabled;
        else fail(rc);
    }
    if (fault.load() && enabled) stop_trace();
    return fault.load();
}

extern "C" size_t trace_snapshot(const Row **ptr) {
    std::lock_guard<std::mutex> lock(guard);
    *ptr = rows;
    // A normal flush can retain buffers containing incomplete records.
    // Never admit a partial snapshot, even when drop counters are zero.
    return (!started || enabled || fault.load() || outstanding.load() != 0) ? 0 : used;
}

#ifdef READER_TEST
int main() {
    CUpti_ActivityKernel10 k{};
    k.kind = kinds[0]; k.start = 120; k.end = 126; k.correlationId = 15;
    CUpti_ActivityMemcpy6 c{};
    c.kind = kinds[1]; c.start = 128; c.end = 129; c.bytes = 512;
    CUpti_ActivityAPI r{};
    r.kind = kinds[3]; r.start = 119; r.end = 122; r.cbid = 131;
    collect(reinterpret_cast<CUpti_Activity*>(&k));
    collect(reinterpret_cast<CUpti_Activity*>(&c));
    collect(reinterpret_cast<CUpti_Activity*>(&r));
    const Row *p = nullptr;
    started = true;
    outstanding.store(1);
    if (trace_snapshot(&p) != 0) return 2;
    outstanding.store(0);
    if (trace_snapshot(&p) != 3 || p != rows) return 3;
    return !(used == 3 && rows[0].corr == 15 && rows[0].end == 126 &&
             rows[1].detail == 512 && rows[2].kind == 4 && rows[2].detail == 131);
}
#endif
