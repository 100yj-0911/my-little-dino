import unittest

from growth import Growth


class GrowthTest(unittest.TestCase):
    def test_egg_is_ready_after_12000_ticks(self):
        growth = Growth()
        for _ in range(11999):
            growth.update(well_cared=False)
        self.assertFalse(growth.is_ready())
        growth.update(well_cared=False)
        self.assertTrue(growth.is_ready())

    def test_baby_grows_only_when_well_cared(self):
        growth = Growth("baby", 100)
        growth.update(well_cared=False)
        self.assertEqual(growth.ticks, 100)
        growth.update(well_cared=True)
        self.assertEqual(growth.ticks, 101)

    def test_advance_goes_through_all_stages(self):
        growth = Growth("egg", 12000)
        stages = []
        for _ in range(3):
            growth.advance()
            stages.append(growth.stage)
            self.assertEqual(growth.ticks, 0)
        self.assertEqual(stages, ["baby", "child", "adult"])

    def test_adult_is_never_ready(self):
        growth = Growth("adult")
        for _ in range(10):
            growth.update(well_cared=True)
        self.assertFalse(growth.is_ready())
        self.assertEqual(growth.percent(), 100)

    def test_warming_works_once_a_minute(self):
        growth = Growth()
        for _ in range(5):
            growth.warm()
        self.assertEqual(growth.ticks, 600)
        for _ in range(1200):
            growth.update(well_cared=False)
        self.assertEqual(growth.ticks, 1800)
        growth.warm()
        self.assertEqual(growth.ticks, 2400)

    def test_warming_only_helps_eggs(self):
        growth = Growth("baby")
        growth.warm()
        self.assertEqual(growth.ticks, 0)

    def test_percent(self):
        self.assertEqual(Growth("egg", 6000).percent(), 50)
        self.assertEqual(Growth("egg", 99999).percent(), 100)


if __name__ == "__main__":
    unittest.main()
