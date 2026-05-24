from pathlib import Path
import unittest

from extract_data import compute_dashboard_data, find_input_csv, load_deliveries


class DashboardMetricsTest(unittest.TestCase):
    def test_dashboard_metrics_match_expected_values(self):
        csv_path = find_input_csv(Path(__file__).parent)
        deliveries = load_deliveries(csv_path)
        data = compute_dashboard_data(deliveries)

        self.assertEqual(
            data["toss"],
            {
                "won_toss_won_match": 161,
                "lost_toss_won_match": 137,
                "total_matches": 298,
                "win_rate_toss_winner": 54.0,
                "win_rate_toss_loser": 46.0,
            },
        )
        self.assertAlmostEqual(data["phases"]["true"]["Middle"], 73.70)
        self.assertAlmostEqual(data["phases"]["false"]["Middle"], 65.95)
        self.assertEqual(data["batters"]["V Kohli"], 2780)
        self.assertEqual(data["batters"]["DA Warner"], 2743)
        self.assertEqual(data["bowlers"]["B Kumar"], 89)
        self.assertEqual(data["bowlers"]["YS Chahal"], 88)
        self.assertAlmostEqual(data["dismissals"]["caught"], 62.7)
        self.assertAlmostEqual(data["dismissals"]["bowled"], 16.3)
        self.assertEqual(data["season_trend"]["2018"], 19901)
        self.assertEqual(data["venues"]["Eden Gardens"], 37)
        self.assertEqual(data["team_wins"]["Mumbai Indians"], 44)
        self.assertAlmostEqual(data["over_scoring"]["19"], 1.81)


if __name__ == "__main__":
    unittest.main()
