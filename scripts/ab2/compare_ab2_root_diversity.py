"""Checkpointed screening of diverse-root AB2 on the existing mixed maps."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import campaign
import scripts.ab2.ab2_root_diversity  # Register in every spawned worker.
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, recorded_job, write_breakdown

AGENT = ('ab2-root-diverse:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,'
         'diversity_slots=2,expansion=3')


def save_diagnostics(plan, checkpoint):
    counts = {'decisions': 0, 'decisions_with_promotions': 0, 'candidate_promotions': 0,
              'completed_depth_total': 0, 'bootstrap_decisions': 0,
              'changed_final_move': 'not measured'}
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
            if info.get('experiment') != 'ab2-root-diverse':
                raise ValueError('Missing diverse candidate diagnostics in trace.')
            promoted = info['diverse_added']
            counts['decisions'] += 1
            counts['decisions_with_promotions'] += bool(promoted)
            counts['candidate_promotions'] += promoted
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
    counts['completed_games'] = len(results)
    counts['planned_games'] = len(plan['jobs'])
    counts['mean_completed_depth'] = counts['completed_depth_total'] / max(1, counts['decisions'])
    counts['note'] = 'Promotions may include interrupted search iterations and do not prove the final move changed.'
    atomic_json(checkpoint / 'diversity-diagnostics.json', counts)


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
        plan = comparison_plan(args.checkpoint, agent=AGENT,
                               opponent=AB2 if args.opponent == 'ab2' else V6,
                               map_seed=20270107, seed=20270108,
                               per_family=args.per_family, workers=args.workers,
                               max_plies=args.max_plies, move_time=args.move_time, margin=args.margin)
        plan['diversity_source_sha256'] = {
            p.relative_to(ROOT).as_posix(): sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for p in (Path(__file__), ROOT / 'scripts/ab2/ab2_root_diversity.py')}
        if (args.checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout; inspect INVALID_RUN.json before resuming.')
        print(f'Diverse AB2 vs {args.opponent}: {len(plan["jobs"])} games; candidate scores shown.', flush=True)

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
                     f'# Diverse-root AB2 vs {args.opponent}').replace('scores are for V6.',
                     'scores are for diverse-root AB2.')
        path.write_text(content, encoding='utf-8')
        save_diagnostics(plan, args.checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {path}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'Comparison failed: {error}\nCompleted checkpoints are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
