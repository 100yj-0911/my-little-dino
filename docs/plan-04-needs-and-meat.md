# 4단계: 배부름, 기분, 고기 주기, 말풍선 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡의 배부름과 기분이 천천히 떨어지고, 고기를 주거나 쓰다듬으면 회복된다. 배고프거나 심심하면 말풍선으로 알려 준다.

**구조:** 두 수치는 새 파일 `needs.py`의 `Needs`가 맡고, `Pet`이 그것을 하나 가진다. 5단계에서 저장할 값이 한곳에 모인다. 무슨 말을 할지는 `Pet.message()`가 정하고, `main.py`는 그 글을 말풍선으로 그리기만 한다.

**기술:** Python 3.14, `tkinter`, `unittest`. 그림 제작과 테스트에만 Pillow를 쓴다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 그림은 24×24칸이고, 반투명한 점과 투명색(`#ff00ff`)을 쓰지 않는다.
- 저장은 이번 단계에 넣지 않는다. 껐다 켜면 수치가 처음 값으로 돌아간다.
- 수치가 0이 되어도 공룡은 죽지 않고, 평소처럼 움직인다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **객체가 다른 객체를 가지기(composition):** `Pet` 안에 `Needs`를 넣어 `pet.needs.fullness`처럼 쓴다. 모든 것을 `Pet` 하나에 넣으면 점점 읽기 어려워진다.
- **나머지 연산자로 주기 만들기:** `ticks % 1200 == 0`은 1200틱마다 한 번만 참이다.
- **`max(0, ...)`와 `min(100, ...)`:** 수치가 0~100을 벗어나지 않게 막는다.

## 수치 규칙

| | 배부름 `fullness` | 기분 `mood` |
|---|---|---|
| 처음 값 | 80 | 80 |
| 떨어지는 속도 | 1200틱(약 1분)마다 1 | 1800틱(약 1분 30초)마다 1 |
| 회복 | 고기 한 번에 30 | 쓰다듬기 한 번에 5 |
| 부족하다고 느낄 때 | 30보다 작을 때 | 30보다 작을 때 |

- 수치는 항상 0~100의 정수다.
- 자거나 집혀 있는 동안에도 떨어진다. 앱이 꺼져 있는 동안에는 떨어지지 않는다.
- 설계의 "배고픔 수치"는 낮을수록 배고프다는 뜻이라 헷갈려서 "배부름"으로 부른다.

## 먹기와 말풍선 규칙

- **먹기 `eat`:** 2초(40틱) 동안 앉아서 고기를 먹고, 끝나면 앉기로 간다. `eat_1`~`eat_4`를 10틱씩 보여 준다. 자는 중에 주면 깨어나서 먹는다.
- 공중에 있거나 집혀 있을 때 고기를 주면 배부름만 오르고 먹는 동작은 건너뛴다.
- **말풍선:** 아래 표의 위쪽부터 확인해서 처음 맞는 글을 보여 준다.

| 순서 | 언제 | 글 |
|---|---|---|
| 1 | `상태 보기`를 누른 뒤 4초(80틱) | `배부름 80` 줄바꿈 `기분 80` |
| 2 | `eat` | `냠냠!` |
| 3 | `sleep`, `held`, `fall`, `happy` | 없음 |
| 4 | 배고플 때, 30초(600틱)마다 4초(80틱) 동안 | `크앙... 배고파` |
| 5 | 심심할 때, 30초(600틱)마다 4초(80틱) 동안 | `심심해...` |

- 배고프면서 심심할 때는 말풍선이 뜰 때마다 1/2 확률로 둘 중 하나를 고른다. 떠 있는 동안에는 바뀌지 않는다.

## 놓치기 쉬운 상황 (Review Focus)

- 배부른데 고기를 계속 줌: 100을 넘지 않아야 한다. → 작업 2 테스트
- 오래 켜 둠: 수치가 0 아래로 내려가지 않고 공룡이 계속 움직여야 한다. → 작업 2 테스트
- 점프하거나 떨어지는 중에 고기를 줌: 공중에 앉지 않고 착지해야 한다. → 작업 2 테스트
- 먹는 도중에 집음: 바로 집히고, 놓으면 평소처럼 떨어져야 한다. → 작업 2 테스트
- 배고프면서 심심함: 말풍선 두 개가 겹치지 않고, 떠 있는 동안 글이 바뀌지 않아야 한다. → 작업 2 테스트

## 작업 1: 고기 먹는 그림

**파일:** `tools/draw_dino.py`, `test_sprites.py` 수정, `images`에 PNG 생성

**다음 작업에 제공하는 것:** 그림 이름 `eat_1`~`eat_4`(24×24칸, 오른쪽을 봄)

- [ ] **1. 테스트 고치기** (`test_sprites.py`): `DINO_NAMES`에 `eat_1`~`eat_4`를 추가한다.
- [ ] **2. 실패 확인:** `py -m unittest -v` → `eat_1.png` 없음
- [ ] **3. 그림 그리기:** `SIT`을 바탕으로 앞발에 뼈 달린 고기를 든다. 고기를 공룡 그림 안에 함께 그려서, 왼쪽을 볼 때도 자동으로 뒤집히게 한다.
  - `eat_1`: 입을 벌리고 고기가 온전함, `eat_2`: 입을 다물고 한 입 먹은 고기
  - `eat_3`: 입을 벌리고 고기가 조금 남음, `eat_4`: 입을 다물고 뼈만 남음
  - 고기 색은 `PALETTE`에 `M`(고기)과 `m`(고기 그림자)을 추가하고, 뼈는 `W`를 쓴다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 그림 확인받기:** 움직이는 미리보기를 사용자에게 보여 준다.
- [ ] **6. 커밋 제안:** `고기를 주면 먹는 모습을 보여 주도록 먹는 그림 추가`

## 작업 2: 수치와 먹기 규칙

**파일:** `needs.py`, `test_needs.py` 생성, `pet.py`, `test_pet.py` 수정

**다음 작업에 제공하는 것:**
- `Needs(fullness: int = 80, mood: int = 80)`: 속성 `fullness`, `mood`, 함수 `update()`, `eat_meat()`, `cheer_up()`, `is_hungry() -> bool`, `is_bored() -> bool`
- `Pet.needs: Needs`
- `Pet.feed() -> None`: 고기를 준다.
- `Pet.show_status() -> None`: 80틱 동안 상태를 말하게 한다.
- `Pet.message() -> str | None`: 지금 말풍선에 쓸 글. 없으면 `None`

- [ ] **1. 실패하는 테스트 쓰기**

| 테스트 (`test_needs.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_fullness_drops_every_1200_ticks` | `update` 1199번, 이어서 1번 | `fullness`가 80, 이어서 79 |
| `test_mood_drops_every_1800_ticks` | `update` 1799번, 이어서 1번 | `mood`가 80, 이어서 79 |
| `test_needs_never_go_below_zero` | `Needs(0, 0)`, `update` 3600번 | 둘 다 0 |
| `test_needs_never_go_above_100` | `Needs(90, 98)`, `eat_meat()`, `cheer_up()` | 둘 다 100 |
| `test_meat_and_petting_amounts` | `Needs(10, 10)`, `eat_meat()`, `cheer_up()` | `fullness == 40`, `mood == 15` |
| `test_hungry_and_bored_below_30` | `Needs(30, 30)`, `Needs(29, 29)` | 둘 다 `False`, 둘 다 `True` |

| 테스트 (`test_pet.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_petting_improves_mood` | `needs = Needs(50, 50)`, `grab()`, `release(False)` | `mood == 55` |
| `test_dragging_does_not_improve_mood` | `needs = Needs(50, 50)`, `grab()`, `release(True)` | `mood == 50` |
| `test_needs_drop_while_sleeping` | `sleep`, `ticks_left=5000`, `update` 1200번 | `fullness == 79` |
| `test_feeding_wakes_and_eats` | `sleep`, `needs = Needs(50, 50)`, `feed()` | `state == "eat"`, `ticks_left == 40`, `fullness == 80` |
| `test_sits_after_eating` | `eat`, `ticks_left=1`, `update` 1번 | `state == "sit"` |
| `test_feeding_in_air_only_fills_stomach` | `jump`, `altitude=50`, `needs = Needs(50, 50)`, `feed()` | `state == "jump"`, `fullness == 80` |
| `test_can_be_grabbed_while_eating` | `eat`, `grab()`, `release(True)` | `state == "fall"` |
| `test_eating_images_play_in_order` | `eat`, `ticks_left`가 40, 30, 20, 10 | `eat_1`, `eat_2`, `eat_3`, `eat_4` |
| `test_hungry_message_comes_and_goes` | `walk`, `needs = Needs(29, 80)`, `age`가 600, 679, 680 | `크앙... 배고파`, `크앙... 배고파`, `None` |
| `test_picks_random_message_when_hungry_and_bored` | `Needs(20, 20)`, `age=599`, `random.random`이 0.0 또는 0.9, `update` 1번 | `크앙... 배고파`, `심심해...` |
| `test_message_does_not_change_while_shown` | `Needs(20, 20)`, `age=599`, `update` 80번 | 나온 글이 한 가지 |
| `test_only_says_what_is_lacking` | `Needs(29, 80)`, `Needs(80, 29)` | 뽑기와 상관없이 부족한 것만 말함 |
| `test_quiet_while_sleeping` | `sleep`, `Needs(0, 0)`, `age=600` | `None` |
| `test_status_message_disappears` | `sleep`, `show_status()`, `update` 80번 | 처음에는 `배부름 80\n기분 80`, 끝나면 `None` |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'needs'`
- [ ] **3. `needs.py` 구현:** "수치 규칙" 표의 숫자는 파일 위쪽에 이름 있는 값으로 둔다. 처음 값은 `START_FULLNESS = 80`, `START_MOOD = 80`이다.
- [ ] **4. `pet.py` 구현:**
  - `DURATIONS["eat"] = (40, 40)`, `NEXT_STATES["eat"] = ("sit",)`, `STEPS["eat"] = 0`
  - `update`는 상태와 상관없이 매번 `needs.update()`를 부르고, `status_ticks`가 0보다 크면 1 줄인다.
  - `release`에서 `happy`가 될 때만 `needs.cheer_up()`을 부른다.
- [ ] **5. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **6. 커밋 제안:** `공룡을 돌볼 이유가 생기도록 배부름과 기분 수치 추가`

## 작업 3: 말풍선과 메뉴

**파일:** `main.py` 수정

**사용하는 것:** 작업 2의 `feed`, `show_status`, `message`

- [ ] **1. 말풍선 만들기:** 하트 자리(72픽셀)에 말풍선을 그린다. `HEART_SPACE`는 이제 하트만 쓰지 않으므로 이름을 `TOP_SPACE`로 바꾼다.
  - 글: `("맑은 고딕", -15, "bold")`, 색은 외곽선과 같은 `#22301f`, 가운데 정렬. 크기를 음수로 쓰면 픽셀 단위가 된다.
  - 배경: 글 둘레에 여백 6픽셀을 둔 `#f4f1e4` 사각형과 3픽셀 외곽선, 아래쪽 가운데에 작은 꼬리. 배경이 불투명해서 글자 가장자리에 자홍색이 비치지 않는다.
  - 글, 배경, 꼬리에 `"bubble"` 태그를 붙여 한꺼번에 보이고 숨긴다. 꼬리의 끝은 항상 `y=70`에 두고, 글의 크기에 맞춰 위로 커진다.
- [ ] **2. `draw()`에서 보여 주기:** `pet.message()`가 바뀌었을 때만 말풍선을 다시 그린다. `None`이면 숨긴다.
- [ ] **3. 메뉴 추가:** `고기 주기`(`pet.feed`), `상태 보기`(`pet.show_status`), 구분선, `종료` 순서로 놓는다.
- [ ] **4. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 직접 실행해서 확인:** `py main.py`
  - 우클릭 → `고기 주기`: 앉아서 고기를 먹고 `냠냠!`이 뜬다.
  - 우클릭 → `상태 보기`: 두 수치가 4초 동안 보인다. 고기를 주거나 쓰다듬은 뒤 다시 보면 올라 있다.
  - 배고픈 모습은 처음부터 기다리면 50분쯤 걸린다. `needs.py`의 `START_FULLNESS`를 잠깐 `20`으로 바꿔 실행하면 30초 안에 볼 수 있다. 확인한 뒤 `80`으로 되돌린다.
- [ ] **6. 커밋 제안:** `공룡의 상태를 알 수 있도록 말풍선과 돌보기 메뉴 추가`
