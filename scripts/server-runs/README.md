# Course-server experiments

Windows, Python 3.10+, the course server archive and an interactive desktop session are required. Keep port 5555 free.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/server-runs/run_series.ps1 `
    -Archive C:/path/to/Softwares.zip -LogDir .local/server-logs -WorkDir .local/server-runs
```

This historical comparison runs the existing `alphabeta` agent against MCTS, OEP and baseline on both supplied maps, with both connection orders. Defaults: 40 and 200 plies, 24 games. It does not select the final hybrid.

| Option | Default / role |
|---|---|
| `-Maps` | `thetrap.xml`, `testmap2.xml` |
| `-MaxPlays` | `40, 200`; use `-MaxPlays 40` for a short series |
| `-LogDir` | Bot logs; choose a path without spaces |
| `-WorkDir` | Commands, timing, UI captures and completed-run records |

- Setup selects the map, sets `MaxGameDuration=00:10:00` and matches the server and bot ply caps.
- Completed `_run.json` records are skipped on restart. Resume with the same paths.
- The first connection receives vampires and starts. The second bot connects after the first.
- Read the winner and final populations from the server UI; do not infer a missing verdict.

```powershell
python -I scripts/server-runs/analyze.py .local/server-logs .local/server-runs .local/server-runs/analysis.json
python -I scripts/server-runs/make_table.py .local/server-runs/analysis.json
```

| Tool | Output |
|---|---|
| `analyze.py` | Results, times, >1.8 s alerts, faults, fallbacks and errors |
| `make_table.py` | Results and timing tables |
| `compare.py` | Comparison of two analysis JSON files |
| `oscillation.py` | Repeated two-position movement sequences |
| `replay.py` | Ply-by-ply reconstruction from a map and two logs |

Replays choose battle outcomes compatible with later moves; they do not recover unlogged random outcomes exactly. `fallback=False` is a status message, not a fault.
