"""지금 하고 있는 퀘스트와 그 진행 정도."""

import random
from dataclasses import dataclass

# 1200틱이 1분이다.
FIRST_WAIT = 1200
QUEST_WAIT = 12000


@dataclass
class Quest:
    text: str
    goal: int
    meat: int


QUESTS = {
    "pet": Quest("쓰다듬기", goal=5, meat=1),
    "carry": Quest("왼쪽 끝에서\n오른쪽 끝까지\n옮기기", goal=1, meat=1),
    "drop": Quest("높은 곳에서\n떨어뜨리기", goal=3, meat=1),
    "catch_run": Quest("달릴 때 잡기", goal=1, meat=2),
    "catch_jump": Quest("점프할 때\n공중에서 잡기", goal=1, meat=2),
}

# 아기는 달리거나 점프하지 않아서 잡기 퀘스트를 할 수 없다.
BABY_QUESTS = ("pet", "carry", "drop")


class Quests:
    def __init__(self):
        self.current = None
        self.count = 0
        self.wait = FIRST_WAIT
        self.last = None

    def update(self, stage):
        """한 틱 기다린다. 새 퀘스트가 나온 순간에만 True를 돌려준다."""
        if stage == "egg" or self.current is not None:
            return False
        self.wait -= 1
        if self.wait > 0:
            return False
        names = BABY_QUESTS if stage == "baby" else QUESTS
        self.current = random.choice([name for name in names if name != self.last])
        self.count = 0
        return True

    def record(self, event):
        """방금 있었던 일을 센다. 퀘스트에 성공하면 받을 고기 개수, 아니면 0."""
        if event != self.current:
            return 0
        self.count += 1
        quest = QUESTS[self.current]
        if self.count < quest.goal:
            return 0
        self.last = self.current
        self.current = None
        self.count = 0
        self.wait = QUEST_WAIT
        return quest.meat

    def text(self):
        if self.current is None:
            # 남은 시간이 1초여도 0분이 아니라 1분으로 보이게 올림한다.
            minutes = -(-self.wait // 1200)
            return f"다음 퀘스트까지\n{minutes}분"
        quest = QUESTS[self.current]
        return f"{quest.text}\n{self.count}/{quest.goal}"
