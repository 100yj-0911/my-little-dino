"""키우던 공룡을 파일에 저장하고 다시 불러온다."""

import json
import os
from pathlib import Path

from growth import GROW_TICKS, STAGES, WARM_INTERVAL, Growth
from needs import PETTING_INTERVAL, Needs
from pet import MAX_MEAT
from quests import QUEST_WAIT, QUESTS, Quests

# exe는 실행할 때마다 임시 폴더에 풀리므로 프로그램 옆에 저장하면 사라질 수 있다.
SAVE_PATH = Path(os.environ["APPDATA"]) / "DinoPet" / "save.json"


def save_pet(pet, path):
    data = {
        "needs": vars(pet.needs),
        "growth": vars(pet.growth),
        "meat": pet.meat,
        "quests": vars(pet.quests),
    }
    # 쓰는 도중에 꺼져도 예전 파일이 남도록, 다 쓴 다음에 이름을 바꾼다.
    temporary_path = path.with_name("save.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            # 디스크에 다 쓰기 전에 이름을 바꾸면, 전원이 나갔을 때 빈 파일이 남을 수 있다.
            file.flush()
            os.fsync(file.fileno())
        temporary_path.replace(path)
    except OSError:
        # 저장하지 못해도 공룡은 계속 움직여야 한다. 다음 저장 때 다시 시도한다.
        pass


def load_pet(pet, path):
    """저장된 값을 pet에 채운다. 파일이 없거나 내용이 깨졌으면 그대로 둔다.

    다른 프로그램이 파일을 쓰고 있어서 열 수 없으면 OSError가 난다. 이때 새 알로
    시작하면 멀쩡한 기록을 덮어쓰게 되므로, 부른 쪽에서 앱을 멈춰야 한다.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        needs = read_needs(data["needs"])
        growth = read_growth(data["growth"])
        quests = read_quests(data["quests"])
        meat = in_range(data["meat"], MAX_MEAT)
    except FileNotFoundError:
        return
    except (ValueError, KeyError, TypeError, OverflowError):
        keep_broken_file(path)
        return

    # 모두 읽은 다음에 넣어야 깨진 파일의 값이 반만 들어가지 않는다.
    pet.needs = needs
    pet.growth = growth
    pet.quests = quests
    pet.meat = meat
    if growth.stage != "egg":
        pet.state = "sit"


def keep_broken_file(path):
    """새 알이 키우던 기록을 덮어쓰지 않도록 다른 이름으로 남긴다."""
    number = 1
    while path.with_name(f"save_broken_{number}.json").exists():
        number += 1
    path.replace(path.with_name(f"save_broken_{number}.json"))


def in_range(value, highest):
    return max(0, min(int(value), highest))


def one_of(name, names):
    if name not in names:
        raise ValueError(f"모르는 이름: {name}")
    return name


def read_needs(data):
    needs = Needs(in_range(data["fullness"], 100), in_range(data["mood"], 100))
    needs.ticks = int(data["ticks"])
    needs.petting_wait = in_range(data["petting_wait"], PETTING_INTERVAL)
    return needs


def read_growth(data):
    stage = one_of(data["stage"], STAGES)
    # 어른은 더 자라지 않으므로 GROW_TICKS에 없다.
    growth = Growth(stage, in_range(data["ticks"], GROW_TICKS.get(stage, 0)))
    growth.warm_wait = in_range(data["warm_wait"], WARM_INTERVAL)
    return growth


def read_quests(data):
    quests = Quests()
    quests.current = one_of(data["current"], (None, *QUESTS))
    quests.last = one_of(data["last"], (None, *QUESTS))
    if quests.current is not None:
        quests.count = in_range(data["count"], QUESTS[quests.current].goal - 1)
    quests.wait = in_range(data["wait"], QUEST_WAIT)
    return quests
