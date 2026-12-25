# 8단계: exe로 만들어 공유하기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** Python이 없는 Windows PC에서도 `MyLittleDino.exe` 하나만 더블클릭하면 공룡을 키울 수 있다.

**구조:** 앱 코드에는 한 번만 켜지게 하는 것과 화면 배율 설정만 더한다. exe는 `tools/build.py`을 실행하면 언제든 똑같이 다시 만들 수 있다.

**기술:** Python 3.14, PyInstaller 6.21.0 (이미 설치되어 있음), `ctypes`, 아이콘 제작에만 Pillow

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 파일 이름은 `MyLittleDino.exe`, 창 제목은 `My Little Dino`다. 이미 키우던 공룡이 이어지도록 저장 폴더 이름은 `DinoPet` 그대로 둔다.
- exe는 PowerShell 대신 Python 스크립트로 만든다. `.ps1`은 보안 설정 때문에 실행이 막히는 PC가 많다.
- 앱 코드는 Python 기본 라이브러리만 사용한다. PyInstaller와 Pillow는 만들 때만 쓰고 exe에 넣지 않는다.
- 새 패키지를 설치하지 않는다. PyInstaller에 문제가 있어 새 버전이 필요하면 먼저 사용자에게 묻는다.
- Claude가 하는 실행 확인은 `APPDATA`를 임시 폴더로 바꾸고 한다. 사용자의 공룡을 건드리지 않고, 화면은 찍지 않는다.
- 파일을 어디에 올리거나 누구에게 보내는 일은 사용자가 직접 한다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.
- 작업 하나가 끝날 때마다 멈추고 사용자의 확인을 받는다.

## 새로 나오는 개념

- **PyInstaller:** Python, 라이브러리, 내 코드, 그림을 exe 하나로 묶는 도구. 실행하면 임시 폴더에 풀린 다음 켜지기 때문에 시작이 몇 초 걸린다.
- **뮤텍스(mutex):** Windows에 이름표를 하나 걸어 두는 방법. 같은 이름표가 이미 있으면 공룡이 켜져 있다는 뜻이다. 프로그램이 꺼지면 강제로 꺼져도 Windows가 이름표를 치운다. 파일로 표시하는 방법도 있지만, 강제로 꺼지면 파일이 남아서 다시 켜지지 않을 수 있다.
- **화면 배율(DPI):** 노트북은 글자가 크게 보이도록 화면을 125%나 150%로 키우는 경우가 많다. 프로그램이 배율을 안다고 알리지 않으면 Windows가 창을 사진처럼 늘려서 흐려지고, 공룡 둘레에 자홍색이 비칠 수 있다.

## 놓치기 쉬운 상황 (Review Focus)

- exe를 두 번 더블클릭함: 두 마리가 되어 저장 파일을 서로 덮어쓰지 않아야 한다. → 작업 1 확인
- 강제로 끈 뒤 다시 켬: "이미 켜져 있다"며 막히지 않아야 한다. → 작업 1 확인
- 배율이 125%나 150%인 PC: 자홍색 테두리 없이 선명해야 한다. → 작업 1에서 사용자가 확인
- exe를 다른 폴더나 한글 이름 폴더에서 켬: 그림을 찾고 저장도 이어져야 한다. → 작업 2 확인
- 시험용 숫자를 그대로 둔 채 exe를 만듦: 공룡이 순식간에 자란다. → 작업 2의 `tools/build.py`이 막음

## 작업 1: 공유하기 전에 막아 둘 것

**파일:** `main.py`, `test_main.py` 수정

- [ ] **1. 한 번만 켜지게 하기:** `is_first_run() -> bool`이 `CreateMutexW`로 `DinoPet`이라는 이름표를 건다. 이미 있으면(`GetLastError()`가 183) `False`다. `main()`은 저장 파일을 읽기 전에 확인하고, 이미 켜져 있으면 `공룡이 이미 켜져 있어요.`라고 안내한 뒤 끝낸다. `ctypes.WinDLL("kernel32", use_last_error=True)`를 써야 오류 번호가 정확하다.
- [ ] **2. 배율 알리기:** `tk.Tk()`를 만들기 전에 `ctypes.windll.shcore.SetProcessDpiAwareness(1)`을 부른다. 점 하나가 항상 정수 픽셀이 되어 선명하다. 대신 배율이 큰 PC에서는 공룡이 상대적으로 작게 보인다.
- [ ] **3. 테스트:** `test_second_run_is_detected`는 테스트용 이름표로 `is_first_run`을 두 번 불러 `True`, `False`를 확인한다. 이를 위해 `is_first_run(name="DinoPet")`처럼 이름을 받게 한다.
- [ ] **4. 전체 테스트:** `py -m unittest -v` → 모두 `OK`
- [ ] **5. 실행 확인 (Claude):** 두 번째로 켠 앱이 안내하고 꺼지는지, 첫 번째를 강제로 끈 다음 다시 켜지는지 확인한다.
- [ ] **6. 배율 확인 (사용자):** Windows 설정 → 시스템 → 디스플레이 → 배율을 150%로 바꾸고 `py main.py`를 실행한다. 선명한지, 자홍색이 없는지, 작업 표시줄 위에 서는지, 집어서 옮길 수 있는지 본 뒤 100%로 되돌린다.
- [ ] **7. 커밋 제안:** `두 번 켜서 기록이 덮어써지지 않도록 한 번만 실행되게 하고 화면 배율 지원`

## 작업 2: exe 만들기

**파일:** `tools/draw_dino.py` 수정, `images/icon.ico`, `tools/build.py`, `.gitignore`, `MyLittleDino.spec`(PyInstaller가 만듦) 생성

- [ ] **1. 아이콘:** `draw_dino.py`가 어른 공룡의 머리로 `images/icon.ico`를 만들게 한다. 16, 32, 48, 256픽셀을 넣고, 흐려지지 않게 가장 가까운 점 색으로 키운다(`NEAREST`).
- [ ] **2. `tools/build.py`:** 순서대로 실행하고, 하나라도 실패하면 멈춘다.
  1. `GROWTH_SPEED`가 1, `FIRST_WAIT`가 1200, `QUEST_WAIT`가 12000인지 확인한다.
  2. `py -m unittest`
  3. `py -m PyInstaller --onefile --windowed --noconfirm --name MyLittleDino --icon images/icon.ico --add-data "images;images" main.py`
- [ ] **3. `.gitignore`:** `build/`, `dist/`, `__pycache__/`를 넣는다. 다시 만들 수 있는 파일이라서 Git에 올릴 필요가 없다.
- [ ] **4. exe 확인 (Claude):** `dist\MyLittleDino.exe`를 임시의 한글 이름 폴더로 복사하고, `PATH`에서 Python을 뺀 채로 켠다.
  - 창이 뜨고, 닫기 신호를 보내면 저장하고 꺼지며, 다시 켜면 이어진다.
  - 두 번 켜면 두 번째가 안내하고 꺼진다.
  - 켜지는 데 걸리는 시간과 파일 크기를 잰다. Pillow가 들어가지 않았는지 확인한다.
- [ ] **5. 직접 실행해서 확인 (사용자):** `dist\MyLittleDino.exe`를 더블클릭한다. `py main.py`로 키우던 공룡이 이어지고, 까만 창이 뜨지 않으면 된다.
- [ ] **6. 커밋 제안:** `Python 없이도 실행할 수 있도록 exe 만드는 방법 추가`

## 작업 3: 공유 준비

**파일:** `README.md`, `사용법.txt` 생성, `tools/build.py` 수정

- [ ] **1. `사용법.txt`:** exe를 받는 사람이 읽는 글. 켜는 방법, 키우는 방법, 끄는 방법, 지우는 방법(`MyLittleDino.exe`와 `%APPDATA%\DinoPet` 폴더 삭제)을 짧게 쓴다. 처음 켤 때 Windows가 "PC를 보호했습니다"라고 할 수 있는 이유(서명하지 않은 프로그램)와, 믿을 수 있는 사람에게 직접 받은 파일일 때만 `추가 정보` → `실행`을 누르라는 안내도 넣는다.
- [ ] **2. `README.md`:** 코드를 보는 사람이 읽는 글. 무엇을 하는 앱인지, `py main.py`로 실행하는 방법, 테스트 방법, `tools/build.py`로 exe를 만드는 방법, 시험용 실행 방법, 파일별 역할.
- [ ] **3. 묶기:** `tools/build.py`이 마지막에 `MyLittleDino.exe`와 `사용법.txt`를 `dist\MyLittleDino.zip`으로 묶게 한다.
- [ ] **4. 확인 (Claude):** zip을 임시 폴더에 풀어 exe가 켜지는지 본다. 이 PC에는 Python이 있으므로 이것만으로 "Python 없는 PC에서 된다"고 말하지 않는다.
- [ ] **5. 진짜 확인 (사용자):** Python이 없는 다른 PC에서 zip을 풀고 켜 본다. Windows 경고가 어떻게 나오는지도 본다.
- [ ] **6. 전체 검토:** 8단계까지의 코드를 새로 검토받고 고친다.
- [ ] **7. 커밋 제안:** `다른 사람에게 나눠 줄 수 있도록 사용법과 zip 만들기 추가`
