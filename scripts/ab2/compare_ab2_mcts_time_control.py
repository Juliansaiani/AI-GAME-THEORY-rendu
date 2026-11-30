"""Matched AB2 hybrid, time-only and full-time controls against two opponents."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
import scripts.ab2.ab2_mcts_hybrid
import scripts.ab2.ab2_mcts_time_control
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest
from scripts.ab2.screen_ab2_mcts_hybrid import HYBRID

SHORT = ('ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,'
         'mcts_fraction=0.15,mcts_max_seconds=0.225')
CONDITIONS = {'hybrid-v6': (HYBRID, V6), 'time-only-v6': (SHORT, V6),
              'full-v6': (AB2, V6), 'hybrid-ab2': (HYBRID, AB2), 'time-only-ab2': (SHORT, AB2)}
MAP_SEED, BATTLE_SEED = 20270501, 20270502
SOURCES = ('scripts/ab2/compare_ab2_mcts_time_control.py', 'scripts/ab2/ab2_mcts_time_control.py',
           'scripts/ab2/ab2_mcts_hybrid.py', 'scripts/ab2/screen_ab2_mcts_hybrid.py')


def fingerprints():
    return {name: sha256((ROOT / name).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for name in SOURCES}


def check_maps(per_family):
    maps = {map_digest(pos.to_dict()) for _, pos in make_maps(MAP_SEED, per_family)}
    previous = set()
    for seed, count in ((20261220, 4), (20261222, 2), (20261224, 2), (20261230, 4),
                        (20270107, 4), (20270120, 2), (20270129, 4), (20270201, 1),
                        (20270211, 1), (20270221, 1), (20270301, 4), (20270331, 2), (20270411, 2)):
        previous.update(map_digest(pos.to_dict()) for _, pos in make_maps(seed, count))
    if maps & previous:
        raise ValueError('A new map exactly matches an earlier known generated map.')


def build_plan(base, condition, *, per_family=2, workers=6, max_plies=200, move_time=2., margin=.5):
    if condition not in CONDITIONS:
        raise ValueError('Unknown condition.')
    agent, opponent = CONDITIONS[condition]
    checkpoint = Path(base) / condition
    plan = comparison_plan(checkpoint, agent=agent, opponent=opponent, map_seed=MAP_SEED,
                           seed=BATTLE_SEED, per_family=per_family, workers=workers,
                           max_plies=max_plies, move_time=move_time, margin=margin)
    plan['time_control_condition'] = condition
    plan['time_control_sources'] = fingerprints()
    return plan


def diagnostics(plan, checkpoint):
    games = read_games(checkpoint, plan)
    counts = dict(decisions=0, completed_depth_total=0, bootstrap_decisions=0,
                  novel_proposals_added=0, novel_proposal_chosen=0,
                  actual_wait_total=0., planned_wait_total=0., mcts_seconds_total=0.)
    endings = Counter()
    for game in games.values():
        endings[game['termination']] += 1
        path = Path(game['trace_file'])
        if not path.is_file():
            path = Path(checkpoint) / 'traces' / path.name
        trace = json.loads(path.read_text(encoding='utf-8'))
        for turn in trace['turns']:
            if turn['position']['to_play'] != trace['job']['a_species']:
                continue
            info = turn.get('info') or {}
            counts['decisions'] += 1
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
            counts['novel_proposals_added'] += bool(info.get('proposal_added', False))
            counts['novel_proposal_chosen'] += bool(info.get('proposal_added', False) and info.get('proposal_chosen', False))
            counts['actual_wait_total'] += info.get('actual_wait', 0.)
            counts['planned_wait_total'] += info.get('planned_wait', 0.)
            counts['mcts_seconds_total'] += info.get('mcts_seconds', 0.)
    n = max(1, counts['decisions'])
    counts.update(completed_games=len(games), planned_games=len(plan['jobs']), game_endings=dict(endings),
                  mean_depth=counts['completed_depth_total']/n,
                  mean_actual_wait=counts['actual_wait_total']/n,
                  mean_planned_wait=counts['planned_wait_total']/n,
                  mean_mcts_seconds=counts['mcts_seconds_total']/n,
                  note='Proposals may be added during interrupted iterations; matching a proposal does not prove causality.')
    atomic_json(Path(checkpoint) / 'time-control-diagnostics.json', counts)
    return counts


def read_valid(base, condition):
    path = Path(base) / condition
    if (path / 'INVALID_RUN.json').exists():
        raise ValueError('Recorded fault or timeout.')
    plan = json.loads((path / 'manifest.json').read_text(encoding='utf-8'))['plan']
    if (plan['time_control_condition'] != condition or plan['agents'] != list(CONDITIONS[condition]) or
            plan['time_control_sources'] != fingerprints()):
        raise ValueError('Condition, agent or source fingerprint mismatch.')
    games = read_games(path, plan)
    if len(games) != len(plan['jobs']):
        raise ValueError(f'Incomplete: {len(games)}/{len(plan["jobs"])}')
    if any(game[s]['faults'] or game[s]['timeouts'] for game in games.values() for s in ('a_stats', 'b_stats')):
        raise ValueError('Faults or timeouts recorded.')
    return plan, games, diagnostics(plan, path)


def summarize(base):
    results, errors, reference = {}, {}, None
    comparable_keys = ('source_sha256', 'varied_source_sha256', 'python_version', 'workers', 'time_control_sources')
    fields = ('map_name', 'map', 'round', 'a_species', 'first', 'seed', 'settings')
    for condition in CONDITIONS:
        try:
            plan, games, stats = read_valid(base, condition)
            signature = {key: plan[key] for key in comparable_keys}
            signature['jobs'] = [{key: job[key] for key in fields} for job in plan['jobs']]
            if reference is None:
                reference = signature
            elif reference != signature:
                raise ValueError('Maps, roles, seeds, timing or source fingerprints differ.')
            results[condition] = (games, stats)
        except (OSError, KeyError, TypeError, ValueError) as error:
            errors[condition] = str(error)
    lines = ['# Hybrid MCTS versus time-only AB2 control', '',
             'First-agent scores: win 1, draw 0.5, loss 0.', '',
             '| Condition | Games | Wins | Draws | Losses | Score | Mean depth | Mean wait | Mean MCTS |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for condition in CONDITIONS:
        if condition in errors:
            lines.append(f'| {condition} | unavailable: {errors[condition]} | — | — | — | — | — | — | — |')
            continue
        games, stats = results[condition]
        values = [game['a_score'] for game in games.values()]
        lines.append(f'| {condition} | {len(values)} | {values.count(1)} | {values.count(.5)} | {values.count(0)} | '
                     f'{sum(values)/len(values):.3f} | {stats["mean_depth"]:.2f} | '
                     f'{stats["mean_actual_wait"]:.3f}s | {stats["mean_mcts_seconds"]:.3f}s |')
    lines += ['', 'The time-only control waits before running unmodified AB2; it approximates the MCTS wall-time cost,',
              'but not its CPU use or per-decision duration. Scores use matched boards, roles and seeds;',
              'game trajectories can differ and four results per map are correlated.',
              'Asymmetric layouts are stress tests, not verified samples of tournament maps.',
              'A novel proposal counter may include interrupted iterations and does not establish causality.']
    return '\n'.join(lines) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base', type=Path, required=True)
    p.add_argument('--condition', choices=tuple(CONDITIONS))
    p.add_argument('--preflight', action='store_true')
    p.add_argument('--summary', action='store_true')
    p.add_argument('--per-family', type=int, default=2)
    p.add_argument('--workers', type=int, default=6)
    p.add_argument('--max-plies', type=int, default=200)
    p.add_argument('--move-time', type=float, default=2.)
    p.add_argument('--margin', type=float, default=.5)
    p.add_argument('--max-games', type=int)
    args = p.parse_args()
    try:
        if args.summary:
            report = summarize(args.base)
            args.base.mkdir(parents=True, exist_ok=True)
            (args.base / 'summary.md').write_text(report, encoding='utf-8')
            print(report)
            return 0
        if args.preflight:
            check_maps(args.per_family)
            for condition in CONDITIONS:
                build_plan(args.base, condition, per_family=args.per_family, workers=args.workers,
                           max_plies=args.max_plies, move_time=args.move_time, margin=args.margin)
            print(f'Preflight passed: 5 conditions, {6*args.per_family} maps, {120*args.per_family} games.')
            return 0
        if args.condition is None:
            raise ValueError('Specify --condition.')
        check_maps(args.per_family)
        checkpoint = args.base / args.condition
        if (checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout: inspect INVALID_RUN.json.')
        plan = build_plan(args.base, args.condition, per_family=args.per_family, workers=args.workers,
                          max_plies=args.max_plies, move_time=args.move_time, margin=args.margin)
        print(f'{args.condition}: {len(plan["jobs"])} games; scores are for the first agent.', flush=True)
        def progress(done, total, game):
            if game is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {game["map_name"]} score {game["a_score"]}', flush=True)
            bad = [side for side in ('a_stats', 'b_stats') if game[side]['faults'] or game[side]['timeouts']]
            if bad:
                atomic_json(checkpoint / 'INVALID_RUN.json', {'map': game['map_name'], 'seed': game['seed'], 'sides': bad})
                raise ValueError('A fault or timeout occurred; stopping this campaign.')
        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, checkpoint)
        path = checkpoint / 'breakdown.md'
        path.write_text(path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                        f'# {args.condition}').replace('scores are for V6.', 'scores are for the first agent.'), encoding='utf-8')
        diagnostics(plan, checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}', flush=True)
        return 130 if interrupted else 0
    except (OSError, KeyError, TypeError, ValueError) as error:
        p.exit(1, f'Comparison failed: {error}\nCompleted games are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
