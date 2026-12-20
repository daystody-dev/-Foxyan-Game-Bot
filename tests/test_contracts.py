import unittest

from foxyan.utils.contracts import all_contracts, daily_contracts


class DailyContractsTests(unittest.TestCase):
    def test_pool_has_380_unique_playable_contracts(self):
        pool = all_contracts()
        self.assertEqual(len(pool), 380)
        self.assertEqual(len({contract.code for contract in pool}), 380)
        self.assertTrue(all(contract.target in (1, 2, 3) and contract.reward > 0 for contract in pool))

    def test_daily_selection_is_stable_and_personal(self):
        today = daily_contracts(123, "2026-12-20")
        self.assertEqual(today, daily_contracts(123, "2026-12-20"))
        self.assertNotEqual(today, daily_contracts(456, "2026-12-20"))
        self.assertEqual(len(today), 3)

    def test_reject_invalid_daily_count(self):
        for count in (0, 381):
            with self.subTest(count=count), self.assertRaises(ValueError):
                daily_contracts(1, "2026-12-20", count)


if __name__ == "__main__":
    unittest.main()
