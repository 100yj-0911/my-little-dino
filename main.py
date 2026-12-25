import ctypes
import tkinter as tk
from ctypes import wintypes
from tkinter import messagebox

from panel import draw_status_panel, draw_text_panel, load_meat_images, status_bars
from pet import TICK_MS, Pet
from save import SAVE_PATH, load_pet, save_pet
from sprites import IMAGES_DIR, TRANSPARENT, load_sprite

APP_TITLE = "My Little Dino"

SPI_GETWORKAREA = 0x0030
ERROR_ALREADY_EXISTS = 183

# 하트, 말풍선, 상태판이 뜰 자리로 창 위쪽에 비워 두는 높이. 투명해서 보이지 않는다.
TOP_SPACE = 116

# 그림 칸의 맨 위에서 머리까지의 거리. 작은 공룡도 말풍선이 머리 가까이에 뜨게 한다.
HEAD_DROP = {"egg": 60, "hatch": 36, "baby": 48, "child": 24, "adult": 0}

DRAG_DISTANCE = 5

SAVE_INTERVAL_MS = 30_000

BUBBLE_COLOR = "#f4f1e4"
BUBBLE_OUTLINE = "#22301f"
# 글자 크기를 음수로 쓰면 픽셀 단위가 된다.
BUBBLE_FONT = ("맑은 고딕", -15, "bold")
BUBBLE_PADDING = 6
BUBBLE_TAIL_HEIGHT = 9


def is_first_run(name="DinoPet"):
    """공룡이 아직 켜져 있지 않으면 True. 두 번 켜면 저장 파일을 서로 덮어쓴다."""
    # 이름표(mutex)는 프로그램이 어떻게 꺼지든 Windows가 치워 준다.
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW(None, False, name)
    return ctypes.get_last_error() != ERROR_ALREADY_EXISTS


def get_work_area():
    """작업 표시줄을 뺀 화면 영역을 (왼쪽, 위, 오른쪽, 아래)로 돌려준다."""
    rect = wintypes.RECT()
    ok = ctypes.windll.user32.SystemParametersInfoW(
        SPI_GETWORKAREA, 0, ctypes.byref(rect), 0
    )
    if not ok:
        raise ctypes.WinError()
    return rect.left, rect.top, rect.right, rect.bottom


def start_position(work_area, width, height):
    """작업 영역의 아래쪽 가운데에 서도록 창의 왼쪽 위 좌표를 구한다."""
    left, _, right, bottom = work_area
    x = left + (right - left - width) // 2
    y = bottom - height
    return x, y


def is_drag(dx, dy):
    """누른 곳에서 충분히 움직였는지 본다. 클릭할 때의 손떨림은 드래그가 아니다."""
    return abs(dx) > DRAG_DISTANCE or abs(dy) > DRAG_DISTANCE


def is_inside(x, y, box):
    """점이 (왼쪽, 위, 오른쪽, 아래) 상자 안에 있는지 본다. 상자가 없으면 False."""
    if box is None:
        return False
    left, top, right, bottom = box
    return left <= x <= right and top <= y <= bottom


def load_all_sprites():
    """모든 그림을 {(이름, 방향, 배율): 그림}으로 불러온다.

    방향은 오른쪽이 1, 왼쪽이 -1이다.
    """
    sprites = {}
    for path in IMAGES_DIR.glob("*.png"):
        name = path.stem
        # 어린이는 어른 그림을 작게 쓰므로 어른 그림만 두 가지 크기로 불러온다.
        only_big = name.startswith(("egg_", "hatch_", "baby_", "heart", "meat"))
        for scale in (6,) if only_big else (6, 5):
            sprites[name, 1, scale] = load_sprite(name, scale=scale)
            sprites[name, -1, scale] = load_sprite(name, facing_left=True, scale=scale)
    return sprites


def head_drop(pet):
    # 깨어날 때는 머리에 쓴 껍데기만큼 더 높다.
    return HEAD_DROP["hatch" if pet.state == "hatch" else pet.growth.stage]


def draw_bubble(canvas, text, center_x, head_y):
    """머리 위에 말풍선을 새로 그린다. text가 None이면 지우기만 한다."""
    canvas.delete("bubble")
    if text is None:
        return

    tail_end = head_y - 2
    bubble_bottom = tail_end - BUBBLE_TAIL_HEIGHT
    # 글의 크기를 알아야 배경을 맞출 수 있어서 글을 먼저 만든다.
    text_item = canvas.create_text(
        center_x,
        bubble_bottom - BUBBLE_PADDING,
        text=text,
        font=BUBBLE_FONT,
        fill=BUBBLE_OUTLINE,
        anchor="s",
        justify="center",
        tags="bubble",
    )
    left, top, right, _ = canvas.bbox(text_item)
    canvas.create_rectangle(
        left - BUBBLE_PADDING,
        top - BUBBLE_PADDING,
        right + BUBBLE_PADDING,
        bubble_bottom,
        fill=BUBBLE_COLOR,
        outline=BUBBLE_OUTLINE,
        width=3,
        tags="bubble",
    )
    tail = (
        center_x - 7, bubble_bottom,
        center_x, tail_end,
        center_x + 7, bubble_bottom,
    )
    canvas.create_polygon(tail, fill=BUBBLE_COLOR, tags="bubble")
    canvas.create_line(tail, fill=BUBBLE_OUTLINE, width=3, tags="bubble")
    # 나중에 그린 배경이 글을 덮었으니 글을 맨 앞으로 꺼낸다.
    canvas.tag_raise(text_item)


def main():
    # 배율을 안다고 알리지 않으면 Windows가 창을 늘려서 흐려진다. 창을 만들기 전에 해야 한다.
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
    root = tk.Tk()
    if not is_first_run():
        root.withdraw()
        messagebox.showinfo(APP_TITLE, "공룡이 이미 켜져 있어요.")
        root.destroy()
        return

    root.title(APP_TITLE)
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", TRANSPARENT)

    # 변수에 담아 두지 않으면 Python이 그림을 메모리에서 지워 화면에서도 사라진다.
    # 0.05초마다 파일을 다시 읽지 않도록 시작할 때 한꺼번에 불러온다.
    sprites = load_all_sprites()
    meat_images = load_meat_images()
    first_sprite = sprites["stand", 1, 6]
    width = first_sprite.width()
    height = TOP_SPACE + first_sprite.height()

    canvas = tk.Canvas(
        root, width=width, height=height, bg=TRANSPARENT, highlightthickness=0
    )
    # 발을 기준으로 놓으면 그림 크기가 달라져도 항상 땅에 서 있다.
    dino_image = canvas.create_image(
        width // 2, height, image=first_sprite, anchor="s"
    )
    heart_image = canvas.create_image(
        width // 2, 0, image=sprites["heart", 1, 6], anchor="n", state="hidden"
    )
    canvas.pack()

    x, y = start_position(get_work_area(), width, height)
    root.geometry(f"{width}x{height}+{x}+{y}")
    pet = Pet(x)
    try:
        load_pet(pet, SAVE_PATH)
    except OSError:
        messagebox.showerror(
            APP_TITLE,
            "다른 프로그램이 저장 파일을 쓰고 있어서 공룡을 불러오지 못했어요.\n"
            "잠시 뒤에 다시 켜 주세요. 키우던 공룡은 그대로 있어요.",
        )
        root.destroy()
        return
    shown = None

    def draw(bottom):
        nonlocal shown
        sprite = sprites[pet.sprite_name(), pet.direction, pet.sprite_scale()]
        canvas.itemconfigure(dino_image, image=sprite)
        head_y = TOP_SPACE + head_drop(pet)
        if pet.state == "happy":
            # 남은 시간이 줄어들수록 하트가 위로 올라간다.
            heart_y = head_y - 72 + pet.ticks_left * 2
            canvas.coords(heart_image, width // 2, heart_y)
            canvas.itemconfigure(heart_image, state="normal")
        else:
            canvas.itemconfigure(heart_image, state="hidden")
        message = pet.message()
        bars = status_bars(pet) if pet.is_status_shown() else None
        panel_text = pet.panel_text if pet.is_panel_shown() else None
        # 내용이 달라졌을 때만 다시 그린다.
        content = (message, bars, panel_text, pet.meat, head_y)
        if content != shown:
            draw_bubble(canvas, message, width // 2, head_y)
            canvas.delete("panel")
            if bars is not None:
                draw_status_panel(
                    canvas, bars, pet.meat, meat_images, width // 2, head_y
                )
            elif panel_text is not None:
                draw_text_panel(canvas, panel_text, width // 2, head_y)
            # 새로 그린 말풍선이 떠오르는 하트를 가리지 않게 한다.
            canvas.tag_raise(heart_image)
            # 쓰다듬기 퀘스트의 횟수는 하트에 가리면 읽을 수 없어서 판은 더 앞에 둔다.
            canvas.tag_raise("panel")
            shown = content
        root.geometry(f"+{pet.x}+{bottom - height - pet.altitude}")

    def tick():
        # 맨 먼저 예약해야 아래에서 오류가 한 번 나도 공룡이 계속 움직인다.
        root.after(TICK_MS, tick)
        # 실행 중에 해상도나 작업 표시줄이 바뀔 수 있어서 매번 다시 확인한다.
        left, _, right, bottom = get_work_area()
        pet.update(left, right - width)
        draw(bottom)

    def save_regularly():
        root.after(SAVE_INTERVAL_MS, save_regularly)
        save_pet(pet, SAVE_PATH)

    def quit_app():
        save_pet(pet, SAVE_PATH)
        root.destroy()

    # Alt+F4로 꺼도 저장한다.
    root.protocol("WM_DELETE_WINDOW", quit_app)

    # 누른 순간의 위치를 기억해야 끌 때 공룡이 마우스 쪽으로 순간이동하지 않는다.
    mouse_start = (0, 0)
    pet_start = (0, 0)
    dragged = False

    def on_press(event):
        nonlocal mouse_start, pet_start, dragged
        if is_inside(event.x, event.y, canvas.bbox("panel")):
            pet.close_panel()
            return
        mouse_start = (event.x_root, event.y_root)
        pet_start = (pet.x, pet.altitude)
        dragged = False
        pet.grab()

    def on_drag(event):
        nonlocal dragged
        dx = event.x_root - mouse_start[0]
        dy = event.y_root - mouse_start[1]
        dragged = dragged or is_drag(dx, dy)
        if dragged and pet.state == "held":
            left, top, right, bottom = get_work_area()
            # 하트와 말풍선 자리는 화면 위로 나가도 되니 공룡의 키만 뺀다.
            dino_height = first_sprite.height() - head_drop(pet)
            max_altitude = bottom - top - dino_height
            # 화면 좌표는 아래로 갈수록 커지고, altitude는 위로 갈수록 커진다.
            pet.drag_to(
                pet_start[0] + dx,
                pet_start[1] - dy,
                left,
                right - width,
                max_altitude,
            )
            # 다음 tick까지 기다리면 공룡이 마우스보다 늦게 따라온다.
            draw(bottom)

    def on_release(event):
        if pet.state == "held":
            pet.release(dragged)

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)

    menu = tk.Menu(root, tearoff=False)
    menu.add_command(label="고기 주기", command=pet.feed)
    menu.add_command(label="상태 보기", command=pet.toggle_status)
    menu.add_command(label="퀘스트 보기", command=pet.show_quest)
    menu.add_separator()
    menu.add_command(label="종료", command=quit_app)

    def show_menu(event):
        # 고기 개수, 단계, 상태판은 계속 달라지므로 메뉴를 열 때마다 확인한다.
        is_egg = pet.growth.stage == "egg"
        can_feed = not is_egg and pet.meat > 0
        menu.entryconfigure(
            0,
            label=f"고기 주기 ({pet.meat}개)",
            state="normal" if can_feed else "disabled",
        )
        menu.entryconfigure(
            1, label="상태 닫기" if pet.is_status_open else "상태 보기"
        )
        menu.entryconfigure("퀘스트 보기", state="disabled" if is_egg else "normal")
        menu.tk_popup(event.x_root, event.y_root)

    canvas.bind("<Button-3>", show_menu)

    tick()
    # 켜자마자 저장할 것은 없으므로 첫 저장은 30초 뒤에 한다.
    root.after(SAVE_INTERVAL_MS, save_regularly)
    root.mainloop()


if __name__ == "__main__":
    main()
