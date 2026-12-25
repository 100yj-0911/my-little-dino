# 1단계: 투명한 창에 공룡 띄우기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**목표:** 실행하면 티라노가 작업 표시줄 바로 위에 서 있고, 우클릭 메뉴로 종료할 수 있다.

**구조:** 그림 불러오기(`sprites.py`)와 창(`main.py`)을 나눈다. 창 위치 계산은 창 없이도 테스트할 수 있게 별도 함수로 둔다.

**기술:** Python 3.14, `tkinter`, `ctypes`, `unittest` (모두 Python 기본 포함). 그림 제작과 테스트에만 Pillow를 쓴다.

**설계 문서:** [design.md](design.md)

## 공통 규칙

- 앱 코드는 Python 기본 라이브러리만 사용한다.
- 공룡 그림은 `images` 폴더의 PNG를 불러온다.
- Windows만 지원한다.
- 걷기, 드래그, 수치, 저장은 이번 단계에 넣지 않는다.
- 모든 명령은 `dino-pet` 폴더에서 실행한다.
- `git init`과 커밋은 사용자가 요청할 때만 한다. 작업이 끝날 때마다 아래의 커밋 메시지를 제안한다.

## 새로 나오는 개념

- **스프라이트(sprite):** 게임 캐릭터 그림 한 장. 여기서는 PNG 파일 하나다.
- **투명색(`-transparentcolor`):** 지정한 색을 Windows가 투명하게 처리하는 창 옵션. 공룡에 안 쓰는 자홍색을 지정한다.
- **작업 영역(work area):** 화면에서 작업 표시줄을 뺀 부분. `tkinter`는 알려 주지 않아서 `ctypes`(Python에서 Windows 기능을 직접 부르는 라이브러리)로 물어본다.

## 놓치기 쉬운 상황 (Review Focus)

- 작업 표시줄이 왼쪽이나 위에 있음: 공룡이 작업 영역 안에 있어야 한다. → 작업 2 테스트
- 그림에 반투명한 점이 들어감: 자홍색 테두리가 생기기 전에 테스트가 알려야 한다. → 작업 1 테스트
- 그림에 투명색을 씀: 공룡 몸에 구멍이 나기 전에 테스트가 알려야 한다. → 작업 1 테스트

## 작업 1: 공룡 그림 불러오기

**파일:** `tools/draw_dino.py`, `images/stand.png`, `sprites.py`, `test_sprites.py`

**다음 작업에 제공하는 것:** `TRANSPARENT: str`, `SCALE = 6`, `image_path(name: str) -> Path`, `load_sprite(name: str) -> tk.PhotoImage` (144×144, `tk.Tk()`를 만든 뒤에 불러야 함)

- [ ] **1. 그림 만들기:** `py tools/draw_dino.py` → `images/stand.png` (24×24)
- [ ] **2. 실패하는 테스트 쓰기** (`test_sprites.py`)
  - `test_image_is_24_by_24`: PNG 크기가 `(24, 24)`
  - `test_image_has_no_half_transparent_pixels`: 투명도 값이 `{0, 255}`뿐
  - `test_transparent_color_is_not_used_by_dino`: 보이는 점에 `TRANSPARENT` 색이 없음
  - `test_load_sprite_scales_image`: 불러온 그림이 144×144
- [ ] **3. 실패 확인:** `py -m unittest -v` → `cannot import name`
- [ ] **4. `sprites.py` 구현:** `sprites.py`가 있는 폴더를 기준으로 `images/<name>.png`를 찾고, `PhotoImage.zoom(SCALE)`로 키운다.
- [ ] **5. 통과 확인:** `py -m unittest -v` → 테스트 4개 `OK`
- [ ] **6. 커밋 제안:** `그림을 쉽게 바꿀 수 있게 공룡을 PNG로 불러오기`

## 작업 2: 투명한 창과 종료 메뉴

**파일:** `main.py`, `test_main.py` 생성

**사용하는 것:** 작업 1의 `TRANSPARENT`, `load_sprite`

**다음 단계에 제공하는 것:**
- `get_work_area() -> tuple[int, int, int, int]` (왼쪽, 위, 오른쪽, 아래)
- `start_position(work_area, width, height) -> tuple[int, int]`
- `main() -> None`

- [ ] **1. 실패하는 테스트 쓰기** (`test_main.py`, `unittest.TestCase`)

```python
def test_dino_stands_on_bottom_taskbar(self):
    self.assertEqual(start_position((0, 0, 1920, 1040), 144, 144), (888, 896))

def test_dino_stays_inside_when_taskbar_is_on_left(self):
    self.assertEqual(start_position((60, 0, 1920, 1080), 144, 144), (918, 936))

def test_dino_reaches_screen_bottom_when_taskbar_is_on_top(self):
    self.assertEqual(start_position((0, 40, 1920, 1080), 144, 144), (888, 936))
```

- [ ] **2. 실패 확인:** `py -m unittest -v` → `No module named 'main'`
- [ ] **3. `start_position` 구현:** 가로는 작업 영역의 가운데, 세로는 창 아래쪽이 작업 영역 아래쪽에 닿게 한다. 정수 나눗셈 `//`을 쓴다.
- [ ] **4. 통과 확인:** `py -m unittest -v` → 테스트 7개 `OK`
- [ ] **5. `get_work_area` 구현:** `ctypes.windll.user32.SystemParametersInfoW`를 `SPI_GETWORKAREA`(`0x0030`)와 `ctypes.wintypes.RECT`로 호출한다. 반환값이 0이면 `ctypes.WinError()`를 발생시킨다.
- [ ] **6. `main` 구현:**
  - 창: `overrideredirect(True)`(제목 줄 없애기), `-topmost`는 `True`, `-transparentcolor`는 `TRANSPARENT`
  - `Canvas`: 배경은 `TRANSPARENT`, `highlightthickness=0`, 크기는 그림과 같게 하고 `create_image(0, 0, anchor="nw")`로 그린다. 그림은 `main`이 끝날 때까지 변수에 담아 둔다(변수가 없어지면 그림도 사라진다).
  - 우클릭(`<Button-3>`): `종료` 항목 하나가 있는 `tk.Menu(tearoff=False)`를 마우스 위치에 띄우고, `종료`는 `root.destroy`를 부른다.
  - 테스트에서 import할 때 창이 뜨지 않도록 `if __name__ == "__main__":` 아래에서 `main()`을 부른다.
- [ ] **7. 직접 실행해서 확인:** `py main.py`
  - 공룡이 작업 표시줄 바로 위에 서 있고, 주변에 자홍색이 보이지 않는다.
  - 다른 창을 클릭해도 공룡이 위에 보인다.
  - 공룡을 우클릭해 `종료`를 누르면 사라지고, 터미널에 에러가 없다.
- [ ] **8. 커밋 제안:** `공룡을 바탕화면에 띄우기 위해 투명 창과 종료 메뉴 추가`
