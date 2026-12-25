import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from growth import Growth
from needs import Needs
from pet import Pet
from save import load_pet, save_pet

SAVED = {
    "needs": {"fullness": 72, "mood": 55, "ticks": 300, "petting_wait": 4200},
    "growth": {"stage": "baby", "ticks": 57600, "warm_wait": 0},
    "meat": 2,
    "quests": {"current": "pet", "count": 3, "wait": 0, "last": "drop"},
}


def values_of(pet):
    return {
        "needs": vars(pet.needs),
        "growth": vars(pet.growth),
        "meat": pet.meat,
        "quests": vars(pet.quests),
    }


def changed(section, **values):
    """SAVED에서 한 부분만 바꾼 저장 파일의 내용."""
    return json.dumps(SAVED | {section: SAVED[section] | values})


class SaveTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "DinoPet" / "save.json"
        self.broken_path = self.path.with_name("save_broken_1.json")

    def load(self, text=None):
        if text is not None:
            self.path.parent.mkdir(exist_ok=True)
            self.path.write_text(text, encoding="utf-8")
        pet = Pet(100)
        load_pet(pet, self.path)
        return pet

    def test_everything_comes_back(self):
        pet = self.load(json.dumps(SAVED))
        self.assertEqual(values_of(pet), SAVED)
        save_pet(pet, self.path)
        self.assertEqual(values_of(self.load()), SAVED)

    def test_new_egg_without_file(self):
        self.assertEqual(values_of(self.load()), values_of(Pet(100)))
        self.assertFalse(self.broken_path.exists())

    def test_broken_file_starts_new_egg_and_is_kept(self):
        without_quests = {name: SAVED[name] for name in ("needs", "growth", "meat")}
        for text in (
            "",
            '{"needs": ',
            "[]",
            "{}",
            changed("needs", fullness=None),
            changed("needs", fullness=float("inf")),
            changed("growth", stage="dragon"),
            changed("quests", current="fly"),
            changed("quests", last="fly"),
            json.dumps(without_quests),
        ):
            with self.subTest(text=text):
                pet = self.load(text)
                self.assertEqual(values_of(pet), values_of(Pet(100)))
                self.assertEqual(pet.state, "egg")
                self.assertEqual(self.broken_path.read_text(encoding="utf-8"), text)
                self.assertFalse(self.path.exists())
                self.broken_path.unlink()

    def test_every_broken_file_is_kept(self):
        self.load("첫 번째")
        self.load("두 번째")
        self.assertEqual(self.broken_path.read_text(encoding="utf-8"), "첫 번째")
        second = self.path.with_name("save_broken_2.json")
        self.assertEqual(second.read_text(encoding="utf-8"), "두 번째")

    def test_locked_file_is_an_error_instead_of_a_new_egg(self):
        with mock.patch.object(Path, "read_text", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.load(json.dumps(SAVED))
        self.assertEqual(values_of(self.load()), SAVED)

    def test_old_save_survives_interrupted_write(self):
        self.load(json.dumps(SAVED))
        with mock.patch.object(Path, "replace", side_effect=PermissionError):
            save_pet(Pet(100), self.path)
        self.assertEqual(values_of(self.load()), SAVED)

    def test_file_that_is_not_text_is_broken_too(self):
        self.path.parent.mkdir()
        self.path.write_bytes(b"\xff\xfe\x00\x81")
        self.assertEqual(values_of(self.load()), values_of(Pet(100)))
        self.assertTrue(self.broken_path.exists())

    def test_numbers_are_kept_in_range(self):
        pet = self.load(
            json.dumps(
                {
                    "needs": {
                        "fullness": 999,
                        "mood": -5,
                        "ticks": 0,
                        "petting_wait": 99999,
                    },
                    "growth": {"stage": "baby", "ticks": 9999999, "warm_wait": 99999},
                    "meat": 50,
                    "quests": {"current": "pet", "count": 99, "wait": -1, "last": None},
                }
            )
        )
        self.assertEqual((pet.needs.fullness, pet.needs.mood, pet.meat), (100, 0, 5))
        self.assertEqual(pet.needs.petting_wait, 6000)
        self.assertEqual((pet.growth.ticks, pet.growth.warm_wait), (144000, 1200))
        self.assertEqual((pet.quests.count, pet.quests.wait), (4, 0))

    def test_loaded_dino_keeps_moving(self):
        for stage in ("egg", "baby", "child", "adult"):
            with self.subTest(stage=stage):
                saved = Pet(100)
                saved.growth = Growth(stage)
                saved.needs = Needs(60, 60)
                save_pet(saved, self.path)
                pet = self.load()
                self.assertEqual(pet.state, "egg" if stage == "egg" else "sit")
                for _ in range(2000):
                    pet.update(0, 1000)
                    pet.sprite_name()
                self.assertEqual(pet.growth.stage, stage)

    def test_new_save_replaces_old_one(self):
        pet = Pet(100)
        for meat in (1, 3):
            pet.meat = meat
            save_pet(pet, self.path)
        self.assertEqual(self.load().meat, 3)
        self.assertEqual(
            [file.name for file in self.path.parent.iterdir()], ["save.json"]
        )

    def test_failed_save_does_not_stop_the_app(self):
        self.path.parent.write_text("폴더 자리를 차지한 파일", encoding="utf-8")
        save_pet(Pet(100), self.path)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
