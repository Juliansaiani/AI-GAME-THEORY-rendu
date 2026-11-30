"""Archive completed 40-ply replays, old-agent controls and decision probes."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from summarize_ab_server import summarize

EXPECTED = {1, 4, 7, 8, 9, 10, 11, 17, 65, 66, 67, 68, 71, 72}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--followup', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    attempts = summarize(args.followup/'real-server')
    selected = {}
    for r in sorted(attempts, key=lambda r: (r['ui']['confirmed'], r['started'])):
        selected[r['id']] = r
    replay = list(selected.values())
    if {r['id'] for r in replay} != EXPECTED or not all(r['ui']['confirmed'] for r in replay):
        p.error('All fourteen new WPF results must be explicitly confirmed before final publication')
    if any(r['max_plies'] != 40 for r in replay):
        p.error('A 200-ply result cannot enter this report')
    if args.output.exists():
        p.error('Refusing to replace a previous report')
    args.output.mkdir(parents=True)
    (args.output/'.gitattributes').write_text('* -text\n', encoding='utf8')
    def copy_game(src, dst):
        dst.mkdir(parents=True)
        for f in src.iterdir():
            if f.is_file() and f.suffix in ('.json', '.config', '.log', '.txt'):
                shutil.copy2(f, dst/f.name)
    for r in summarize(args.original):
        if r['max_plies'] == 40:
            copy_game(args.original/r['directory'], args.output/'original'/r['directory'])
    for r in attempts:
        copy_game(args.followup/'real-server'/r['directory'], args.output/'replayed'/r['directory'])
    shutil.copytree(args.followup/'decisions', args.output/'decisions')
    subprocess.run([sys.executable, '-B', str(ROOT/'scripts/summarize_ab_server.py'),
                    str(args.output), '--max-plies', '40'], check=True, stdout=subprocess.DEVNULL)
    aggregate = json.loads((args.output/'aggregate-40.json').read_text(encoding='utf8'))
    probe = json.loads((args.output/'decisions/summary.json').read_text(encoding='utf8'))
    protocol = dict(rerun_ids=sorted(EXPECTED-{65,66,67,68,71,72}), control_ids=[65,66,67,68,71,72],
                    alias_ab90='Original unchanged alphabeta agent with default parameters',
                    alias_ab91='Original unchanged one-group baseline, independent of AB search',
                    max_plies=40, new_games=len(attempts), new_conditions=14, original_games=32,
                    note='Replays replace missing conditions in the composed comparison, not the '
                    'unknown outcomes of the original random games. All attempts are retained. '
                    'No 200-ply game was scheduled. The launcher was stopped after job 4 '
                    'to retain the final window while we restored it; then resumed with remaining IDs.',
                    source_sha=subprocess.check_output(['git','-c','safe.directory=*','rev-parse','HEAD'],
                                                       cwd=ROOT, text=True).strip())
    (args.output/'protocol.json').write_text(json.dumps(protocol, indent=2), encoding='utf8')
    lines = ['# 40-ply server controls', '',
             'Fourteen confirmed WPF conditions: eight replays and six controls. '
             'All 32 AB-family conditions now have a confirmed result.', '',
             f'Retained new attempts: {len(attempts)}. Expired UI captures were replayed; '
             'their original verdicts remain unknown. Randomness can change the replay outcome. '
             'The combined comparison counts one confirmed attempt per condition.', '',
             '## Combined comparison against AB3', '',
             '| Profile | Games | W / D / L | Max (s) | Mean (s) | Faults |',
             '|---|---:|---|---:|---:|---:|']
    for name, s in sorted(aggregate['architectures'].items()):
        label = {'ab90': 'original alpha-beta (AB90)', 'ab91': 'original baseline (AB91)'}.get(name, name)
        lines.append(f'| {label} | {s["games"]} | {s["wins"]}/{s["draws"]}/{s["losses"]} | '
                     f'{s["max_seconds"]:.3f} | {s["mean_seconds"]:.3f} | {s["faults"]} |')
    lines += ['', 'AB3 aggregates all opponents. AB7 here is the historical profile; '
              'discount=0.97 appears only in the decision probe, not these WPF games.', '',
              '## Original-agent controls', '',
              'AB90 selects unchanged --agent alphabeta with its native parameters. '
              'AB91 selects the unchanged one-group strategy.py baseline, without alpha-beta search. '
              'Both connection orders use the same server, MaxPlays=40 and --move-time 1.5.', '',
              '| Map | Order | WPF winner | Final populations (order) |',
              '|---|---|---|---|']
    for r in replay:
        if r['id'] < 65:
            continue
        a, b = r['order']
        pop = r['ui']['populations']
        lines.append(f'| {r["map"]} | {a} then {b} | {r["ui"]["winner"]} | {pop.get(a)} / {pop.get(b)} |')
    legacy_big = [r for r in replay if r['id'] in (67, 68)]
    draws = sum(r['ui']['winner'] == 'draw' for r in legacy_big)
    baseline_big = [r for r in replay if r['id'] in (71, 72)]
    baseline_draws = sum(r['ui']['winner'] == 'draw' for r in baseline_big)
    lines += ['', f'On testmap2: original alpha-beta **{draws}/2 draws**; '
              f'baseline **{baseline_draws}/2 draws**. This small set does not isolate the cause. '
              'The original alpha-beta shares evaluation and simulator components with the AB family.', '',
              '## Fixed-depth decisions', '',
              'Twelve identical positions: eight reconstructed server UPD states before turns '
              '1, 9, 17 and 29 on both maps, plus four new generated maps. '
              'All agents completed depth 2 without a deadline. AB5 retains bounded quiescence; '
              'AB6 retains chance nodes.', '',
              '| Profile | Choices different from AB3, common settings /12 | Tuned settings /12 |',
              '|---|---:|---:|']
    for name, s in probe['summary']['common'].items():
        lines.append(f'| {name} | {s["different_from_ab3"]} | '
                     f'{probe["summary"]["selected"][name]["different_from_ab3"]} |')
    lines += ['', 'Common settings normalise AB0-AB8. The legacy agent keeps its native width 10, '
              'so its differences do not isolate the algorithm.', '',
              'AB0/AB1/AB2/AB8 produced identical choices and values on all twelve common-setting '
              'positions; AB3/AB4 also matched. Search optimisations can preserve fixed-depth choices '
              'while allowing different depths under a deadline.', '',
              'AB6 matched AB3 choices but assigned a different value on generated-44002 '
              '(deterministic substitute: +1,000,000; stochastic mean: 0). '
              'This shows a model difference, not a changed action in this sample. '
              'Historical AB7 duplicated its reference; revised AB7 changed one of twelve choices.', '',
              '## Earlier reports', '',
              'The [historical report](../../2026-10-22-670a148/SUMMARY.md) recorded two 16-16 draws '
              'against OEP on testmap2 at 40 plies. Four wins against MCTS/baseline ended 16-14 at '
              'the cap, without elimination. Opponents and recruitment differed; machine, commit '
              'and server archive also differed. These controls are not exact reproductions.', '',
              '## Evidence and limits', '',
              '[Conditions](SUMMARY-40.md), [all attempts](aggregate-40.json), '
              '[decisions and states](decisions/decisions.json), [protocol](protocol.json).', '',
              'Four games per challenger with random battles: exploratory results. '
              'Logged times are rounded. Untimed probes do not measure two-second performance. '
              'The original agent has no internal-fallback counter; only logged faults/fallbacks '
              'can be checked. No existing agent was changed and no 200-ply game was run.']
    (args.output/'SUMMARY.md').write_text('\n'.join(lines)+'\n', encoding='utf8')
    hashes = [hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(args.output).as_posix()
              for f in sorted(args.output.rglob('*')) if f.is_file() and f.name != 'SHA256SUMS.txt']
    (args.output/'SHA256SUMS.txt').write_text('\n'.join(hashes)+'\n', encoding='utf8')
    print(json.dumps(dict(conditions=len(aggregate['games']), confirmed=sum(
        r['ui']['confirmed'] for r in aggregate['games']), attempts=len(aggregate['attempts']),
        legacy_testmap_draws=draws)))


if __name__ == '__main__':
    main()
