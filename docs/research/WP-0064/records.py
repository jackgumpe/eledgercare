"""WP-0064 | Reconstruct one profiled window. Python 3.12 stdlib, no model imports."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
PIN = '8af6d7eb753c9826024e785523071c142093790c'
INPUTS = json.loads((ROOT / 'docs/coordination/WP-0064/inputs.json').read_bytes())
BF = 'struct c10::BFloat16'
I64 = '__int64'


def check(ok, what):
    if not ok:
        raise ValueError(what)


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', str(ROOT), *args],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0'))


def get(path):
    return git('cat-file', 'blob', PIN + ':' + path)


def obj(relative):
    b = get('docs/research/WP-00' + relative)
    return json.loads(gzip.decompress(b) if relative.endswith('.gz') else b)


def sha(b):
    return sha256(b).hexdigest()


def provenance():
    refs = INPUTS['objects']
    check(INPUTS['integration_base'] == PIN and len(refs) == 42, 'pins')
    actual = git('rev-parse', *(PIN + ':' + path for path in refs)).decode().splitlines()
    check(actual == list(refs.values()), 'object identity')
    pre = obj('56/evidence/suite-preflight.json')
    trace = obj('58/page/source.json')
    root = 'workers/local_ocr/'
    # protocol.py 114-126. This is a directory digest, not a single-file hash.
    py = git('ls-tree', '--name-only', PIN + ':' + root + 'local_ocr').decode().splitlines()
    files = ['run_worker.py'] + sorted('local_ocr/' + p for p in py if p.endswith('.py'))
    h = sha256()
    for f in files:
        b = get(root + f).replace(b'\r\n', b'\n')
        h.update(f'{f}:{len(b)}:{sha(b)}\n'.encode())
    check(h.hexdigest() == pre['worker_source_sha256'] == trace['worker_source'], 'worker digest')
    lock = get(root + 'manifests/dependency-lock.json')
    dep = json.loads(lock)
    check(dep['cuda']['required_arch'] == 'sm_120' and
          dep['cuda']['torch_cuda_version_expected'] == '13.0' and
          dep['triton_policy'] == 'absent' and 'triton' in dep['forbidden_importable_modules']
          and dep['allowed_unlocked_tooling'] == ['pip'], 'runtime boundary')
    manifest = get(root + 'manifests/model-files.json')
    check(sha(lock) == pre['lock_sha256'] == trace['lock'], 'environment')
    check(sha(manifest) == pre['manifest_sha256'] == trace['manifest'], 'manifest')
    model = json.loads(manifest)
    check(model['revision'] == trace['checkpoint'] == INPUTS['checkpoint'], 'checkpoint')
    for path, oid in refs.items():
        if path.startswith('research/astra/sources/hf-'):
            hf = path.split('/hf-')[1][:-4]
            check(oid == only(x for x in model['files'] if x['path'] == hf)['git_blob_sha1'], hf)
    config = json.loads(get('research/astra/sources/hf-config.json.txt'))
    fields = dict(hidden_size=1280, moe_intermediate_size=896, intermediate_size=6848,
                  num_hidden_layers=12, first_k_dense_replace=1, moe_layer_freq=1,
                  num_experts_per_tok=6, n_shared_experts=2, n_routed_experts=64,
                  scoring_func='softmax', topk_method='greedy', norm_topk_prob=False,
                  routed_scaling_factor=1.0, ep_size=1, hidden_act='silu', torch_dtype='bfloat16')
    check(all(config[k] == x for k, x in fields.items()), 'configuration')
    check(obj('56/evidence/load.json')['target_dtype'] == 'torch.bfloat16', 'load')
    return dict(worker=h.hexdigest(), worker_files=len(files), checkpoint=model['revision'],
                versions=trace['runtime_versions'], config=fields, pins=len(refs))


def ordinary():
    rows = obj('56/evidence/summary.json')['rows'][1:]
    profile = obj('58/page/window-001.json')
    check(len(rows) == 6 and profile['forward_count'] == 364 and
          len(profile['window_token_ids']) == 363, 'decode count')
    for row in rows:
        w = obj('56/evidence/rows/' + row['row'] + '/window-001.json')
        check(all(w[k] == profile[k] for k in (
            'source_sha256', 'window_token_ids', 'raw_output', 'first_page', 'pages', 'prompt',
            'native_call_kwargs', 'forward_count', 'finish_reason', 'wp55_common_calls', 'kernel_path',
            'triton_starts', 'triton_none_returns', 'dense_starts')), 'archive identity')
        check(row['parity'] is True and w['finish_reason'] == 'stop' and w['pages'] == 1 and
              w['kernel_path'] == 'triton_import_failed_dense_fallback' and
              w['triton_starts'] == w['triton_none_returns'] == w['dense_starts'] == 12, 'path')
    return dict(post_first_ns=[r['post_first_ns'] for r in rows], stock_ns=[r['outer_ns'] for r in rows], peak_reserved=[r['peak_reserved'] for r in rows],
                kernel_path=profile['kernel_path'], ids=len(profile['window_token_ids']),
                source=profile['source_sha256'], raw_utf8=sha(profile['raw_output'].encode()))


def only(xs):
    item, = xs
    return item


def span(a):
    return a['end'] - a['start']


def contained(a, b):
    return a['start'] <= b['start'] < b['end'] <= a['end']


def ordered(group):
    seq = sorted(group, key=lambda x: x['start'])
    check(all(span(x) > 0 for x in seq) and all(x['end'] <= y['start']
          for x, y in zip(seq, seq[1:])), 'overlap within one population')
    return seq


def timing(diff, endpoints):
    lo, hi = endpoints
    return 'before' if diff + hi < 0 else 'after' if diff + lo > 0 else 'unresolved'


def frozen_issue(gpu, calls, upper):
    """Maximum advance in ns for six five-stage chains. Fixed launch floors and durations.

    For each stage, bound newly usable slack from the measured preceding completion.
    Reproduce the bound independently by assigning a residual to each stage at the
    given offset. This relaxation deletes cross-expert edges and assumes no contention.
    """
    check(len(gpu) == 30, 'activity count')
    advances, finishes = [], []
    for j, x in enumerate(gpu):
        a = calls[x['corr']]['start'] - upper
        start = x['start']
        if j == 0:
            advances.append(0)
            finishes.append(x['end'])
            continue
        prev = gpu[j-1]['end']
        slack = max(0, prev - a)
        first = j % 5 == 0
        advances.append(slack if first else min(slack, advances[-1]))
        residual = start - max(a, prev)
        check(residual >= 0, 'infeasible offset at the upper endpoint')
        earlier = a if first else max(a, finishes[-1])
        finishes.append(earlier + residual + span(x))
        check(x['end'] - finishes[-1] == advances[-1], 'recurrence')
    return dict(peak_ns=max(advances), last_stage_bound_ns=advances[-1],
                relaxed_join_gain_ns=gpu[-1]['end'] - max(finishes))


def wait_membership(shared_events):
    """Check enclosing observer brackets on their own QPC clock."""
    observed = obj('59/evidence/observer.json')['matched']
    matches = {(x['kineto_start'], x['kineto_end']): x for x in observed if x['tag'] == 'wp55/mlp'}
    check(len(matches) == 156, 'observer MLP pairs')
    waits = obj('59/evidence/wait-witnesses.json')['waits']
    rows = []
    for w in waits:
        hits = []
        for frame, layer, s in shared_events:
            q = matches[s['start'], s['end']]
            if q['q_start'] <= w['out_ns'] < w['end_ns'] <= q['q_end']:
                hits.append([frame, layer])
        rows.append(dict(span_ns=w['end_ns']-w['out_ns'], shared_outer_brackets=hits))
    check([r['shared_outer_brackets'] for r in rows] == [[[201, 5]], [[202, 5]], []], 'wait joins')
    return rows


def reconstruct(t, op):
    fingerprint = t['source_hashes']['window-trace.json']
    check(fingerprint == op['raw_sha256'] and
          (t['pid'], t['tid']) == (op['pid'], op['tid']), 'population')
    offsets = dict(device_fences=obj('58/page/analysis.json')['host_device_offset_ns'],
                   scalar_fences=obj('58/page/scalar-result.json')['clock_offset_ns'])
    check(list(offsets.values()) == [[-10646, 104154], [-10646, 5256]], 'offsets')
    gpu = ordered(t['gpu'])
    worker = lambda x: (x['pid'], x['tid']) == (t['pid'], t['tid'])
    calls = {x['corr']: x for x in t['api']}
    check(len(calls) == len(t['api']) and len(gpu) == len(set(x['corr'] for x in gpu)) == 6974
          and all((x['device'], x['context'], x['stream']) == (0, 1, 7) and
                  worker(calls[x['corr']]) and x['submitted'] is None for x in gpu), 'stream')
    operators = {a['id']: a for a in op['ops']}
    check(len(operators) == len(op['ops']), 'operator identities')

    def ranges(tag):
        return ordered(x for x in t['scopes'] if worker(x) and x['name'] == 'wp55/' + tag)

    def within(parent, seq):
        return [z for z in seq if contained(parent, z)]

    def operations(parent, name):
        return [z for z in within(parent, op['ops']) if z['name'] == 'aten::' + name]

    def kernels(parent):
        return [z for z in gpu if contained(parent, calls[z['corr']])]

    frames, layers, blocks, gates, routes, mlps = map(
        ranges, ('model_forward', 'decoder_layer', 'moe', 'moe_gate', 'moe_infer', 'mlp'))
    check(list(map(len, [frames, layers, blocks, gates, routes, mlps])) ==
          [2, 24, 22, 22, 22, 156], 'population sizes')
    for frame in frames:
        ll = within(frame, layers)
        check(len(ll) == 12 and [len(within(layer, blocks)) for layer in ll] == [0]+[1]*11,
              'layer coverage')
        dense = only(within(ll[0], mlps))
        check(operations(dense, 'linear')[0]['dims'][1] == [6848, 1280], 'layer zero')

    # Anchor on the device transfer census. Walk back to operator ancestors, then to layer.
    audit = obj('58/page/page-clocks.json')
    check(audit['profiler_trace_sha256'] == fingerprint and audit['window']['start_decode'] == 201 and
          (audit['actual_pid'], audit['actual_tid']) == (t['pid'], t['tid']), 'trace binding')
    rows, edges, shared_events = [], [], []
    positions = {x['corr']: j for j, x in enumerate(gpu)}
    # Larger context. All times below remain within this same instrumented window.
    dash = ranges('dash_decode')
    check([len(within(x, dash)) for x in frames] == [12, 12], 'attention membership')
    ordered(dash+blocks)
    syncs = ordered(x for x in t['api'] if worker(x) and x['name'] == 'cudaStreamSynchronize')
    check(len(syncs) == 28 and not any(within(x, syncs) for x in dash), 'synchronization census')
    copies = [gpu[positions[x['corr']-1]] for x in syncs]
    check(all(calls[y['corr']]['name'] == 'cudaMemcpyAsync'
              and calls[y['corr']]['end'] <= x['start'] for x, y in zip(syncs, copies)), 'copy association')
    for i, frame in enumerate(frames):
        tail = syncs[14*i+11:14*i+14]
        check(within(frame, syncs) == syncs[14*i:14*i+11] and frame['end'] <= tail[0]['start']
              and (i == 1 or tail[-1]['end'] <= frames[1]['start']), 'synchronization placement')
        check([x['name'] for x in copies[14*i:14*i+14]] ==
              ['Memcpy DtoH (Device -> Pageable)']*11 + ['Memcpy DtoH (Device -> Pinned)']
              + ['Memcpy HtoD (Pageable -> Device)']*2, 'directions')
        only(x for x in op['ops'] if x['name'] == 'aten::_local_scalar_dense' and contained(x, tail[0]))
    unpadded = [max(calls[x['corr']]['start'] - x['start'] for x in gpu),
                min(x['end'] - y['end'] for x, y in zip(syncs, copies))]
    check([unpadded[0]-500, unpadded[1]+500] == offsets['scalar_fences'], 'all stream fences')
    window = dict(forward_host_ns=sum(map(span, frames)), dash_decode_host_ns=sum(map(span, dash)),
                  stream_synchronizations=len(syncs), inside_dash=0, unpadded_shift_ns=unpadded,
                  sync_classes_per_step=dict(routing=11, scalar=1, host_to_device=2))
    floor_margins = []
    relax = {k: [] for k in offsets}
    for ix, device in enumerate(gpu):
        if device['name'] != 'Memcpy DtoH (Device -> Pageable)':
            continue
        issue = calls[device['corr']]
        cp = only(x for x in op['ops'] if x['name'] == 'aten::copy_' and contained(x, issue))
        mid = operators[only(cp['parents'])]
        outer = operators[only(mid['parents'])]
        sync = only(x for x in t['api'] if worker(x) and x['name'] == 'cudaStreamSynchronize'
                    and contained(cp, x))
        check(cp['dims'] == [[64], [64], []] and cp['types'][:2] == [I64, I64] and
              [outer['name'], mid['name']] == ['aten::to', 'aten::_to_copy'] and
              contained(outer, mid) and contained(mid, cp) and issue['name'] == 'cudaMemcpyAsync'
              and issue['end'] <= sync['start'], 'read path')
        m = only(x for x in routes if contained(x, outer))
        block = only(x for x in blocks if contained(x, m))
        gate = only(within(block, gates))
        layer = only(x for x in layers if contained(x, block))
        frame = only(x for x in frames if contained(x, layer))
        route = within(m, mlps)
        shared = only(x for x in within(block, mlps) if x not in route)
        check(gate['end'] <= m['start'] and m['end'] <= shared['start'] and len(route) == 6 and
              outer['end'] <= route[0]['start'], 'route order')
        gl = only(operations(gate, 'linear'))
        check(gl['dims'][:2] == [[1, 1280], [64, 1280]] and gl['types'][:2] == ['float']*2
              and only(operations(gate, 'topk'))['dims'][0] == [1, 64]
              and only(operations(gate, 'softmax'))['types'][0] == 'float', 'gate')
        shared_linears = operations(shared, 'linear')
        check([x['dims'][1] for x in shared_linears] == [[1792, 1280]]*2+[[1280, 1792]] and
              only(operations(block, 'add'))['types'][:2] == [BF]*2, 'shared')
        sums = operations(m, 'sum')
        check([(x['dims'][0], x['types'][0]) for x in sums] ==
              [([1, 64], I64), ([1, 6, 1280], 'float')] and
              only(operations(m, 'mul_'))['types'][:2] == ['float']*2 and
              only(operations(m, 'index_put_'))['dims'][0] == [6, 1280], 'counts and restore')
        count = only(kernels(sums[0]))
        gather = only(kernels(only(operations(m, 'index'))))
        check(ix > 0 and gpu[ix-1] == gather and count['end'] <= gather['start'], 'precedence')
        groups = []
        for mlp in route:
            lin = operations(mlp, 'linear')
            check([x['dims'][:2] for x in lin] ==
                  [[[1, 1280], [896, 1280]]]*2 + [[[1, 896], [1280, 896]]] and
                  all(x['types'][:2] == [BF]*2 and x['strides'][1] == [x['dims'][1][1], 1]
                      for x in lin), 'expert shapes')
            k = kernels(mlp)
            check(len(k) == 5 and all('gemv' in k[i]['name'] for i in (0, 2, 4)) and
                  [only(kernels(x)) for x in lin] == k[::2] and
                  [only(kernels(only(operations(mlp, name)))) for name in ('silu', 'mul')]
                  == k[1::2], 'five launches')
            groups.append(k)
        for left, right in zip(groups, groups[1:]):
            end = left[-1]['end']
            entry = calls[right[0]['corr']]['start']
            edges.append(end-entry)
        routed = [x for bank in groups for x in bank]
        floor_margins.extend(x['start'] - calls[x['corr']]['start'] + offsets['scalar_fences'][0]
                             for x in routed)
        whole = kernels(m)
        prefix = [x for x in whole if calls[x['corr']]['end'] <= route[0]['start']]
        restore = [only(kernels(only(operations(m, name)))) for name in ('cat', 'index_put_')]
        check(len(whole) == 47 and len(prefix) == 11 and whole[:43] == prefix+routed+restore,
              'cost boundary')
        indexes = [positions[z['corr']] for z in routed]
        check(indexes == list(range(indexes[0], indexes[0]+30)), 'adjacent device kernels')
        serial = [201+frames.index(frame), within(frame, layers).index(layer)]
        shared_events.append((*serial, shared))
        for key, (_, upper) in offsets.items():
            relax[key].append(dict(location=serial, **frozen_issue(routed, calls, upper)))
        if serial == [202, 5]:
            check((gather['corr'], device['corr']) == (68447, 68459), 'late gather')
            window['gather_68447_ns'] = dict(
                launch_return_to_copy_entry=issue['start']-calls[gather['corr']]['end'],
                launch_return_to_start_raw=gather['start']-calls[gather['corr']]['end'],
                duration=span(gather), end_to_device_copy=device['start']-gather['end'],
                end_minus_copy_return_raw=gather['end']-issue['end'])
        delta = gather['end'] - issue['start']
        rows.append(dict(
            forward=201+frames.index(frame), layer=within(frame, layers).index(layer),
            correlation=device['corr'], count_correlation=count['corr'], gather_correlation=gather['corr'],
            count_read_ns=span(outer), nested_sync_ns=span(sync), memcpy_api_ns=span(issue),
            copy_through_sync_ns=sync['end']-issue['start'], transfer_device_ns=span(device), moe_ns=span(m), whole_moe_ns=span(block),
            infer_activities=len(whole), pre_expert_activities=len(prefix),
            through_restore_activities=len(prefix)+len(routed)+len(restore),
            routed_calls=len(route), routed_mlp_ns=sum(map(span, route)), shared_ns=span(shared),
            routed_activity_ns=sum(map(span, routed)), routed_launches=len(routed),
            routed_api_ns=sum(span(x) for x in ordered(calls[z['corr']] for z in routed)),
            routed_kernel_span_ns=routed[-1]['end']-routed[0]['start'],
            count_end_minus_entry_ns=count['end']-issue['start'],
            preceding_end_minus_entry_ns_before_offset=delta,
            **{label: timing(delta, v) for label, v in offsets.items()}))
    check([(r['forward'], r['layer']) for r in rows] ==
          [(f, l) for f in (201, 202) for l in range(1, 12)] and len(edges) == 110, 'coverage')
    def counts(ds):
        return {k: dict(Counter(timing(d, e) for d in ds)) for k, e in offsets.items()}

    def total(seq):
        return {k: sum(x[k] for x in seq) for k in rows[0] if k not in
                ('forward', 'layer', 'correlation', 'count_correlation', 'gather_correlation',
                 'count_end_minus_entry_ns', 'preceding_end_minus_entry_ns_before_offset', *offsets)}

    check(len(floor_margins) == 660 and min(floor_margins) >= 0, 'routed release floor')
    window['min_routed_start_minus_entry_ns'] = min(floor_margins)
    return dict(window=window, trace_sha256=fingerprint, offsets_ns=offsets, reads=len(rows), rows=rows,
                totals=total(rows), by_forward={str(f): total([r for r in rows if r['forward'] == f])
                                               for f in (201, 202)},
                count_end_vs_entry=counts([r['count_end_minus_entry_ns'] for r in rows]),
                gather_end_vs_entry=counts([r['preceding_end_minus_entry_ns_before_offset'] for r in rows]),
                expert_last_end_vs_next_first_issue=counts(edges),
                cross_expert_raw_deltas_ns=edges, fixed_issue=relax,
                wait_membership=wait_membership(shared_events))


def compare(profile, external):
    rows = external['rows']
    check(external['archive'] == INPUTS['archive'] and len(rows) == profile['reads'] and
          external['offsets_ns'] == profile['offsets_ns'], 'advisory population')
    check(external['preceding_activity_end_vs_copy_API_entry'] == profile['gather_end_vs_entry'],
          'advisory offset labels')
    for a, b in zip(rows, profile['rows']):
        check(len(a) == 11 and all(b[k] == v for k, v in a.items()), 'advisory row')
    for src, dst in [(external['total'], profile['totals'])] + [
            (external['by_forward'][f], t) for f, t in profile['by_forward'].items()]:
        check(src['reads'] == dst['routed_calls']//6 and all(
            v == dst[k] for k, v in src.items() if k != 'reads'), 'advisory totals')
    return len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--compare', type=Path, help='JSON from the external script with --detail')
    args = parser.parse_args()
    provenance_record = provenance()
    measured = ordinary()
    profiled = reconstruct(obj('58/page/timeline.json.gz'), obj('59/evidence/operators.json.gz'))
    result = dict(base=PIN, sources=provenance_record, ordinary=measured, profiled=profiled)
    if args.compare:
        result['matched_advisory_rows'] = compare(profiled, json.loads(args.compare.read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True))
