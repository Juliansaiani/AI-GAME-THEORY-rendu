"""Checkpointed round robin: six existing agents, common held-out maps."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
import scripts.ab2.ab2_mcts_hybrid
import scripts.ab2.ab2_policy_agent
import scripts.compare_v6_value_fast
from agents import make_agent
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest
from scripts.ab2.screen_ab2_mcts_hybrid import HYBRID

MAP_SEED, GAME_SEED = 20270301, 20270302
LABELS = ('ab2', 'v6', 'v6-nn', 'ab2-nn', 'hybrid', 'v1')
PAIRS = tuple(combinations(LABELS, 2))
SOURCES = ('scripts/overnight_round_robin.py', 'scripts/ab2/ab2_mcts_hybrid.py',
           'scripts/ab2/screen_ab2_mcts_hybrid.py', 'scripts/ab2/ab2_policy_agent.py',
           'scripts/ab2/ab2_policy_features.py', 'scripts/compare_v6_value_fast.py',
           'scripts/compare_v6_value.py', 'scripts/benchmark_v6_value.py',
           'scripts/train_v6_value.py')


def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def setup(value_model, policy_model, per_family):
    value, policy = Path(value_model).resolve(), Path(policy_model).resolve()
    payloads = [json.loads(p.read_text(encoding='utf-8')) for p in (value, policy)]
    maps = make_maps(MAP_SEED, per_family)
    identities = {map_digest(position.to_dict()) for _, position in maps}
    for payload in payloads:
        if not isinstance(payload.get('training_maps'), list) or not isinstance(payload.get('validation_maps'), list):
            raise ValueError('Models must contain training_maps and validation_maps lists.')
        if identities & (set(payload['training_maps']) | set(payload['validation_maps'])):
            raise ValueError('A tournament board exactly matches a model training/validation board.')
    vhash, phash = file_hash(value), file_hash(policy)
    specs = {
        'ab2': AB2, 'v6': V6,
        'v6-nn': f'mcts-v6-value-fast:model={str(value)!r},model_sha256={vhash!r},weight=0.25,iterations=100000',
        'ab2-nn': (f'ab2-policy:model={str(policy)!r},model_sha256={phash!r},'
                    'depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3'),
        'hybrid': HYBRID, 'v1': 'mcts-v1:iterations=100000',
    }
    for spec in specs.values():
        make_agent(spec)
    return specs, {'value': vhash, 'policy': phash}


def build_plan(checkpoint, pair, value, policy, *, per_family=4, workers=6,
               max_plies=200, move_time=2.0, margin=.5):
    specs, models = setup(value, policy, per_family)
    a, b = PAIRS[pair]
    plan = comparison_plan(checkpoint, agent=specs[a], opponent=specs[b],
                           map_seed=MAP_SEED, seed=GAME_SEED, per_family=per_family,
                           workers=workers, max_plies=max_plies, move_time=move_time, margin=margin)
    plan['round_robin_pair'] = [a, b]
    plan['model_sha256'] = models
    plan['round_robin_source_sha256'] = {name: file_hash(ROOT / name) for name in SOURCES}
    return plan


def summary(base):
    """Regenerate a matrix from verified checkpoints, marking invalid and incomplete pairs."""
    base = Path(base)
    entries, signatures = {}, []
    for a, b in PAIRS:
        path = base / (a + '-vs-' + b)
        if not (path / 'manifest.json').exists():
            entries[a, b] = ('missing', None, 0, 0)
            continue
        try:
            plan = json.loads((path / 'manifest.json').read_text(encoding='utf-8'))['plan']
            if plan['round_robin_pair'] != [a, b] or (path / 'INVALID_RUN.json').exists():
                raise ValueError('invalid pair or recorded fault')
            games = read_games(path, plan)
            if any(game[side]['faults'] or game[side]['timeouts'] for game in games.values()
                   for side in ('a_stats', 'b_stats')):
                raise ValueError('fault or timeout')
            comparable = {key: plan[key] for key in ('model_sha256', 'source_sha256',
                          'round_robin_source_sha256', 'varied_source_sha256', 'python_version', 'workers')}
            comparable['jobs'] = [{key: job[key] for key in ('map_name', 'map', 'round', 'a_species',
                                  'first', 'seed', 'settings')} for job in plan['jobs']]
            signatures.append(campaign.digest(comparable))
            score = sum(g['a_score'] for g in games.values()) / len(games) if games else None
            entries[a, b] = ('complete' if len(games) == len(plan['jobs']) else 'partial',
                             score, len(games), len(plan['jobs']))
        except (OSError, KeyError, TypeError, ValueError) as error:
            entries[a, b] = ('invalid: ' + str(error), None, 0, 0)
    if len(set(signatures)) > 1:
        raise ValueError('Campaign configurations differ; cannot combine them into a fair table.')
    lines = ['# Overnight round-robin tournament', '',
             'Each cell is the row agent score against the column agent (win 1, draw 0.5).',
             'Asterisk means partial; -- means unavailable or invalid.', '',
             '| Agent | ' + ' | '.join(LABELS) + ' |', '|---|' + '---:|' * len(LABELS)]
    for row in LABELS:
        cells = []
        for col in LABELS:
            if row == col:
                cells.append('—')
                continue
            a, b = (row, col) if LABELS.index(row) < LABELS.index(col) else (col, row)
            status, score, _, _ = entries[a, b]
            cells.append('--' if score is None else f'{score if row == a else 1-score:.3f}' + ('*' if status != 'complete' else ''))
        lines.append('| ' + row + ' | ' + ' | '.join(cells) + ' |')
    lines += ['', '| Pair | Status | Saved / planned |', '|---|---|---:|']
    for (a, b), (status, _, n, total) in entries.items():
        lines.append(f'| {a} vs {b} | {status} | {n}/{total} |')
    lines += ['', 'Each game has two players. Four games per map cover both species and starting sides.',
              'Exact training-map hashes are excluded; related maps may still overlap.',
              'Generated asymmetric maps are stress tests; tournament map distribution is unknown.',
              'Games on the same maps are correlated; small differences may be noise.',
              'The 200-ply simulator scoring and two-second deadline need verification against the tournament server.']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--value-model', type=Path)
    parser.add_argument('--policy-model', type=Path)
    parser.add_argument('--pair', type=int, choices=range(len(PAIRS)))
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--per-family', type=int, default=4)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.0)
    parser.add_argument('--margin', type=float, default=.5)
    parser.add_argument('--max-games', type=int)
    args = parser.parse_args()
    try:
        if args.summary:
            report = summary(args.base)
            args.base.mkdir(parents=True, exist_ok=True)
            (args.base / 'summary.md').write_text(report, encoding='utf-8')
            print(report)
            return 0
        if not args.value_model or not args.policy_model:
            raise ValueError('Both model files are required.')
        if args.preflight:
            setup(args.value_model, args.policy_model, args.per_family)
            print(f'Preflight passed: {len(PAIRS)} pairings, {6*args.per_family} maps, '
                  f'{len(PAIRS)*24*args.per_family} games. No games submitted.')
            return 0
        if args.pair is None:
            raise ValueError('Specify --pair 0..14.')
        a, b = PAIRS[args.pair]
        checkpoint = args.base / (a + '-vs-' + b)
        if (checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError(f'Inspect {checkpoint}/INVALID_RUN.json before resuming.')
        plan = build_plan(checkpoint, args.pair, args.value_model, args.policy_model,
                          per_family=args.per_family, workers=args.workers, max_plies=args.max_plies,
                          move_time=args.move_time, margin=args.margin)
        print(f'{a} vs {b}: {len(plan["jobs"])} games; scores are for {a}.', flush=True)
        def progress(done, total, game):
            if game is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {game["map_name"]} score {game["a_score"]}', flush=True)
            bad = [side for side in ('a_stats', 'b_stats') if game[side]['faults'] or game[side]['timeouts']]
            if bad:
                atomic_json(checkpoint / 'INVALID_RUN.json', {'map': game['map_name'], 'seed': game['seed'], 'sides': bad})
                raise ValueError('Fault or timeout: stopping this pairing.')
        previous = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = previous
        write_breakdown(report, checkpoint)
        breakdown = checkpoint / 'breakdown.md'
        text = breakdown.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
               f'# {a} vs {b}').replace('scores are for V6.', f'scores are for {a}.')
        breakdown.write_text(text, encoding='utf-8')
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Tournament error: {error}\nCompleted games are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
