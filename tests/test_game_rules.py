import unittest

from foxyan.utils.game_rules import dice_payout, parse_bet


class DiceRulesTests(unittest.TestCase):
    def test_parse_valid_bet(self):
        self.assertEqual(parse_bet("/dice 6 25"), (6, 25))
        self.assertEqual(parse_bet("кубик 1 1"), (1, 1))

    def test_reject_invalid_bets(self):
        for text in (None, "", "/dice", "/dice 0 10", "/dice 7 10", "/dice 3 0", "/dice 3 -1", "/dice x 4", "/dice 3 4 extra"):
            with self.subTest(text=text):
                self.assertIsNone(parse_bet(text))

    def test_payout_includes_stake_return(self):
        self.assertEqual(dice_payout(1, 100), 120)
        self.assertEqual(dice_payout(6, 100), 220)

    def test_payout_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            dice_payout(0, 1)
        with self.assertRaises(ValueError):
            dice_payout(1, 0)


if __name__ == "__main__":
    unittest.main()
