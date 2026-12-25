# 5단계: 알에서 어른까지 성장 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡이 알에서 깨어나 아기, 어린이, 어른으로 자란다. 잘 돌본 시간만큼만 자란다.

**구조:** 몇 단계인지와 얼마나 자랐는지는 새 파일 `growth.py`의 `Growth`가 맡고, `Pet`이 하나 가진다. 단계마다 그림의 이름과 크기만 달라지고, 걷기와 집기 같은 규칙은 그대로 쓴다.

**기술:** Python 3.14, `tkinter`, `unittest`. 그림 제작과 테스트에만 Pillow를 쓴다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 그림은 24×24칸이고, 반투명한 점과 투명색(`#ff00ff`)을 쓰지 않는다.
- 고기 개수, 퀘스트, 떨어지는 속도 변경은 6단계에서, 저장은 7단계에서 한다. 저장이 생기기 전에는 켤 때마다 알에서 시작한다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **시험용 배속(`GROWTH_SPEED`):** 어른까지 7시간 넘게 걸려서 그대로는 확인할 수 없다. 이 숫자를 `100`으로 바꾸면 100배 빨리 자란다. 공유하기 전에는 `1`로 되돌린다.
- **기준점(anchor):** 그림을 놓을 때 어느 점을 기준으로 할지 정한다. 발바닥 가운데(`"s"`)를 기준으로 하면 그림 크기가 달라져도 발이 항상 땅에 닿는다.

## 성장 규칙

| 단계 | 이름 | 다음 단계까지 | 자라는 조건 | 그림 | 크기 |
|---|---|---|---|---|---|
| `egg` | 알 | 12000틱(약 10분) | 항상 | `egg_...` | 6배 |
| `baby` | 아기 | 144000틱(약 2시간) | 배부름과 기분이 모두 50 이상 | `baby_...` | 6배 |
| `child` | 어린이 | 360000틱(약 5시간) | 배부름과 기분이 모두 50 이상 | 지금 그림 | 5배 |
| `adult` | 어른 | 없음 | | 지금 그림 | 6배 |

- **알:** 걷지 않고 제자리에서 가끔 흔들린다. 50%부터 금이 가고, 80%부터 금이 커진다. 집고 떨어뜨릴 수 있다. 배부름과 기분은 떨어지지 않고, 고기를 줄 수 없다.
- **품기:** 알을 쓰다듬으면 600틱(약 30초)만큼 빨리 자란다. 1분(1200틱)에 한 번만 효과가 있고, 하트는 항상 뜬다.
- **아기:** 어른의 절반 속도(2픽셀)로 걷고, 달리거나 점프하지 않는다.
- **깨어나기 `hatch`:** 3초(60틱) 동안 `hatch_1`, `hatch_2`를 보여 주고 `삐약... 아니, 크앙!`라고 말한다.
- **자라기 `grow`:** 2초(40틱) 동안 5틱마다 전 모습과 새 모습을 번갈아 보여 주고 어린이가 되면 `나 이제 뛸 수 있어!`, 어른이 되면 `크아앙!`이라고 말한다. 얼마나 자랐는지 말로 설명하지 않는다.
- 집혀 있거나 공중에 있으면 땅에 내려온 뒤에 자란다.
- **상태 보기:** 알은 `알 40%`, 그다음은 `아기 40%`와 배부름, 기분을 세 줄로 보여 준다. 자라는 조건이 안 되면 `아기 40% (멈춤)`, 어른은 `어른`으로 쓴다.

## 놓치기 쉬운 상황 (Review Focus)

- 집고 있는 동안 자랄 때가 됨: 손에서 빠져나가지 않고, 내려놓은 뒤에 자라야 한다. → 작업 2 테스트
- 알을 계속 클릭함: 순식간에 깨어나지 않아야 한다. → 작업 2 테스트
- 알을 떨어뜨리거나 쓰다듬음: 공룡처럼 앉거나 걷지 않고 알로 돌아와야 한다. → 작업 2 테스트
- 돌보지 않음: 자란 정도가 줄거나 어려지지 않고 멈추기만 해야 한다. → 작업 2 테스트
- 작은 아기나 어린이가 말함: 말풍선과 하트가 머리에서 너무 멀리 떠 있지 않아야 한다. → 작업 3 확인

## 작업 1: 알과 아기 그림

**파일:** `tools/draw_dino.py`, `test_sprites.py` 수정, `images`에 PNG 생성

**다음 작업에 제공하는 것** (모두 24×24칸, 오른쪽을 봄):
- 알: `egg_1`(멀쩡함), `egg_2`(금이 감), `egg_3`(금이 큼)과 각각의 `_left`, `_right`(기울어짐)
- 깨어나기: `hatch_1`(껍데기 틈으로 눈만 보임), `hatch_2`(머리에 껍데기를 쓰고 나옴)
- 아기: `baby_stand`, `baby_walk_1`~`baby_walk_4`, `baby_sit`, `baby_held`와 각각의 `_blink`, `baby_sleep`, `baby_eat_1`~`baby_eat_4`
- 자기 (어른과 아기 모두): `sleep`(내쉼), `sleep_in`(들이쉼), `sleep_bubble_1`~`sleep_bubble_4`(콧방울), `sleep_pop`(터짐). 잘 때마다 1/2 확률로 콧방울이 나오고, 깨어나기 직전에 터진다.

- [ ] **1. 테스트 고치기** (`test_sprites.py`): 위의 이름을 `DINO_NAMES`와 `BLINKING_NAMES`에 추가한다.
- [ ] **2. 실패 확인:** `py -m unittest -v`
- [ ] **3. 그림 그리기**
  - 알: 크림색 바탕에 올리브색 점무늬. 가로 12칸, 세로 14칸쯤으로 맨 아래 줄에 닿는다. 기울어진 알은 새로 그리지 않고 윗줄을 옆으로 밀어서 만든다.
  - 아기: 높이 14칸쯤. 머리가 몸보다 크고 눈이 크며, 등의 돌기는 한 개만 있고 꼬리가 짧다. 색은 어른과 같다.
  - 아기의 눈 감은 그림과 고기 먹는 그림은 기존 `close_eyes`와 `overlay`로 만든다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 그림 확인받기:** 알에서 어른까지 이어지는 미리보기를 사용자에게 보여 준다.
- [ ] **6. 커밋 제안:** `알에서부터 키울 수 있도록 알과 아기 그림 추가`

## 작업 2: 성장 규칙

**파일:** `growth.py`, `test_growth.py` 생성, `needs.py`, `pet.py`, `test_needs.py`, `test_pet.py` 수정

**다음 작업에 제공하는 것:**
- `Growth(stage: str = "egg", ticks: int = 0)`: 속성 `stage`, `ticks`, 함수 `update(well_cared: bool)`, `warm()`, `is_ready() -> bool`, `advance()`, `percent() -> int`
- `STAGE_NAMES = {"egg": "알", "baby": "아기", "child": "어린이", "adult": "어른"}`
- `Needs.is_well() -> bool`: 배부름과 기분이 모두 50 이상
- `Pet.growth: Growth`
- `Pet.sprite_name() -> str`: 단계에 맞는 그림 이름, `Pet.sprite_scale() -> int`: `child`의 모습이면 5, 아니면 6

- [ ] **1. 실패하는 테스트 쓰기.** `test_pet.py`의 `make_pet`은 `growth=Growth("adult")`를 기본으로 넣어서 기존 테스트가 그대로 통과하게 한다.

| 테스트 (`test_growth.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_egg_is_ready_after_12000_ticks` | `update(False)` 11999번, 이어서 1번 | `is_ready()`가 `False`, 이어서 `True` |
| `test_baby_grows_only_when_well_cared` | `Growth("baby", 100)`, `update(False)`, `update(True)` | `ticks`가 100, 이어서 101 |
| `test_advance_goes_through_all_stages` | 알에서 `advance()` 3번 | `baby`, `child`, `adult`, 매번 `ticks == 0` |
| `test_adult_is_never_ready` | `Growth("adult")`, `update(True)` 10번 | `is_ready()`가 `False`, `percent() == 100` |
| `test_warming_works_once_a_minute` | `warm()` 5번, `update(False)` 1200번, `warm()` | `ticks`가 600, 이어서 1800, 이어서 2400 |
| `test_warming_only_helps_eggs` | `Growth("baby")`, `warm()` | `ticks == 0` |
| `test_percent` | `Growth("egg", 6000)`, `Growth("egg", 99999)` | 50, 100 |

| 테스트 (`test_pet.py`) | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_new_pet_is_an_egg` | `Pet(100)`, `update` 200번 | `state == "egg"`, `x == 100` |
| `test_egg_does_not_get_hungry` | 알, `update` 1800번 | 배부름과 기분이 80 |
| `test_petting_egg_warms_it` | 알, `grab()`, `release(False)` | `state == "happy"`, `growth.ticks == 600`, 기분은 그대로 |
| `test_egg_stays_egg_after_falling_or_petting` | 알을 떨어뜨리거나 쓰다듬고 200번 `update` | `state == "egg"` |
| `test_egg_cannot_eat` | 알, `Needs(50, 50)`, `feed()` | `state == "egg"`, 배부름 50 |
| `test_egg_hatches_into_baby` | `Growth("egg", 11999)`, `update` 1번, 이어서 60번 | `state == "hatch"`, `stage == "baby"`, 이어서 `sit` |
| `test_child_grows_into_adult` | `Growth("child", 359999)`, `sit`, `update` 1번 | `state == "grow"`, `stage == "adult"`, 글은 `크아앙!` |
| `test_waits_to_grow_until_put_down` | `Growth("baby", 143999)`, `grab()`, `drag_to`로 공중에서 `update` 10번, `release(True)` 뒤 착지 | 들고 있는 동안 `baby`, 착지한 뒤 `child` |
| `test_baby_walks_slowly_and_never_runs` | 아기, `walk`에서 `update` 1번, `walk`가 끝날 때 `random.choice`가 `run`을 고름 | `x`가 2 늘어남, `state == "walk"` |
| `test_stage_images` | 알 0%, 50%, 80%, 아기 `sit`, 어린이 `sit` | `egg_1`, `egg_2`, `egg_3`으로 시작, `baby_sit`, `sit`과 크기 5 |
| `test_growing_flickers_between_sizes` | 어른이 되는 `grow` 40틱 동안의 `sprite_scale()` | 5와 6이 모두 나오고 마지막은 6 |
| `test_status_shows_growth` | 알 40%, 아기 40%(잘 돌봄), 아기 40%(`Needs(49, 80)`), 어른 | `알 40%`, `아기 40%\n배부름 80\n기분 80`, 첫 줄 `아기 40% (멈춤)`, 첫 줄 `어른` |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'growth'`
- [ ] **3. `growth.py` 구현:** 규칙 표의 숫자와 `GROWTH_SPEED = 1`을 파일 위쪽에 둔다. `update`는 `GROWTH_SPEED`만큼 더하고, 다음 단계에 필요한 틱을 넘지 않게 한다.
- [ ] **4. `needs.py`, `pet.py` 구현:**
  - 새 상태 `egg`, `hatch`, `grow`를 표에 추가한다. 알이면 `_change_state()`가 항상 `egg`로 간다. `hatch`와 `grow`가 끝나면 `sit`으로 간다.
  - `update`에서 `growth.is_ready()`이고, `altitude == 0`이고, `held`, `fall`, `jump`가 아니면 자란다.
  - 알의 흔들림: 80틱마다 처음 16틱 동안 4틱씩 가운데, 왼쪽, 가운데, 오른쪽 그림을 보여 준다.
- [ ] **5. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **6. 커밋 제안:** `돌본 만큼 자라도록 성장 단계와 규칙 추가`

## 작업 3: 화면에 연결하기

**파일:** `main.py`, `sprites.py`, `test_sprites.py` 수정

**사용하는 것:** 작업 2의 `sprite_name`, `sprite_scale`, `growth`

- [ ] **1. 크기를 고를 수 있게 하기:** `load_sprite(name, facing_left=False, scale=SCALE)`로 바꾸고, `scale=5`일 때 120×120이 되는 테스트를 추가한다. `load_all_sprites()`의 키는 `(이름, 방향, 크기)`로 바꾼다. 5배 그림은 `egg_`, `hatch_`, `baby_`로 시작하지 않는 것만 만든다.
- [ ] **2. 발을 기준으로 놓기:** 공룡 그림을 `anchor="s"`로 창의 맨 아래 가운데에 놓는다.
- [ ] **3. 말풍선 자리 넓히기:** 상태가 세 줄이 되므로 `TOP_SPACE`를 72에서 96으로 늘린다. 말풍선 꼬리와 하트의 시작 높이는 `HEAD_DROP = {"egg": 60, "hatch": 36, "baby": 48, "child": 24, "adult": 0}`만큼 내려서 머리 가까이에 띄운다. 숫자는 실제 그림을 보고 맞춘다.
- [ ] **4. 메뉴:** 알일 때는 `고기 주기`를 누를 수 없게 흐리게 표시한다. 메뉴를 열 때마다 확인한다.
- [ ] **5. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **6. 직접 실행해서 확인:** `growth.py`의 `GROWTH_SPEED`를 잠깐 `100`으로 바꾸고 `py main.py`
  - 알은 6초쯤, 아기는 1분 12초쯤, 어린이는 3분쯤 뒤에 다음 단계가 된다.
  - 각 단계에서 집기, 쓰다듬기, `상태 보기`를 해 본다.
  - 확인한 뒤 `1`로 되돌린다.
- [ ] **7. 커밋 제안:** `공룡이 자라는 모습을 볼 수 있도록 성장 단계를 화면에 연결`
