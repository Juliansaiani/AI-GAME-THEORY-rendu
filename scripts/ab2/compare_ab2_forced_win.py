"""Screen exact immediate-win AB2 against unchanged baselines on new maps."""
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
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest

AGENT = 'ab2-forced-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000'


def save_diagnostics(plan, checkpoint):
    counts = {'decisions': 0, 'decisions_with_forced_win': 0, 'forced_checks': 0,
              'forced_wins': 0, 'root_wins': 0, 'completed_depth_total': 0,
              'bootstrap_decisions': 0, 'changed_final_move': 'not measured'}
    results = read_games(checkpoint, plan)
    for result in results.values():
        path = Path(result['trace_file'])
        if not path.is_file():
            path = checkpoint / 'traces' / path.name
        trace = json.loads(path.read_text(encoding='utf-8'))
        for turn in trace['turns']:
            if turn['position']['to_play'] != trace['job']['a_species']:
                continue
            info = turn.get('info') or {}
            if info.get('experiment') != 'ab2-forced-win':
                raise ValueError('Missing forced-win diagnostics.')
            counts['decisions'] += 1
            counts['decisions_with_forced_win'] += bool(info['forced_wins'])
            for key in ('forced_checks', 'forced_wins'):
                counts[key] += info[key]
            counts['root_wins'] += info['forced_root_wins']
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
    counts['completed_games'], counts['planned_games'] = len(results), len(plan['jobs'])
    counts['mean_completed_depth'] = counts['completed_depth_total'] / max(1, counts['decisions'])
    counts['note'] = 'Counts include interrupted search iterations; detections do not prove the move changed.'
    atomic_json(checkpoint / 'forced-win-diagnostics.json', counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--opponent', choices=('ab2', 'v6'), default='ab2')
    parser.add_argument('--per-family', type=int, default=4)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.0)
    parser.add_argument('--margin', type=float, default=.5)
    parser.add_argument('--max-games', type=int)
    args = parser.parse_args()
    try:
        boards = {map_digest(pos.to_dict()) for _, pos in make_maps(20270129, args.per_family)}
        old = set()
        for seed, count in ((20261220, 4), (20261222, 2), (20261224, 2),
                            (20261230, 4), (20270107, 4), (20270120, 2)):
            old.update(map_digest(pos.to_dict()) for _, pos in make_maps(seed, count))
        if boards & old:
            raise ValueError('Evaluation map exactly overlaps an earlier varied-map campaign.')
        plan = comparison_plan(args.checkpoint, agent=AGENT, opponent=AB2 if args.opponent == 'ab2' else V6,
                               map_seed=20270129, seed=20270130, per_family=args.per_family,
                               workers=args.workers, max_plies=args.max_plies,
                               move_time=args.move_time, margin=args.margin)
        plan['forced_win_source_sha256'] = {p.relative_to(ROOT).as_posix(): sha256(
            p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for p in (Path(__file__), ROOT / 'scripts/ab2/ab2_forced_win.py')}
        if (args.checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout; inspect INVALID_RUN.json before resuming.')
        print(f'Forced-win AB2 vs {args.opponent}: {len(plan["jobs"])} games. Candidate scores shown.', flush=True)
        print('Earlier varied-map exact overlaps checked; related maps are not checked.', flush=True)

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
                     f'# Forced-win AB2 vs {args.opponent}').replace('scores are for V6.',
                     'scores are for forced-win AB2.')
        path.write_text(content, encoding='utf-8')
        save_diagnostics(plan, args.checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {path}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Comparison failed: {error}\nCompleted checkpoints are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
