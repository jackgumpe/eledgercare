"""WP-0064 | Exact finite examples and synthetic schedules, no device, model or timer."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
import json
from math import comb
from struct import pack, unpack


def require(condition, label):
    if not condition:
        raise ValueError(label)


def f32(z):
    return unpack('>f', pack('>f', z))[0]


def bf(z):
    # Only finite, normal or zero, exactly FP32-representable input fixtures.
    bits = unpack('>I', pack('>f', z))[0]
    require(f32(z) == z and (z == 0 or 0 < ((bits >> 23) & 255) < 255), 'test domain')
    return unpack('>f', pack('>I', (bits + 0x7fff + ((bits >> 16) & 1)) & 0xffff0000))[0]


def fold(xs):
    # One possible reduction order for a counterexample. The GPU tree is unknown.
    result = 0.0
    for value in xs:
        result = f32(result + value)
    return result


def denominators():
    # Real softmax example, using exact exp(log(63)) = 63, exp(0) = 1.
    # This checks the normalization, not an exponential kernel.
    nums = [63] + [1] * 63
    weights = [F(num, sum(nums)) for num in nums]
    require(sum(weights) == 1 and weights[:2] == [F(1, 2), F(1, 126)], 'softmax denominator')
    require(F(1, sum([1] * 64)) == F(1, 64), 'equal logits')
    stock, trial, setup = [10, 20], [9, 18], 2
    net = sum(stock) - sum(trial) - setup
    ratio = F(net, sum(stock))
    require(net == 1 and ratio == F(1, 30), 'page denominator')
    return dict(score_sum=sum(nums), first_two=[str(v) for v in weights[:2]],
                stock_seconds=sum(stock), net_seconds=net, net_fraction=str(ratio))


def finite():
    tiny = 2.0**-24
    six = [8, 8*tiny, -8, 0, 0, 0]
    terms = [f32(bf(x) * 0.125) for x in six]
    left = bf(fold(terms))
    swapped = bf(fold([terms[i] for i in [0, 2, 1, 3, 4, 5]]))
    require((left, swapped) == (0, tiny), 'accumulation order')
    total = f32(8*0.125 + (1/32)*0.125)
    original, late = bf(f32(bf(total) - 1)), bf(f32(total - 1))
    require((original, late) == (0, 1/256), 'cast position')
    w = f32(1/8 + 1/4096)
    exact, low = bf(f32(8*w - 1)), bf(f32(8*bf(w) - 1))
    require((exact, low) == (1/512, 0), 'weight precision')
    # Exactly normalized rational scores. A boundary tie can change membership.
    scores = [F(1, 8)]*7 + [F(1, 456)]*57
    require(sum(scores) == 1 and scores[6] > scores[7], 'distribution')
    def mix(ids):
        return sum(scores[i] * int(i == 6) for i in ids)
    a, b = mix(range(6)), mix(range(1, 7))
    require((a, b) == (0, F(1, 8)), 'selection tie')
    return dict(left_and_reordered=[left, swapped], cast_before_and_after_shared=[original, late],
                f32_and_bf16_weight=[exact, low], tied_subsets=[float(a), float(b)],
                six_ones_native_and_renormalized=[sum(map(float, scores[:6])), 1])


def slots():
    bank = (2, 5, 17, 31, 48, 63)
    orders = list(permutations(range(6)))
    tried = 0
    for ids in permutations(bank):
        sorted_to_slot = sorted(range(6), key=ids.__getitem__)
        require([ids[j] for j in sorted_to_slot] == list(bank), 'dispatch sort')
        # Abstract per-expert output tagged by expert ID. Completion is arbitrary.
        for done in orders:
            result = [None]*6
            for i in done:
                result[sorted_to_slot[i]] = bank[i]
            require(tuple(result) == ids, 'completion-dependent output')
            tried += 1
    # A two-token negative control. A count identifies neither token ownership nor order.
    first = (bank, (1, 5, 17, 31, 48, 63))
    require(Counter(sum(first, ())) == Counter(sum(first[::-1], ())) and
            first[0] != first[1], 'multiplicity')
    return dict(pairs=tried, distinct_sets=comb(64, 6), index_bits=(comb(64, 6)-1).bit_length(),
                ordered_routes=comb(64, 6)*720)


def memory():
    h, w = 1280, 896
    one = 3*h*w*2
    routed, combined = 6*one, 8*one
    # Logical payload, not allocator peak. GiB is binary, GB/s is decimal.
    min_us = F(routed, 896000)
    require(min_us == F(1152, 25) and combined == 55050240, 'unit conversions')
    return dict(weight_bytes=dict(one=one, routed=routed, shared=2*one, combined=combined,
                                  banks=64*11*one, gate=64*h*2, six_per_decode_page=3993*routed),
                flops_per_six_linears_only=6*3*2*h*w, ideal_cold_us=float(min_us),
                route_tables_bytes=64*3*8*11, selected_pointer_bytes=6*3*8,
                per_layer_scratch_payload=dict(gathered=6*h*2, gate_up=2*6*w*2,
                                               products=6*w*2, routed=6*h*2, fp32_terms=6*h*4))


def chain(device, host, issue, service, count):
    """Serial stream. Integer time units. CPU issue i ready at host + i*issue."""
    require(min(device, host, issue, service) >= 0 and count > 0, 'inputs')
    end = device
    for i in range(1, count+1):
        end = max(end, host+i*issue) + service
    closed = max(device+count*service, host+issue+count*service, host+count*issue+service)
    require(end == closed, 'max-plus formula')
    return end


def arms(r, h, c, p, m, issue, single, grouped, barrier=0, extra=0):
    """Four upper-level design packages. The external join is a synthetic competitor."""
    result = {}
    for name, device_route, group in [('A', 0, 0), ('B', 1, 0), ('C', 0, 1), ('D', 1, 1)]:
        if device_route:
            device, host = max(r, p)+m, p
        else:
            device, host = r, max(r, h)+c
        finish = chain(device, host, issue, grouped if group else single, 5 if group else 30)
        result[name] = max(finish, barrier) + (extra if name == 'D' else 0)
    return result


def interaction(t):
    return t['B'] + t['C'] - t['D'] - t['A']


def propagate(releases, starts, durations, width):
    """Exhaust a small fixed-release model. Bound the last-stage advantage."""
    old = [s+d for s, d in zip(starts, durations)]
    new = [old[0]]
    cap = 0
    for i in range(1, len(old)):
        slack = max(0, old[i-1]-releases[i])
        cap = min(slack, cap) if i % width else slack
        delay = starts[i] - max(releases[i], old[i-1])
        require(delay >= 0, 'bad reconstruction')
        early = releases[i] if i % width == 0 else max(new[-1], releases[i])
        new.append(early + delay + durations[i])
        require(old[i]-new[-1] == cap, 'propagation identity')
    require(0 <= old[-1]-max(new) <= cap, 'last completion')
    return old[-1]-max(new)


def pilot():
    # Fable's order witness, with exact inputs in the FP32 normal range.
    terms = [1., 2.**-8, 2.**-24, 2.**-24]
    a, b = bf(fold(terms)), bf(fold(terms[::-1]))
    require((a, b) == (1., 1.0078125), 'Fable order witness')
    # Neon tiled product witness. Every multiplicand is exactly BF16.
    terms = [bf(x) for x in [2**24, 1, 1, -(2**24)]]
    dot = [bf(fold(terms)), bf(fold([fold(terms[::3]), fold(terms[1:3])]))]
    require(dot == [0, 2], 'dot tree')
    return dict(reordered=[a, b], dot=dot, projection_elements=3993*6*(896+896+1280),
                expert_elements=3993*6*1280, bank_bytes=11*64*6881280,
                scratch_write_bytes=3993*6*6881280, aggregate_120us=3993*120,
                extra_expert_activities_per_forward=11*(64-6)*5)


def verify_grids():
    tested = 0
    for d, h, issue, service, n in product(range(6), range(6), range(7), range(7), (1, 5, 30)):
        chain(d, h, issue, service, n)
        tested += 1
    fixes = Counter()
    # Nondecreasing releases for two abstract experts, each with two operations.
    for a, b, c in product(range(5), repeat=3):
        releases = [0, a, a+b, a+b+c]
        for lags in product(range(3), repeat=4):
            ends, starts = 0, []
            for r, lag in zip(releases, lags):
                starts.append(max(r, ends)+lag)
                ends = starts[-1]+2
            fixes[propagate(releases, starts, [2]*4, 2)] += 1
    require(len(fixes) > 1, 'prevent vacuous bound')
    return dict(chains=tested, fixed_cases=sum(fixes.values()), fixed_gain_counts=dict(fixes))


def scenarios():
    # r,h,c,p,m,issue,single,grouped,external_floor,D_only_cost. Arbitrary time units.
    cases = dict(
        issue_pressure=[10, 8, 3, 9, 2, 4, 1, 6, 0, 0],
        service_pressure=[10, 8, 3, 9, 2, 1, 4, 24, 0, 0],
        saturated_and_costly=[10, 8, 3, 9, 9, 1, 4, 26, 0, 0],
        masked=[10, 8, 3, 9, 2, 4, 1, 6, 200, 0],
        coupling=[10, 8, 3, 9, 2, 4, 1, 6, 0, 8],
        serial_device_wins=[10, 8, 8, 9, 2, 1, 4, 28, 0, 0],
        cooperative=[10, 8, 6, 6, 1, 3, 5, 1, 0, 0])
    rows = {}
    for name, args in cases.items():
        t = arms(*args)
        rows[name] = dict(parameters=args, finish=t, interaction=interaction(t),
                          best=[k for k in t if t[k] == min(t.values())])
    return rows


def interaction_check():
    # Neon R3. Common issue interval, no outside competitor or joint cost.
    counts = Counter()
    for r, h, c, p, m, a, s, sg in product(range(3), repeat=8):
        t = arms(r, h, c, p, m, a, s, sg)
        x = max(r, p)+m-p-a
        u, v = 29*max(0, a-s), 4*max(0, a-sg)
        i = interaction(t)
        require(i == max(0, x-u)-max(0, x-v), 'difference of excesses')
        require((i > 0) == (v > u and x > u), 'positive interaction condition')
        require(i <= 0 or sg < s, 'conditional service restriction')
        counts['positive' if i > 0 else ('negative' if i < 0 else 'zero')] += 1
    negative = arms(10, 0, 1, 1, 1, 3, 1, 3)
    masked = arms(0, 0, 0, 0, 2, 0, 3, 3, 50)
    require(negative == dict(A=102, B=92, C=29, D=26) and interaction(negative) == -7,
            'intrinsic negative interaction')
    require(masked == dict(A=90, B=92, C=50, D=50) and interaction(masked) == 2,
            'masked regression')
    return dict(grid=sum(counts.values()), signs=dict(counts), negative=negative, masked=masked)


def flush():
    # Neon R2. Artificial FIFO, 20 jobs per flush, final return drains the queue.
    def run(force):
        host = gpu = 0
        pending = []
        for index in range(30):
            light = index < 10
            host += 10 if light else 1
            pending.append(1 if light else 10)
            fence = force and index == 9
            if fence or len(pending) == 20:
                host += int(fence)
                gpu = max(host, gpu) + sum(pending)
                pending.clear()
                if fence:
                    host = gpu + 1
        return max(host+200, gpu) + sum(pending)
    times = [run(True), run(False)]
    require(times == [332, 420], 'changed flush phase')
    return dict(with_and_without_us=times)


def balanced():
    # One full Williams square. Permute labels once per block, keeping positions fixed.
    rows = ('ABDC', 'BCAD', 'CDBA', 'DACB')
    require(all(sorted(r) == list('ABCD') for r in [*rows, *zip(*rows)]), 'position balance')
    pairs = Counter(edge for row in rows for edge in zip(row, row[1:]))
    require(pairs == Counter(permutations('ABCD', 2)), 'ordered pairs')
    def test(times):
        values = []
        for perm in permutations('ABCD'):
            relabel = dict(zip('ABCD', perm))
            totals = Counter()
            for x in ''.join(rows):
                totals[relabel[x]] += times[x]
            values.append(totals['A'] - totals['D'])
        return F(sum(x >= values[0] for x in values), len(values))
    best = test(dict(A=10, B=9, C=8, D=7))
    tie = test(dict.fromkeys('ABCD', 1))
    require((best, tie) == (F(1, 12), 1), 'randomization ranks')
    return dict(rows=rows, assignments=24, max_contrast_tail=str(best), tied_tail=str(tie))


def decision(gains, budget, setup, exact=True, qualified=True, setup_budget=0):
    """Paired net savings interval with one price for setup. Integer time units."""
    if exact is False:
        return 'veto'
    if (not qualified or exact is not True or not gains or len(budget) != len(gains)
            or any(type(v) is not int for v in [*gains, *budget, setup, setup_budget])
            or min(*budget, setup, setup_budget) < 0):
        return 'incomplete'
    centre = sum(gains) - setup
    radius = sum(budget) + setup_budget
    if centre > radius:
        return 'positive'
    if centre + radius <= 0:
        return 'no positive gain'
    return 'unresolved'


def price():
    tests = [decision([4, 5], [1, 1], x) for x in [6, 7, 11]]
    tests += [decision([1], [0], 0, False), decision([1], [0], 0, None),
              decision([1, None], [0, 0], 0), decision([1], [0], 0, True, False)]
    require(tests == ['positive', 'unresolved', 'no positive gain', 'veto']+['incomplete']*3,
            'economic decision')
    tests.extend([decision([4, 5], [1, 1], 6, setup_budget=b) for b in (1, -1)])
    require(tests[-2:] == ['unresolved', 'incomplete'], 'setup uncertainty')
    return tests


if __name__ == '__main__':
    print(json.dumps(dict(denominators=denominators(), pilot=pilot(), finite=finite(), permutations=slots(),
                          memory=memory(), grids=verify_grids(),
                          simulations=scenarios(), decisions=price(), flush=flush(),
                          interaction=interaction_check(), randomization=balanced()), sort_keys=True, indent=2))
