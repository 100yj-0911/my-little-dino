"""공룡의 배부름과 기분. 0이 가장 나쁘고 100이 가장 좋다."""

START_FULLNESS = 80
START_MOOD = 80

# 이만큼 틱이 지날 때마다 1씩 떨어진다. 1200틱이 1분이다.
FULLNESS_DROP_TICKS = 800
MOOD_DROP_TICKS = 900

MEAT_FULLNESS = 20
PETTING_MOOD = 20

# 계속 클릭해서 기분을 바로 채우지 못하게, 한 번 오르면 5분 동안 기다린다.
PETTING_INTERVAL = 6000

# 이보다 배부르면 고기를 먹지 않는다.
FULL_LEVEL = 80

# 이보다 낮아지면 배고프거나 심심하다고 느낀다.
LOW_LEVEL = 30

# 둘 다 이 이상이어야 잘 돌본 것으로 보고 자란다.
WELL_LEVEL = 50


class Needs:
    def __init__(self, fullness=START_FULLNESS, mood=START_MOOD):
        self.fullness = fullness
        self.mood = mood
        self.ticks = 0
        self.petting_wait = 0

    def update(self):
        self.ticks += 1
        self.petting_wait = max(0, self.petting_wait - 1)
        if self.ticks % FULLNESS_DROP_TICKS == 0:
            self.fullness = max(0, self.fullness - 1)
        if self.ticks % MOOD_DROP_TICKS == 0:
            self.mood = max(0, self.mood - 1)

    def eat_meat(self):
        self.fullness = min(100, self.fullness + MEAT_FULLNESS)

    def cheer_up(self):
        if self.petting_wait == 0:
            self.mood = min(100, self.mood + PETTING_MOOD)
            self.petting_wait = PETTING_INTERVAL

    def is_full(self):
        return self.fullness > FULL_LEVEL

    def is_hungry(self):
        return self.fullness < LOW_LEVEL

    def is_bored(self):
        return self.mood < LOW_LEVEL

    def is_well(self):
        return self.fullness >= WELL_LEVEL and self.mood >= WELL_LEVEL
