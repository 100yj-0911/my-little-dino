import unittest

from quests import QUESTS, Quests


def make_quests(current=None, count=0, wait=0, last=None):
    quests = Quests()
    quests.current = current
    quests.count = count
    quests.wait = wait
    quests.last = last
    return quests


class QuestsTest(unittest.TestCase):
    def test_first_quest_comes_after_1200_ticks(self):
        quests = Quests()
        for _ in range(1199):
            self.assertFalse(quests.update("baby"))
        self.assertIsNone(quests.current)
        self.assertTrue(quests.update("baby"))
        self.assertIn(quests.current, QUESTS)
        self.assertFalse(quests.update("baby"))

    def test_time_does_not_pass_for_eggs(self):
        quests = Quests()
        for _ in range(2000):
            quests.update("egg")
        self.assertEqual((quests.current, quests.wait), (None, 1200))

    def test_baby_gets_only_easy_quests(self):
        for stage, expected in (
            ("baby", {"pet", "carry", "drop"}),
            ("child", set(QUESTS)),
            ("adult", set(QUESTS)),
        ):
            with self.subTest(stage=stage):
                found = set()
                for _ in range(200):
                    quests = make_quests(wait=1)
                    quests.update(stage)
                    found.add(quests.current)
                self.assertEqual(found, expected)

    def test_same_quest_does_not_repeat(self):
        for _ in range(200):
            quests = make_quests(wait=1, last="pet")
            quests.update("baby")
            self.assertNotEqual(quests.current, "pet")

    def test_counts_only_current_quest(self):
        quests = make_quests("pet")
        quests.record("drop")
        self.assertEqual(quests.count, 0)
        quests.record("pet")
        self.assertEqual(quests.count, 1)

    def test_success_gives_meat_and_waits(self):
        quests = make_quests("pet")
        self.assertEqual([quests.record("pet") for _ in range(5)], [0, 0, 0, 0, 1])
        self.assertEqual((quests.current, quests.last), (None, "pet"))
        self.assertEqual((quests.count, quests.wait), (0, 12000))
        self.assertEqual(quests.record("pet"), 0)

    def test_text(self):
        self.assertEqual(make_quests("pet", count=3).text(), "쓰다듬기\n3/5")
        for wait, minutes in ((12000, 10), (1201, 2), (1, 1)):
            with self.subTest(wait=wait):
                self.assertEqual(
                    make_quests(wait=wait).text(), f"다음 퀘스트까지\n{minutes}분"
                )


if __name__ == "__main__":
    unittest.main()
