"""Run two short local games on an isolated copy of the supplied Windows server."""
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / '.local/server'
EXE = 'VampiresVSWerewolvesGameServer.exe'


def hidden_options():
    if os.name != 'nt':
        raise RuntimeError('The supplied server smoke test needs Windows.')
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 0
    return {'startupinfo': startup, 'creationflags': subprocess.CREATE_NO_WINDOW}


def allocate_port():
    # Choose an available port outside Windows' default dynamic port range.
    # The provided server failed to start with dynamically selected ports in
    # testing, while port 40000 worked. This is still only a best-effort
    # availability check: another process could bind after we close the socket.
    # Never connect a probe socket: the server treats it as a game player.
    for port in range(40000, 40200):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind(('127.0.0.1', port))
            return port
        except OSError:
            continue
    raise RuntimeError('No free local test port found between 40000 and 40199.')


def owns_server_socket(netstat_output, port, pid):
    """Find this server's bound local port without relying on status wording.

    On the development machine, netstat sometimes reported an owned server
    socket as CLOSED even though the real game clients connected successfully.
    Match the local port, zero remote port and process ID instead. The first
    real client must still receive a board; no probe connection is made.
    """
    for line in netstat_output.splitlines():
        fields = line.split()
        if (len(fields) >= 5 and fields[1].endswith(f':{port}') and
                fields[2].endswith(':0') and fields[-1] == str(pid)):
            return True
    return False


def listening(port, pid):
    result = subprocess.run(['netstat', '-ano', '-p', 'tcp'], capture_output=True, text=True,
                            check=True, **hidden_options())
    return owns_server_socket(result.stdout, port, pid)


def run_one(base, index, hybrid_first):
    game = base / f'game-{index}'
    game.mkdir()
    runtime = game / 'server'
    runtime.mkdir()
    for name in (EXE, EXE + '.config', 'VVSW.Controls.dll', 'VVSW.Model.dll', 'thetrap.xml'):
        shutil.copy2(SERVER / name, runtime / name)
    port = allocate_port()
    config = runtime / (EXE + '.config')
    tree = ET.ElementTree(ET.fromstring(config.read_text(encoding='utf-8-sig')))
    settings = {e.get('key'): e for e in tree.findall('./appSettings/add')}
    values = dict(ServerIP='127.0.0.1', ServerPort=str(port), PlayersCount='2',
                  Map=str((runtime / 'thetrap.xml').resolve()), MaxPlays='8',
                  MaxPlayDuration='00:00:02', MaxGameDuration='00:00:30',
                  AutoRestart='False', DebugMode='False')
    for key, value in values.items():
        settings[key].set('value', value)
    tree.write(config, encoding='utf-8', xml_declaration=True)
    server = None
    bots, streams = [], []
    try:
        server_out = (game / 'server.out.log').open('w', encoding='utf-8')
        server_err = (game / 'server.err.log').open('w', encoding='utf-8')
        streams.extend((server_out, server_err))
        server = subprocess.Popen([str(runtime / EXE)], cwd=runtime, stdout=server_out, stderr=server_err,
                                  **hidden_options())
        limit = time.monotonic() + 20
        while not listening(port, server.pid):
            if server.poll() is not None or time.monotonic() > limit:
                raise RuntimeError(f'Server did not listen: exit={server.poll()}')
            time.sleep(.2)
        order = ('hybrid', 'baseline') if hybrid_first else ('baseline', 'hybrid')
        for i, name in enumerate(order):
            stdout = (game / f'{name}.out.log').open('w', encoding='utf-8')
            stderr = (game / f'{name}.log').open('w', encoding='utf-8')
            streams.extend((stdout, stderr))
            args = ([sys.executable, '-B', 'tournament_bot.py', '--name', 'Hybrid',
                     '--max-plies', '8', '127.0.0.1', str(port)] if name == 'hybrid' else
                    [sys.executable, '-B', 'main.py', '--agent', 'baseline', '--name', 'Baseline',
                     '--max-plies', '8', '127.0.0.1', str(port)])
            bot = subprocess.Popen(args, cwd=ROOT, stdout=stdout, stderr=stderr, **hidden_options())
            bots.append(bot)
            if i == 0:
                limit = time.monotonic() + 15
                while 'Board:' not in (game / f'{name}.log').read_text(encoding='utf-8'):
                    if bot.poll() is not None or time.monotonic() > limit:
                        raise RuntimeError(f'First client did not receive its initial board: {name}')
                    time.sleep(.1)
        limit = time.monotonic() + 50
        while any(bot.poll() is None for bot in bots):
            if time.monotonic() > limit:
                raise TimeoutError('Clients did not finish the short server game.')
            time.sleep(.2)
        hybrid_log = (game / 'hybrid.log').read_text(encoding='utf-8')
        baseline_log = (game / 'baseline.log').read_text(encoding='utf-8')
        times = [float(value) for value in re.findall(r'Turn \d+:.*?\(([\d.]+) seconds\)', hybrid_log)]
        species = re.search(r'playing (vampires|werewolves)', hybrid_log)
        result = dict(order=order, exits=[bot.returncode for bot in bots],
                      species=species.group(1) if species else None, hybrid_decisions=len(times),
                      hybrid_max_seconds=max(times, default=None),
                      hybrid_faults=hybrid_log.count('Agent fault'),
                      hybrid_new_game_failures=hybrid_log.count('Agent new_game failed'),
                      hybrid_end='Game ended;' in hybrid_log, hybrid_bye='Server finished the session.' in hybrid_log,
                      baseline_end='Game ended;' in baseline_log, baseline_bye='Server finished the session.' in baseline_log)
        (game / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(f'Game {index}: {json.dumps(result)}', flush=True)
        if (any(result['exits']) or not result['species'] or not times or result['hybrid_faults'] or
                result['hybrid_new_game_failures'] or not all(result[k] for k in
                ('hybrid_end', 'hybrid_bye', 'baseline_end', 'baseline_bye')) or max(times) >= 2.):
            raise RuntimeError(f'Server smoke test failed; inspect {game}')
        return result
    finally:
        for bot in bots:
            if bot.poll() is None:
                bot.terminate()
                bot.wait(timeout=10)
        if server is not None and server.poll() is None:
            server.terminate()
            server.wait(timeout=10)
        for stream in streams:
            stream.close()


def main():
    if os.name != 'nt':
        raise RuntimeError('This test requires the supplied Windows server.')
    for name in (EXE, EXE + '.config', 'VVSW.Controls.dll', 'VVSW.Model.dll', 'thetrap.xml'):
        if not (SERVER / name).is_file():
            raise FileNotFoundError(f'Missing server file: {SERVER / name}')
    folder = Path(tempfile.mkdtemp(prefix='hybrid-server-smoke-', dir=ROOT / '.local'))
    print(f'Isolated short server games; logs: {folder}', flush=True)
    first = run_one(folder, 1, True)
    second = run_one(folder, 2, False)
    if {first['species'], second['species']} != {'vampires', 'werewolves'}:
        raise RuntimeError('Both connection orders completed but did not cover both species.')
    print('PASS: both species completed short games on the supplied server.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, TimeoutError, subprocess.SubprocessError) as error:
        print(f'Server test failed: {error}', file=sys.stderr)
        raise SystemExit(1)
