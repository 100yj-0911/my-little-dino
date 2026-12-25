import unittest

from needs import Needs


def update_times(needs, count):
    for _ in range(count):
        needs.update()


class NeedsTest(unittest.TestCase):
    def test_fullness_drops_every_800_ticks(self):
        needs = Needs()
        update_times(needs, 799)
        self.assertEqual(needs.fullness, 80)
        needs.update()
        self.assertEqual(needs.fullness, 79)

    def test_mood_drops_every_900_ticks(self):
        needs = Needs()
        update_times(needs, 899)
        self.assertEqual(needs.mood, 80)
        needs.update()
        self.assertEqual(needs.mood, 79)

    def test_needs_never_go_below_zero(self):
        needs = Needs(0, 0)
        update_times(needs, 3600)
        self.assertEqual((needs.fullness, needs.mood), (0, 0))

    def test_needs_never_go_above_100(self):
        needs = Needs(90, 98)
        needs.eat_meat()
        needs.cheer_up()
        self.assertEqual((needs.fullness, needs.mood), (100, 100))

    def test_meat_fills_20(self):
        needs = Needs(50, 50)
        needs.eat_meat()
        self.assertEqual(needs.fullness, 70)

    def test_petting_helps_once_in_five_minutes(self):
        needs = Needs(50, 50)
        for _ in range(3):
            needs.cheer_up()
        self.assertEqual(needs.mood, 70)
        update_times(needs, 5999)
        needs.cheer_up()
        self.assertEqual(needs.mood, 64)
        needs.update()
        needs.cheer_up()
        self.assertEqual(needs.mood, 84)

    def test_full_above_80(self):
        self.assertFalse(Needs(80, 0).is_full())
        self.assertTrue(Needs(81, 0).is_full())

    def test_hungry_and_bored_below_30(self):
        enough = Needs(30, 30)
        self.assertEqual((enough.is_hungry(), enough.is_bored()), (False, False))
        lacking = Needs(29, 29)
        self.assertEqual((lacking.is_hungry(), lacking.is_bored()), (True, True))

    def test_is_well_when_both_are_50_or_more(self):
        self.assertTrue(Needs(50, 50).is_well())
        self.assertFalse(Needs(49, 80).is_well())
        self.assertFalse(Needs(80, 49).is_well())


if __name__ == "__main__":
    unittest.main()
