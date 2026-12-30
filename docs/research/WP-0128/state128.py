"""Deterministic scalar checks and memory arithmetic for state.md. No learned model."""
from hashlib import sha256
import json
from math import exp, expm1, isclose, log, log2
from pathlib import Path
from struct import pack, unpack

TRUTH = Path(__file__).resolve().parents[1] / "WP-0113/truth.json"
MIB = 2**20


def check(condition, label):
    if not condition:
        raise ValueError(label)


def close(a, b):
    return isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)


def ctc_steps(text):
    return len(text) + sum(a == b for a, b in zip(text, text[1:]))


def register():
    data = TRUTH.read_bytes()
    check(sha256(data).hexdigest() == "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae",
          "unexpected WP-0113 truth")
    pages = json.loads(data)
    rows = [(p["page"], i, s) for p in pages for i, (s, *_) in enumerate(p["lines"], 1)]
    check(all(32 <= ord(c) <= 126 for _, _, s in rows for c in s), "printable ASCII")
    lengths = [len(s) for _, _, s in rows]
    repeats = [ctc_steps(s) - len(s) for _, _, s in rows]
    overflow = [(p, i, s, len(s), ctc_steps(s)) for p, i, s in rows if ctc_steps(s) > 64]
    counts = (len(pages), len(rows), sum(lengths), sum(repeats), sum(r > 0 for r in repeats))
    check(counts == (192, 1116, 49306, 444, 391), "line census")
    check(len(overflow) == 1 and overflow[0][:2] == (5, 42) and overflow[0][3:] == (62, 65)
          and max(lengths) == 63 and ctc_steps("444") == 5, "CTC minimum")
    print("Register pages, lines, characters, adjacent equals, affected lines", counts)
    print("Only failure at 64 frames (page, line, label, length, minimum)", overflow[0])


def held(h, distance, q, target, leak=.25):
    """One exact scalar step with held conductance, including q=0 on blank support."""
    check(distance >= 0 and q >= 0 and leak > 0 and abs(target) <= 1, "step domain")
    rate = leak + q
    write = -expm1(-rate * distance)
    return h + write * (q * target / rate - h)


def combine(left, right):
    """Apply left, then right, each a scalar affine map (multiplier, offset)."""
    a, b = left
    c, d = right
    return c*a, c*b+d


def split_and_scan():
    for q in (0, .3, 2):
        for h in (-1, -.1, 1):
            whole = held(h, 4, q, .7)
            pair = held(held(h, .25, q, .7), 3.75, q, .7)
            check(close(whole, pair) and abs(whole) <= 1, "held split")
    maps, h = [], .6
    for distance, q, target in ((.25, 1, .9), (2, 0, 0), (1, .8, -.4)):
        maps.append((exp(-(.25+q)*distance), held(0, distance, q, target)))
        h = held(h, distance, q, target)
    a, b = combine(maps[0], combine(*maps[1:]))
    c, d = combine(combine(*maps[:2]), maps[2])
    check(close(h, a*.6+b) and close(a, c) and close(b, d), "associative scan")
    short, long = (held(1, size, 0, 0) for size in (1, 4))
    wrong = held(1, 4/2, 0, 0)
    check(long < .5 < short and wrong > .5 and close(short**4, long), "geometry")
    print(f"Affine scan {h:.9f}, blank short {short:.9f}, long {long:.9f}, double height {wrong:.9f}")
    print(f"Interval half-life {log(2)/.25:.6f} line heights")


def gate(h):
    return 2/(1+exp(-.2*h))


def numerical():
    # x fixes bias 0 and target .9. Independent fine RK4 reference for the true feedback ODE.
    def rhs(h):
        return -.25*h + gate(h)*(.9-h)

    def rk4(n):
        dt, x = 1/n, -.8
        for _ in range(n):
            a = rhs(x)
            b = rhs(x + dt*a/2)
            c = rhs(x + dt*b/2)
            d = rhs(x + dt*c)
            x += dt*(a+2*b+2*c+d)/6
        return x

    reference = rk4(4096)
    check(close(reference, rk4(2048)), "reference refinement")
    print(f"Feedback numerical reference {reference:.9f}")
    previous = 1
    for k in (1, 4, 16, 64):
        h = -.8
        for _ in range(k):
            h = held(h, 1/k, gate(h), .9)
            check(abs(h) <= 1, "bounded frozen step")
        error = abs(h-reference)
        check(error < previous, "refinement")
        previous = error
        print(f"  K={k:2} frozen {h:.9f} absolute error {error:.9f}")
    check(previous < .0005, "last step error")
    # Explicit and semi-implicit Euler on h'=-h with h(0)=1.
    check(1-3 == -2 and 1/(1+3) == .25 and close(held(1, 3, .75, 0), exp(-3)), "Euler")
    # A bounded cell with locally expanding feedback at h=.5.
    def field(h):
        return -h + 2/(1+exp(-16*(h-.5))) * (1-h)
    slope = (field(.500001)-field(.499999))/.000002
    check(field(.5) == 0 and abs(slope-2) < 1e-8, "expanding equilibrium")
    # CfC equation (4), g(h)=h, second head zero and f=1.
    def cfc(h, delta):
        return h/(1+exp(delta))
    check(cfc(1, 0) == .5 and not close(cfc(cfc(1, 1), 1), cfc(1, 2)), "CfC boundary")
    print(f"Feedback slope {slope:.6f}, CfC direct {cfc(1,2):.6f}, split {cfc(cfc(1,1),1):.6f}")
    # Round a positive, normal float32 coefficient to nearest-even bfloat16.
    bits, = unpack(">I", pack(">f", exp(-.001)))
    bf, = unpack(">f", pack(">I", (bits + 0x7fff + ((bits >> 16) & 1)) & 0xffff0000))
    check(bf == 1 and exp(-1) < .37, "coefficient rounding")
    print(f"1000 blank steps, rounded multiplier {bf**1000:.6f}, real {exp(-1):.6f}")


def resources():
    # Bytes for deliberately stated shapes. Excludes all unlisted workspaces.
    B, T, D, R, L, K, C, N, V = 16, 256, 256, 2, 4, 4, 512, 16, 96
    carry = 4*B*R*L*D
    ssm = 4*B*R*L*C*N
    snapshots = 4*B*R*T*L*D
    base = 2*B*3*48*1024 + 2*B*T*(2*D+R*D) + 4*B*T*V
    buffers = {
        "BF16 weights (illustrative 100M)": 2*10**8,
        "Common crop, features, logits": base,
        "Full resolution 64 channel reader map": 2*B*48*1024*64,
        "Recurrent carry": carry,
        "SSM carry": ssm,
        "SSM convolution history (3)": 4*B*R*L*C*3,
        "Affine pairs, one layer": 2*4*B*T*R*D,
        "SSM expanded pairs, one layer": 2*4*B*T*R*C*N,
        "Attention score array, 8 heads": 2*B*8*T*T,
        "Feedback states saved for backward": K*snapshots,
        "SSM states saved for backward": 4*B*R*T*L*C*N,
        "Training parameter package (100M)": 16*10**8,
    }
    check((base, carry, ssm) == (14*MIB, MIB//8, 4*MIB), "memory units")
    print("Illustrative allocations in MiB, alternatives and lifetimes differ")
    for name, size in buffers.items():
        print(f"  {name}: {size/MIB:.3f}")
    print("Bidirectional layers, stages for recurrence, K-step feedback, ideal tree upper bound",
          L*T, L*T*K, 2*L*int(log2(T)))


if __name__ == "__main__":
    register()
    split_and_scan()
    numerical()
    resources()
