import tkinter as tk
from pathlib import Path

# 창에서 이 색을 투명하게 처리하므로, 공룡에는 절대 쓰지 않을 색이어야 한다.
TRANSPARENT = "#ff00ff"
SCALE = 6

# 실행한 위치가 아니라 이 파일의 위치를 기준으로 해야 어디서 실행해도 그림을 찾는다.
IMAGES_DIR = Path(__file__).resolve().parent / "images"


def image_path(name):
    return IMAGES_DIR / f"{name}.png"


def load_sprite(name, facing_left=False, scale=SCALE):
    """그림을 불러와 키운다. tk.Tk()를 만든 다음에 불러야 한다."""
    sprite = tk.PhotoImage(file=image_path(name)).zoom(scale)
    if facing_left:
        # 가로 간격을 -1로 주면 오른쪽 끝부터 거꾸로 읽어 좌우가 뒤집힌다.
        sprite = sprite.subsample(-1, 1)
    return sprite
