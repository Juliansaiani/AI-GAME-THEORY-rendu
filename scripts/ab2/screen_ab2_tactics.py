"""Small checkpointed screens of two isolated AB2 tactical modifications."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
import scripts.ab2.ab2_forced_win
import scripts.ab2.ab2_previous_move
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest

BASE = 'depth=1,max_depth=24,width=7,extra=0,tt_size=50000'
CANDIDATES = {
    'forced': f'ab2-forced-win:{BASE}',
    'quiescence': f'ab2controle:{BASE},tactical=True,qdepth=1,qwidth=2',
    'ordering': f'ab2-previous-move:{BASE}',
}


def write_diagnostics(plan, checkpoint):
    counts = {'decisions': 0, 'completed_depth_total': 0, 'bootstrap_decisions': 0,
              'decisions_with_tactical_nodes': 0, 'tactical_nodes': 0,
              'decisions_with_forced_win': 0, 'forced_win_detections': 0,
              'forced_root_detections': 0, 'decisions_with_hint_matches': 0,
              'hint_matches': 0, 'hints_saved': 0}
    games = read_games(checkpoint, plan)
    for result in games.values():
        path = Path(result['trace_file'])
        if not path.is_file():
            path = checkpoint / 'traces' / path.name
        trace = json.loads(path.read_text(encoding='utf-8'))
        for turn in trace['turns']:
            if turn['position']['to_play'] != trace['job']['a_species']:
                continue
            info = turn.get('info') or {}
            if 'qnodes' not in info or 'depth' not in info:
                raise ValueError('Missing candidate diagnostics.')
            counts['decisions'] += 1
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
            counts['decisions_with_tactical_nodes'] += bool(info['qnodes'])
            counts['tactical_nodes'] += info['qnodes']
            counts['decisions_with_forced_win'] += bool(info.get('forced_wins', 0))
            counts['forced_win_detections'] += info.get('forced_wins', 0)
            counts['forced_root_detections'] += info.get('forced_root_wins', 0)
            counts['decisions_with_hint_matches'] += bool(info.get('hint_matches', 0))
            counts['hint_matches'] += info.get('hint_matches', 0)
            counts['hints_saved'] += info.get('hint_saved', 0)
    counts['completed_games'] = len(games)
    counts['planned_games'] = len(plan['jobs'])
    counts['mean_completed_depth'] = counts['completed_depth_total'] / max(1, counts['decisions'])
    counts['note'] = 'Counters include work in interrupted iterations; final move changes are not measured.'
    atomic_json(checkpoint / 'tactical-diagnostics.json', counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', choices=tuple(CANDIDATES), required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.0)
    parser.add_argument('--margin', type=float, default=.5)
    parser.add_argument('--max-games', type=int)
    args = parser.parse_args()
    try:
        maps = {map_digest(pos.to_dict()) for _, pos in make_maps(20270201, 1)}
        old = set()
        for seed, count in ((20261220, 4), (20261222, 2), (20261224, 2),
                            (20261230, 4), (20270107, 4), (20270120, 2), (20270129, 4)):
            old.update(map_digest(pos.to_dict()) for _, pos in make_maps(seed, count))
        if maps & old:
            raise ValueError('Screen map exactly overlaps a prior varied-map campaign.')
        plan = comparison_plan(args.checkpoint, agent=CANDIDATES[args.candidate], opponent=AB2,
                               map_seed=20270201, seed=20270202, per_family=1, workers=args.workers,
                               max_plies=args.max_plies, move_time=args.move_time, margin=args.margin)
        plan['screen_source_sha256'] = {p.relative_to(ROOT).as_posix(): sha256(
            p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for p in (Path(__file__), ROOT / 'scripts/ab2/ab2_forced_win.py', ROOT / 'scripts/ab2/ab2_previous_move.py')}
        plan['tactical_candidate'] = args.candidate
        plan['screen_note'] = ('24 games; six maps; four roles per map. Exploratory only. '
                               'Asymmetric boards use the first generator mode, village placement.')
        if (args.checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout; inspect INVALID_RUN.json before resuming.')
        print(f'{args.candidate} vs original AB2: {len(plan["jobs"])} games on six maps.', flush=True)
        print('Candidate score shown; asymmetric boards are generated stress tests.', flush=True)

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
        text = path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                   f'# {args.candidate} AB2 screen vs original AB2').replace('scores are for V6.',
                   'scores are for the candidate.')
        path.write_text(text, encoding='utf-8')
        write_diagnostics(plan, args.checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {path}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Screen failed: {error}\nCompleted checkpoints are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
