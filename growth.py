"""공룡이 몇 단계인지, 다음 단계까지 얼마나 자랐는지."""

# 시험할 때만 100처럼 크게 바꾸면 그만큼 빨리 자란다. 평소에는 1이어야 한다.
GROWTH_SPEED = 1

STAGES = ("egg", "baby", "child", "adult")
STAGE_NAMES = {"egg": "알", "baby": "아기", "child": "어린이", "adult": "어른"}

# 다음 단계가 되는 데 필요한 틱. 1200틱이 1분이다.
GROW_TICKS = {"egg": 12000, "baby": 144000, "child": 360000}

WARM_TICKS = 600
WARM_INTERVAL = 1200


class Growth:
    def __init__(self, stage="egg", ticks=0):
        self.stage = stage
        self.ticks = ticks
        self.warm_wait = 0

    def update(self, well_cared):
        """한 틱만큼 자란다. 알은 항상 자라고, 그 뒤로는 잘 돌볼 때만 자란다."""
        self.warm_wait = max(0, self.warm_wait - 1)
        if self.stage == "egg" or well_cared:
            self._add(GROWTH_SPEED)

    def warm(self):
        """알을 품어 준다. 계속 클릭해서 바로 깨우지 못하게 1분에 한 번만 듣는다."""
        if self.stage == "egg" and self.warm_wait == 0:
            self._add(WARM_TICKS)
            self.warm_wait = WARM_INTERVAL

    def is_ready(self):
        return self.stage != "adult" and self.ticks >= GROW_TICKS[self.stage]

    def advance(self):
        self.stage = STAGES[STAGES.index(self.stage) + 1]
        self.ticks = 0

    def percent(self):
        if self.stage == "adult":
            return 100
        return min(100, self.ticks * 100 // GROW_TICKS[self.stage])

    def _add(self, ticks):
        if self.stage != "adult":
            self.ticks = min(GROW_TICKS[self.stage], self.ticks + ticks)
