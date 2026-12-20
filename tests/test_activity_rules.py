import unittest

from foxyan.utils.activity_rules import combat_damage, farm_yield, home_upgrade_cost, mine_reward, rest_energy, training_cost


class ActivityRulesTests(unittest.TestCase):
    def test_mining_rewards_cover_each_band(self):
        self.assertEqual(mine_reward(1), ("stone", "камень", "🪨", 1))
        self.assertEqual(mine_reward(8)[3], 2)
        self.assertEqual(mine_reward(15)[3], 3)
        self.assertEqual(mine_reward(20), ("relic", "обломок реликвии", "🔮", 2))
        with self.assertRaises(ValueError):
            mine_reward(21)

    def test_farming_yield_scales_with_roll(self):
        self.assertEqual(farm_yield(1), 2)
        self.assertEqual(farm_yield(12), 3)
        self.assertEqual(farm_yield(19), 4)
        with self.assertRaises(ValueError):
            farm_yield(0)

    def test_training_cost_increases_and_has_a_cap(self):
        self.assertEqual(training_cost(0), 25)
        self.assertEqual(training_cost(2), 75)
        with self.assertRaises(ValueError):
            training_cost(20)

    def test_defense_reduces_monster_damage(self):
        self.assertEqual(combat_damage(3, 0), 3)
        self.assertEqual(combat_damage(3, 2), 1)
        self.assertEqual(combat_damage(3, 5), 0)
        with self.assertRaises(ValueError):
            combat_damage(-1, 0)

    def test_home_upgrade_cost_scales_and_caps(self):
        self.assertEqual(home_upgrade_cost(1), 100)
        self.assertEqual(home_upgrade_cost(9), 900)
        with self.assertRaises(ValueError):
            home_upgrade_cost(10)

    def test_resting_is_capped_at_max_energy(self):
        self.assertEqual(rest_energy(20, 100), 45)
        self.assertEqual(rest_energy(90, 100), 100)


if __name__ == "__main__":
    unittest.main()
