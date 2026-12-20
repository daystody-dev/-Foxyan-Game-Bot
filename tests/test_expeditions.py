import unittest

from foxyan.utils.expeditions import BIOMES, all_encounters, biome_encounters


class ExpeditionTests(unittest.TestCase):
    def test_has_200_unique_encounters_across_ten_biomes(self):
        encounters = all_encounters()
        self.assertEqual(len(encounters), 200)
        self.assertEqual(len({encounter.code for encounter in encounters}), 200)
        self.assertEqual(len(BIOMES), 10)
        self.assertTrue(all(1 <= encounter.amount <= 3 for encounter in encounters))
        self.assertTrue(all(5 <= encounter.coins <= 30 for encounter in encounters))

    def test_each_biome_has_twenty_encounters(self):
        for index in range(len(BIOMES)):
            with self.subTest(biome=index):
                self.assertEqual(len(biome_encounters(index)), 20)

    def test_invalid_biome_is_rejected(self):
        for index in (-1, len(BIOMES)):
            with self.subTest(biome=index), self.assertRaises(ValueError):
                biome_encounters(index)


if __name__ == "__main__":
    unittest.main()
