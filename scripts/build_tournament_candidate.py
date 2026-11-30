"""Build the source bundle for the selected hybrid."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def files():
    # Agent discovery imports every included agent, so keep its existing modules
    # together. The unselected root-win experiment is deliberately excluded.
    paths = list(ROOT.glob('*.py'))
    paths += list((ROOT / 'src').glob('*.py'))
    paths += [p for p in (ROOT / 'agents').glob('*.py') if p.name != 'hybrid_root_win.py']
    paths += [ROOT / 'scripts/__init__.py', ROOT / 'scripts/ab2/__init__.py',
              ROOT / 'scripts/ab2/ab2_mcts_hybrid.py']
    for name in ('mcts_v5', 'mcts_v6'):
        paths += list((ROOT / 'scripts' / name).glob('*.py'))
    return sorted(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'dist/bot.zip')
    args = parser.parse_args()
    source_files = files()
    for name in ('tournament_bot.py', 'agents/tournament_hybrid.py', 'agents/ab2_controle.py',
                 'agents/ab2_risk.py', 'agents/ab2_risk_tie.py', 'scripts/ab2/ab2_mcts_hybrid.py'):
        if ROOT / name not in source_files or not (ROOT / name).is_file():
            raise FileNotFoundError(name)
    manifest = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in source_files}
    readme = (
        'Vampires vs Werewolves - Tournament Bot (AB2 + MCTS)\n'
        '\n'
        'Requires Python 3.10+ (standard library only).\n'
        '\n'
        'Run: python tournament_bot.py SERVER_IP SERVER_PORT\n'
        '\n'
        'Fallback (AB2 only): python main.py --agent ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 SERVER_IP SERVER_PORT\n'
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Refuse to replace an existing archive: a frozen package must be immutable.
    with zipfile.ZipFile(args.output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in source_files:
            archive.write(path, path.relative_to(ROOT).as_posix())
        archive.writestr('BUNDLE_README.txt', readme)
        archive.writestr('SOURCE_SHA256.json', json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print(f'Built {args.output} with {len(source_files)} source files.')
    print('SHA-256:', sha256(args.output.read_bytes()).hexdigest())
    print('Verify the extracted bundle and the official submission format.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        print(f'Bundle failed: {error}', file=sys.stderr)
        raise SystemExit(1)
