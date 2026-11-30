"""Run local, isolated server games between the tournament hybrid and AB2."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

from smoke_tournament_server import ROOT, SERVER, EXE, allocate_port, hidden_options, listening

AB2 = 'ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000'
DEFAULT_MAP = ROOT / '.local/maps/mcts-vs-best-ab/val-large-1290000.xml'


def time_setting(seconds):
    return f'{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}'


def summarize_client(log):
    times = [float(x) for x in re.findall(r'Turn \d+:.*?\(([\d.]+) seconds\)', log)]
    species = re.search(r'playing (vampires|werewolves)', log)
    ordered = sorted(times)
    return {
        'species': species.group(1) if species else None,
        'decisions': len(times),
        'max_seconds': max(times, default=None),
        'p95_seconds': ordered[max(0, (95 * len(ordered) + 99) // 100 - 1)] if ordered else None,
        'decisions_at_least_2_seconds': sum(x >= 2 for x in times),
        'agent_faults': log.count('Agent fault'),
        'new_game_failures': log.count('Agent new_game failed'),
        'end_received': 'Game ended;' in log,
        'bye_received': 'Server finished the session.' in log,
    }


def run_game(base, index, args):
    game = base / f'game-{index}'
    runtime = game / 'server'
    runtime.mkdir(parents=True)
    for name in (EXE, EXE + '.config', 'VVSW.Controls.dll', 'VVSW.Model.dll'):
        shutil.copy2(SERVER / name, runtime / name)
    shutil.copy2(args.map, runtime / 'validation-map.xml')
    port = allocate_port()
    config = runtime / (EXE + '.config')
    tree = ET.ElementTree(ET.fromstring(config.read_text(encoding='utf-8-sig')))
    settings = {entry.get('key'): entry for entry in tree.findall('./appSettings/add')}
    values = dict(ServerIP='127.0.0.1', ServerPort=str(port), PlayersCount='2',
                  Map=str((runtime / 'validation-map.xml').resolve()), MaxPlays=str(args.max_plies),
                  MaxPlayDuration='00:00:02', MaxGameDuration=time_setting(args.max_game_seconds),
                  AutoRestart='False', DebugMode='True')
    for key, value in values.items():
        settings[key].set('value', value)
    tree.write(config, encoding='utf-8', xml_declaration=True)
    server = None
    bots = {}
    streams = []
    order = ('hybrid', 'ab2') if index % 2 else ('ab2', 'hybrid')
    try:
        out = (game / 'server.out.log').open('w', encoding='utf-8')
        err = (game / 'server.err.log').open('w', encoding='utf-8')
        streams.extend((out, err))
        server = subprocess.Popen([str(runtime / EXE)], cwd=runtime, stdout=out, stderr=err,
                                  **hidden_options())
        limit = time.monotonic() + 20
        while not listening(port, server.pid):
            if server.poll() is not None or time.monotonic() > limit:
                raise RuntimeError(f'Server did not listen; exit={server.poll()}')
            # Some Windows/netstat combinations do not expose this server's
            # bound socket reliably. In debug mode its own trace signals the
            # start of connection handling. The first real client must still
            # connect and receive a board; never probe with a dummy player.
            traces = list(runtime.glob('trace*.txt'))
            if traces and any(b'connexion(s)' in p.read_bytes() for p in traces):
                time.sleep(1)
                break
            time.sleep(.2)
        for i, name in enumerate(order):
            out = (game / f'{name}.out.log').open('w', encoding='utf-8')
            err = (game / f'{name}.log').open('w', encoding='utf-8')
            streams.extend((out, err))
            command = ([sys.executable, '-B', 'tournament_bot.py', '--name', 'Hybrid'] if name == 'hybrid'
                       else [sys.executable, '-B', 'main.py', '--agent', AB2, '--name', 'AB2'])
            command += ['--max-plies', str(args.max_plies), '--move-time', str(args.move_time),
                        '127.0.0.1', str(port)]
            bots[name] = subprocess.Popen(command, cwd=args.bot_dir, stdout=out, stderr=err, **hidden_options())
            if i == 0:
                limit = time.monotonic() + 15
                while 'Board:' not in (game / f'{name}.log').read_text(encoding='utf-8'):
                    if bots[name].poll() is not None or time.monotonic() > limit:
                        raise RuntimeError(f'First client did not receive its initial board: {name}')
                    time.sleep(.1)
        print(f'Game {index}: running; first connection: {order[0]}; logs: {game}', flush=True)
        limit = time.monotonic() + args.max_game_seconds + 45
        while any(bot.poll() is None for bot in bots.values()):
            if time.monotonic() > limit:
                raise TimeoutError(f'Clients did not finish in game {index}.')
            time.sleep(.2)
        result = {'order': order, 'exits': {name: bot.returncode for name, bot in bots.items()}}
        for name in order:
            result[name] = summarize_client((game / f'{name}.log').read_text(encoding='utf-8'))
        (game / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(f'Game {index} result: {json.dumps(result)}', flush=True)
        if any(result['exits'].values()):
            raise RuntimeError(f'Client failed in game {index}; inspect logs.')
        for name in order:
            client = result[name]
            if (not client['species'] or not client['decisions'] or client['agent_faults'] or
                    client['new_game_failures'] or not client['end_received'] or not client['bye_received'] or
                    client['decisions_at_least_2_seconds']):
                raise RuntimeError(f'{name} failed validation in game {index}; inspect logs.')
        return result
    finally:
        for bot in bots.values():
            if bot.poll() is None:
                bot.terminate()
                bot.wait(timeout=10)
        if server is not None and server.poll() is None:
            server.terminate()
            server.wait(timeout=10)
        for stream in streams:
            stream.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map', type=Path, default=DEFAULT_MAP)
    parser.add_argument('--max-plies', type=int, default=200)
    parser.add_argument('--max-game-seconds', type=int, default=600)
    parser.add_argument('--move-time', type=float, default=1.5)
    parser.add_argument('--bot-dir', type=Path, default=ROOT,
                        help='Folder containing tournament_bot.py and main.py.')
    args = parser.parse_args()
    if os.name != 'nt':
        parser.error('The supplied server requires Windows.')
    if not args.map.is_file():
        parser.error(f'Map not found: {args.map}')
    if not (args.bot_dir / 'tournament_bot.py').is_file() or not (args.bot_dir / 'main.py').is_file():
        parser.error('Bot directory must contain tournament_bot.py and main.py.')
    if not 1 <= args.max_plies <= 200 or not 1 <= args.max_game_seconds < 86400 or not 0 < args.move_time < 2:
        parser.error('Invalid game limit or move time.')
    folder = Path(tempfile.mkdtemp(prefix='hybrid-server-validation-', dir=ROOT / '.local'))
    print(f'Isolated hybrid vs AB2 server validation; logs: {folder}', flush=True)
    print(f'Map: {args.map}; bot directory: {args.bot_dir}; server cap: {args.max_plies} plies, {args.max_game_seconds}s; move limit 2s.', flush=True)
    results = [run_game(folder, index, args) for index in (1, 2)]
    if {result['hybrid']['species'] for result in results} != {'vampires', 'werewolves'}:
        raise RuntimeError('The two games did not cover both species.')
    print('PASS: both clients completed both games; inspect server traces for termination and timing.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, TimeoutError, subprocess.SubprocessError) as error:
        print(f'Server validation failed: {error}', file=sys.stderr)
        raise SystemExit(1)
