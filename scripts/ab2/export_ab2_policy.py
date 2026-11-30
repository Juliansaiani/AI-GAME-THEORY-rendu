"""Replay completed campaigns and export original AB2 chosen-move examples."""
import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
from tempfile import NamedTemporaryFile
import shutil

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from campaign import digest, read_games
from candidates import generate_candidates, supported_turn
from scripts.ab2.ab2_policy_features import FEATURE_VERSION, features
from scripts.export_v6_examples import map_digest
from simulator import Position, get_outcome, opponent, simulate_turn


def examples(job, result, trace, provenance):
    specs = [job['a'], job['b']]
    teachers = [i for i, spec in enumerate(specs) if spec.partition(':')[0] == 'ab2controle']
    if len(teachers) != 1:
        raise ValueError('Need exactly one original AB2 Controle per game.')
    teacher = job['a_species'] if teachers[0] == 0 else opponent(job['a_species'])
    if any(result[side]['faults'] or result[side]['timeouts'] for side in ('a_stats', 'b_stats')):
        raise ValueError('Game has faults or timeouts.')
    for key in ('seed', 'map_name', 'a_species', 'first', 'i', 'j', 'round'):
        if trace['job'][key] != job[key] or result[key] != job[key]:
            raise ValueError(f'Inconsistent game {key}.')
    if trace['job']['map'] != job['map'] or trace['job']['settings'] != job['settings']:
        raise ValueError('Trace map or settings differ from job.')
    for key in ('winner', 'termination', 'plies', 'final_populations'):
        if trace['result'][key] != result[key]:
            raise ValueError(f'Inconsistent result {key}.')
    position = replace(Position.from_dict(job['map']), to_play=job['first'])
    rng = random.Random(job['seed'])
    rows = []
    game_id = digest({'job': {k: v for k, v in job.items() if k != 'trace_directory'},
                      'provenance': provenance})
    board_id = map_digest(job['map'])
    for turn in trace['turns']:
        if get_outcome(position, max_plies=job['settings']['max_plies']) is not None:
            raise ValueError('Trace extends beyond game end.')
        if turn['position'] != position.to_dict() or turn['fault']:
            raise ValueError('Trace discontinuity or fault.')
        moves = tuple(sorted(tuple(m) for m in turn['moves']))
        if not supported_turn(position.to_game_state(), moves):
            raise ValueError('Recorded illegal turn.')
        info = turn.get('info') or {}
        if position.to_play == teacher and info.get('bootstrap') is False and info.get('depth', 0) > 0:
            candidates = [tuple(sorted(tuple(m) for m in choice))
                          for choice in generate_candidates(position, limit=21)]
            in_generator = moves in candidates
            if not in_generator:
                candidates.append(moves)
            if len(candidates) >= 2:
                rows.append(dict(version=FEATURE_VERSION, map_id=board_id, map_name=job['map_name'],
                                 game_id=game_id, ply=position.ply, candidates=[features(position, c) for c in candidates],
                                 chosen=candidates.index(moves), teacher_in_generator=in_generator))
        position = simulate_turn(position, moves, rng)
    outcome = get_outcome(position, max_plies=job['settings']['max_plies'])
    populations = {s: sum(getattr(cell, s) for cell in position.cells.values())
                   for s in ('vampires', 'werewolves')}
    if (outcome is None or outcome.winner != result['winner'] or outcome.reason != result['termination']
            or position.ply != result['plies'] or populations != result['final_populations']):
        raise ValueError('Seeded replay differs from recorded result.')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--campaigns', nargs='+', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output already exists; refusing to replace it.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    total_games = total_rows = generated = 0
    boards = set()
    temp_path = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=args.output.parent, delete=False) as stream:
            temp_path = Path(stream.name)
            for folder in args.campaigns:
                plan = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))['plan']
                if (folder / 'INVALID_RUN.json').exists():
                    raise ValueError(f'Invalid campaign: {folder}')
                for name in ('game.py', 'combat.py', 'simulator.py'):
                    source_key = name if name in plan['source_sha256'] else 'src/' + name
                    source_path = ROOT / source_key
                    if not source_path.is_file():
                        source_path = ROOT / 'src' / name
                    current = sha256(source_path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
                    if plan['source_sha256'].get(source_key) != current:
                        raise ValueError(f'Replay source differs from campaign: {name}')
                games = read_games(folder, plan)
                if len(games) != len(plan['jobs']):
                    raise ValueError(f'Campaign incomplete: {folder}')
                provenance = digest({'source_sha256': plan['source_sha256'], 'campaign': str(folder)})
                for index, result in sorted(games.items()):
                    trace_path = Path(result['trace_file'])
                    if not trace_path.is_file():
                        trace_path = folder / 'traces' / trace_path.name
                    trace = json.loads(trace_path.read_text(encoding='utf-8'))
                    rows = examples(plan['jobs'][index], result, trace, provenance)
                    for row in rows:
                        stream.write(json.dumps(row, separators=(',', ':'), allow_nan=False) + '\n')
                        boards.add(row['map_id'])
                        generated += row['teacher_in_generator']
                    total_rows += len(rows)
                    total_games += 1
                    if total_games % 10 == 0:
                        print(f'Verified {total_games} games; {total_rows} teacher decisions.', flush=True)
        if not total_rows or len(boards) < 2:
            raise ValueError('Not enough positions or maps.')
        with args.output.open('x', encoding='utf-8', newline='\n') as target, temp_path.open(encoding='utf-8') as source:
            shutil.copyfileobj(source, target)
        print(f'Exported {total_rows} decisions from {total_games} games on {len(boards)} exact maps.', flush=True)
        print(f'Teacher action in generated 21: {generated}/{total_rows}. Chosen moves are imitation labels, not move values.', flush=True)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
