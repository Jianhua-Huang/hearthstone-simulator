"""Reinforcement-learning style self-play throughput and behaviour fingerprint.

Fixed-seed random policy over the per-seat player API on the full CN37 local
host, release mode by default. Timings cover only legal_actions/submit/observe
(and optional clone); fingerprints are computed outside timed regions. Two
reports from different sources compare step by step with --compare.
Retries preserve the historical workload. A finished game counts as clean
only when every attempted submission was accepted.

  python -B -X utf8 tools/rl_throughput_bench.py --output outputs/new-dir
  python -B -X utf8 tools/rl_throughput_bench.py --source D:/frozen --output outputs/x --strict
  python -B -X utf8 tools/rl_throughput_bench.py --compare a/report.json b/report.json
"""
from pathlib import Path
import argparse, gc, hashlib, json, random, statistics, sys, time


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def _choose(rng, listing):
    pending = listing['observation']['pending_choice']
    if pending is not None:
        options = [o['ref'] for o in pending['options']]
        count = rng.randint(pending['min_count'], min(pending['max_count'], len(options)))
        return {'type': 'select_choice', 'choice': pending['ref'], 'options': rng.sample(options, count)}
    actions = listing['actions'] or []
    other = [a for a in actions if a['type'] not in ('end_turn', 'concede')]
    if other and rng.random() < 0.85:
        return rng.choice(other)
    # None: only Concede is legal (e.g. every End Turn fails on unsupported content).
    return next((a for a in actions if a['type'] == 'end_turn'), None)


def _summary(values):
    if not values:
        return None
    ordered = sorted(values)
    return {'n': len(values), 'mean_ms': 1000 * statistics.mean(values),
            'median_ms': 1000 * statistics.median(values),
            'p90_ms': 1000 * ordered[int(0.9 * (len(ordered) - 1))], 'max_ms': 1000 * ordered[-1],
            'total_s': sum(values)}


def _game_quality(status, trace):
    rejected = [i for i, row in enumerate(trace) if not row['accepted']]
    return {'finished_without_rejection': status == 'finished' and not rejected,
            'rejected_submissions': len(rejected),
            'first_rejection': None if not rejected else {
                'attempt': rejected[0] + 1, 'actor': trace[rejected[0]]['actor'],
                'action': trace[rejected[0]]['action'], 'error': trace[rejected[0]]['error']}}


def run(args):
    source = (args.source or Path(__file__).resolve().parents[1]).resolve()
    sys.path.insert(0, str(source))
    from hs_sim.local_pool_format import build_cn37_local_pool_format, build_cn37_standard_match_format
    from hs_sim.engine import Game, CardClass, DeckSpec
    from hs_sim.engine.model import Runes
    from hs_sim.engine.sideboards import SideboardSpec
    import hs_sim
    assert Path(hs_sim.__file__).resolve().is_relative_to(source), 'Engine not loaded from --source'
    started = time.perf_counter()
    fmt = build_cn37_standard_match_format() if args.host == 'match' else build_cn37_local_pool_format()
    registry_s = time.perf_counter() - started
    decks = json.loads((source / 'web_ui/autoplay_decks.json').read_text(encoding='utf-8'))['decks']
    spec = lambda d: DeckSpec(d['hero_card_id'], d['hero_power_card_id'], CardClass(d['card_class']),
                              tuple(d['cards']), None if not d.get('runes') else Runes(**d['runes']),
                              tuple(SideboardSpec(b['source_card_id'], tuple(b['cards'])) for b in d.get('sideboards', [])))
    specs = tuple(spec(decks[k]) for k in sorted(decks))
    profiler = None
    if args.profile_from is not None:
        import cProfile
        profiler = cProfile.Profile()
    timings = {k: [] for k in ('create', 'legal_actions', 'submit', 'rejected_submit', 'observe', 'clone')}
    by_turn = {}
    games = []

    def play(seed, record):
        rng = random.Random(seed)
        t = time.perf_counter()
        game = Game.from_decks(fmt.match_setup(specs, seed=seed, first_player=1), fmt.registry, mode=args.mode)
        if record: timings['create'].append(time.perf_counter() - t)
        ports = {1: game.for_player(1), 2: game.for_player(2)}
        steps, trace, status = 0, [], 'budget'
        while steps < args.max_steps:
            t = time.perf_counter(); routing = ports[1].observe()['observation']
            if record: timings['observe'].append(time.perf_counter() - t)
            if routing['status'] != 'playing':
                status = routing['status']; break
            actor = routing['pending_choice']['player_id'] if routing['pending_choice'] else routing['active_player']
            t = time.perf_counter(); listing = ports[actor].legal_actions(); dt = time.perf_counter() - t
            if record: timings['legal_actions'].append(dt)
            if listing['actions'] is None:
                status = 'enumeration_error:' + str(listing['error']); break
            for _ in range(30):
                action = _choose(rng, listing)
                if action is None:
                    status = 'blocked:only_concede'
                    break
                profiling = record and profiler is not None and steps >= args.profile_from
                if profiling: profiler.enable()
                t = time.perf_counter(); reply = ports[actor].submit({'revision': listing['revision'], 'action': action})
                dt = time.perf_counter() - t
                if profiling: profiler.disable()
                row = {'actor': actor, 'action': action, 'accepted': reply['accepted'], 'error': reply['error'],
                       'revision': reply['revision'], 'listing': _digest(listing['actions'])}
                if record:
                    timings['submit' if reply['accepted'] else 'rejected_submit'].append(dt)
                    if reply['accepted']:
                        by_turn.setdefault(min(routing['turn'], 60) // 5 * 5, []).append(dt)
                if args.strict:
                    row['state_hash'] = game.state_hash()
                    row['other_view'] = _digest(ports[3 - actor].observe())
                trace.append(row)
                if reply['accepted']:
                    break
                listing = ports[actor].legal_actions()
                if listing['observation']['pending_choice'] is None and listing['actions']:
                    listing['actions'] = [x for x in listing['actions'] if x != action] or listing['actions']
            else:
                status = 'stuck'; break
            if status == 'blocked:only_concede':
                break
            if record and args.clone_every and steps % args.clone_every == 0:
                t = time.perf_counter(); game.clone(); timings['clone'].append(time.perf_counter() - t)
            steps += 1
        return {'seed': seed, 'steps': steps, 'status': status, **_game_quality(status, trace),
                'final_state_hash': game.state_hash(),
                'trace_digest': _digest(trace), 'trace': trace if args.strict else None}

    out = args.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    play(args.seeds[0] - 1, False)  # warm caches/imports, excluded
    wall = time.perf_counter()
    for seed in args.seeds:
        games.append(play(seed, True))
    elapsed = time.perf_counter() - wall
    total_steps = sum(g['steps'] for g in games)
    report = {'source': str(source), 'mode': args.mode, 'host': args.host, 'seeds': args.seeds, 'strict': args.strict,
              'python': sys.version, 'registry_build_s': registry_s, 'cards': len(fmt.registry.cards),
              'games': games, 'total_steps': total_steps, 'wall_s': elapsed,
              'engine_seconds': sum(sum(timings[k]) for k in ('create', 'legal_actions', 'submit', 'rejected_submit', 'observe')),
              'timings': {k: _summary(v) for k, v in timings.items()},
              'submit_by_turn': {str(k): _summary(v) for k, v in sorted(by_turn.items())}}
    report['engine_steps_per_s'] = total_steps / report['engine_seconds']
    report['finished_without_rejection'] = sum(g['finished_without_rejection'] for g in games)
    if profiler is not None:
        profiler.dump_stats(str(out / 'submit-profile.prof'))
    (out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('total_steps', 'wall_s', 'engine_seconds', 'engine_steps_per_s')}, indent=1))
    for k, v in report['timings'].items():
        if v: print(f"{k:16s} n={v['n']:5d} mean={v['mean_ms']:8.2f} med={v['median_ms']:8.2f} p90={v['p90_ms']:8.2f} max={v['max_ms']:8.2f}")
    print('submit mean by turn:', {k: round(v['mean_ms'], 1) for k, v in report['submit_by_turn'].items()})
    print('games (seed, steps, status, rejected):',
          [(g['seed'], g['steps'], g['status'], g['rejected_submissions']) for g in games])
    print('finished without rejection:', report['finished_without_rejection'], '/', len(games))


def compare(a, b):
    left, right = (json.loads(Path(p).read_text(encoding='utf-8')) for p in (a, b))
    if (any(left.get(k) != right.get(k) for k in ('seeds', 'mode', 'strict'))
            or left.get('host', 'format') != right.get('host', 'format')):
        raise ValueError('Different workload or host')
    for report in (left, right):
        if [g['seed'] for g in report['games']] != report['seeds']:
            raise ValueError('Missing or reordered game results')
        if report['strict']:
            for game in report['games']:
                trace = game.get('trace')
                if not isinstance(trace, list) or _digest(trace) != game['trace_digest']:
                    raise ValueError(f"Missing or inconsistent trace for seed {game['seed']}")
    failures = []
    for x, y in zip(left['games'], right['games']):
        for key in ('steps', 'status', 'final_state_hash', 'trace_digest'):
            if x[key] != y[key]:
                failures.append((x['seed'], key))
        if left['strict']:
            for i, (p, q) in enumerate(zip(x['trace'], y['trace'])):
                if p != q:
                    failures.append((x['seed'], 'first_divergent_row', i, sorted(k for k in p if p[k] != q.get(k))))
                    break
    same = left['total_steps'] == right['total_steps']
    print(json.dumps({'identical': not failures, 'failures': failures[:20],
                      'engine_seconds': [left['engine_seconds'], right['engine_seconds']],
                      'speedup': left['engine_seconds'] / right['engine_seconds'] if same and not failures else None}, indent=1))
    return 0 if not failures else 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--source', type=Path); p.add_argument('--output', type=Path)
    p.add_argument('--seeds', type=int, nargs='+', default=[11, 12, 13, 14, 15, 16])
    p.add_argument('--mode', choices=('release', 'debug'), default='release')
    p.add_argument('--host', choices=('format', 'match'), default='match',
                   help='match: standard match host with aliases (default); format: fixed inventory for historical comparisons')
    p.add_argument('--max-steps', type=int, default=400); p.add_argument('--clone-every', type=int, default=0)
    p.add_argument('--strict', action='store_true', help='Per-row state hash and other-seat view (untimed).')
    p.add_argument('--compare', nargs=2, type=Path)
    p.add_argument('--profile-from', type=int, help='cProfile accepted/rejected submits from this step on (timings then include profiler overhead).')
    args = p.parse_args()
    if args.compare:
        raise SystemExit(compare(*args.compare))
    if args.output is None:
        p.error('--output is required')
    assert gc.isenabled()
    run(args)


if __name__ == '__main__':
    main()
