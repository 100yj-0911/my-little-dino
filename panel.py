"""공룡의 상태와 퀘스트를 보여 주는 판. 공룡의 말이 아니므로 말풍선과 다르게 생겼다."""

from growth import STAGE_NAMES
from pet import MAX_MEAT
from sprites import load_sprite

PANEL_COLOR = "#22301f"
PANEL_OUTLINE = "#f4f1e4"
PANEL_FONT = ("맑은 고딕", -13, "bold")
PANEL_WIDTH = 140
ROW_HEIGHT = 21
MEAT_ROW_HEIGHT = 22
PADDING = 6

EMPTY_COLOR = "#46563f"
GROWTH_COLOR = "#a9c957"
PAUSED_COLOR = "#8d9488"
FULLNESS_COLOR = "#d9803f"
MOOD_COLOR = "#d9534f"


def load_meat_images():
    """(고기, 빈칸) 그림을 돌려준다. tk.Tk()를 만든 다음에 불러야 한다."""
    return load_sprite("meat", scale=2), load_sprite("meat_empty", scale=2)


def status_bars(pet):
    """상태판에 그릴 막대를 (이름, 퍼센트, 색)의 목록으로 돌려준다."""
    stage = pet.growth.stage
    paused = stage in ("baby", "child") and not pet.needs.is_well()
    growth_color = PAUSED_COLOR if paused else GROWTH_COLOR
    bars = [(STAGE_NAMES[stage], pet.growth.percent(), growth_color)]
    if stage != "egg":
        bars.append(("배부름", pet.needs.fullness, FULLNESS_COLOR))
        bars.append(("기분", pet.needs.mood, MOOD_COLOR))
    return bars


def draw_background(canvas, center_x, top, bottom):
    left = center_x - PANEL_WIDTH // 2
    canvas.create_rectangle(
        left, top, left + PANEL_WIDTH, bottom,
        fill=PANEL_COLOR, outline=PANEL_OUTLINE, width=2, tags="panel",
    )


def draw_text_panel(canvas, text, center_x, head_y):
    """머리 위에 글이 쓰인 판을 그린다."""
    bottom = head_y - 4
    text_item = canvas.create_text(
        center_x, bottom - PADDING - 2,
        text=text, font=PANEL_FONT, fill=PANEL_OUTLINE,
        anchor="s", justify="center", tags="panel",
    )
    _, top, _, _ = canvas.bbox(text_item)
    draw_background(canvas, center_x, top - PADDING, bottom)
    # 나중에 그린 배경이 글을 덮었으니 글을 맨 앞으로 꺼낸다.
    canvas.tag_raise(text_item)


def draw_status_panel(canvas, bars, meat, meat_images, center_x, head_y):
    """머리 위에 막대와 고기 칸이 있는 판을 그린다."""
    # 알은 고기를 먹지 않으므로 성장 막대만 보여 준다.
    has_meat_row = len(bars) > 1
    height = PADDING * 2 + ROW_HEIGHT * len(bars)
    if has_meat_row:
        height += MEAT_ROW_HEIGHT
    left = center_x - PANEL_WIDTH // 2
    right = left + PANEL_WIDTH
    bottom = head_y - 4
    top = bottom - height
    draw_background(canvas, center_x, top, bottom)

    bar_left = left + 57
    bar_right = right - 9
    for row, (label, percent, color) in enumerate(bars):
        middle = top + PADDING + ROW_HEIGHT * row + ROW_HEIGHT // 2
        canvas.create_text(
            left + 9, middle,
            text=label, font=PANEL_FONT, fill=PANEL_OUTLINE, anchor="w", tags="panel",
        )
        filled = bar_left + (bar_right - bar_left) * percent // 100
        for end, bar_color in ((bar_right, EMPTY_COLOR), (filled, color)):
            canvas.create_rectangle(
                bar_left, middle - 6, end, middle + 6,
                fill=bar_color, width=0, tags="panel",
            )

    if has_meat_row:
        meat_image, empty_image = meat_images
        for number in range(MAX_MEAT):
            canvas.create_image(
                left + 12 + number * 25, bottom - PADDING,
                image=meat_image if number < meat else empty_image,
                anchor="sw", tags="panel",
            )
