import tkinter as tk
import unittest

from PIL import Image, ImageColor

from sprites import SCALE, TRANSPARENT, image_path, load_sprite

POSES = ("stand", "held", "walk_1", "walk_2", "walk_3", "walk_4", "sit")
BLINKING_NAMES = (*POSES, *(f"baby_{pose}" for pose in POSES))
SLEEP_NAMES = (
    "sleep",
    "sleep_in",
    *(f"sleep_bubble_{number}" for number in (1, 2, 3, 4)),
    "sleep_pop",
)
EGG_NAMES = tuple(
    f"egg_{crack}{tilt}" for crack in (1, 2, 3) for tilt in ("", "_left", "_right")
)
DINO_NAMES = (
    *BLINKING_NAMES,
    *(f"{name}_blink" for name in BLINKING_NAMES),
    *SLEEP_NAMES,
    *(f"baby_{name}" for name in SLEEP_NAMES),
    *(f"eat_{number}" for number in (1, 2, 3, 4)),
    *(f"baby_eat_{number}" for number in (1, 2, 3, 4)),
    *EGG_NAMES,
    "hatch_1",
    "hatch_2",
)
ALL_NAMES = (*DINO_NAMES, "heart", "meat", "meat_empty")
EYE_WHITE = ImageColor.getcolor("#f4f1e4", "RGBA")


def open_image(name):
    with Image.open(image_path(name)) as image:
        return image.convert("RGBA")


class SpriteImageTest(unittest.TestCase):
    def test_dino_image_is_24_by_24(self):
        for name in DINO_NAMES:
            with self.subTest(name=name):
                self.assertEqual(open_image(name).size, (24, 24))

    def test_heart_image_is_7_by_6(self):
        self.assertEqual(open_image("heart").size, (7, 6))

    def test_image_has_no_half_transparent_pixels(self):
        for name in ALL_NAMES:
            with self.subTest(name=name):
                alpha = open_image(name).getchannel("A")
                self.assertEqual(set(alpha.tobytes()), {0, 255})

    def test_transparent_color_is_not_used_by_dino(self):
        for name in ALL_NAMES:
            with self.subTest(name=name):
                colors = {color for _, color in open_image(name).getcolors()}
                self.assertNotIn(ImageColor.getcolor(TRANSPARENT, "RGBA"), colors)

    def test_blink_closes_eye_without_changing_shape(self):
        for name in BLINKING_NAMES:
            with self.subTest(name=name):
                opened = open_image(name)
                closed = open_image(f"{name}_blink")
                self.assertIn(EYE_WHITE, {color for _, color in opened.getcolors()})
                self.assertNotIn(EYE_WHITE, {color for _, color in closed.getcolors()})
                self.assertEqual(
                    opened.getchannel("A").tobytes(), closed.getchannel("A").tobytes()
                )


class LoadSpriteTest(unittest.TestCase):
    def setUp(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()

    def test_load_sprite_scales_image(self):
        sprite = load_sprite("stand")
        self.assertEqual((sprite.width(), sprite.height()), (144, 144))

    def test_child_image_is_smaller(self):
        sprite = load_sprite("stand", scale=5)
        self.assertEqual((sprite.width(), sprite.height()), (120, 120))

    def test_facing_left_mirrors_image(self):
        def color_at(sprite, column, row):
            center = SCALE // 2
            return sprite.get(column * SCALE + center, row * SCALE + center)

        right = load_sprite("stand")
        left = load_sprite("stand", facing_left=True)
        # 눈 흰자는 오른쪽을 볼 때 (9, 4), 왼쪽을 볼 때 (14, 4) 칸에 있다.
        eye = color_at(right, 9, 4)
        self.assertEqual(color_at(left, 14, 4), eye)
        self.assertNotEqual(color_at(left, 9, 4), eye)


if __name__ == "__main__":
    unittest.main()
