# 3단계: 마우스로 집기, 떨어지기, 쓰다듬기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡을 마우스로 집어서 옮기고, 놓으면 중력으로 떨어지고, 가볍게 클릭하면 하트가 뜬다.

**구조:** 집힘, 떨어짐, 기뻐함을 `pet.py`에 새 상태로 추가한다. `main.py`는 마우스 이벤트를 받아 `Pet`의 함수를 부르기만 한다. 하트가 떠오를 자리는 창 위쪽을 72픽셀 늘려서 만든다. 늘어난 부분도 투명해서 뒤쪽 창을 그대로 클릭할 수 있다.

**기술:** Python 3.14, `tkinter`, `unittest`. 그림 제작과 테스트에만 Pillow를 쓴다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 그림에는 반투명한 점과 투명색(`#ff00ff`)을 쓰지 않는다.
- 배고픔과 기분 수치, 말풍선, 저장은 이번 단계에 넣지 않는다. 쓰다듬어도 아직 수치는 바뀌지 않는다.
- 주 모니터 안에서만 옮길 수 있다. 다른 모니터로 끌면 화면 끝에서 멈춘다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **마우스 이벤트 세 가지:** 누름(`<ButtonPress-1>`), 누른 채 움직임(`<B1-Motion>`), 뗌(`<ButtonRelease-1>`). 드래그는 이 셋을 이어서 만든다.
- **클릭과 드래그 구분:** 클릭할 때도 손이 조금 떨린다. 누른 곳에서 5픽셀 넘게 움직였을 때만 드래그로 본다.
- **잡은 위치 기억하기:** 누른 순간 마우스와 공룡 사이의 거리를 기억해야, 끌 때 공룡이 마우스 위치로 순간이동하지 않는다.

## 행동 규칙

| 상태 | 시작 | 하는 일 | 다음 상태 |
|---|---|---|---|
| `held` 집힘 | 마우스를 누름 | 제자리에 멈추고, 끌면 마우스를 따라감 | 뗄 때 정해짐 |
| `fall` 떨어짐 | 끌다가 놓음, 또는 공중에서 집었다 놓음 | 속도 0에서 시작해 중력 3으로 떨어짐 | 착지하면 앉기 |
| `happy` 기뻐함 | 땅에 있을 때 끌지 않고 클릭함 | 1.5초(30틱) 동안 앉아서 눈을 감고, 머리 위로 하트가 떠오름 | 앉기 |

- 걷기, 달리기, 점프, 앉기, 자기 중 언제든 집을 수 있다. 자는 공룡을 클릭하면 깨어나서 기뻐한다.
- 작업 표시줄보다 아래로는 끌 수 없다.
- 집혔을 때 땅에 있으면 `stand`, 공중에 있으면 `held` 그림을 보여 준다. 떨어질 때도 `held`를 쓴다. `happy`는 `sit_blink`를 쓴다.

## 놓치기 쉬운 상황 (Review Focus)

- 클릭하면서 손이 조금 떨림: 떨어지지 않고 쓰다듬기로 처리해야 한다. → 작업 3 테스트
- 점프하는 중에 클릭함: 공중에서 앉지 않고 떨어져서 착지해야 한다. → 작업 2 테스트
- 화면 옆이나 작업 표시줄 아래로 끎: 화면 밖으로 나가거나 땅 밑으로 들어가지 않아야 한다. → 작업 2 테스트
- 끄는 도중에 시간이 흐름: 손에 들린 채로 걷거나 떨어지지 않아야 한다. → 작업 2 테스트
- 하트가 뜬 동안 다시 클릭함: 하트가 처음부터 다시 떠올라야 한다. → 작업 2 테스트

## 작업 1: 집힌 그림과 하트

**파일:** `tools/draw_dino.py`, `test_sprites.py` 수정, `images`에 PNG 생성

**다음 작업에 제공하는 것:** 그림 이름 `held`, `held_blink`, `stand_blink`(24×24칸), `heart`(7×6칸, 6배로 키우면 42×36)

- [ ] **1. 테스트 고치기** (`test_sprites.py`): `BLINKING_NAMES`에 `stand`, `held`를 추가한다. 크기 테스트는 24×24 그림들과 `heart`의 `(7, 6)`을 따로 확인하고, 반투명과 투명색 검사에는 `heart`도 넣는다.
- [ ] **2. 실패 확인:** `py -m unittest -v`
- [ ] **3. 그림 그리기**
  - `held`: 머리와 몸은 `HIGH_BODY`를 쓰고, 두 다리가 아래로 축 늘어져 대롱거리는 모습. 눈은 뜨고 있다.
  - `heart`: 돌기와 같은 빨강(`R`), 외곽선(`O`), 흰 점(`W`) 하나로 반짝임을 준다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 그림 확인받기:** 미리보기를 사용자에게 보여 준다.
- [ ] **6. 커밋 제안:** `마우스로 집고 쓰다듬는 모습을 보여 주도록 집힌 그림과 하트 추가`

## 작업 2: 집기, 떨어지기, 기뻐하기 규칙

**파일:** `pet.py`, `test_pet.py` 수정

**다음 작업에 제공하는 것:**
- `Pet.grab() -> None`: `held`가 되고 `rise_speed`를 0으로 한다.
- `Pet.drag_to(x: int, altitude: int, min_x: int, max_x: int, max_altitude: int) -> None`: `x`는 `min_x`~`max_x`, `altitude`는 0~`max_altitude`로 맞춘다.
- `Pet.release(dragged: bool) -> None`: 끌지 않았고 `altitude`가 0이면 `happy`(30틱), 아니면 `fall`

- [ ] **1. 실패하는 테스트 쓰기** (`test_pet.py`)

| 테스트 | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_held_dino_stays_in_place` | `walk`에서 `grab()`, `drag_to(300, 200, 0, 1000, 800)`, `update` 50번 | `x == 300`, `altitude == 200`, `state == "held"` |
| `test_drag_stays_inside_screen` | `grab()`, `drag_to(1500, -40, 0, 1000, 800)`, 이어서 `drag_to(-50, 3000, 0, 1000, 800)` | `(1000, 0)`, 이어서 `(0, 800)` |
| `test_dropped_dino_falls_and_sits` | `grab()`, `drag_to(300, 200, 0, 1000, 800)`, `release(True)`, `update`를 착지할 때까지 | `altitude`가 한 번도 늘지 않고 0이 됨, `x == 300`, `state == "sit"` |
| `test_click_makes_dino_happy` | `sleep`에서 `grab()`, `release(False)` | `state == "happy"`, `ticks_left == 30` |
| `test_sits_after_being_happy` | `happy`, `ticks_left=1`, `update` 1번 | `state == "sit"` |
| `test_click_in_air_makes_dino_fall` | `jump`, `altitude=50`에서 `grab()`, `release(False)` | `state == "fall"` |
| `test_click_while_happy_starts_again` | `happy`, `ticks_left=5`에서 `grab()`, `release(False)` | `ticks_left == 30` |
| `test_mouse_images` | 각 상태의 `sprite_name()` | 땅의 `held`는 `stand`, 공중의 `held`와 `fall`은 `held`, `happy`는 `sit_blink` |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `'Pet' object has no attribute 'grab'`
- [ ] **3. `pet.py` 구현:** 표에 새 값을 더한다.
  - `DURATIONS["happy"] = (30, 30)`, `NEXT_STATES["happy"] = ("sit",)`, `NEXT_STATES["fall"] = ("sit",)`, `STEPS`의 `held`, `fall`, `happy`는 0
  - `update`: `held`면 시간과 높이를 바꾸지 않는다. `fall`은 `jump`와 같은 `_fly()`를 쓰고, 착지하면 `jump`는 `run`으로, `fall`은 `_change_state()`로 넘어간다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 커밋 제안:** `공룡과 놀 수 있도록 집기, 떨어지기, 기뻐하기 규칙 추가`

## 작업 3: 마우스와 하트 연결하기

**파일:** `main.py`, `test_main.py` 수정

**사용하는 것:** 작업 1의 `heart`, 작업 2의 `grab`, `drag_to`, `release`

- [ ] **1. 실패하는 테스트 쓰기** (`test_main.py`): `is_drag(dx: int, dy: int) -> bool`
  - `is_drag(5, -5)`는 `False`, `is_drag(6, 0)`과 `is_drag(0, -6)`은 `True`
- [ ] **2. 실패 확인 후 `is_drag` 구현:** `DRAG_DISTANCE = 5`, 가로나 세로로 5픽셀 넘게 움직였으면 `True`
- [ ] **3. 하트 자리 만들기:** `HEART_SPACE = 72`. 창과 `Canvas`의 높이를 `72 + 144`로 하고 공룡 그림을 `y=72`에 그린다. 창의 세로 위치는 늘어난 높이로 계산해서 발이 그대로 작업 표시줄 위에 닿게 한다.
- [ ] **4. `draw()` 나누기:** `tick()`에서 그림과 위치를 바꾸는 부분을 `draw()`로 옮긴다. 끌 때도 `draw()`를 불러서 0.05초를 기다리지 않고 바로 따라오게 한다.
- [ ] **5. 마우스 연결:**
  - 누름: 마우스 위치, `pet.x`, `pet.altitude`를 기억하고 `pet.grab()`
  - 움직임: 한 번이라도 `is_drag`면 그때부터 드래그로 보고, 누른 뒤 움직인 거리만큼 `pet.drag_to(...)`, 이어서 `draw()`
  - 뗌: `pet.release(dragged)`
- [ ] **6. 하트 그리기:** `happy`일 때만 가로 가운데에 하트를 보이고 `y = ticks_left * 2`로 놓는다. 60에서 0까지 천천히 떠오른다. 다른 상태에서는 `state="hidden"`으로 숨긴다.
- [ ] **7. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **8. 직접 실행해서 확인:** `py main.py`
  - 공룡을 끌면 바로 따라오고 다리가 대롱거린다. 놓으면 떨어져서 앉는다.
  - 가볍게 클릭하면 하트가 떠오른다. 자고 있을 때도 된다.
  - 공룡 주변의 투명한 곳을 클릭하면 뒤쪽 창이 클릭된다.
  - 우클릭 → `종료`가 그대로 된다.
- [ ] **9. 커밋 제안:** `공룡을 마우스로 만질 수 있도록 드래그와 쓰다듬기 연결`
