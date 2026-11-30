"""Small checkpointed tests of an AB2 + MCTS proposal hybrid."""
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
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest

HYBRID = ('ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,'
          'mcts_fraction=0.15,mcts_max_seconds=0.225')
CONDITIONS = {'hybrid-ab2': (HYBRID, AB2), 'hybrid-v6': (HYBRID, V6), 'control-v6': (AB2, V6)}


def write_diagnostics(plan, checkpoint, condition):
    counts = {'decisions': 0, 'mcts_attempted_decisions': 0, 'mcts_fallback_decisions': 0,
              'mcts_iterations_total': 0, 'mcts_seconds_total': 0.0,
              'proposals_seen_in_root': 0, 'novel_proposals_added': 0,
              'mcts_proposal_chosen': 0, 'novel_proposal_chosen': 0,
              'completed_depth_total': 0, 'bootstrap_decisions': 0}
    endings = Counter()
    games = read_games(checkpoint, plan)
    for result in games.values():
        endings[result['termination']] += 1
        path = Path(result['trace_file'])
        if not path.is_file():
            path = checkpoint / 'traces' / path.name
        trace = json.loads(path.read_text(encoding='utf-8'))
        for turn in trace['turns']:
            if turn['position']['to_play'] != trace['job']['a_species']:
                continue
            info = turn.get('info') or {}
            if 'depth' not in info or 'bootstrap' not in info:
                raise ValueError('Missing first-agent search diagnostics.')
            if condition != 'control-v6' and info.get('experiment') != 'ab2-mcts-proposal':
                raise ValueError('Missing hybrid diagnostics.')
            counts['decisions'] += 1
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
            counts['mcts_attempted_decisions'] += bool(info.get('mcts_attempted', False))
            counts['mcts_fallback_decisions'] += bool(info.get('mcts_fallback', False))
            counts['mcts_iterations_total'] += info.get('mcts_iterations', 0)
            counts['mcts_seconds_total'] += info.get('mcts_seconds', 0.0)
            counts['proposals_seen_in_root'] += bool(info.get('proposal_seen', False))
            counts['novel_proposals_added'] += bool(info.get('proposal_added', False))
            counts['mcts_proposal_chosen'] += bool(info.get('proposal_chosen', False))
            counts['novel_proposal_chosen'] += bool(info.get('proposal_chosen', False) and info.get('proposal_added', False))
    counts['completed_games'], counts['planned_games'] = len(games), len(plan['jobs'])
    counts['game_endings'] = dict(endings)
    counts['mean_completed_depth'] = counts['completed_depth_total'] / max(1, counts['decisions'])
    counts['mean_mcts_seconds_when_attempted'] = counts['mcts_seconds_total'] / max(1, counts['mcts_attempted_decisions'])
    counts['note'] = 'MCTS time shares the same move deadline. Added candidates may come from an interrupted iteration.'
    atomic_json(checkpoint / 'hybrid-diagnostics.json', counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--condition', choices=tuple(CONDITIONS), required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.0)
    parser.add_argument('--margin', type=float, default=.5)
    parser.add_argument('--max-games', type=int)
    args = parser.parse_args()
    try:
        maps = {map_digest(pos.to_dict()) for _, pos in make_maps(20270221, 1)}
        old = set()
        for seed, count in ((20261220, 4), (20261222, 2), (20261224, 2), (20261230, 4),
                            (20270107, 4), (20270120, 2), (20270129, 4), (20270201, 1), (20270211, 1)):
            old.update(map_digest(pos.to_dict()) for _, pos in make_maps(seed, count))
        if maps & old:
            raise ValueError('Screen map exactly overlaps an earlier varied-map campaign.')
        agent, opponent_spec = CONDITIONS[args.condition]
        plan = comparison_plan(args.checkpoint, agent=agent, opponent=opponent_spec,
                               map_seed=20270221, seed=20270222, per_family=1, workers=args.workers,
                               max_plies=args.max_plies, move_time=args.move_time, margin=args.margin)
        plan['hybrid_source_sha256'] = {p.relative_to(ROOT).as_posix(): sha256(
            p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for p in (Path(__file__), ROOT / 'scripts/ab2/ab2_mcts_hybrid.py')}
        plan['condition'] = args.condition
        plan['screen_note'] = ('24 games; six maps; four roles per map. Exploratory only. '
                               'Asymmetric boards use the first generator mode, village placement.')
        if (args.checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout; inspect INVALID_RUN.json before resuming.')
        print(f'{args.condition}: {len(plan["jobs"])} games on six maps. First-agent score shown.', flush=True)

        def progress(done, total, result):
            if result is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {result["map_name"]} score {result["a_score"]}', flush=True)
            bad = [side for side in ('a_stats', 'b_stats')
                   if result[side]['faults'] or result[side]['timeouts']]
            if bad:
                atomic_json(args.checkpoint / 'INVALID_RUN.json', {'map': result['map_name'],
                            'seed': result['seed'], 'sides': bad})
                raise ValueError('Recorded fault or timeout; stopping.')

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint,
                                               max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        path = args.checkpoint / 'breakdown.md'
        content = path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                  f'# AB2 + MCTS screen: {args.condition}').replace('scores are for V6.',
                  'scores are for the first agent.')
        path.write_text(content, encoding='utf-8')
        write_diagnostics(plan, args.checkpoint, args.condition)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {path}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Screen failed: {error}\nCompleted checkpoints are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
