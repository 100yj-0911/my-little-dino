"""공룡의 행동 규칙. 창 없이도 테스트할 수 있게 tkinter를 쓰지 않는다."""

import random

from growth import Growth
from needs import Needs
from quests import Quests

TICK_MS = 50

# 각 상태가 이어지는 시간(틱)의 최솟값과 최댓값. 20틱이 1초다.
DURATIONS = {
    "walk": (60, 160),
    "run": (40, 80),
    "sit": (40, 100),
    "sleep": (160, 300),
    "happy": (30, 30),
    "eat": (40, 40),
    "egg": (80, 80),
    "hatch": (60, 60),
    "grow": (40, 40),
}

# 같은 상태를 여러 번 적으면 그만큼 자주 뽑힌다.
NEXT_STATES = {
    "walk": ("walk", "sit", "run"),
    "run": ("walk",),
    "sit": ("walk", "walk", "sleep"),
    "sleep": ("sit",),
    "happy": ("sit",),
    "eat": ("sit",),
    "hatch": ("sit",),
    "grow": ("sit",),
    "fall": ("sit",),
}

# 한 틱에 움직이는 거리(픽셀)
STEPS = {
    "walk": 4,
    "run": 10,
    "jump": 10,
    "sit": 0,
    "sleep": 0,
    "happy": 0,
    "eat": 0,
    "egg": 0,
    "hatch": 0,
    "grow": 0,
    "held": 0,
    "fall": 0,
}

JUMP_CHANCE = 0.01
JUMP_SPEED = 20
GRAVITY = 3

BLINK_INTERVAL = (40, 100)
BLINK_TICKS = 3

# 말풍선은 30초마다 4초 동안 보인다. 계속 떠 있으면 화면을 가려서 귀찮다.
MESSAGE_INTERVAL = 600
MESSAGE_TICKS = 80

# 이보다 높은 곳에서 놓아야 떨어뜨리기로 센다.
HIGH_ALTITUDE = 300

HATCH_MEAT = 2
MAX_MEAT = 5

GROWN_MESSAGES = {"child": "나 이제\n뛸 수 있어!", "adult": "크아앙!"}


class Pet:
    def __init__(self, x):
        self.x = x
        self.altitude = 0
        self.rise_speed = 0
        self.state = "egg"
        self.direction = random.choice((-1, 1))
        self.ticks_left = random.randint(*DURATIONS["egg"])
        self.blink_timer = random.randint(*BLINK_INTERVAL)
        self.age = 0
        self.notice = None
        self.notice_ticks = 0
        self.panel_ticks = 0
        self.panel_text = None
        self.is_status_open = False
        self.hunger_first = random.random() < 0.5
        self.has_nose_bubble = False
        self.meat = 0
        self.needs = Needs()
        self.growth = Growth()
        self.previous_stage = self.growth.stage
        self.quests = Quests()
        self.touched_left = False
        self.fall_height = 0

    def update(self, min_x, max_x):
        """한 틱만큼 행동한다. 공룡은 min_x와 max_x 사이에서만 움직인다."""
        self.age += 1
        if self.growth.stage != "egg":
            self.needs.update()
        self.growth.update(self.needs.is_well())
        if self.quests.update(self.growth.stage):
            self.say("놀아 줘!")
        self.notice_ticks = max(0, self.notice_ticks - 1)
        self.panel_ticks = max(0, self.panel_ticks - 1)
        if self.age % MESSAGE_INTERVAL == 0:
            # message()에서 뽑으면 말풍선이 떠 있는 동안 글이 계속 바뀐다.
            self.hunger_first = random.random() < 0.5
        self.blink_timer -= 1
        if self.blink_timer <= 0:
            self.blink_timer = random.randint(*BLINK_INTERVAL)

        if self.state in ("jump", "fall"):
            self._fly()
        elif self.state != "held":
            self._spend_time()
        self._move(min_x, max_x)

        # 들고 있거나 공중일 때 자라면 손에서 빠져나가므로 내려올 때까지 기다린다.
        on_ground = self.altitude == 0 and self.state not in ("held", "fall", "jump")
        if self.growth.is_ready() and on_ground:
            self._grow()

    def grab(self):
        """마우스로 붙잡는다. 놓을 때까지 스스로 움직이지 않는다."""
        # 이 장면은 한 번만 나오므로, 알을 쓰다듬던 클릭에 끊기지 않게 한다.
        if self.state in ("hatch", "grow"):
            return
        if self.state == "run":
            self._tell("catch_run")
        elif self.state == "jump":
            self._tell("catch_jump")
        self.state = "held"
        self.rise_speed = 0
        self.touched_left = False

    def drag_to(self, x, altitude, min_x, max_x, max_altitude):
        previous_x = self.x
        self.x = max(min_x, min(x, max_x))
        self.altitude = max(0, min(altitude, max_altitude))
        # 왼쪽 끝에 서 있던 공룡을 집었을 때도 왼쪽 끝에서 출발한 것이다.
        if min_x in (previous_x, self.x):
            self.touched_left = True
        elif self.touched_left and self.x == max_x:
            self.touched_left = False
            self._tell("carry")

    def release(self, dragged):
        """끌지 않고 놓으면 쓰다듬은 것이고, 끌었거나 공중이면 떨어진다."""
        if dragged or self.altitude > 0:
            self.state = "fall"
            self.fall_height = self.altitude
        else:
            self._start("happy")
            self._tell("pet")
            if self.growth.stage == "egg":
                self.growth.warm()
            else:
                self.needs.cheer_up()

    def feed(self):
        """고기를 준다. 공중이거나 집혀 있으면 앉아서 먹는 동작은 건너뛴다."""
        if self.growth.stage == "egg" or self.meat == 0:
            return
        if self.needs.is_full():
            self.say("배불러!")
            return
        self.meat -= 1
        self.needs.eat_meat()
        if self.altitude == 0 and self.state not in ("held", "hatch", "grow"):
            self._start("eat")

    def add_meat(self, count):
        self.meat = min(MAX_MEAT, self.meat + count)

    def say(self, text):
        """잠깐 동안 이 글을 말풍선에 띄운다."""
        self.notice = text
        self.notice_ticks = MESSAGE_TICKS
        # 글 판과 말풍선은 같은 자리에 뜨므로 나중에 나온 것만 보여 준다.
        self.panel_ticks = 0

    def toggle_status(self):
        """상태판을 열거나 닫는다. 열면 닫을 때까지 계속 떠 있다."""
        self.is_status_open = not self.is_status_open
        self.panel_ticks = 0
        self.notice_ticks = 0

    def close_panel(self):
        """지금 보이는 판을 닫는다. 잠깐 뜬 글 뒤에 있던 상태판은 남긴다."""
        if self.panel_ticks > 0:
            self.panel_ticks = 0
        else:
            self.is_status_open = False

    def show_quest(self):
        self._open_panel(self.quests.text())

    def _open_panel(self, text):
        """글이 쓰인 판을 잠깐 띄운다."""
        self.panel_text = text
        self.panel_ticks = MESSAGE_TICKS
        self.notice_ticks = 0

    def is_panel_shown(self):
        # 성장 장면이나 "놀아 줘!" 같은 말이 나오면 잠깐 비켜 준다.
        if self.state in ("hatch", "grow") or self.notice_ticks > 0:
            return False
        return self.panel_ticks > 0 or self.is_status_open

    def is_status_shown(self):
        return self.is_panel_shown() and self.panel_ticks == 0

    def message(self):
        """지금 말풍선에 쓸 글. 할 말이 없으면 None."""
        if self.state == "hatch":
            return "삐약... 아니, 크앙!"
        if self.state == "grow":
            return GROWN_MESSAGES[self.growth.stage]
        if self.is_panel_shown():
            return None
        if self.notice_ticks > 0:
            return self.notice
        if self.growth.stage == "egg":
            return None
        if self.state == "eat":
            return "냠냠!"
        if self.state in ("sleep", "held", "fall", "happy"):
            return None
        if self.age % MESSAGE_INTERVAL >= MESSAGE_TICKS:
            return None
        hungry = self.needs.is_hungry()
        bored = self.needs.is_bored()
        if hungry and (self.hunger_first or not bored):
            return "크앙... 배고파"
        if bored:
            return "심심해..."
        return None

    def _tell(self, event):
        """방금 있었던 일을 퀘스트에 알리고, 성공했으면 고기를 받는다."""
        count_before = self.quests.count
        meat = self.quests.record(event)
        if meat > 0:
            meat_before = self.meat
            self.add_meat(meat)
            gained = self.meat - meat_before
            reward = f"고기 +{gained}" if gained > 0 else "고기 칸이 가득!"
            self._open_panel(f"퀘스트 완료!\n{reward}")
        elif self.quests.count > count_before:
            # 셌는지 바로 알 수 있도록 진행 정도를 보여 준다.
            self.show_quest()

    def _grow(self):
        self.previous_stage = self.growth.stage
        self.growth.advance()
        if self.previous_stage == "egg":
            self.add_meat(HATCH_MEAT)
            self._start("hatch")
        else:
            self._start("grow")

    def _fly(self):
        self.altitude += self.rise_speed
        self.rise_speed -= GRAVITY
        if self.altitude <= 0:
            self.altitude = 0
            if self.state == "jump":
                self.state = "run"
            else:
                if self.fall_height >= HIGH_ALTITUDE:
                    self._tell("drop")
                self._change_state()

    def _spend_time(self):
        self.ticks_left -= 1
        if self.ticks_left <= 0:
            self._change_state()
        elif self.state == "run" and random.random() < JUMP_CHANCE:
            self.state = "jump"
            self.rise_speed = JUMP_SPEED

    def _change_state(self):
        if self.growth.stage == "egg":
            self._start("egg")
            return
        previous = self.state
        next_state = random.choice(NEXT_STATES[previous])
        if self.growth.stage == "baby" and next_state == "run":
            next_state = "walk"
        self._start(next_state)
        # 달리다 걸을 때까지 방향을 새로 뽑으면 갑자기 뒤돌아서 어색하다.
        if self.state == "walk" and previous != "run":
            self.direction = random.choice((-1, 1))

    def _start(self, state):
        self.state = state
        self.ticks_left = random.randint(*DURATIONS[state])
        if state == "sleep":
            self.has_nose_bubble = random.random() < 0.5

    def _move(self, min_x, max_x):
        step = STEPS[self.state]
        if self.growth.stage == "baby":
            step //= 2
        self.x += self.direction * step
        # 화면이 작아졌을 수도 있으니 쉬는 중에도 항상 화면 안으로 넣는다.
        self.x = max(min_x, min(self.x, max_x))
        if step and self.x == min_x:
            self.direction = 1
        elif step and self.x == max_x:
            self.direction = -1

    def _sleep_sprite_name(self):
        # 남은 시간으로 고르면 콧방울이 터지는 순간과 깨어나는 순간이 맞는다.
        ticks = self.ticks_left
        if self.has_nose_bubble and ticks < 60:
            if ticks >= 50:
                return "sleep_bubble_1"
            if ticks >= 40:
                return "sleep_bubble_2"
            if ticks >= 20:
                return "sleep_bubble_3"
            if ticks >= 12:
                return "sleep_bubble_2"
            if ticks >= 4:
                return "sleep_bubble_4"
            return "sleep_pop"
        # 1초 동안 들이쉬고 1초 동안 내쉰다.
        return "sleep_in" if ticks // 20 % 2 == 1 else "sleep"

    def _visible_stage(self):
        """자라는 동안에는 전 모습과 새 모습이 번갈아 보인다."""
        if self.state == "grow" and (self.ticks_left - 1) // 5 % 2 == 1:
            return self.previous_stage
        return self.growth.stage

    def sprite_scale(self):
        """그림의 점 하나를 몇 픽셀로 키울지. 어린이는 어른 그림을 작게 쓴다."""
        return 5 if self._visible_stage() == "child" else 6

    def sprite_name(self):
        """지금 보여 줄 그림의 이름."""
        if self.state == "hatch":
            return "hatch_1" if self.ticks_left > 30 else "hatch_2"
        stage = self._visible_stage()
        if stage == "egg":
            return self._egg_sprite_name()
        if stage == "baby":
            return f"baby_{self._pose_name()}"
        return self._pose_name()

    def _egg_sprite_name(self):
        percent = self.growth.percent()
        crack = 3 if percent >= 80 else 2 if percent >= 50 else 1
        # 4초마다 잠깐씩 왼쪽과 오른쪽으로 흔들린다.
        wobble = self.age % 80
        if self.state != "egg" or wobble >= 16:
            return f"egg_{crack}"
        tilt = ("", "_left", "", "_right")[wobble // 4]
        return f"egg_{crack}{tilt}"

    def _pose_name(self):
        if self.state == "sleep":
            return self._sleep_sprite_name()
        if self.state == "happy":
            return "sit_blink"
        if self.state == "eat":
            return f"eat_{(40 - self.ticks_left) // 10 + 1}"
        if self.state in ("sit", "grow"):
            name = "sit"
        elif self.state == "fall":
            name = "held"
        elif self.state == "held":
            name = "held" if self.altitude > 0 else "stand"
        elif self.state == "jump":
            name = "walk_1"
        else:
            ticks_per_image = 2 if self.state == "run" else 3
            name = f"walk_{self.age // ticks_per_image % 4 + 1}"
        if self.blink_timer <= BLINK_TICKS:
            name += "_blink"
        return name
