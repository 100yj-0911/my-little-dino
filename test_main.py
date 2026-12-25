import tkinter as tk
import unittest

from growth import STAGES, Growth
from main import (
    head_drop,
    is_drag,
    is_first_run,
    is_inside,
    load_all_sprites,
    start_position,
)
from pet import DURATIONS, Pet


class StartPositionTest(unittest.TestCase):
    def test_dino_stands_on_bottom_taskbar(self):
        self.assertEqual(start_position((0, 0, 1920, 1040), 144, 144), (888, 896))

    def test_dino_stays_inside_when_taskbar_is_on_left(self):
        self.assertEqual(start_position((60, 0, 1920, 1080), 144, 144), (918, 936))

    def test_dino_reaches_screen_bottom_when_taskbar_is_on_top(self):
        self.assertEqual(start_position((0, 40, 1920, 1080), 144, 144), (888, 936))


class IsDragTest(unittest.TestCase):
    def test_small_shake_is_a_click(self):
        self.assertFalse(is_drag(5, -5))

    def test_moving_more_than_five_pixels_is_a_drag(self):
        self.assertTrue(is_drag(6, 0))
        self.assertTrue(is_drag(0, -6))


class IsInsideTest(unittest.TestCase):
    def test_checks_whether_panel_was_clicked(self):
        panel = (2, 10, 142, 107)
        self.assertTrue(is_inside(70, 50, panel))
        self.assertFalse(is_inside(70, 150, panel))
        self.assertFalse(is_inside(70, 50, None))


class FirstRunTest(unittest.TestCase):
    def test_second_run_is_detected(self):
        # 진짜 이름을 쓰면 공룡이 켜져 있을 때 테스트가 실패한다.
        self.assertTrue(is_first_run("DinoPetTest"))
        self.assertFalse(is_first_run("DinoPetTest"))


class StageTest(unittest.TestCase):
    def setUp(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()

    def test_every_state_has_an_image_below_the_bubble(self):
        sprites = load_all_sprites()
        dino_states = (DURATIONS.keys() - {"egg", "hatch"}) | {"held", "fall", "jump"}
        states = {stage: dino_states for stage in STAGES}
        states["egg"] = {"egg", "held", "fall", "happy"}
        # 깨어나는 순간부터 아기다.
        states["baby"] = dino_states | {"hatch"}
        for stage in STAGES:
            for state in states[stage]:
                with self.subTest(stage=stage, state=state):
                    pet = Pet(0)
                    pet.growth = Growth(stage)
                    pet.state = state
                    pet.ticks_left = 1
                    sprite = sprites[pet.sprite_name(), 1, pet.sprite_scale()]
                    head_row = next(
                        y
                        for y in range(sprite.height())
                        if not all(
                            sprite.transparency_get(x, y)
                            for x in range(sprite.width())
                        )
                    )
                    # 발을 창 바닥에 맞추므로 작은 그림은 그만큼 아래에서 시작한다.
                    self.assertGreaterEqual(
                        144 - sprite.height() + head_row, head_drop(pet)
                    )


if __name__ == "__main__":
    unittest.main()
