"""Small matched screen of a root-only guaranteed-win check for the hybrid."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest
from scripts.ab2.screen_ab2_mcts_hybrid import HYBRID

NEW = 'hybrid-root-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225'
CONDITIONS = {'upgrade-hybrid': (NEW, HYBRID), 'upgrade-ab2': (NEW, AB2),
              'hybrid-ab2': (HYBRID, AB2)}
MAP_SEED, BATTLE_SEED = 20271129, 20271130
OLD = ((20261220, 4), (20261222, 2), (20261224, 2), (20261230, 4), (20270107, 4),
       (20270120, 2), (20270129, 4), (20270201, 1), (20270211, 1), (20270221, 1),
       (20270301, 4), (20270331, 2), (20270411, 2), (20270501, 2))


def check_fresh_maps():
    current = {map_digest(pos.to_dict()) for _, pos in make_maps(MAP_SEED, 1)}
    old = {map_digest(pos.to_dict()) for seed, count in OLD for _, pos in make_maps(seed, count)}
    if current & old:
        raise ValueError('A screen map exactly matches a known previous map.')


def diagnostics(plan, checkpoint):
    counts = Counter()
    for result in read_games(checkpoint, plan).values():
        path = Path(result['trace_file'])
        if not path.is_file():
            path = checkpoint / 'traces' / path.name
        trace = json.loads(path.read_text(encoding='utf-8'))
        for turn in trace['turns']:
            if turn['position']['to_play'] != trace['job']['a_species']:
                continue
            info = turn.get('info') or {}
            counts['decisions'] += 1
            counts['root_wins'] += bool(info.get('root_win'))
            counts['bootstrap'] += bool(info.get('bootstrap'))
            counts['completed_depth_sum'] += info.get('depth', 0)
            counts['root_check_seconds_sum'] += info.get('root_check_seconds', 0)
    n = max(1, counts['decisions'])
    data = dict(counts, mean_depth=counts['completed_depth_sum'] / n,
                mean_root_check_seconds=counts['root_check_seconds_sum'] / n,
                note='Immediate wins do not prove stronger overall play; depth zero includes direct wins.')
    atomic_json(checkpoint / 'root-win-diagnostics.json', data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--condition', required=True, choices=tuple(CONDITIONS))
    parser.add_argument('--max-games', type=int)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--checkpoint', type=Path, help='Separate checkpoint, for local smoke tests.')
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.)
    parser.add_argument('--margin', type=float, default=.5)
    args = parser.parse_args()
    try:
        check_fresh_maps()
        checkpoint = args.checkpoint or ROOT / '.local/campaigns' / ('final-hybrid-root-win-' + args.condition + '-20271129')
        if (checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('An earlier fault or timeout invalidated this campaign.')
        a, b = CONDITIONS[args.condition]
        plan = comparison_plan(checkpoint, agent=a, opponent=b, map_seed=MAP_SEED, seed=BATTLE_SEED,
                               per_family=1, workers=args.workers, max_plies=args.max_plies,
                               move_time=args.move_time, margin=args.margin)
        plan['final_screen_condition'] = args.condition
        print(f'{args.condition}: {len(plan["jobs"])} games, 6 maps, score for first agent.', flush=True)

        def progress(done, total, game):
            if game is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {game["map_name"]} score {game["a_score"]}', flush=True)
            bad = [s for s in ('a_stats', 'b_stats') if game[s]['faults'] or game[s]['timeouts']]
            if bad:
                atomic_json(checkpoint / 'INVALID_RUN.json', {'map': game['map_name'], 'seed': game['seed'], 'sides': bad})
                raise ValueError('Recorded fault or timeout; stopping.')

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, checkpoint)
        path = checkpoint / 'breakdown.md'
        path.write_text(path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                        '# Final hybrid screen: ' + args.condition).replace('scores are for V6.',
                        'scores are for the first agent.'), encoding='utf-8')
        diagnostics(plan, checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {checkpoint}', flush=True)
        return 130 if interrupted else 0
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f'Screen failed: {error}\nCompleted games are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
