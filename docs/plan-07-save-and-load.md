# 7단계: 저장하고 불러오기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 공룡을 껐다 켜도 성장, 배부름, 기분, 고기, 퀘스트가 그대로 이어진다.

**구조:** 파일을 읽고 쓰는 일은 새 파일 `save.py`가 맡는다. `Pet`은 파일에 대해 모르고, `main.py`가 `Pet`을 만든 다음 `save.py`에 넘겨 저장된 값을 채운다.

**기술:** Python 3.14, `json`, `pathlib`, `unittest`, `tempfile` (모두 Python 기본 포함)

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 저장 위치는 `%APPDATA%\DinoPet\save.json`이다.
- 앱이 꺼져 있는 동안에는 수치가 떨어지지 않고, 자라지도 않고, 퀘스트를 기다리는 시간도 가지 않는다.
- 저장 파일의 내용이 깨져도 앱은 켜져야 한다.
- 테스트와 Claude가 하는 실행 확인은 임시 폴더에 저장한다. 사용자의 실제 저장 파일을 건드리지 않기 위해서다. 화면은 찍지 않는다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **JSON:** 데이터를 글로 저장하는 형식. Python의 dict와 거의 똑같이 생겼고, 메모장으로도 읽을 수 있다.
- **`%APPDATA%`:** Windows가 프로그램들의 데이터를 두라고 정해 둔 폴더. Python에서는 `os.environ["APPDATA"]`로 위치를 알 수 있다.
- **예외 처리(`try`/`except`):** 파일이 없거나 깨졌을 때 앱이 멈추는 대신 할 일을 정한다.
- **임시 파일에 쓰고 바꿔치기:** 저장하는 도중에 컴퓨터가 꺼지면 반만 써진 파일이 남는다. 다른 이름으로 끝까지 쓴 다음 이름을 바꾸면, 예전 파일이나 새 파일 중 하나는 항상 온전하다.

## 저장하는 값

```json
{
  "needs": {"fullness": 72, "mood": 55, "ticks": 300, "petting_wait": 4200},
  "growth": {"stage": "baby", "ticks": 57600, "warm_wait": 0},
  "meat": 2,
  "quests": {"current": "pet", "count": 3, "wait": 0, "last": "drop"}
}
```

- 이름은 각 클래스의 속성 이름과 같다. 기다리는 시간도 저장해야 껐다 켜서 바로 다시 쓰다듬는 꼼수가 통하지 않는다.
- 공룡의 위치, 하던 행동, 상태창이 열려 있었는지는 저장하지 않는다. 다시 켜면 화면 가운데에서 알은 `egg`, 나머지는 `sit`으로 시작한다.

## 저장 규칙

- **저장할 때:** 30초마다, 그리고 `종료`나 `Alt+F4`로 끌 때. 컴퓨터가 갑자기 꺼져도 최대 30초 분량만 잃는다.
- **불러올 때:** 앱을 켤 때 한 번.
- **파일이 없을 때:** 새 알로 시작한다.
- **다른 프로그램이 파일을 쓰고 있어서 열 수 없을 때:** 새 알로 시작하면 멀쩡한 기록을 덮어쓰므로, 안내 창을 띄우고 앱을 끈다.
- **내용이 깨졌을 때:** 새 알로 시작하되, 문제가 생긴 파일은 지우지 않고 `save_broken_1.json`, `save_broken_2.json`처럼 번호를 붙인 이름으로 이름을 바꿔 남긴다. 몇 시간 키운 기록을 새 알로 덮어쓰지 않기 위해서다.
- **숫자가 범위를 벗어났을 때:** 가까운 끝값으로 맞춘다. 배부름과 기분은 0~100, 고기는 0~5, 성장은 0~그 단계에 필요한 틱, 기다리는 시간은 0~그 항목의 최댓값, 퀘스트 횟수는 0~목표보다 1 작은 수다.
- **단계나 퀘스트 이름이 모르는 이름일 때:** 읽을 수 없는 파일로 본다.
- **저장에 실패했을 때:** 공룡은 계속 움직이고, 다음 저장 때 다시 시도한다. `종료`를 누른 때라면 그대로 꺼진다.

## 놓치기 쉬운 상황 (Review Focus)

- 처음 실행해서 폴더와 파일이 없음: 에러 없이 켜지고, 저장할 때 폴더가 만들어져야 한다. → 작업 1 테스트
- 저장 파일이 깨짐: 새 알로 켜지고, 깨진 파일은 남아 있어야 한다. 값이 반만 적용되면 안 된다. → 작업 1 테스트
- 아기부터 어른까지 불러옴: 알의 상태(`egg`)로 시작하면 다음 행동을 고를 때 오류가 난다. → 작업 1 테스트
- 저장할 수 없는 상황에서 `종료`를 누름: 꺼지지 않고 남아 있으면 안 된다. → 작업 1 테스트, 작업 2 확인
- 시험용 배속으로 실행함: 실제로 키우던 공룡이 순식간에 자라 버린다. → 아래 시험용 실행 방법

## 작업 1: 저장 파일 읽고 쓰기

**파일:** `save.py`, `test_save.py` 생성

**다음 작업에 제공하는 것:**
- `SAVE_PATH: Path` (`%APPDATA%\DinoPet\save.json`)
- `load_pet(pet: Pet, path: Path) -> None`: 저장된 값을 `pet`에 채운다. 문제가 있으면 `pet`을 그대로 둔다.
- `save_pet(pet: Pet, path: Path) -> None`

- [ ] **1. 실패하는 테스트 쓰기** (`test_save.py`). `setUp`에서 `tempfile.TemporaryDirectory`를 만들고, 그 안의 아직 없는 폴더를 가리키는 `self.path = 임시폴더 / "DinoPet" / "save.json"`을 쓴다.

| 테스트 | 준비와 행동 | 기대하는 값 |
|---|---|---|
| `test_everything_comes_back` | 위 예시의 값을 가진 공룡을 저장하고 새 `Pet`에 불러오기 | 11개 값이 모두 같음 |
| `test_new_egg_without_file` | 파일 없이 불러오기 | 알, 배부름 80, 고기 0, `save_broken_1.json`이 없음 |
| `test_broken_file_starts_new_egg_and_is_kept` | 내용이 `""`, `{"needs": `, `[]`, `{}`, 배부름이 `null`, 배부름이 `Infinity`, 단계가 `"dragon"`, 퀘스트가 `"fly"`, `quests`만 빠짐 (각각 `subTest`) | 모든 값이 새 알 그대로이고, `save_broken_1.json`의 내용이 원래와 같음 |
| `test_numbers_are_kept_in_range` | 배부름 999, 기분 -5, 고기 50, 아기의 성장 9999999, 쓰다듬기 횟수 99, 기다림 -1 | 100, 0, 5, 144000, 4, 0 |
| `test_loaded_dino_keeps_moving` | 아기, 어린이, 어른을 각각 불러와 `update` 2000번 | 오류가 없고, 불러온 직후 `state == "sit"` |
| `test_new_save_replaces_old_one` | 고기 1, 이어서 고기 3 저장 | 고기 3이고 폴더에 `save.json` 하나만 있음 |
| `test_failed_save_does_not_stop_the_app` | `DinoPet`이라는 이름의 파일을 먼저 만들어 폴더를 못 만들게 하고 저장 | 예외가 나지 않음 |

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'save'`
- [ ] **3. `save.py` 구현:**
  - `load_pet`: 새 `Needs`, `Growth`, `Quests`를 모두 만든 다음 마지막에 한꺼번에 `pet`에 넣는다. `FileNotFoundError`는 그대로 돌아가고, 다른 `OSError`는 `main.py`가 안내하도록 그대로 두며, `ValueError`, `KeyError`, `TypeError`, `OverflowError`는 파일 이름을 바꾸고 돌아간다. 깨진 JSON은 `ValueError`에 속한다.
  - `save_pet`: 폴더를 만들고(`mkdir(parents=True, exist_ok=True)`), 같은 폴더의 `save.tmp`에 쓴 다음 `replace(path)`로 바꾼다. `OSError`는 잡아서 넘어간다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 커밋 제안:** `키우던 공룡을 이어 가도록 저장 파일 읽고 쓰기 추가`

## 작업 2: 앱에 연결하기

**파일:** `main.py` 수정

**사용하는 것:** 작업 1의 `SAVE_PATH`, `load_pet`, `save_pet`

- [ ] **1. 불러오기:** `main()`에서 `Pet(x)`를 만든 바로 다음에 `load_pet(pet, SAVE_PATH)`를 부른다.
- [ ] **2. 30초마다 저장:** `SAVE_INTERVAL_MS = 30_000`. `tick()`과 따로 `save_regularly()`를 만들어 `root.after`로 반복한다. 첫 저장은 30초 뒤에 한다.
- [ ] **3. 종료할 때 저장:** `quit_app()`이 저장하고 `root.destroy()`를 부르게 하고, 메뉴의 `종료`에 연결한다.
- [ ] **4. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 실행 확인 (Claude):** `APPDATA`를 임시 폴더로 바꾼 채 앱을 켜서 확인한다.
  - 고기를 주고 `종료`한 뒤 다시 켜면 11개 값이 이어진다.
  - 저장 간격을 짧게 바꾸고 강제로 끄면 마지막 저장부터 이어진다.
  - 저장할 수 없게 해 두고 `종료`를 눌러도 꺼진다.
- [ ] **6. 직접 실행해서 확인 (사용자):** `py main.py`
  - `상태 보기`로 막대를 본 뒤 `종료`하고, 다시 켜서 같은지 본다.
  - 저장된 내용은 PowerShell에서 `Get-Content "$env:APPDATA\DinoPet\save.json"`으로 볼 수 있다.
- [ ] **7. 커밋 제안:** `껐다 켜도 공룡이 이어지도록 저장 기능 연결`

## 시험용 실행 방법

`GROWTH_SPEED`를 바꿔 시험할 때는 진짜 공룡이 자라 버리지 않도록 저장 위치를 임시 폴더로 바꾼다. 이 설정은 그 터미널 창에서만 유지된다.

```powershell
$env:APPDATA = "$env:TEMP\DinoPetTest"; py main.py
```
