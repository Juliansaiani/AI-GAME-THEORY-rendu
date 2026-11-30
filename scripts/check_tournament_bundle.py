"""Check a tournament ZIP with a local mock server; no external server is used."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import socket
import subprocess
import sys
import tempfile
import time
import zipfile

EXPECTED = '0d2fcf9b0722ce02c0539123021fd4732b3e1a7aa55eae33aaba8e381257d77b'


def receive(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise RuntimeError('Client disconnected before completing its response.')
        data.extend(chunk)
    return bytes(data)


def send_fragmented(sock, data):
    for byte in data:
        sock.sendall(bytes((byte,)))


def packet(command, records):
    return command + bytes((len(records),)) + b''.join(bytes(row) for row in records)


def check_moves(payload, count):
    if not count:
        raise RuntimeError('The client sent an empty movement.')
    total = 0
    for offset in range(0, len(payload), 5):
        x, y, number, tx, ty = payload[offset:offset + 5]
        if ((x, y) != (0, 0) or number == 0 or not (0 <= tx < 3 and 0 <= ty < 3) or
                max(abs(tx - x), abs(ty - y)) != 1):
            raise RuntimeError(f'The client sent an invalid test move: {(x, y, number, tx, ty)}')
        total += number
    if total > 6:
        raise RuntimeError('The client moved more creatures than the test group owns.')


def check_game(sock, species):
    records = [(0, 0, 0, 6, 0), (2, 2, 0, 0, 4), (1, 2, 2, 0, 0)]
    if species == 'werewolves':
        records = [(x, y, h, w, v) for x, y, h, v, w in records]
    send_fragmented(sock, b'SET\x03\x03' + packet(b'HUM', [(1, 2)]) + b'HME\x00\x00' +
                    packet(b'MAP', records) + packet(b'UPD', []))
    started = time.perf_counter()
    if receive(sock, 3) != b'MOV':
        raise RuntimeError('Expected a MOV message.')
    count = receive(sock, 1)[0]
    check_moves(receive(sock, 5 * count), count)
    elapsed = time.perf_counter() - started
    if elapsed >= 2:
        raise RuntimeError(f'{species} response exceeded 2 seconds: {elapsed:.3f}s')
    send_fragmented(sock, b'END')
    return elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path, help='Path to the delivered bot.zip')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        raise RuntimeError('This bundle requires Python 3.10 or newer.')
    digest = hashlib.sha256(args.bundle.read_bytes()).hexdigest()
    print('Python:', sys.version.split()[0], flush=True)
    print('Platform:', sys.platform, flush=True)
    print('Bundle SHA-256:', digest, flush=True)
    if digest != EXPECTED:
        raise RuntimeError('Bundle differs from the selected, locally tested package.')
    with tempfile.TemporaryDirectory(prefix='twilight-bundle-check-') as tmp:
        root = Path(tmp) / 'bundle'
        root.mkdir()
        with zipfile.ZipFile(args.bundle) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise RuntimeError('Archive contains duplicate file names.')
            for item in archive.infolist():
                name = PurePosixPath(item.filename)
                if name.is_absolute() or '..' in name.parts or '\\' in item.filename:
                    raise RuntimeError('Unsafe archive path.')
            manifest = json.loads(archive.read('SOURCE_SHA256.json'))
            for name, expected in manifest.items():
                if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                    raise RuntimeError(f'Source checksum mismatch: {name}')
            archive.extractall(root)
        print(f'Archive and {len(manifest)} source checksums verified.', flush=True)
        process = None
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
                server.bind(('127.0.0.1', 0))
                server.listen(1)
                server.settimeout(15)
                host, port = server.getsockname()
                # The professor appends IP and port. Start from a different
                # working directory to verify absolute-path launching as well.
                command = [sys.executable, str(root / 'tournament_bot.py'), host, str(port)]
                process = subprocess.Popen(command, cwd=tmp, stdin=subprocess.DEVNULL,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                connection, _ = server.accept()
                with connection:
                    connection.settimeout(2.5)
                    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    if receive(connection, 3) != b'NME':
                        raise RuntimeError('Expected NME from the client.')
                    name = receive(connection, receive(connection, 1)[0]).decode('ascii')
                    if not name:
                        raise RuntimeError('The client sent an empty name.')
                    print('Connected; client name:', name, flush=True)
                    for species in ('vampires', 'werewolves'):
                        elapsed = check_game(connection, species)
                        print(f'{species}: legal movement in {elapsed:.3f}s', flush=True)
                    send_fragmented(connection, b'BYE')
            stdout, stderr = process.communicate(timeout=10)
            log = stderr.decode('utf-8', errors='replace')
            if process.returncode or 'Agent fault' in log or 'Agent new_game failed' in log:
                raise RuntimeError(f'Client failed or used a fault fallback: {log[-3000:]}')
            if log.count('Game ended;') != 2 or 'Server finished the session.' not in log:
                raise RuntimeError('Client did not report both ENDs and BYE.')
            print('PASS: IP/port launch, two species on one connection, END and BYE.', flush=True)
            print('Local mock only: verify the actual server, network and official move limit separately.', flush=True)
        finally:
            if process is not None and process.poll() is None:
                process.terminate()
                process.wait(timeout=10)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        print(f'Check failed: {error}', file=sys.stderr)
        raise SystemExit(1)
