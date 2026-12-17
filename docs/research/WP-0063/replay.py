"""WP-0063. Read only the pinned Git objects. Standard library, no inference."""
import gzip
import hashlib
import json
import os
import subprocess
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PINS = json.loads((ROOT / 'docs/coordination/WP-0063/inputs.json').read_bytes())
PIN = '287db652faf967524798ed21b44e5fc6cc62688f'
NS = 1_000_000_000


def need(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', str(ROOT), *args],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0'))


def data(name):
    b = git('cat-file', 'blob', PIN + ':' + name)
    if name in PINS['ordinary']:
        oid = hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()
        need(oid == PINS['ordinary'][name], name)
    return b


def pin_check():
    need(PIN == PINS['archive'] and len(PINS['ordinary']) == 49, 'evidence revision')
    trees = PINS['git_objects']
    got = git('rev-parse', *(PIN + ':' + p for p in trees)).decode().splitlines()
    need(got == list(trees.values()) and len(got) == 18, 'trees and source blobs')
    manifest = json.loads(data('workers/local_ocr/manifests/model-files.json'))
    need(manifest['revision'] == '0480966938291445591f69f08a13b041c073a96a', 'model revision')
    by_name = {entry['path']: entry for entry in manifest['files']}
    for name in ('config.json', 'modeling_unlimitedocr.py', 'modeling_deepseekv2.py',
                 '_sparse_base_impl.py'):
        b = data('research/astra/sources/hf-' + name + '.txt')
        oid = hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()
        need(oid == by_name[name]['git_blob_sha1'], name)
        if name == 'config.json':
            need(json.loads(b)['sparse_attention_config']['page_token_id'] == 128827, 'marker')


def bounds(p, d, c, eps):
    need(all(type(t) is int for t in (p, d, c, eps)) and 0 < d <= p
         and min(c, eps) >= 0, 'invalid clock')
    lo, hi = max(0, c - eps - (p - d)), min(d, c + eps)
    need(lo <= hi, 'infeasible charge')
    return lo, hi


def guard_actions(ids):
    """Mathematical prefix reconstruction only. No logits or live state observed."""
    out = []
    for j in range(len(ids) + 1):
        prefix = ids[:j]
        # Candidate full 35-grams contained in the trailing 128 generated IDs.
        banned = {prefix[i + 34] for i in range(max(0, j - 128), j - 34)
                  if prefix[i:i + 34] == prefix[-34:]}
        count = prefix.count(128827)
        length = j if not count else prefix[::-1].index(128827)
        if count > 1 or (count == 1 and length >= 20000):
            page = 'force EOS'
        elif length >= 20000:
            page = 'force marker'
        else:
            page = 'ban EOS' if not count else 'no change'
        out.append((sorted(banned), count, length, page))
    return out


def ns(seconds):
    ticks = seconds * NS
    need(int(ticks) == ticks, 'not integral nanoseconds')
    return int(ticks)


def ordinary():
    prefix = 'docs/research/WP-0056/evidence/'
    summary = json.loads(data(prefix + 'summary.json'), parse_float=Decimal)
    need(summary['verdict'] == 'FAIL_SPREAD' and len(summary['rows']) == 7
         and summary['rows'][0]['row'] == '00-warmup', 'six scored stock calls')
    checked = set()

    def obj(part):
        path = prefix + part
        b = data(path)
        need(path in PINS['ordinary'], 'unbound file')
        if not part.endswith('.call.json'):
            need(sha(b) == summary['raw_artifact_sha256'][part], part)
            checked.add(part)
        return json.loads(b, parse_float=Decimal)

    out, last = [], -1
    for i, row in enumerate(summary['rows'][1:], 1):
        label = f'0{i}-A{i}'
        u = obj(f'progress/{2*i+5:02}-{label}-start.json')
        v = obj(f'progress/{2*i+6:02}-{label}-end.json')
        cpu, call = obj(f'cpu/{label}.cpu.json'), obj(f'rows/{label}.call.json')
        win, raw, page, pred = (obj(f'rows/{label}/{f}.json')
                                for f in ('window-001', 'raw-001', 'page-001', 'prediction'))
        need(all((x['pid'], x['tid']) == (23024, 28840) for x in [u, v, cpu, row])
             and u['step'] == v['step'] == call['row'] == row['row'] == label
             and (u['phase'], v['phase']) == ('start', 'end'), label + ' identity')
        m = win['clock_marks_ns']
        ticks = [u['ns'], call['sync_begin_ns'], call['page_begin_ns'], m['first_token'],
                 m['last_token'], m['generate_end'], call['page_end_ns'], call['sync_end_ns'], v['ns']]
        need(last < ticks[0] and ticks == sorted(ticks), label + ' nesting')
        last = ticks[-1]
        p, t, d, middle = (ticks[y] - ticks[x] for x, y in [(0, 8), (1, 7), (3, 5), (3, 4)])
        need(t == row['outer_ns'] == ns(v['outer_s']) and d == row['post_first_ns'], 'delta')
        charges = {}
        for key, delta in row['cpu_delta_s'].items():
            value = ns(cpu['after'][key]) - ns(cpu['before'][key])
            need(value == ns(delta) and value >= 0, 'charge')
            charges[key] = value
        c, process = (charges[s + '_user_s'] + charges[s + '_kernel_s'] for s in ('thread', 'process'))
        ids = win['window_token_ids']
        need(call['arm'] == 'A' and call['observed'] is False
             and call['status'] == row['status'] == 'completed' and row['parity'] is True
             and call['parity']['exact'] is True and row['time_ok'] and row['vram_ok'], 'row validity')
        need(ids == raw['token_ids'] and len(ids) == 363 and
             sha(json.dumps(ids, separators=(',', ':')).encode()) == row['id_sha256']
             and win['raw_output'] == raw['raw_output'] and
             sha(win['raw_output'].encode()) == row['raw_utf8_sha256'], 'tokens and raw bytes')
        need(page['source_sha256'] == raw['source_sha256'] == row['source'] ==
             win['source_sha256'] == call['request']['sha256']
             and page['page'] == win['first_page'] == win['pages'] == win['expected_pages'] == 1
             and win['finish_reason'] == 'stop' and win['eos_id'] == 1
             and win['eos_is_excluded_from_returned_ids'] and win['forward_count'] == 364
             and win['wp55_common_calls'] == dict(ngram_guard=364, page_guard=364, stream_put=363),
             'page, guards and termination')
        kw = win['native_call_kwargs']
        need(kw['ngram_window'] == 128 and kw['no_repeat_ngram_size'] == 35
             and kw['ngram_whitelist_token_ids'] is None and kw['page_count_guard']
             and kw['max_page_tokens'] == 20000 and kw['temperature'] == 0, 'guard contract')
        signature = (ids, win['raw_output'], page, pred, kw, win['kernel_path'], call['request'])
        if i == 1:
            ref = signature
        need(signature == ref, 'row drift')
        out.append(dict(row=label, P=p, T=t, D=d, middle=middle, C=c,
                        user=charges['thread_user_s'], process=process))
    need(len(checked) == 42, 'digest coverage')
    actions = guard_actions(ref[0])
    need(guard_actions([9]*35)[-1][0] == [9] and guard_actions([128827]*2)[-1][3] == 'force EOS',
         'guard positive controls')
    return out, dict(ngram_nonempty=sum(bool(a[0]) for a in actions),
                     page=dict(Counter(a[3] for a in actions)),
                     prefix_states=len(actions), observed_masks=False)


def contrast(rows, key):
    return F(sum(r[key] for r in rows[:5]), 5) - rows[5][key]


def sensitivity(rows, eps):
    intervals = [bounds(r['P'], r['D'], r['C'], eps) for r in rows]
    left, right = zip(*intervals)
    return dict(epsilon_ns=eps, intervals_ns=intervals,
                min_pct=round(100*min(a/r['D'] for a, r in zip(left, rows)), 7),
                contrast_ns=[(sum(side[:5]) - 5 * other[5]) / 5
                             for side, other in [(left, right), (right, left)]])


def profiled():
    """Recompute the two clock envelopes using the published timeline projection."""
    root = 'docs/research/WP-0058/page/'
    t = json.loads(gzip.decompress(data(root + 'timeline.json.gz')))
    gpu = sorted(t['gpu'], key=lambda x: x['start'])
    api = {r['corr']: r for r in t['api']}
    need(len(api) == len(t['api']) and len(gpu) == len({r['corr'] for r in gpu}) == 6974,
         'unique correlations')
    launch = [api[g['corr']] for g in gpu]
    need(all((g['device'], g['context'], g['stream']) == (0, 1, 7) and
             (a['pid'], a['tid']) == (t['pid'], t['tid']) for g, a in zip(gpu, launch)),
         'single captured stream and issuing thread')
    fences = sorted((a['start'], a['end']) for a in t['api']
                    if a['name'] == 'cudaDeviceSynchronize' and a['tid'] == t['tid'])
    lower = max(a['start']-g['start'] for g, a in zip(gpu, launch)) - 500
    upper = min(end - g['end'] for g, a in zip(gpu, launch)
                for start, end in fences if start >= a['end']) + 500
    scalar = []
    for row in json.loads(data(root + 'scalar-fences.json')):
        transfer, cp, sync = [row[k] for k in ('gpu', 'copy', 'sync')]
        need(transfer['external'] == cp['external'] == sync['external']
             and transfer['correlation'] == cp['correlation'] and transfer['stream'] == 7
             and api[sync['correlation']]['end'] == sync['end_ns']
             and cp['end_ns'] <= sync['start_ns'] and transfer['bytes'] == 8, 'scalar witness')
        scalar.append(sync['end_ns'] - transfer['end_ns'] + 500)
    need(len(scalar) == 2 and lower <= min(scalar) <= upper, 'fences')
    future, earliest = [], None
    for a in reversed(launch):
        earliest = min(a['start'], earliest) if earliest is not None else a['start']
        future.append(earliest)
    future.reverse()

    def count(lo, hi):
        c, pre = Counter(), 0
        for prev, nxt, a, f in zip(gpu, gpu[1:], launch[1:], future[1:]):
            end = prev['end']
            width = nxt['start'] - end
            need(width > 0, 'disjoint recorded activity')
            c['late' if a['start'] > end + hi else
              'returned' if a['end'] < end + lo else 'uncertain'] += 1
            pre += max(0, min(width, f - end - hi))
        return dict(offset_ns=[lo, hi], counts=c, pre_ns=pre)

    scopes = [s for s in t['scopes'] if s['name'] == 'wp55/rotary2d' and s['tid'] == t['tid']]
    inside = [(g, a) for g, a in zip(gpu, launch)
              if any(s['start'] <= a['start'] and a['end'] <= s['end'] for s in scopes)]

    def union(rows):
        total, right = 0, 0
        for a, b in sorted((x['start'], x['end']) for x in rows):
            total += max(0, b - max(a, right))
            right = max(right, b)
        return total

    waits = json.loads(data('docs/research/WP-0059/evidence/wait-witnesses.json'))['waits']
    return dict(primary=count(lower, upper), scalar=count(lower, min(scalar)),
                wider=count(lower-100000, upper+100000), activities=len(gpu),
                wait_ns=[w['end_ns'] - w['out_ns'] for w in waits],
                rotary=dict(calls=len(scopes), host_ns=union(scopes), activities=len(inside),
                            device_ns=union(g for g, a in inside), issue_ns=union(a for g, a in inside)))


# Mirrors the proposal's finite screen. A positive label only sends the case for review.
ORDER = ('EG', 'GE', 'GE', 'EG', 'EG', 'GE')
MS = 1_000_000


def screen(pairs, setup=0):
    # Input rows (order, stock_ns, replay_ns, exact, complete). Preserve all attempts.
    if any(row[3] is False for row in pairs):
        return 'veto'
    if (tuple(row[0] for row in pairs) != ORDER or type(setup) is not int or setup < 0
            or any(parity is not True or valid is not True or
                   any(type(t) is not int or not 0 < t <= 120*NS for t in (e, g))
                   for _, e, g, parity, valid in pairs)):
        return 'incomplete'
    for times in list(zip(*pairs))[1:3]:
        if 20*max(times) > 21*min(times):
            return 'unstable'
    for order in set(ORDER):
        margin = sum(F(19*e, 20) - g - F(setup, 6) for o, e, g, _, _ in pairs if o == order)
        if margin < 0:
            return 'hold'
    return 'review'


def paired_tests(stock):
    def pair(e, g):
        return [(o, e, g, True, True) for o in ORDER]

    flat = pair(NS, 940*MS)
    drift = [(o, NS if o == 'EG' else 940*MS, 940*MS if o == 'EG' else NS, True, True)
             for o in ORDER]  # Each second slot is 6% faster, irrespective of treatment.
    common = [(o, x, x*94//100, True, True) for o, x in zip(ORDER, stock)]
    need(all(100*g == 94*e for _, e, g, _, _ in common), 'rounding')
    # Fixed slot pattern. In every pair, the slot assigned G by ORDER is intrinsically faster.
    slots = [(NS, 940*MS) if o == 'EG' else (940*MS, NS) for o in ORDER]
    null_diffs = []
    for first in combinations(range(6), 3):
        null_diffs.append(sum(x-y if j in first else y-x for j, (x, y) in enumerate(slots)))
    need(len(null_diffs) == 20 and max(null_diffs) == 360*MS and
         null_diffs.count(360*MS) == null_diffs.count(-360*MS) == 1, 'balanced enumeration')
    cases = [
        ('threshold', flat, 60*MS, 'review'), ('setup_plus_1ns', flat, 60*MS+1, 'hold'),
        ('null', pair(NS, NS), 0, 'hold'), ('slower', pair(NS, NS+MS), 0, 'hold'),
        ('timing_drift', drift, 0, 'unstable'), ('fixed_slot_null', flat, 0, 'review'),
        ('common_shock_real_6pct', common, 0, 'unstable'),
        ('order_miss', [(o, NS, (920 if o == 'EG' else 960)*MS, True, True)
                        for o in ORDER], 0, 'hold'),
        ('guard_mismatch', flat[:-1]+[('GE', NS, 1, False, False)], 0, 'veto'),
        ('no_guard_evidence', flat[:-1]+[('GE', NS, 1, None, True)], 0, 'incomplete'),
        ('unexplained_fallback', flat[:-1]+[('GE', NS, 1, True, False)], 0, 'incomplete'),
        ('timeout', pair(NS, 121*NS), 0, 'incomplete'), ('missing', flat[:-1], 0, 'incomplete'),
        ('unpriced', flat, None, 'incomplete'), ('wrong_order', flat[::-1], 0, 'incomplete')]
    results = {}
    for name, pairs, setup, expected in cases:
        results[name] = screen(pairs, setup)
        need(results[name] == expected, name)
    return dict(synthetic=results, sharp_null_sum_ms=sorted(x//MS for x in null_diffs))


def witness():
    """Two resource clocks. Delay coordinate is measured in abstract ms."""
    def finish(h, g, exposed):
        return max(h, g) + exposed

    # Identical baseline accounting; one program runs serially, the other polls.
    cases = {}
    for key, h, g, other in [('serial', 90, 0, 8), ('poll', 8, 98, 0)]:
        before = finish(h, g, other)
        after = finish(h-4, g, other)
        need(before == 98 and before + 2 == 100, 'constructed witness')
        cases[key] = before - after
    need(cases == dict(serial=4, poll=0), 'nonidentification')
    for h, g in product(range(12), repeat=2):
        for x in range(h+1):
            need(max(h, g)-max(h-x, g) == min(x, max(0, h-g)), 'join')
    return cases


def audit_bounds():
    # Enumerate the possible numbers of busy ticks in both parts independently.
    tests = 0
    for p in range(1, 13):
        for d, eps in product(range(1, p+1), range(4)):
            for charge in range(p+eps+2):
                xs = {x for x in range(d+1) for y in range(p-d+1) if abs(x+y-charge) <= eps}
                try:
                    lo, hi = bounds(p, d, charge, eps)
                except ValueError:
                    need(not xs, 'false rejection')
                else:
                    need(xs and xs == set(range(lo, hi+1)), 'extrema or hole')
                tests += 1
    for bad in ((2, 3, 1, 0), (2, 0, 0, 0), (1, 1, -1, 0), (1, 1, 1, -1)):
        try:
            bounds(*bad)
        except ValueError:
            continue
        raise ValueError('bad bound accepted')
    return tests



def delay_check():
    """Synthetic matched-position contrast only. Milliseconds, never a timer."""
    d = 8
    checked = 0
    for w, r in product(range(32), repeat=2):
        pre = max(w + d, r)
        post = max(w, r) + d
        need(post - pre == min(d, max(0, r-w)), 'absorbed delay')
        # Holding readiness fixed, a positive perturbation gives an upper bound
        # on the benefit of trimming the same work. Never use it as a lower bound.
        for cut in range(w+1):
            saved = max(w, r) - max(w-cut, r)
            need(0 <= saved*d <= (pre-max(w, r))*cut, 'one-sided bound')
            checked += 1

    def simulate(slack, bias=0):
        # Synthetic draw of orientations. Reverse each item on the other page.
        diffs = []
        for j in range(362):
            post_page = (j + j//2) % 2
            vals = []
            for run in (0, 1):
                w = 11 + j % 3
                r = w + slack
                post = run == post_page
                base = 7*run + 2*(j % 5)
                span = max(w, r)+d if post else max(w+d, r)
                vals.append(span + base + (bias if post else 0))
            diffs.append(vals[post_page] - vals[1-post_page])
        return float(F(sum(diffs), len(diffs)*d))

    vals = [simulate(0), simulate(3), simulate(12), simulate(0, 8)]
    need(vals == [0, 0.375, 1, 1], 'dose normalization or cancellation')
    return dict(cases=checked, serial_partial_full_and_biased_null=vals,
                fixed_cost_ms_per_page=362*d, required_net_ns_per_call_at_8712=2392713330/8712)


def observer_check():
    obs = json.loads(data('docs/research/WP-0059/evidence/observer.json'))
    rot = [a for a in obs['matched'] if a['tag'] == 'wp55/rotary2d']
    need(len(rot) == 48, 'outer timer population')
    qpc = sum(a['q_end']-a['q_start'] for a in rot)
    kineto = sum(a['kineto_end']-a['kineto_start'] for a in rot)
    return dict(qpc_sum_ns=qpc, kineto_sum_ns=kineto, difference_ns=qpc-kineto)

def main():
    pin_check()
    rows, guard = ordinary()
    pages = [r['T'] for r in rows]
    contrast_ns = {k: int(contrast(rows, k)) for k in ('T', 'D', 'middle', 'C', 'user')}
    need(contrast_ns['T'] == 7068221600 and contrast_ns['D'] == 7082282300, 'archive contrast')
    mean = F(sum(pages[:5]), 5)
    print(json.dumps(dict(
        archive=PIN, rows_ns=rows, guard_reconstruction=guard, contrast_ns=contrast_ns,
        stock_spread_pct=round(100*(max(pages)-min(pages))/min(pages), 6),
        thread_process_pct=round(100*sum(r['C'] for r in rows)/sum(r['process'] for r in rows), 6),
        common_95pct_budget_ns=min((r['C']-r['P'])*20+r['D'] for r in rows)//20,
        cpu=[sensitivity(rows, e) for e in [0, NS//10, NS, 3*NS//2]],
        gross_floor_ns_before_overhead={str(percent): int(mean*percent/100) for percent in (5, 10, 15, 20)},
        dose=delay_check(), observer=observer_check(),
        profile=profiled(), counterexample_ms=witness(), grid_tests=audit_bounds(), pairs=paired_tests(pages)
    ), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
