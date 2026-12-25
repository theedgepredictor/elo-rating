# ELO Rating

[![ELO-Rating Data trigger](https://github.com/theedgepredictor/elo-rating/actions/workflows/elo_data_trigger.yaml/badge.svg)](https://github.com/theedgepredictor/elo-rating/actions/workflows/elo_data_trigger.yaml)   [![Build and Deploy React App to Pages](https://github.com/theedgepredictor/elo-rating/actions/workflows/pages_build_and_deploy.yaml/badge.svg)](https://github.com/theedgepredictor/elo-rating/actions/workflows/pages_build_and_deploy.yaml)

## ETL process for Generating Elo Ratings from the ESPN API

This service will:
1. Extract data from the ESPN API
2. Handle attribute selection from the sport event payloads
3. Apply ELO calculations to each event
4. Store ELO for each sport and handle upsert logic as needed
5. Generate updated reports on each elo system for:
    1. Upcoming Event Ratings: unplayed events up to 2, 7 or 14 days ahead, depending on the sport
    6. Previous Event Ratings: finished events from the last 2, 7 or 14 days, with results
    2. Rest of Season Event Ratings: ELO ratings for all unfinished events (the favorite is assumed to win narrowly, and ratings carry forward)
    3. System Evaluation: Performance metrics overall and for the current and previous two seasons. For ranges of more than five seasons, the first two are excluded.
        1. Accuracy, Precision, Recall, F1, AUC, Brier Score, Log Loss, System Score (mean of 25 - 100 * (home win probability - home win))
        2. Point spread errors: MSE, MAE, MAPE, R2
        3. Number of records: Number of games making up the evaluation report
        4. Avg Number of Games Played: The average number of games played for a team across the evaluation slice
        5. Avg Points per Game: The average number of points scored for a team across the evaluation slice
        6. Home Win Percentage: Mean of the seasonal home win percentages, excluding neutral-site games
    4. System Settings: Current System Hyperparameters and info about number of teams and number of seasons
    5. Team Ratings: Current ELO Ratings and Rankings for the system


```mermaid
flowchart TB
    subgraph A[Event Collection];
        direction TB;
        A2[Scoreboard API]-->A3[events_runner.py]
        A3[events_runner.py]-->A4[Attribute Selection];
        A4[Attribute Selection]-->A5[data/events/SPORT/SEASON.parquet];
    end;
    subgraph B[Apply Elo];
        direction TB;
        B3[data/events/SPORT/SEASON.parquet]-->B4[elo_runner.py];
        B4[elo_runner.py]-->B5[data/elo/SPORT/SEASON.parquet];
    end;
        subgraph C[Generate Reports];
        direction LR;
        C3[data/elo/SPORT/SEASON.parquet]-->C5[report_runner.py];
        C5[report_runner.py]-->C6[data/reports/SPORT/upcoming_event_ratings.json];
        C5[report_runner.py]-->C7[data/reports/SPORT/restofseason_event_ratings.json];
        C5[report_runner.py]-->C8[data/reports/SPORT/system_evaluation.json];
        C5[report_runner.py]-->C9[data/reports/SPORT/system_settings.json];
        C5[report_runner.py]-->C10[data/reports/SPORT/team_ratings.json];
        C5[report_runner.py]-->C11[data/reports/SPORT/previous_event_ratings.json];
    end;
A-->B;
B-->C;
```

## Github Pages
[Site Link](https://theedgepredictor.github.io/elo-rating)

The React app in `docs/` shows upcoming events, past events, team ratings and evaluations. It reads `data/reports/` directly from the `main` branch on GitHub. It is built and deployed on every push to `main`.

## Data
Source: ESPN's public `site.api.espn.com` and `sports.core.api.espn.com` endpoints (no key). Only regular-season and postseason games are kept; college baseball, basketball and football are limited to Division I.

| Path | Contents |
|---|---|
| `data/events/SPORT/SEASON.parquet` | one row per game |
| `data/elo/SPORT/SEASON.parquet` | the same games with ratings and probabilities |
| `data/reports/SPORT/*.json` | the reports above |

`SPORT` is the ESPN path, such as `football/nfl`.

| Sport | Seasons on disk |
|---|---|
| NFL, College Football | 2002-2026 |
| MLB | 2000-2026 |
| NBA | 2000-2027 |
| NHL | 2000-2004, 2006-2027 |
| Mens College Basketball | 2002-2027 |
| College Baseball | 2015-2027 |
| Mens College Hockey | 2005-2027 |
| Mens College Lacrosse | 2008-2027 |
| PLL | 2022-2026 (events), 2022-2023 and 2025-2027 (Elo) |

Key columns:
- Both: `id`, `str_event_id`, `season`, `date`, `datetime`, `is_postseason`, `tournament_id`, `is_finished`, `neutral_site`, `home_team_id`, `away_team_id`, `home_team_name`, `away_team_name`, `home_team_score`, `away_team_score`
- Elo only: `home_elo_pre`, `away_elo_pre`, `home_elo_prob`, `away_elo_prob`, `home_elo_post`, `away_elo_post`
- Event reports add `elo_diff` (includes home advantage) and `elo_spread` (away minus home points; negative favors the home team). Previous events also add `result` and `point_dif`.
- In `team_ratings.json`, `id` is the id of the team's latest game, not a team id.

For unfinished games the post ratings are simulated, not results.

## Model
Each sport has its own K factor and home advantage in `src/consts.py`. Rating changes are scaled by margin of victory, ratings revert one third of the way to 1505 between seasons, and the NFL starts from preloaded ratings.

## Running
Python 3.12:

```bash
pip install -r requirements.txt
python events_runner.py   # fetch games
python elo_runner.py      # rate them
python report_runner.py   # write reports
python -m unittest        # tests
```

No environment variables are needed.

Web app (Node 18):

```bash
cd docs
npm i
npm start
```

### Schedules
- `elo_data_trigger.yaml`: daily at 09:00 UTC (or manually) runs the three scripts and commits the data. `report_runner.py` stops the job before it commits if a report fails or results are stale. For each sport, it checks only the latest game time more than 4 days ago. At least one game at that time must be finished. Across all sports, there must also be a result within the last 4 days.
- `pages_build_and_deploy.yaml`: on push to `main` (or manually) builds `docs/` and deploys to GitHub Pages.

## Active Sports
- Baseball
  - MLB
  - College Baseball
- Basketball
  - NBA
  - Mens College Basketball
- Football
  - NFL
  - College Football
- Hockey
  - NHL
  - Mens College Hockey
- Lacrosse
  - PLL
  - Mens College Lacrosse

## Resources
- [ELO Rating](https://en.wikipedia.org/wiki/Elo_rating_system)
- [538 Elo](https://github.com/fivethirtyeight/nfl-elo-game/tree/master)
- [ESPN Api Hidden Docs](https://gist.github.com/nntrn/ee26cb2a0716de0947a0a4e9a157bc1c)
- [Github Actions Trigger Python Script](https://canovasjm.netlify.app/2020/11/29/github-actions-run-a-python-script-on-schedule-and-commit-changes/)
- [Github Actions Setup Python](https://github.com/actions/setup-python/tree/main)
- [Github Actions Pricing](https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions)

## Future
- ESPN ORM: Map all endpoints to pydantic classes for validation and structure
- Add Soccer Leagues
- Add overtime column to datasets to give partial wins for hockey and soccer
- Advanced ELO systems: The current system uses a basic static k value, more advanced systems improve upon that by implementing a dynamic k value and a dynamic home_field_advantage factor
- Dockerized runner 