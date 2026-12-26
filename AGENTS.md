# AGENTS.md

Elo ratings for ten sports from ESPN data, published as JSON reports and a React site.

## Where things live
- `events_runner.py`, `elo_runner.py`, `report_runner.py`: the pipeline, run in that order
- `src/`: ESPN access, Elo maths (`elo.py`), per-sport settings (`consts.py`), helpers (`utils.py`)
- `data/`: generated pipeline output
- `docs/`: the React web app (not documentation)
- `tests/`: unit tests
- `notebooks/`: exploration
- `.github/workflows/`: daily data job and Pages deploy

## Run and test
Python 3.12, from the repo root:

    pip install -r requirements.txt
    python events_runner.py
    python elo_runner.py
    python report_runner.py
    python -m unittest

Web app (Node 18): `cd docs`, `npm i`, then `npm start` or `npm run build`.

## Data rules
- `data/events/` is written by `events_runner.py`, `data/elo/` by `elo_runner.py`, `data/reports/` by `report_runner.py`. Do not hand edit them; the daily job rewrites and commits them.
- Only `events_runner.py` calls the live ESPN API. The other runners read saved data from `data/`.
- Stored game order matters: ratings depend on the order of games that start at the same time (see `merge_events`).
- `report_runner.py` exits non-zero on stale or failed data, which stops the daily job before it commits.
- The web app reads `data/reports/` from the `main` branch on GitHub, so changing a file name or field breaks the site.

## Conventions
- A sport is an `ESPNSportTypes` member; its value (`football/nfl`) is also its folder path under `data/`.
- Per-sport settings live in `src/consts.py`. Soccer EPL is defined there but skipped by the runners.
- The events and Elo runners catch errors per sport and carry on.
- Deliberate limits are marked with a `shortcut:` comment.

## Domain docs
Single-context. Read GLOSSARY.md before naming things and use its words; read docs/adr/ if present.
