"""Tests for the Stage 2 episode-window sensitivity."""

import unittest

import numpy as np
import pandas as pd

from analysis.sens_pm3_episode import episode_background


def matlab_prctile(values, p):
    ordered = np.sort(values)
    ranks = 100 * (np.arange(1, len(ordered) + 1) - 0.5) / len(ordered)
    return np.interp(p, ranks, ordered)


class TestEpisodeSensitivity(unittest.TestCase):
    def test_matlab_p50_matches_median(self):
        for n in range(2, 7):
            for values in (np.arange(n)[::-1] ** 2, np.arange(n)[::-1] // 2):
                with self.subTest(n=n, values=values.tolist()):
                    self.assertAlmostEqual(matlab_prctile(values, 50), np.median(values), places=12)

    def test_background_is_shared_for_all_seven_dust_days(self):
        dates = pd.date_range("2020-01-01", periods=13, freq="D")
        daily = pd.DataFrame({
            "dust": [False] * 3 + [True] * 7 + [False] * 3,
            "episode": [1] * 3 + [2] * 7 + [3] * 3,
            "sin": [6.0, np.nan, 10.0] + [np.nan] * 10,
        }, index=dates)
        background = episode_background(daily)
        pd.testing.assert_index_equal(background.index, dates[3:10])
        np.testing.assert_array_equal(background.to_numpy(), np.full(7, 8.0))

    def test_episode_without_two_valid_days_has_no_background(self):
        dates = pd.date_range("2020-01-01", periods=8, freq="D")
        daily = pd.DataFrame({
            "dust": [False] * 4 + [True] + [False] * 3,
            "episode": [1] * 4 + [2] + [3] * 3,
            "sin": [100.0, np.nan, 8.0, np.nan, np.nan, np.nan, np.nan, np.nan],
        }, index=dates)
        background = episode_background(daily)
        pd.testing.assert_index_equal(background.index, dates[4:5])
        self.assertTrue(background.isna().all())
