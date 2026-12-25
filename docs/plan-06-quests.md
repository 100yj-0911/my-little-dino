# 6단계: 퀘스트와 난이도 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡과 노는 퀘스트로만 고기를 얻고, 배부름과 기분을 채우는 데 정성이 들게 한다.

**구조:** 지금 퀘스트가 무엇이고 몇 번 했는지는 새 파일 `quests.py`의 `Quests`가 맡고, `Pet`이 하나 가진다. `Pet`은 쓰다듬기나 떨어뜨리기 같은 일이 생길 때마다 `Quests`에 알리기만 한다. 고기 개수는 `Pet`이 가진다.

**기술:** Python 3.14, `tkinter`, `unittest`. 새 그림과 새 패키지는 없다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 저장은 7단계에서 한다. 그 전에는 켤 때마다 알에서 시작한다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **이벤트(event) 알리기:** `Pet`이 "방금 쓰다듬었다"를 `"pet"`이라는 짧은 이름으로 알리면, `Quests`가 지금 퀘스트와 같은 이름일 때만 센다. `Pet`은 어떤 퀘스트가 진행 중인지 몰라도 되므로, 퀘스트를 늘려도 `Pet`은 거의 바뀌지 않는다.
- **`@dataclass`:** 값 몇 개를 묶는 클래스를 짧게 만드는 방법. `__init__`을 직접 쓰지 않아도 된다. 퀘스트 하나의 글, 목표 횟수, 고기 개수를 묶는 데 쓴다.

## 난이도 규칙

| 항목 | 지금 | 바꿀 값 |
|---|---|---|
| 배부름이 1 떨어지는 간격 | 1200틱(1분) | 800틱(40초) |
| 기분이 1 떨어지는 간격 | 1800틱(1분 30초) | 900틱(45초) |
| 고기 하나 | 배부름 +30 | 배부름 +20 |
| 배부름이 80보다 높을 때 고기 | 먹음 | 먹지 않고 `배불러!`, 고기는 그대로 |
| 쓰다듬기 | 매번 기분 +5 | 기분 +20, 6000틱(5분)에 한 번. 하트는 항상 뜸 |
| 고기 개수 | 무한 | 최대 5개, 깨어날 때 2개 |

배부름을 유지하려면 한 시간에 고기 4~5개가 필요하다.

## 퀘스트 규칙

| 이름 | `퀘스트 보기`의 글 | 목표 | 고기 | 세는 순간 | 나오는 단계 |
|---|---|---|---|---|---|
| `pet` | `쓰다듬기` | 5 | 1 | 끌지 않고 놓았을 때 | 아기부터 |
| `carry` | `왼쪽 끝에서\n오른쪽 끝까지\n옮기기` | 1 | 1 | 한 번 집은 채로 왼쪽 끝에서 오른쪽 끝까지 갔을 때 (왼쪽 끝에 있던 공룡을 집어도 됨) | 아기부터 |
| `drop` | `높은 곳에서\n떨어뜨리기` | 3 | 1 | 300픽셀 이상 높이에서 놓아 땅에 닿았을 때 | 아기부터 |
| `catch_run` | `달릴 때 잡기` | 1 | 2 | 달리는 공룡을 눌렀을 때 | 어린이부터 |
| `catch_jump` | `점프할 때\n공중에서 잡기` | 1 | 2 | 점프해서 떠 있는 공룡을 눌렀을 때 | 어린이부터 |

- 첫 퀘스트는 깨어나고 1200틱(1분) 뒤에, 다음 퀘스트는 성공하고 12000틱(10분) 뒤에 나온다. 알일 때는 시간이 가지 않는다.
- 방금 한 퀘스트가 바로 다시 나오지 않는다.
- 새 퀘스트가 나오면 `놀아 줘!`라고 4초 동안 말한다. 횟수가 늘 때마다 상태판에 진행 정도를, 성공하면 `퀘스트 완료!\n고기 +1`을 4초 동안 띄운다.
- `퀘스트 보기`는 `쓰다듬기\n3/5`처럼 보여 주고, 기다리는 동안에는 `다음 퀘스트까지\n7분`(올림)으로 보여 준다.
- 고기가 5개면 성공해도 5개에서 멈추고 `고기 칸이 가득!`이라고 보여 준다.

## 상태판

- `상태 보기`와 `퀘스트 보기`는 공룡의 말이 아니므로 말풍선 대신 머리 위의 어두운 상태판(`panel.py`)에 보여 준다. 상태는 상태판을 클릭하거나 메뉴의 `상태 닫기`를 누를 때까지 떠 있고, 퀘스트 글은 4초 동안 떠 있다. 말풍선에는 공룡이 하는 말만 띄운다.
- 상태는 성장, 배부름, 기분 막대와 고기 다섯 칸으로 보여 준다. 알은 성장 막대만 나오고, 성장이 멈추면 성장 막대가 회색이 된다.
- 상태판과 말풍선은 같은 자리에 뜬다. `배불러!`, `놀아 줘!`, 퀘스트 글이 나오면 상태가 잠깐 비켜 주었다가 다시 나오고, `냠냠!`이나 `배고파` 같은 말은 상태판이 떠 있는 동안 가려진다. 성장 대사가 가장 먼저다.

## 놓치기 쉬운 상황 (Review Focus)

- 떨어지는 공룡을 계속 잡았다 놓음: 땅에 닿지 않으면 세지 않아야 한다. → 작업 2 테스트
- 왼쪽 끝에 닿은 뒤 중간에 놓고, 다시 집어 오른쪽 끝으로 감: 한 번에 옮긴 것이 아니므로 세지 않아야 한다. → 작업 2 테스트
- 공룡이 스스로 점프했다 착지함: 떨어뜨리기로 세지 않아야 한다. → 작업 2 테스트
- 고기가 없거나 배부른데 `고기 주기`를 누름: 고기가 음수가 되거나 헛되이 사라지지 않아야 한다. → 작업 1 테스트
- 깨어나거나 자라는 동안 새 말이 생김: 성장 대사를 가리지 않아야 한다. → 작업 2 테스트

## 작업 1: 난이도와 고기 개수

**파일:** `needs.py`, `pet.py`, `main.py`, `test_needs.py`, `test_pet.py` 수정

**다음 작업에 제공하는 것:**
- `Needs.is_full() -> bool`: 배부름이 80보다 높음
- `Pet.meat: int`, `Pet.add_meat(count: int)`: 최대 `MAX_MEAT = 5`
- `Pet.say(text: str)`: `MESSAGE_TICKS`(4초) 동안 말풍선에 띄운다. 성장 대사 다음으로 우선한다.
- `Pet.toggle_status()`, `Pet.close_panel()`, `Pet.is_status_shown() -> bool`, `panel.py`의 `draw_status_panel(...)`

- [ ] **1. 실패하는 테스트 쓰기**

| 테스트 | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_fullness_drops_every_800_ticks`, `test_mood_drops_every_900_ticks` (기존 것을 고침) | `update` 799번, 1번 / 899번, 1번 | 80, 79 |
| `test_meat_fills_20` (`test_needs.py`) | `Needs(50, 50)`, `eat_meat()` | 배부름 70 |
| `test_petting_helps_once_in_five_minutes` (`test_needs.py`) | `Needs(50, 50)`, `cheer_up()` 3번, `update` 6000번 뒤 `cheer_up()` | 기분 70, 이어서 `70 - 6 + 20` = 84 |
| `test_feeding_uses_one_meat` | 고기 2, 배부름 50, `feed()` | 고기 1, 배부름 70, `eat` |
| `test_cannot_feed_without_meat` | 고기 0, 배부름 50, `feed()` | 고기 0, 배부름 50, 상태 그대로 |
| `test_refuses_meat_when_full` | 고기 2, 배부름 81과 80에서 각각 `feed()` | 81: 고기 2, `배불러!` / 80: 고기 1, 배부름 100 |
| `test_hatches_with_two_meats` | `Growth("egg", 11999)`, `update` 1번 | 고기가 0에서 2 |
| `test_meat_stops_at_five` | 고기 4, `add_meat(2)` | 5 |

- [ ] **2. 실패 확인:** `py -m unittest -v`
- [ ] **3. 구현:** 규칙 표의 숫자를 바꾼다. `make_pet`의 기본값에 `meat=2`를 넣는다. 쓰다듬기를 기다리는 시간은 `Needs`가 센다.
- [ ] **4. 메뉴:** `고기 주기 (2개)`처럼 남은 개수를 보여 주고, 알이거나 0개면 흐리게 표시한다. 글이 바뀌므로 이름 대신 순서(`0`)로 메뉴 항목을 찾는다.
- [ ] **5. 말풍선 자리:** 고기 칸까지 들어가도록 `TOP_SPACE`를 96에서 116으로 늘린다.
- [ ] **6. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **7. 커밋 제안:** `키우는 데 정성이 들도록 고기 개수를 정하고 수치가 빨리 떨어지게 변경`

작업 2가 끝나기 전에는 고기를 더 얻을 방법이 없다.

## 작업 2: 퀘스트 규칙

**파일:** `quests.py`, `test_quests.py` 생성, `pet.py`, `test_pet.py` 수정

**다음 작업에 제공하는 것:**
- `Quest`: `text: str`, `goal: int`, `meat: int`를 가진 `@dataclass`. `QUESTS: dict[str, Quest]`는 규칙 표와 같다.
- `Quests()`: 속성 `current: str | None`, `count: int`, `wait: int`, `last: str | None`
  - `update(stage: str) -> bool`: 한 틱 기다리고, 새 퀘스트가 나온 순간에만 `True`
  - `record(event: str) -> int`: 지금 퀘스트와 같으면 1을 세고, 성공했으면 받을 고기 개수, 아니면 0
  - `text() -> str`: `퀘스트 보기`에 쓸 글
- `Pet.quests: Quests`, `Pet.panel_text: str | None`(상태판에 막대 대신 띄울 글), `Pet.is_panel_shown() -> bool`

- [ ] **1. 실패하는 테스트 쓰기**

| 테스트 (`test_quests.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_first_quest_comes_after_1200_ticks` | `update("baby")` 1199번, 1번 | `None`과 `False`, 이어서 퀘스트와 `True` |
| `test_baby_gets_only_easy_quests` | 아기와 어른에게 각각 200번 뽑기 | 아기는 `pet`, `carry`, `drop`만, 어른은 다섯 가지 모두 |
| `test_same_quest_does_not_repeat` | 성공하고 다시 뽑기 200번 | 직전과 같은 것이 없음 |
| `test_counts_only_current_quest` | `current="pet"`, `record("drop")`, `record("pet")` | `count`가 0, 이어서 1 |
| `test_success_gives_meat_and_waits` | `current="pet"`, `record("pet")` 5번 | 0, 0, 0, 0, 1을 돌려줌, `current is None`, `wait == 12000` |
| `test_text` | 3번 쓰다듬음 / `wait`이 12000, 1201, 1 | `쓰다듬기\n3/5` / `다음 퀘스트까지\n10분`, `2분`, `1분` |

| 테스트 (`test_pet.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_egg_gets_no_quest` | 알, `update` 2000번 | `current is None`, `wait == 1200` |
| `test_petting_quest_gives_meat` | `pet` 퀘스트, 고기 0, 쓰다듬기 5번 | 고기 1, `panel_text`는 `퀘스트 완료!\n고기 +1` |
| `test_carry_quest` | 한 번 집어 왼쪽 끝, 오른쪽 끝 / 반대로 / 왼쪽 끝에 닿고 중간에 놓은 뒤 다시 집어 오른쪽 끝 | 성공 / 실패 / 실패 |
| `test_drop_quest_counts_on_landing` | 300에서 놓기, 299에서 놓기, 300에서 놓고 떨어지는 중에 다시 집기, 점프 뒤 착지 | 착지한 뒤 1, 나머지는 0 |
| `test_catch_quests` | `run`, `walk`, 떠 있는 `jump`에서 `grab()` | `run`은 `catch_run`만, `jump`는 `catch_jump`만 성공하고 고기 2 |
| `test_new_quest_message` | 새 퀘스트가 나오는 틱 | 글이 `놀아 줘!` |
| `test_growing_message_comes_first` | `grow` 상태에서 `say("놀아 줘!")` | 성장 대사 |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'quests'`
- [ ] **3. `quests.py` 구현:** 규칙 표의 숫자를 파일 위쪽에 둔다. `FIRST_WAIT = 1200`, `QUEST_WAIT = 12000`.
- [ ] **4. `pet.py` 구현:**
  - `grab()`에서 `held`로 바꾸기 전의 상태를 보고 `catch_run`, `catch_jump`를 알린다. 왼쪽 끝에 닿았다는 기록은 집을 때마다 지운다.
  - `release()`에서 놓은 높이를 기억하고, `_fly()`에서 `fall`이 끝날 때 300 이상이면 `drop`을 알린다. 다시 집으면 지운다.
- [ ] **5. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **6. 빠르게 돌려 보기:** 부지런한 사람(퀘스트가 나오면 3분 안에 성공), 가끔 보는 사람(20분마다), 방치를 창 없이 돌려서 어른이 되는 시간을 잰다. 부지런해도 어른이 되는 데 10시간이 넘으면 숫자를 사용자와 다시 정한다.
- [ ] **7. 커밋 제안:** `공룡과 놀면서 고기를 얻도록 퀘스트 추가`

## 작업 3: 메뉴에 연결하기

**파일:** `main.py`, `panel.py`, `test_panel.py` 수정

**사용하는 것:** `Quests.text()`, `Pet.panel_text`, `Pet.is_panel_shown()`

**만드는 것:** `Pet.show_quest()`, 상태판에 글을 그리는 함수

- [ ] **1. 메뉴:** `상태 보기` 아래에 `퀘스트 보기`를 넣고, 알일 때는 흐리게 표시한다. 글은 상태판과 같은 모양의 판에 보여 준다.
- [ ] **2. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **3. 실제 창 확인:** 다섯 퀘스트의 글이 판 안에 들어오는지, 합성한 마우스 입력으로 `carry`와 `drop`이 성공하는지 확인한다. 공룡 뒤에 단색 창을 깔고 찍는다.
- [ ] **4. 직접 실행해서 확인:** `GROWTH_SPEED`를 `100`으로, `QUEST_WAIT`를 `200`으로 잠깐 바꾸고 `py main.py`. 다섯 퀘스트를 해 본 뒤 되돌린다.
- [ ] **5. 커밋 제안:** `진행 중인 퀘스트를 볼 수 있도록 메뉴에 추가`
