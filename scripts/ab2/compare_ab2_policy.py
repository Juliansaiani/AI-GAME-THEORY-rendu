"""Screen AB2 policy guidance against AB2 or V6 on held-out generated maps."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
import scripts.ab2.ab2_policy_agent
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest


def diagnostics(plan, checkpoint):
    counts = {'decisions': 0, 'decisions_with_promotions': 0, 'candidate_promotions': 0,
              'candidate_scores': 0, 'completed_depth_total': 0, 'bootstrap_decisions': 0,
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
            if info.get('experiment') != 'ab2-policy':
                raise ValueError('Missing policy diagnostics.')
            added = info['policy_added']
            counts['decisions'] += 1
            counts['decisions_with_promotions'] += bool(added)
            counts['candidate_promotions'] += added
            counts['candidate_scores'] += info['policy_scored']
            counts['completed_depth_total'] += info['depth']
            counts['bootstrap_decisions'] += bool(info['bootstrap'])
    counts['completed_games'] = len(results)
    counts['mean_completed_depth'] = counts['completed_depth_total'] / max(1, counts['decisions'])
    counts['note'] = 'Counts may include interrupted iterations; promotions do not prove a different final move.'
    atomic_json(checkpoint / 'policy-diagnostics.json', counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--opponent', choices=('ab2', 'v6'), required=True)
    parser.add_argument('--per-family', type=int, default=2)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--move-time', type=float, default=2.0)
    parser.add_argument('--margin', type=float, default=.5)
    parser.add_argument('--max-games', type=int)
    args = parser.parse_args()
    try:
        model_path = args.model.resolve()
        raw = model_path.read_bytes()
        payload = json.loads(raw)
        known = set(payload['training_maps']) | set(payload['validation_maps'])
        if any(map_digest(p.to_dict()) in known for _, p in make_maps(20270120, args.per_family)):
            raise ValueError('Evaluation map exactly overlaps a training/validation map.')
        model_hash = sha256(raw).hexdigest()
        agent = (f'ab2-policy:model={str(model_path)!r},model_sha256={model_hash!r},'
                 'depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3')
        plan = comparison_plan(args.checkpoint, agent=agent,
                               opponent=AB2 if args.opponent == 'ab2' else V6,
                               map_seed=20270120, seed=20270121, per_family=args.per_family,
                               workers=args.workers, max_plies=args.max_plies,
                               move_time=args.move_time, margin=args.margin)
        sources = (Path(__file__), ROOT / 'scripts/ab2/ab2_policy_agent.py', ROOT / 'scripts/ab2/ab2_policy_features.py')
        plan['policy_source_sha256'] = {p.relative_to(ROOT).as_posix(): sha256(
            p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for p in sources}
        plan['model_sha256'] = model_hash
        if (args.checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError('Recorded fault or timeout; inspect INVALID_RUN.json before resuming.')
        print(f'Neural AB2 vs {args.opponent}: {len(plan["jobs"])} games. Candidate scores shown.', flush=True)
        print('Exact train/validation map overlap checked; related maps may still overlap.', flush=True)

        def progress(done, total, result):
            if result is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {result["map_name"]} candidate score {result["a_score"]}', flush=True)
            bad = [side for side in ('a_stats', 'b_stats')
                   if result[side]['faults'] or result[side]['timeouts']]
            if bad:
                atomic_json(args.checkpoint / 'INVALID_RUN.json', {'map': result['map_name'],
                            'seed': result['seed'], 'sides': bad})
                raise ValueError('Recorded fault or timeout; stopping.')
        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        path = args.checkpoint / 'breakdown.md'
        content = path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                     f'# Neural AB2 vs {args.opponent}').replace('scores are for V6.',
                     'scores are for neural AB2.')
        path.write_text(content, encoding='utf-8')
        diagnostics(plan, args.checkpoint)
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}; {path}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Comparison failed: {error}\nCompleted checkpoints are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
