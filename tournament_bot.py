"""Tournament entry point: python tournament_bot.py SERVER_IP SERVER_PORT."""
import sys

import main


if __name__ == '__main__':
    # The regular client remains unchanged. The caller appends IP and port;
    # optional flags can still be supplied before them.
    raise SystemExit(main.main(['--agent', 'tournament-hybrid', *sys.argv[1:]]))
