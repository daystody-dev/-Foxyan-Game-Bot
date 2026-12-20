import unittest

from foxyan.utils.gameplay_rules import FOOD_EFFECTS, RECIPES, care_clean, care_play, daily_reward, fishing_catch


class GameplayRulesTests(unittest.TestCase):
    def test_daily_streak_rewards_grow_then_cap(self):
        self.assertEqual(daily_reward(1), 30)
        self.assertEqual(daily_reward(10), 75)
        self.assertEqual(daily_reward(100), 150)
        with self.assertRaises(ValueError):
            daily_reward(0)

    def test_play_costs_energy_and_improves_mood(self):
        self.assertEqual(care_play(50, 30), (65, 20))
        self.assertEqual(care_play(95, 30), (100, 20))
        self.assertIsNone(care_play(50, 9))
        self.assertIsNone(care_play(100, 90))

    def test_cleaning_is_capped(self):
        self.assertEqual(care_clean(50), 70)
        self.assertEqual(care_clean(95), 100)
        self.assertIsNone(care_clean(100))

    def test_fishing_reward_is_bounded(self):
        outcomes = [fishing_catch(roll) for roll in range(16)]
        self.assertTrue(all(1 <= fish <= 3 and 5 <= coins <= 20 for fish, coins in outcomes))
        with self.assertRaises(ValueError):
            fishing_catch(16)

    def test_consumables_have_distinct_capped_stat_effects(self):
        self.assertEqual(len(FOOD_EFFECTS), 4)
        self.assertEqual(FOOD_EFFECTS["soup"], (40, 10, 10))
        self.assertNotEqual(FOOD_EFFECTS["tea"], FOOD_EFFECTS["apple"])

    def test_six_recipes_have_positive_requirements(self):
        self.assertEqual(len(RECIPES), 6)
        self.assertTrue(all(recipe.ingredients and all(amount > 0 for amount in recipe.ingredients.values()) for recipe in RECIPES.values()))


if __name__ == "__main__":
    unittest.main()
