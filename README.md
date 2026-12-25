# My Little Dino

Windows 바탕화면에서 알부터 어른까지 키우는 픽셀아트 공룡. Python과 tkinter로 만들었다.

- 작업 표시줄 위를 걷고, 달리고, 점프하고, 잔다.
- 클릭해서 쓰다듬고, 끌어서 옮기고, 퀘스트로 고기를 얻어 먹인다.
- 껐다 켜도 이어진다.

소개와 다운로드: <https://100yj-0911.github.io/my-little-dino/>

플레이 방법은 [사용법.txt](사용법.txt)에 있다.

## 실행하기

Python 3.14에서 만들고 확인했다. 실행하는 데 필요한 다른 패키지는 없다.

```powershell
py main.py
```

기록은 `%APPDATA%\DinoPet\save.json`에 저장된다.

### 빨리 자라게 해서 시험하기

`growth.py`의 `GROWTH_SPEED`를 `100`으로 바꾸고, 키우던 공룡이 자라 버리지 않도록 저장 위치를 바꿔 실행한다.

```powershell
$env:APPDATA = "$env:TEMP\DinoPetTest"; py main.py
```

한 번에 하나만 켜지므로 키우던 공룡을 먼저 종료한다. 저장 위치는 그 PowerShell 창에서 계속 바뀌어 있으니, 시험이 끝나면 창을 닫고 `GROWTH_SPEED`를 `1`로 되돌린다.

## 개발하기

테스트와 그림, exe를 만들 때만 패키지가 필요하다.

```powershell
py -m pip install pillow pyinstaller
```

| 할 일 | 명령 |
|---|---|
| 테스트 | `py -m unittest` |
| 그림과 아이콘 다시 만들기 | `py tools/draw_dino.py` |
| exe와 공유용 zip 만들기 (`dist` 폴더) | `py tools/build.py` |

## 파일 구조

| 파일 | 맡은 일 |
|---|---|
| `main.py` | 창, 마우스, 메뉴, 화면 그리기 |
| `pet.py` | 공룡의 행동과 말 |
| `growth.py` | 성장 단계 |
| `needs.py` | 배부름과 기분 |
| `quests.py` | 퀘스트 |
| `panel.py` | 상태판 그리기 |
| `save.py` | 저장하고 불러오기 |
| `sprites.py` | 그림 불러오기 |
| `tools/` | 그림과 exe를 만드는 스크립트 |
| `docs/` | 소개 사이트(`index.html`)와 설계, 단계별 계획 |

난이도 숫자는 `needs.py`, `quests.py`, `growth.py`의 위쪽에 있다.
