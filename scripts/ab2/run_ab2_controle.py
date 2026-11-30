"""Start the AB2 control candidate with the server IP and port as arguments."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from main import main

if __name__ == "__main__":
    args = sys.argv[1:]
    agent_given = any(x == "--agent" or x.startswith("--agent=") for x in args)
    name_given = any(x == "--name" or x.startswith("--name=") for x in args)
    if not agent_given:
        spec = "ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000"
        args = ["--agent", spec, *args]
    if not name_given:
        args = ["--name", "AB2-Controle", *args]
    raise SystemExit(main(args))
