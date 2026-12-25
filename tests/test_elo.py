import unittest

import pandas as pd

from src.elo import EloRunner
from src.utils import merge_events, stale_since


def games(*scores):
    return pd.DataFrame([{
        'str_event_id': str(i), 'season': 2026, 'date': f'2026-01-0{i + 1}', 'neutral_site': 1,
        'home_team_name': 1, 'home_team_score': home, 'away_team_name': 2, 'away_team_score': away,
    } for i, (home, away) in enumerate(scores)])


class RatingUpdate(unittest.TestCase):
    def test_winner_gains_what_loser_loses_and_carries_it_forward(self):
        out = EloRunner(games((10, 3), (None, None)), k=20, mean_elo=1500, home_field_advantage=0).run_to_date()
        first, second = out.iloc[0], out.iloc[1]
        # even teams: 0.5 expected, margin multiplier ln(7 + 1), so shift = 20 * ln(8) * 0.5
        self.assertAlmostEqual(first.home_elo_post, 1520.794415, places=5)
        self.assertAlmostEqual(first.away_elo_post, 1479.205585, places=5)
        self.assertEqual(second.home_elo_pre, first.home_elo_post)


class Merge(unittest.TestCase):
    def test_refetched_game_keeps_its_place_and_replaces_its_renamed_row(self):
        row = lambda i, name: {'id': i, 'str_event_id': name, 'datetime': pd.Timestamp('2026-01-01')}
        stored = pd.DataFrame([row(1, 'old_name'), row(2, 'b')])
        out = merge_events(stored, pd.DataFrame([row(1, 'new_name')]), stored)
        self.assertEqual(list(out.str_event_id), ['new_name', 'b'])


class Staleness(unittest.TestCase):
    now = pd.Timestamp('2026-01-20')

    def frame(self, *rows):
        return pd.DataFrame(rows, columns=['datetime', 'is_finished'])

    def test_latest_due_game_without_result_is_stale(self):
        df = self.frame(('2026-01-01', 1), ('2026-01-10', 0), ('2026-02-01', 0))
        self.assertEqual(stale_since(df, self.now), pd.Timestamp('2026-01-10'))

    def test_offseason_and_old_postponed_game_are_not_stale(self):
        df = self.frame(('2025-12-01', 0), ('2026-01-01', 1), ('2026-02-01', 0))
        self.assertIsNone(stale_since(df, self.now))


if __name__ == '__main__':
    unittest.main()
