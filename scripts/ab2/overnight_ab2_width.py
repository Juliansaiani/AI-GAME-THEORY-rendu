"""Select an AB2 search width on matched maps, then validate on fresh maps."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import campaign
from agents import make_agent
from campaign import atomic_json, read_games, run_campaign
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest

WIDTHS = (5, 10, 14)
MAP_SEEDS = {'screen': 20270331, 'holdout': 20270411}
GAME_SEEDS = {'screen': 20270401, 'holdout': 20270412}
SCREEN = tuple((width, opponent) for width in WIDTHS for opponent in ('ab2', 'v6')) + ((7, 'v6'),)
HOLDOUT = (('selected', 'ab2'), ('selected', 'v6'), (7, 'v6'))


def spec(width):
    return f'ab2controle:depth=1,max_depth=24,width={width},extra=0,tt_size=50000'


def folder(base, stage, width, opponent):
    return Path(base) / stage / f'w{width}-vs-{opponent}'


def build_plan(base, stage, width, opponent, *, per_family=2, workers=6,
               max_plies=200, move_time=2., margin=.5):
    if width not in (*WIDTHS, 7) or opponent not in ('ab2', 'v6') or stage not in MAP_SEEDS:
        raise ValueError('Invalid configuration.')
    if width == 7 and opponent == 'ab2':
        raise ValueError('Identical agents are not a comparison.')
    checkpoint = folder(base, stage, width, opponent)
    plan = comparison_plan(checkpoint, agent=spec(width), opponent=AB2 if opponent == 'ab2' else V6,
                           map_seed=MAP_SEEDS[stage], seed=GAME_SEEDS[stage], per_family=per_family,
                           workers=workers, max_plies=max_plies, move_time=move_time, margin=margin)
    plan['width_experiment'] = {'stage': stage, 'width': width, 'opponent': opponent,
                                'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
    return plan


def read_complete(base, stage, width, opponent):
    path = folder(base, stage, width, opponent)
    if (path / 'INVALID_RUN.json').exists():
        raise ValueError(f'Campaign has a fault/timeout marker: {path}')
    plan = json.loads((path / 'manifest.json').read_text(encoding='utf-8'))['plan']
    games = read_games(path, plan)
    if len(games) != len(plan['jobs']):
        raise ValueError(f'Campaign incomplete: {path} ({len(games)}/{len(plan["jobs"])})')
    if plan['width_experiment'] != {'stage': stage, 'width': width, 'opponent': opponent,
                                    'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}:
        raise ValueError(f'Wrong configuration or changed experiment code: {path}')
    if any(g[side]['faults'] or g[side]['timeouts'] for g in games.values() for side in ('a_stats', 'b_stats')):
        raise ValueError(f'Campaign has faults/timeouts: {path}')
    return plan, games


def ensure_matched(first, second):
    keys = ('source_sha256', 'varied_source_sha256', 'python_version', 'workers')
    if any(first[k] != second[k] for k in keys) or len(first['jobs']) != len(second['jobs']):
        raise ValueError('Campaign settings or sources differ.')
    fields = ('map_name', 'map', 'round', 'a_species', 'first', 'seed', 'settings')
    for left, right in zip(first['jobs'], second['jobs']):
        if any(left[k] != right[k] for k in fields):
            raise ValueError('Maps, roles, seeds, or game settings differ.')


def score(games):
    return sum(g['a_score'] for g in games.values()) / len(games)


def choose(base):
    baseline, control = read_complete(base, 'screen', 7, 'v6')
    rows = []
    for width in WIDTHS:
        ab_plan, ab_games = read_complete(base, 'screen', width, 'ab2')
        v_plan, v_games = read_complete(base, 'screen', width, 'v6')
        ensure_matched(baseline, ab_plan)
        ensure_matched(baseline, v_plan)
        ab_score, v_score, control_score = score(ab_games), score(v_games), score(control)
        rows.append(dict(width=width, vs_ab2=ab_score, vs_v6=v_score,
                         control_vs_v6=control_score, gain_vs_v6=v_score-control_score,
                         qualified=ab_score > .5 and v_score > control_score))
    qualified = [r for r in rows if r['qualified']]
    # This is a noisy screen, not a statistical significance test.
    winner = max(qualified, key=lambda r: (r['vs_ab2']-.5 + r['gain_vs_v6'], -r['width'])) if qualified else None
    output = {'selected_width': winner['width'] if winner else None, 'screen_results': rows,
              'source_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
              'note': 'Selection uses exploratory games; separate holdout does not prove tournament strength.'}
    atomic_json(Path(base) / 'selected.json', output)
    return output


def selected_width(base):
    selection = json.loads((Path(base) / 'selected.json').read_text(encoding='utf-8'))
    if selection['source_sha256'] != sha256(Path(__file__).read_bytes()).hexdigest():
        raise ValueError('Experiment source changed after selection.')
    width = selection['selected_width']
    if width is not None and width not in WIDTHS:
        raise ValueError('Invalid selected width.')
    return width


def summarize(base):
    selection = json.loads((Path(base) / 'selected.json').read_text(encoding='utf-8'))
    width = selected_width(base)
    lines = ['# AB2 width experiment', '',
             'Selection scores: win = 1, draw = 0.5, loss = 0.', '',
             '| Width | vs AB2 | vs V6 | Original AB2 vs V6 | Qualifies |', '|---:|---:|---:|---:|---|']
    for row in selection['screen_results']:
        lines.append(f'| {row["width"]} | {row["vs_ab2"]:.3f} | {row["vs_v6"]:.3f} | '
                     f'{row["control_vs_v6"]:.3f} | {row["qualified"]} |')
    if width is None:
        lines += ['', 'No width passed both screen criteria. No holdout games were played.']
    else:
        lines += ['', f'Selected width: **{width}**. Fresh-map holdout:', '',
                  '| Pair | Status | Candidate score |', '|---|---|---:|']
        baseline = None
        for w, other in ((width, 'ab2'), (width, 'v6'), (7, 'v6')):
            try:
                plan, games = read_complete(base, 'holdout', w, other)
                if baseline is None:
                    baseline = plan
                else:
                    ensure_matched(baseline, plan)
                lines.append(f'| width {w} vs {other} | complete ({len(games)} games) | {score(games):.3f} |')
            except (OSError, KeyError, TypeError, ValueError) as exc:
                lines.append(f'| width {w} vs {other} | incomplete or invalid: {exc} | — |')
    lines += ['', 'Screening and holdout use distinct generated maps. Exact duplicates are checked; related maps can remain similar.',
              'Asymmetric maps are stress tests; tournament distribution is unknown.',
              'Four games on each map are correlated. Small score changes do not establish superiority.',
              'The move limit and 200-ply simulator cap should be checked on the real tournament server.']
    return '\n'.join(lines) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base', type=Path, required=True)
    p.add_argument('--stage', choices=('preflight', 'screen', 'select', 'holdout', 'summary'), required=True)
    p.add_argument('--index', type=int)
    p.add_argument('--per-family', type=int, default=2)
    p.add_argument('--workers', type=int, default=6)
    p.add_argument('--max-plies', type=int, default=200)
    p.add_argument('--move-time', type=float, default=2.)
    p.add_argument('--margin', type=float, default=.5)
    p.add_argument('--max-games', type=int)
    args = p.parse_args()
    try:
        if args.stage == 'preflight':
            for width in (*WIDTHS, 7):
                make_agent(spec(width))
            make_agent(V6)
            screen = {map_digest(pos.to_dict()) for _, pos in make_maps(MAP_SEEDS['screen'], args.per_family)}
            holdout = {map_digest(pos.to_dict()) for _, pos in make_maps(MAP_SEEDS['holdout'], args.per_family)}
            if screen & holdout:
                raise ValueError('Selection and holdout maps overlap exactly.')
            previous = set()
            for seed, count in ((20261220, 4), (20261222, 2), (20261224, 2), (20261230, 4),
                                (20270107, 4), (20270120, 2), (20270129, 4), (20270201, 1),
                                (20270211, 1), (20270221, 1), (20270301, 4)):
                previous.update(map_digest(pos.to_dict()) for _, pos in make_maps(seed, count))
            if (screen | holdout) & previous:
                raise ValueError('An experiment map exactly matches a known earlier generated map.')
            print(f'Preflight: 7 screen pairings of {args.per_family*24} games; up to 3 fresh-map holdout pairings.')
            return 0
        if args.stage == 'select':
            print(json.dumps(choose(args.base), indent=2))
            return 0
        if args.stage == 'summary':
            report = summarize(args.base)
            (args.base / 'summary.md').write_text(report, encoding='utf-8')
            print(report)
            return 0
        cases = SCREEN if args.stage == 'screen' else HOLDOUT
        if args.index is None or not 0 <= args.index < len(cases):
            raise ValueError('Invalid job array index.')
        width, other = cases[args.index]
        if width == 'selected':
            width = selected_width(args.base)
            if width is None:
                print('No screen candidate passed; skipping holdout.')
                return 0
        if args.stage == 'holdout' and selected_width(args.base) is None:
            print('No screen candidate passed; skipping holdout.')
            return 0
        checkpoint = folder(args.base, args.stage, width, other)
        if (checkpoint / 'INVALID_RUN.json').exists():
            raise ValueError(f'Campaign invalid: {checkpoint}')
        plan = build_plan(args.base, args.stage, width, other, per_family=args.per_family,
                          workers=args.workers, max_plies=args.max_plies,
                          move_time=args.move_time, margin=args.margin)
        print(f'{args.stage}: width {width} vs {other}; {len(plan["jobs"])} games', flush=True)
        def progress(done, total, game):
            if game is None:
                print(f'Saved {done}/{total}; workers running...', flush=True)
                return
            print(f'Saved {done}/{total}: {game["map_name"]} score {game["a_score"]}', flush=True)
            bad = [s for s in ('a_stats', 'b_stats') if game[s]['faults'] or game[s]['timeouts']]
            if bad:
                atomic_json(checkpoint / 'INVALID_RUN.json', {'map': game['map_name'], 'seed': game['seed'], 'sides': bad})
                raise ValueError('Fault or timeout; campaign stopped.')
        old = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = old
        write_breakdown(report, checkpoint)
        path = checkpoint / 'breakdown.md'
        path.write_text(path.read_text(encoding='utf-8').replace('# V6 vs AB2 varied-map screening',
                        f'# AB2 width {width} vs {other}').replace('scores are for V6.',
                        f'scores are for width {width}.'), encoding='utf-8')
        print(f'{report["status"].upper()}: {report["completed_games"]}/{report["total_games"]}', flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.exit(1, f'AB2 width experiment failed: {error}\nCompleted games are preserved.\n')


if __name__ == '__main__':
    raise SystemExit(main())
