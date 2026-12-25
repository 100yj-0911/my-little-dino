# 2단계: 걷기, 달리기, 점프, 앉기, 자기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡이 작업 표시줄 위를 걷고, 가끔 달리고 점프하고, 앉아서 쉬거나 잔다. 깨어 있을 때는 눈을 깜빡인다.

**구조:** 공룡의 행동 규칙은 `pet.py`에 두고 `tkinter`를 쓰지 않는다. `main.py`는 0.05초마다 공룡에게 "다음 순간"을 물어보고 그 결과를 화면에 그리기만 한다. 이렇게 나누면 창을 띄우지 않고도 행동을 테스트할 수 있다.

**기술:** Python 3.14, `tkinter`, `random`, `unittest`. 그림 제작과 테스트에만 Pillow를 쓴다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 그림은 24×24칸이고, 반투명한 점과 투명색(`#ff00ff`)을 쓰지 않는다.
- 드래그, 쓰다듬기, 수치, 저장은 이번 단계에 넣지 않는다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **애니메이션:** 조금 다른 그림을 번갈아 보여 주면 움직이는 것처럼 보인다.
- **상태(state):** 공룡이 지금 하는 일. `walk`, `run`, `jump`, `sit`, `sleep` 중 하나이고, 시간이 다 되면 다음 상태로 바뀐다. 이런 구조를 상태 기계(state machine)라고 하고 게임 캐릭터에 자주 쓴다.
- **속도와 중력:** 점프할 때 위로 올라가는 속도를 매 틱 조금씩 줄인다. 속도가 0보다 작아지면 저절로 내려와서 포물선이 된다.
- **`root.after(50, 함수)`:** 50ms(0.05초) 뒤에 함수를 불러 달라는 예약. `while`과 `time.sleep`으로 반복하면 `mainloop`가 멈춰서 우클릭도 안 된다.

## 행동 규칙

| 상태 | 지속 시간 | 한 틱에 움직이는 거리 | 다음 상태 |
|---|---|---|---|
| `walk` 걷기 | 3~8초 | 4픽셀 | 걷기, 앉기, 달리기 중 하나 (각 1/3) |
| `run` 달리기 | 2~4초 | 10픽셀 | 걷기 |
| `jump` 점프 | 땅에 닿을 때까지 | 10픽셀 | 달리던 중으로 돌아감 |
| `sit` 앉기 | 2~5초 | 0 | 걷기 2/3, 자기 1/3 |
| `sleep` 자기 | 8~15초 | 0 | 앉기 |

- 0.05초를 1틱(tick)으로 센다.
- 화면 끝에 닿으면 돌아선다. 걷기를 새로 시작할 때 방향을 무작위로 고르고, 달리다가 걷기로 바뀔 때는 방향을 유지한다.
- 달리는 동안 한 틱마다 1/100 확률로 점프한다. 처음 올라가는 속도는 20, 중력은 3이라서 15틱(0.75초) 동안 최고 77픽셀까지 뛴다.
- 걷는 그림 `walk_1`~`walk_4`를 걸을 때는 3틱, 달릴 때는 2틱마다 순서대로 넘긴다. 점프 중에는 `walk_1`을 보여 준다.
- 40~100틱(2~5초)마다 3틱(0.15초) 동안 눈을 감는다. 자는 동안에는 깜빡이지 않는다.

## 놓치기 쉬운 상황 (Review Focus)

- 실행 중에 해상도가 낮아지거나 작업 표시줄이 옮겨짐: 앉거나 자는 중이어도 공룡이 화면 안으로 돌아와야 한다. → 작업 2 테스트, 작업 3에서 매 틱 작업 영역 확인
- 화면 끝에 닿음: 밖으로 나가거나 끝에서 떨지 않고 돌아서야 한다. → 작업 2 테스트
- 왼쪽으로 걸음: 뒷걸음질하지 않고 왼쪽을 봐야 한다. → 작업 1 테스트
- 점프하는 중에 화면 끝에 닿음: 공중에 멈추지 않고 돌아서서 착지해야 한다. → 작업 2 테스트
- 걷는 도중에 종료함: 에러 없이 꺼져야 한다. → 작업 3 직접 확인

## 작업 1: 새 그림과 좌우 뒤집기

**파일:** `tools/draw_dino.py`, `sprites.py`, `test_sprites.py` 수정, `images`에 PNG 생성

**다음 작업에 제공하는 것:** `load_sprite(name: str, facing_left: bool = False) -> tk.PhotoImage`, 그림 이름 `stand`, `walk_1`~`walk_4`, `sit`, `sleep`, 눈을 감은 `walk_1_blink`~`walk_4_blink`, `sit_blink` (모두 오른쪽을 봄)

- [ ] **1. 테스트 고치기** (`test_sprites.py`): 그림을 검사하는 테스트 3개가 모든 그림을 `subTest`로 확인한다. 추가하는 테스트:
  - `test_facing_left_mirrors_image`: 왼쪽을 보는 그림의 눈 위치가 좌우로 뒤집힘
  - `test_blink_closes_eye_without_changing_shape`: 눈을 감은 그림에는 눈 흰자 색이 없고, 투명한 칸의 모양은 원래 그림과 같음
- [ ] **2. 실패 확인:** `py -m unittest -v`
- [ ] **3. 그림 그리기** (`tools/draw_dino.py`)
  - 걷기: 발을 디딘 `walk_1`, `walk_3`은 몸이 낮고, 발이 지나가는 `walk_2`, `walk_4`는 몸이 한 칸 높다. 앞으로 디딘 발이 다음 그림에서 몸을 받친다.
  - 눈 감기: `close_eyes(rows)`가 뜬 그림의 눈 부분만 바꿔서 만든다. 따로 그리지 않는다.
- [ ] **4. `load_sprite` 구현:** `facing_left`면 `subsample(-1, 1)`로 좌우를 뒤집는다.
- [ ] **5. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **6. 그림 확인받기:** 움직이는 미리보기를 사용자에게 보여 주고, 마음에 들 때까지 고친다.
- [ ] **7. 커밋 제안:** `공룡이 역동적으로 움직이도록 걷기 동작과 눈 감은 그림 추가`

## 작업 2: 행동 규칙

**파일:** `pet.py`, `test_pet.py` 생성

**다음 작업에 제공하는 것:**
- `TICK_MS = 50`
- `Pet(x: int)`: 속성 `x`, `altitude`(땅에서 떠 있는 높이, 처음 0), `rise_speed`, `state`(처음 `walk`), `direction`(오른쪽 `1`, 왼쪽 `-1`), `ticks_left`, `blink_timer`, `age`(1씩 늘어나는 틱 수, 그림을 순서대로 넘기는 데 쓴다)
- `Pet.update(min_x: int, max_x: int) -> None`: 한 틱만큼 행동한다.
- `Pet.sprite_name() -> str`: 지금 보여 줄 그림 이름

- [ ] **1. 실패하는 테스트 쓰기** (`test_pet.py`). `make_pet(**values)`는 `Pet(100)`에 `direction=1`, `ticks_left=1000`, `blink_timer=1000`을 넣고 `values`로 바꿔 돌려주는 도우미 함수다. 무작위 점프가 끼어들지 않게 달리기 테스트에서는 `pet.random.random`이 `1.0`을 돌려주게 `mock.patch`한다.

| 테스트 | 준비 | `update(0, 1000)` 뒤에 기대하는 값 |
|---|---|---|
| `test_walks_in_its_direction` | `walk` | `x == 104` |
| `test_runs_faster_than_walking` | `run` | `x == 110` |
| `test_turns_around_at_right_edge` | `walk`, `x=998` | `x == 1000`, `direction == -1` |
| `test_turns_around_at_left_edge` | `walk`, `x=3`, `direction=-1` | `x == 0`, `direction == 1` |
| `test_does_not_move_while_sitting` | `sit` | `x == 100` |
| `test_comes_back_when_screen_gets_smaller_while_sleeping` | `sleep`, `x=1500` | `x == 1000` |
| `test_sits_after_sleeping` | `sleep`, `ticks_left=1` | `state == "sit"`, `ticks_left`는 40~100 |
| `test_keeps_direction_when_run_ends` | `run`, `ticks_left=1`, `direction=-1` | `state == "walk"`, `direction == -1` |
| `test_sometimes_jumps_while_running` | `run`, `random.random`은 `0.0` | `state == "jump"` |
| `test_jump_goes_up_and_lands` | `jump`, `rise_speed=20` | 15번 부르는 동안 최고 `altitude == 77`, 끝나면 `altitude == 0`, `state == "run"` |
| `test_jump_turns_around_at_edge` | `jump`, `x=998`, `rise_speed=20` | `x == 1000`, `direction == -1`, `altitude == 20` |
| `test_walk_images_play_in_order` | `walk`, `age=0` | 12번 부르며 모은 이름에서 연속 중복을 빼면 `walk_1`→`walk_2`→`walk_3`→`walk_4`→`walk_1` |
| `test_blinks_for_three_ticks` | `sit`, `blink_timer=4` | 4번 부르며 모은 이름이 `sit_blink` 3번, `sit` 1번 |
| `test_does_not_blink_while_sleeping` | `sleep`, `blink_timer=2` | 이름이 `sleep` |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'pet'`
- [ ] **3. `pet.py` 구현:** 위의 "행동 규칙" 표를 그대로 담는다.

```python
DURATIONS = {"walk": (60, 160), "run": (40, 80), "sit": (40, 100), "sleep": (160, 300)}  # 틱
NEXT_STATES = {
    "walk": ("walk", "sit", "run"),
    "run": ("walk",),
    "sit": ("walk", "walk", "sleep"),
    "sleep": ("sit",),
}
STEPS = {"walk": 4, "run": 10, "jump": 10, "sit": 0, "sleep": 0}  # 픽셀
```

  `update`의 순서:
  1. `age`를 1 늘리고 `blink_timer`를 1 줄인다. `blink_timer`가 0이면 `random.randint(40, 100)`으로 다시 정한다. 1~3이면 눈을 감은 때다.
  2. 점프 중이면 `altitude += rise_speed`, `rise_speed -= 3`. `altitude`가 0 이하면 0으로 맞추고 `run`으로 돌아간다. 점프 중에는 `ticks_left`를 줄이지 않는다.
  3. 점프 중이 아니면 `ticks_left`를 1 줄이고, 0이면 다음 상태로 바꾼다. 계속 `run`이면 `random.random() < 0.01`일 때 `rise_speed = 20`으로 점프를 시작한다.
  4. `x`를 `direction * STEPS[state]`만큼 옮기고 `min_x`~`max_x` 안으로 넣는다. 움직이는 상태로 끝에 닿았으면 안쪽을 보게 한다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 커밋 제안:** `공룡이 스스로 행동하도록 걷기, 달리기, 점프, 쉬기 규칙 추가`

## 작업 3: 창에 연결하기

**파일:** `main.py` 수정

**사용하는 것:** 작업 1의 `load_sprite`, 작업 2의 `TICK_MS`, `Pet`, 기존 `get_work_area`, `start_position`

- [ ] **1. 그림 미리 불러오기:** 시작할 때 `stand`를 뺀 모든 그림의 양쪽 방향을 모두 불러와 `sprites[(name, direction)]` dict에 담는다. 틱마다 파일을 읽지 않기 위해서다.
- [ ] **2. `main` 안에 `tick()` 만들기:** 순서는 `get_work_area()` 다시 확인 → `pet.update(left, right - width)` → `canvas.itemconfigure`로 그림 바꾸기 → `root.geometry(f"+{pet.x}+{bottom - height - pet.altitude}")` → `root.after(TICK_MS, tick)`. 첫 `tick()`은 `mainloop()` 직전에 부른다.
- [ ] **3. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **4. 직접 실행해서 확인:** `py main.py`
  - 움직이는 방향을 바라보고, 화면 양쪽 끝에서 돌아선다.
  - 가끔 달리고 점프하며, 깨어 있을 때 눈을 깜빡인다.
  - 1~2분 지켜보면 앉는 모습이 보인다. 자는 모습은 더 가끔 나온다.
  - 걷는 도중에 우클릭 → `종료`를 눌러도 터미널에 에러가 없다.
- [ ] **5. 커밋 제안:** `공룡이 바탕화면을 돌아다니도록 행동 규칙을 창에 연결`
