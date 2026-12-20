import unittest

from foxyan.utils.achievements import ACHIEVEMENTS, BY_KEY


class AchievementRulesTests(unittest.TestCase):
    def test_achievement_registry_is_unique_and_rewarded(self):
        self.assertGreaterEqual(len(ACHIEVEMENTS), 10)
        self.assertEqual(len(BY_KEY), len(ACHIEVEMENTS))
        self.assertTrue(all(a.target > 0 and a.reward > 0 and a.action for a in ACHIEVEMENTS))

    def test_keys_resolve_to_the_same_achievement(self):
        for item in ACHIEVEMENTS:
            with self.subTest(key=item.key):
                self.assertIs(BY_KEY[item.key], item)


if __name__ == "__main__":
    unittest.main()
