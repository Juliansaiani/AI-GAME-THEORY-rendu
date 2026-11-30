# Validation

## Delivered bot

```powershell
python tournament_bot.py SERVER_IP SERVER_PORT
python -B scripts/check_tournament_bundle.py deliverables/bot.zip
python -B -m unittest discover -s tests -t . -v
```

- Our [bot.zip](../deliverables/bot.zip) contains 52 Python source files and two supporting files. SHA-256: `0d2fcf9b0722ce02c0539123021fd4732b3e1a7aa55eae33aaba8e381257d77b`.
- We ran all 503 tests successfully on the reorganized source tree.
- We checked the ZIP's source hashes, launch from another directory, both species, `END`/restart and `BYE` on a mock TCP server. The two decisions took 1.501 s and 1.503 s.
- We rebuilt this ZIP after moving the AB2 scripts; previous local-server games used the earlier bundle. The rebuilt ZIP has been checked with a mock TCP server and still needs a test on the tournament server.
- Integration tests use the delivered ZIP as their reference.

## Experiment inputs

- We provide weights in `models/` and datasets in `data/`. Their hashes and original locations are in [INDEX.json](../results/INDEX.json).
- Input checks, the six-agent preflight and three two-ply games with real models passed without faults or timeouts. These short games test functionality.
- We checked nine cluster scripts for syntax errors without submitting training jobs.
- PyTorch is used only for offline training experiments. The delivered bot uses Python's standard library.

## Remaining checks and known limits

- We still need to test response times and server compatibility on the tournament machine. Our local search budget is 1.5 s within a 2 s server allowance.
- Most experiments used 200 plies and `server-v3.2.1`. The written rules and supplied server model differ in one stronger-defender case.
- The historical server-series launcher skips an existing `_run.json`, including a failed attempt. A failed record must be moved aside before retrying that game.
