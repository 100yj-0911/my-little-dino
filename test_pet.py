import unittest
from unittest import mock

import pet as pet_module
from growth import Growth
from needs import Needs
from pet import Pet
from quests import Quests


def make_pet(**values):
    pet = Pet(100)
    defaults = {
        "direction": 1,
        "ticks_left": 1000,
        "blink_timer": 1000,
        "growth": Growth("adult"),
        "meat": 2,
    }
    for name, value in (defaults | values).items():
        setattr(pet, name, value)
    return pet


def fixed_random(value):
    """무작위 값을 고정해야 점프가 언제 나올지 정해 놓고 테스트할 수 있다."""
    return mock.patch.object(pet_module.random, "random", return_value=value)


class MovingTest(unittest.TestCase):
    def test_walks_in_its_direction(self):
        pet = make_pet(state="walk")
        pet.update(0, 1000)
        self.assertEqual(pet.x, 104)

    def test_runs_faster_than_walking(self):
        pet = make_pet(state="run")
        with fixed_random(1.0):
            pet.update(0, 1000)
        self.assertEqual(pet.x, 110)

    def test_turns_around_at_right_edge(self):
        pet = make_pet(state="walk", x=998)
        pet.update(0, 1000)
        self.assertEqual((pet.x, pet.direction), (1000, -1))

    def test_turns_around_at_left_edge(self):
        pet = make_pet(state="walk", x=3, direction=-1)
        pet.update(0, 1000)
        self.assertEqual((pet.x, pet.direction), (0, 1))

    def test_does_not_move_while_sitting(self):
        pet = make_pet(state="sit")
        pet.update(0, 1000)
        self.assertEqual(pet.x, 100)

    def test_comes_back_when_screen_gets_smaller_while_sleeping(self):
        pet = make_pet(state="sleep", x=1500)
        pet.update(0, 1000)
        self.assertEqual(pet.x, 1000)


class StateChangeTest(unittest.TestCase):
    def test_sits_after_sleeping(self):
        pet = make_pet(state="sleep", ticks_left=1)
        pet.update(0, 1000)
        self.assertEqual(pet.state, "sit")
        self.assertIn(pet.ticks_left, range(40, 101))

    def test_keeps_direction_when_run_ends(self):
        pet = make_pet(state="run", ticks_left=1, direction=-1)
        pet.update(0, 1000)
        self.assertEqual((pet.state, pet.direction), ("walk", -1))


class JumpTest(unittest.TestCase):
    def test_sometimes_jumps_while_running(self):
        pet = make_pet(state="run")
        with fixed_random(0.0):
            pet.update(0, 1000)
        self.assertEqual(pet.state, "jump")

    def test_jump_goes_up_and_lands(self):
        pet = make_pet(state="jump", rise_speed=20)
        altitudes = []
        for _ in range(15):
            pet.update(0, 1000)
            altitudes.append(pet.altitude)
        self.assertEqual(max(altitudes), 77)
        self.assertGreater(min(altitudes[:-1]), 0)
        self.assertEqual((pet.altitude, pet.state), (0, "run"))

    def test_jump_turns_around_at_edge(self):
        pet = make_pet(state="jump", x=998, rise_speed=20)
        pet.update(0, 1000)
        self.assertEqual((pet.x, pet.direction, pet.altitude), (1000, -1, 20))


class MouseTest(unittest.TestCase):
    def test_held_dino_stays_in_place(self):
        pet = make_pet(state="walk")
        pet.grab()
        pet.drag_to(300, 200, 0, 1000, 800)
        for _ in range(50):
            pet.update(0, 1000)
        self.assertEqual((pet.x, pet.altitude, pet.state), (300, 200, "held"))

    def test_drag_stays_inside_screen(self):
        pet = make_pet(state="walk")
        pet.grab()
        pet.drag_to(1500, -40, 0, 1000, 800)
        self.assertEqual((pet.x, pet.altitude), (1000, 0))
        pet.drag_to(-50, 3000, 0, 1000, 800)
        self.assertEqual((pet.x, pet.altitude), (0, 800))

    def test_dropped_dino_falls_and_sits(self):
        pet = make_pet(state="walk")
        pet.grab()
        pet.drag_to(300, 200, 0, 1000, 800)
        pet.release(dragged=True)
        altitudes = [pet.altitude]
        # 규칙이 잘못돼 착지하지 못해도 테스트가 끝나도록 횟수를 정해 둔다.
        for _ in range(100):
            pet.update(0, 1000)
            altitudes.append(pet.altitude)
            if pet.state != "fall":
                break
        self.assertEqual(altitudes, sorted(altitudes, reverse=True))
        self.assertEqual((pet.x, pet.altitude, pet.state), (300, 0, "sit"))

    def test_click_makes_dino_happy(self):
        pet = make_pet(state="sleep")
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual((pet.state, pet.ticks_left), ("happy", 30))

    def test_sits_after_being_happy(self):
        pet = make_pet(state="happy", ticks_left=1)
        pet.update(0, 1000)
        self.assertEqual(pet.state, "sit")

    def test_click_in_air_makes_dino_fall(self):
        pet = make_pet(state="jump", altitude=50, rise_speed=11)
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual((pet.state, pet.rise_speed), ("fall", 0))

    def test_click_while_happy_starts_again(self):
        pet = make_pet(state="happy", ticks_left=5)
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual((pet.state, pet.ticks_left), ("happy", 30))


class NeedsRuleTest(unittest.TestCase):
    def test_petting_improves_mood(self):
        pet = make_pet(state="walk", needs=Needs(50, 50))
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual(pet.needs.mood, 70)

    def test_dragging_does_not_improve_mood(self):
        pet = make_pet(state="walk", needs=Needs(50, 50))
        pet.grab()
        pet.release(dragged=True)
        self.assertEqual(pet.needs.mood, 50)

    def test_needs_drop_while_sleeping(self):
        pet = make_pet(state="sleep", ticks_left=5000)
        for _ in range(800):
            pet.update(0, 1000)
        self.assertEqual(pet.needs.fullness, 79)

    def test_feeding_uses_one_meat(self):
        pet = make_pet(state="sleep", needs=Needs(50, 50))
        pet.feed()
        self.assertEqual((pet.state, pet.ticks_left), ("eat", 40))
        self.assertEqual((pet.meat, pet.needs.fullness), (1, 70))

    def test_sits_after_eating(self):
        pet = make_pet(state="eat", ticks_left=1)
        pet.update(0, 1000)
        self.assertEqual(pet.state, "sit")

    def test_feeding_in_air_only_fills_stomach(self):
        pet = make_pet(state="jump", altitude=50, needs=Needs(50, 50))
        pet.feed()
        self.assertEqual((pet.state, pet.needs.fullness), ("jump", 70))

    def test_cannot_feed_without_meat(self):
        pet = make_pet(state="walk", meat=0, needs=Needs(50, 50))
        pet.feed()
        self.assertEqual((pet.state, pet.meat, pet.needs.fullness), ("walk", 0, 50))

    def test_refuses_meat_when_full(self):
        full = make_pet(state="walk", needs=Needs(81, 50))
        full.feed()
        self.assertEqual((full.state, full.meat, full.needs.fullness), ("walk", 2, 81))
        self.assertEqual(full.message(), "배불러!")
        not_full = make_pet(state="walk", needs=Needs(80, 50))
        not_full.feed()
        self.assertEqual((not_full.meat, not_full.needs.fullness), (1, 100))

    def test_meat_stops_at_five(self):
        pet = make_pet(meat=4)
        pet.add_meat(2)
        self.assertEqual(pet.meat, 5)

    def test_can_be_grabbed_while_eating(self):
        pet = make_pet(state="eat")
        pet.grab()
        pet.release(dragged=True)
        self.assertEqual(pet.state, "fall")


class GrowingTest(unittest.TestCase):
    def test_new_pet_is_an_egg(self):
        pet = Pet(100)
        for _ in range(200):
            pet.update(0, 1000)
        self.assertEqual((pet.state, pet.x), ("egg", 100))

    def test_egg_does_not_get_hungry(self):
        pet = Pet(100)
        for _ in range(1800):
            pet.update(0, 1000)
        self.assertEqual((pet.needs.fullness, pet.needs.mood), (80, 80))

    def test_petting_egg_warms_it(self):
        pet = Pet(100)
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual((pet.state, pet.growth.ticks), ("happy", 600))
        self.assertEqual(pet.needs.mood, 80)

    def test_egg_stays_egg_after_falling_or_petting(self):
        for dragged in (True, False):
            with self.subTest(dragged=dragged):
                pet = Pet(100)
                pet.grab()
                if dragged:
                    pet.drag_to(100, 300, 0, 1000, 800)
                pet.release(dragged)
                for _ in range(200):
                    pet.update(0, 1000)
                self.assertEqual((pet.state, pet.altitude), ("egg", 0))

    def test_egg_cannot_eat(self):
        pet = Pet(100)
        pet.needs = Needs(50, 50)
        pet.meat = 2
        pet.feed()
        self.assertEqual((pet.state, pet.needs.fullness), ("egg", 50))

    def test_egg_hatches_into_baby(self):
        pet = Pet(100)
        pet.growth = Growth("egg", 11999)
        self.assertEqual(pet.meat, 0)
        pet.update(0, 1000)
        self.assertEqual(pet.meat, 2)
        self.assertEqual((pet.state, pet.growth.stage), ("hatch", "baby"))
        self.assertEqual(pet.sprite_name(), "hatch_1")
        self.assertEqual(pet.message(), "삐약... 아니, 크앙!")
        for _ in range(60):
            pet.update(0, 1000)
        self.assertEqual(pet.state, "sit")

    def test_child_grows_into_adult(self):
        pet = make_pet(state="sit", growth=Growth("child", 359999))
        pet.update(0, 1000)
        self.assertEqual((pet.state, pet.growth.stage), ("grow", "adult"))
        self.assertEqual(pet.message(), "크아앙!")

    def test_waits_to_grow_until_put_down(self):
        pet = make_pet(state="walk", growth=Growth("baby", 143999))
        pet.grab()
        pet.drag_to(300, 200, 0, 1000, 800)
        for _ in range(10):
            pet.update(0, 1000)
        self.assertEqual((pet.state, pet.growth.stage), ("held", "baby"))
        pet.release(dragged=True)
        for _ in range(100):
            pet.update(0, 1000)
            if pet.state != "fall":
                break
        self.assertEqual((pet.state, pet.growth.stage), ("grow", "child"))
        self.assertEqual(pet.message(), "나 이제\n뛸 수 있어!")

    def test_waits_to_grow_while_held_on_ground(self):
        pet = make_pet(state="walk", growth=Growth("baby", 143999))
        pet.grab()
        pet.update(0, 1000)
        self.assertEqual((pet.state, pet.growth.stage), ("held", "baby"))

    def test_growing_scene_is_not_interrupted(self):
        for state in ("hatch", "grow"):
            with self.subTest(state=state):
                pet = make_pet(state=state, needs=Needs(50, 50))
                pet.grab()
                self.assertEqual(pet.state, state)
                pet.feed()
                self.assertEqual((pet.state, pet.needs.fullness), (state, 70))

    def test_baby_walks_slowly_and_never_runs(self):
        pet = make_pet(state="walk", growth=Growth("baby"))
        pet.update(0, 1000)
        self.assertEqual(pet.x, 102)
        pet.ticks_left = 1
        # 첫 번째는 다음 상태, 두 번째는 걷는 방향을 뽑는 값이다.
        with mock.patch.object(pet_module.random, "choice", side_effect=["run", 1]):
            pet.update(0, 1000)
        self.assertEqual(pet.state, "walk")

    def test_growing_flickers_between_sizes(self):
        pet = make_pet(state="sit", growth=Growth("child", 359999))
        pet.update(0, 1000)
        scales = []
        while pet.state == "grow":
            scales.append(pet.sprite_scale())
            pet.update(0, 1000)
        self.assertEqual((scales[0], scales[-1]), (5, 6))
        self.assertGreater(scales.count(5), 10)

    def test_stage_images(self):
        for ticks, expected in ((0, "egg_1"), (6000, "egg_2"), (9600, "egg_3")):
            with self.subTest(ticks=ticks):
                pet = make_pet(state="egg", growth=Growth("egg", ticks))
                self.assertEqual(pet.sprite_name(), expected)
        for stage, expected in (
            ("baby", ("baby_sit", 6)),
            ("child", ("sit", 5)),
            ("adult", ("sit", 6)),
        ):
            with self.subTest(stage=stage):
                pet = make_pet(state="sit", growth=Growth(stage))
                self.assertEqual((pet.sprite_name(), pet.sprite_scale()), expected)

    def test_status_waits_for_growing_scene(self):
        pet = make_pet(state="grow")
        pet.toggle_status()
        self.assertFalse(pet.is_status_shown())
        self.assertEqual(pet.message(), "크아앙!")


def make_quest_pet(quest, **values):
    quests = Quests()
    quests.current = quest
    return make_pet(meat=0, quests=quests, **values)


class QuestTest(unittest.TestCase):
    def test_egg_gets_no_quest(self):
        pet = Pet(100)
        for _ in range(2000):
            pet.update(0, 1000)
        self.assertIsNone(pet.quests.current)

    def test_petting_quest_gives_meat(self):
        pet = make_quest_pet("pet", state="walk")
        for _ in range(5):
            self.assertEqual(pet.meat, 0)
            pet.grab()
            pet.release(dragged=False)
        self.assertEqual(pet.meat, 1)

    def test_carry_quest(self):
        cases = [
            ("왼쪽에서 오른쪽", 500, (0, 500, 1000), 1),
            ("왼쪽 끝에서 집음", 0, (10, 500, 1000), 1),
            ("반대로", 500, (1000, 500, 0), 0),
            ("오른쪽 끝에만 닿음", 500, (900, 1000), 0),
        ]
        for name, start_x, path, meat in cases:
            with self.subTest(name=name):
                pet = make_quest_pet("carry", state="walk", x=start_x)
                pet.grab()
                for x in path:
                    pet.drag_to(x, 50, 0, 1000, 800)
                self.assertEqual(pet.meat, meat)

    def test_carry_must_be_done_in_one_go(self):
        pet = make_quest_pet("carry", state="walk")
        for path in ((0, 500), (600, 1000)):
            pet.grab()
            for x in path:
                pet.drag_to(x, 50, 0, 1000, 800)
            pet.release(dragged=True)
        self.assertEqual(pet.meat, 0)

    def test_drop_quest_counts_on_landing(self):
        for altitude, count in ((300, 1), (299, 0)):
            with self.subTest(altitude=altitude):
                pet = make_quest_pet("drop", state="walk")
                pet.grab()
                pet.drag_to(500, altitude, 0, 1000, 800)
                pet.release(dragged=True)
                self.assertEqual(pet.quests.count, 0)
                while pet.state == "fall":
                    pet.update(0, 1000)
                self.assertEqual(pet.quests.count, count)

    def test_catching_before_landing_does_not_count(self):
        pet = make_quest_pet("drop", state="walk")
        pet.grab()
        pet.drag_to(500, 400, 0, 1000, 800)
        pet.release(dragged=True)
        for _ in range(8):
            pet.update(0, 1000)
        self.assertGreater(pet.altitude, 0)
        pet.grab()
        pet.drag_to(500, 100, 0, 1000, 800)
        pet.release(dragged=True)
        while pet.state == "fall":
            pet.update(0, 1000)
        self.assertEqual(pet.quests.count, 0)

    def test_landing_after_jump_does_not_count(self):
        pet = make_quest_pet("drop", state="jump", rise_speed=20)
        while pet.state == "jump":
            pet.update(0, 1000)
        self.assertEqual(pet.quests.count, 0)

    def test_catch_quests(self):
        for quest, state, altitude, meat in (
            ("catch_run", "run", 0, 2),
            ("catch_run", "walk", 0, 0),
            ("catch_run", "jump", 30, 0),
            ("catch_jump", "jump", 30, 2),
            ("catch_jump", "run", 0, 0),
            ("catch_jump", "fall", 30, 0),
        ):
            with self.subTest(quest=quest, state=state):
                pet = make_quest_pet(quest, state=state, altitude=altitude)
                pet.grab()
                self.assertEqual(pet.meat, meat)

    def test_success_is_shown_on_panel_not_as_message(self):
        pet = make_quest_pet("catch_run", state="run")
        pet.grab()
        self.assertEqual(pet.panel_text, "퀘스트 완료!\n고기 +2")
        self.assertFalse(pet.is_status_shown())
        self.assertIsNone(pet.message())

    def test_success_shows_only_meat_that_fits(self):
        for meat, text in ((4, "고기 +1"), (5, "고기 칸이 가득!")):
            with self.subTest(meat=meat):
                pet = make_quest_pet("catch_run", state="run")
                pet.meat = meat
                pet.grab()
                self.assertEqual(pet.meat, 5)
                self.assertEqual(pet.panel_text, f"퀘스트 완료!\n{text}")

    def test_show_quest(self):
        pet = make_quest_pet("drop", state="walk")
        pet.show_quest()
        self.assertTrue(pet.is_panel_shown())
        self.assertEqual(pet.panel_text, "높은 곳에서\n떨어뜨리기\n0/3")

    def test_progress_is_shown_when_counted(self):
        pet = make_quest_pet("pet", state="walk")
        pet.grab()
        pet.release(dragged=False)
        self.assertEqual(pet.panel_text, "쓰다듬기\n1/5")
        other = make_quest_pet("drop", state="walk")
        other.grab()
        other.release(dragged=False)
        self.assertFalse(other.is_panel_shown())

    def test_new_quest_message(self):
        pet = make_quest_pet(None, state="walk")
        pet.quests.wait = 1
        pet.update(0, 1000)
        self.assertEqual(pet.message(), "놀아 줘!")

    def test_growing_message_comes_first(self):
        pet = make_pet(state="grow")
        pet.say("놀아 줘!")
        self.assertEqual(pet.message(), "크아앙!")


class MessageTest(unittest.TestCase):
    def test_hungry_message_comes_and_goes(self):
        pet = make_pet(state="walk", needs=Needs(29, 80))
        messages = []
        for age in (600, 679, 680):
            pet.age = age
            messages.append(pet.message())
        self.assertEqual(messages, ["크앙... 배고파", "크앙... 배고파", None])

    def test_picks_random_message_when_hungry_and_bored(self):
        for random_value, expected in ((0.0, "크앙... 배고파"), (0.9, "심심해...")):
            with self.subTest(random_value=random_value):
                pet = make_pet(state="sit", age=599, needs=Needs(20, 20))
                with fixed_random(random_value):
                    pet.update(0, 1000)
                self.assertEqual(pet.message(), expected)

    def test_first_message_is_random_too(self):
        for random_value, expected in ((0.0, "크앙... 배고파"), (0.9, "심심해...")):
            with self.subTest(random_value=random_value):
                with fixed_random(random_value):
                    pet = make_pet(state="sit", needs=Needs(20, 20))
                self.assertEqual(pet.message(), expected)

    def test_message_does_not_change_while_shown(self):
        pet = make_pet(state="sit", age=599, needs=Needs(20, 20))
        messages = set()
        for _ in range(80):
            pet.update(0, 1000)
            messages.add(pet.message())
        self.assertEqual(len(messages), 1)

    def test_only_says_what_is_lacking(self):
        for hunger_first in (True, False):
            with self.subTest(hunger_first=hunger_first):
                hungry = make_pet(
                    state="walk", needs=Needs(29, 80), hunger_first=hunger_first
                )
                self.assertEqual(hungry.message(), "크앙... 배고파")
                bored = make_pet(
                    state="walk", needs=Needs(80, 29), hunger_first=hunger_first
                )
                self.assertEqual(bored.message(), "심심해...")

    def test_says_yum_while_eating(self):
        self.assertEqual(make_pet(state="eat").message(), "냠냠!")

    def test_quiet_while_sleeping(self):
        pet = make_pet(state="sleep", age=600, needs=Needs(0, 0))
        self.assertIsNone(pet.message())

    def test_status_stays_until_closed(self):
        pet = make_pet(state="walk", needs=Needs(20, 80))
        pet.toggle_status()
        for _ in range(1000):
            pet.update(0, 1000)
        self.assertTrue(pet.is_status_shown())
        self.assertIsNone(pet.message())
        pet.toggle_status()
        self.assertFalse(pet.is_status_shown())

    def test_status_comes_back_after_notice(self):
        pet = make_pet(state="walk")
        pet.toggle_status()
        pet.say("배불러!")
        self.assertEqual((pet.is_status_shown(), pet.message()), (False, "배불러!"))
        for _ in range(80):
            pet.update(0, 1000)
        self.assertEqual((pet.is_status_shown(), pet.message()), (True, None))

    def test_clicking_panel_closes_what_is_shown(self):
        pet = make_pet(state="walk")
        pet.toggle_status()
        pet.show_quest()
        self.assertFalse(pet.is_status_shown())
        pet.close_panel()
        self.assertTrue(pet.is_status_shown())
        pet.close_panel()
        self.assertFalse(pet.is_panel_shown())


class SpriteNameTest(unittest.TestCase):
    def test_walk_images_play_in_order(self):
        pet = make_pet(state="walk", age=0)
        names = []
        for _ in range(12):
            pet.update(0, 1000)
            if not names or names[-1] != pet.sprite_name():
                names.append(pet.sprite_name())
        self.assertEqual(names, ["walk_1", "walk_2", "walk_3", "walk_4", "walk_1"])

    def test_breathes_while_sleeping(self):
        names = [
            make_pet(state="sleep", ticks_left=ticks).sprite_name()
            for ticks in (200, 199, 180, 179)
        ]
        self.assertEqual(names, ["sleep", "sleep_in", "sleep_in", "sleep"])

    def test_nose_bubble_grows_and_pops_before_waking(self):
        pet = make_pet(state="sleep", ticks_left=61, has_nose_bubble=True)
        names = []
        while pet.state == "sleep":
            if not names or names[-1] != pet.sprite_name():
                names.append(pet.sprite_name())
            pet.update(0, 1000)
        self.assertEqual(
            names,
            [
                "sleep_in",
                "sleep_bubble_1",
                "sleep_bubble_2",
                "sleep_bubble_3",
                "sleep_bubble_2",
                "sleep_bubble_4",
                "sleep_pop",
            ],
        )

    def test_nose_bubble_comes_in_half_of_sleeps(self):
        for random_value, expected in ((0.0, True), (0.9, False)):
            with self.subTest(random_value=random_value):
                pet = make_pet(state="sit", ticks_left=1)
                with fixed_random(random_value), mock.patch.object(
                    pet_module.random, "choice", return_value="sleep"
                ):
                    pet.update(0, 1000)
                self.assertEqual((pet.state, pet.has_nose_bubble), ("sleep", expected))

    def test_eating_images_play_in_order(self):
        names = [
            make_pet(state="eat", ticks_left=ticks).sprite_name()
            for ticks in (40, 30, 20, 10)
        ]
        self.assertEqual(names, ["eat_1", "eat_2", "eat_3", "eat_4"])

    def test_blinks_for_three_ticks(self):
        pet = make_pet(state="sit", blink_timer=4)
        names = []
        for _ in range(4):
            pet.update(0, 1000)
            names.append(pet.sprite_name())
        self.assertEqual(names, ["sit_blink", "sit_blink", "sit_blink", "sit"])

    def test_does_not_blink_while_sleeping(self):
        pet = make_pet(state="sleep", blink_timer=2)
        self.assertEqual(pet.sprite_name(), "sleep")

    def test_mouse_images(self):
        cases = [
            ("held", 0, "stand"),
            ("held", 50, "held"),
            ("fall", 50, "held"),
            ("happy", 0, "sit_blink"),
        ]
        for state, altitude, expected in cases:
            with self.subTest(state=state, altitude=altitude):
                pet = make_pet(state=state, altitude=altitude)
                self.assertEqual(pet.sprite_name(), expected)


if __name__ == "__main__":
    unittest.main()
