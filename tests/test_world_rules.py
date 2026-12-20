import unittest
from datetime import date

from foxyan.utils.world_rules import WEATHERS, weather_bonus, weather_index


class WorldRulesTests(unittest.TestCase):
    def test_weather_is_stable_for_a_day_and_in_range(self):
        day = date(2026, 12, 20)
        self.assertEqual(weather_index(day), weather_index(day))
        self.assertIn(weather_index(day), range(len(WEATHERS)))

    def test_only_favored_biome_gets_bonus(self):
        day = date(2026, 12, 20)
        favored = (2, 1, 9, 8)[weather_index(day)]
        self.assertEqual(weather_bonus(day, favored, 1, 5), (2, 8))
        self.assertEqual(weather_bonus(day, (favored + 1) % 10, 1, 5), (1, 5))


if __name__ == "__main__":
    unittest.main()
