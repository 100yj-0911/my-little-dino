import tkinter as tk
import unittest

from growth import Growth
from main import TOP_SPACE
from needs import Needs
from panel import (
    GROWTH_COLOR,
    PAUSED_COLOR,
    draw_status_panel,
    draw_text_panel,
    load_meat_images,
    status_bars,
)
from pet import Pet
from quests import QUESTS


def make_pet(growth, needs=None):
    pet = Pet(0)
    pet.growth = growth
    pet.needs = needs or Needs(80, 70)
    return pet


class StatusBarsTest(unittest.TestCase):
    def test_egg_shows_only_growth(self):
        bars = status_bars(make_pet(Growth("egg", 4800)))
        self.assertEqual(bars, [("알", 40, GROWTH_COLOR)])

    def test_dino_shows_growth_and_needs(self):
        bars = status_bars(make_pet(Growth("baby", 57600)))
        self.assertEqual(
            [(label, percent) for label, percent, _ in bars],
            [("아기", 40), ("배부름", 80), ("기분", 70)],
        )

    def test_growth_bar_is_gray_when_paused(self):
        paused = status_bars(make_pet(Growth("baby", 57600), Needs(49, 80)))
        self.assertEqual(paused[0], ("아기", 40, PAUSED_COLOR))
        adult = status_bars(make_pet(Growth("adult"), Needs(49, 80)))
        self.assertEqual(adult[0], ("어른", 100, GROWTH_COLOR))


class DrawPanelTest(unittest.TestCase):
    def setUp(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        self.canvas = tk.Canvas(root)

    def test_status_fits_above_adult_head(self):
        bars = status_bars(make_pet(Growth("adult")))
        draw_status_panel(self.canvas, bars, 5, load_meat_images(), 72, TOP_SPACE)
        self.assert_panel_fits()

    def test_fills_as_many_meat_icons_as_meat(self):
        bars = status_bars(make_pet(Growth("adult")))
        full, empty = images = load_meat_images()
        draw_status_panel(self.canvas, bars, 2, images, 72, TOP_SPACE)
        shown = [
            self.canvas.itemcget(item, "image")
            for item in self.canvas.find_withtag("panel")
            if self.canvas.type(item) == "image"
        ]
        self.assertEqual(shown, [str(full)] * 2 + [str(empty)] * 3)

    def test_quest_texts_fit_above_adult_head(self):
        texts = [f"{quest.text}\n0/{quest.goal}" for quest in QUESTS.values()]
        for text in (*texts, "다음 퀘스트까지\n10분", "퀘스트 완료!\n고기 칸이 가득!"):
            with self.subTest(text=text):
                self.canvas.delete("panel")
                draw_text_panel(self.canvas, text, 72, TOP_SPACE)
                self.assert_panel_fits()

    def assert_panel_fits(self):
        left, top, right, bottom = self.canvas.bbox("panel")
        self.assertGreaterEqual(left, 0)
        self.assertLessEqual(right, 144)
        self.assertGreaterEqual(top, 0)
        self.assertLessEqual(bottom, TOP_SPACE)


if __name__ == "__main__":
    unittest.main()
