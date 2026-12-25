"""공룡 픽셀아트를 그려 images 폴더에 PNG로 저장한다.

그림을 바꿀 때만 실행한다. 앱은 완성된 PNG만 사용한다.
"""

from pathlib import Path

from PIL import Image, ImageColor

IMAGES_DIR = Path(__file__).resolve().parent.parent / "images"

PALETTE = {
    "O": "#22301f",  # 외곽선
    "G": "#7d9c3e",  # 몸
    "D": "#55712f",  # 몸 그림자
    "L": "#a5bf5a",  # 머리 위 빛
    "W": "#f4f1e4",  # 눈 흰자
    "K": "#1a1a1a",  # 눈동자
    "R": "#c9432f",  # 돌기
    "r": "#8c2b26",  # 돌기 그림자
    "B": "#e6b687",  # 배
    "b": "#c48f60",  # 배 그림자
    "M": "#a8502f",  # 고기
    "m": "#74321f",  # 고기 그림자
    "E": "#efe3c2",  # 알껍데기
    "e": "#cdb98a",  # 알껍데기 그림자
    "C": "#6aa5c9",  # 콧방울 테두리
    "c": "#d3eef7",  # 콧방울
    "N": "#46563f",  # 상태판의 빈 고기 칸
}

# 칸 수가 적은 그림은 점 하나로 인상이 바뀌어서, 도형 대신 점을 직접 찍는다.
# "."은 투명한 칸이다.
STAND = [
    "........................",
    "........OOOOOOOOOOO.....",
    ".......OLLLLLLLLGGGO....",
    ".....OOLGGGGGGGGGGGGO...",
    "....ORRGGWWWKGGGGGOGO...",
    "....OrRGGWWKKGGGGGGGO...",
    ".....OOGGWWKKGGGGGGGO...",
    ".....OOGGGGGGGGGGGGGO...",
    "....ORRGGGGGDOOOOOOO....",
    "....OrRGGGGGGGGGGGO.....",
    ".....OODGGGGDDDDDO......",
    "......OGGGGDOOOOO.......",
    "....OORGGGGBBBO.........",
    ".O..ORRGGGBBBBOOO.......",
    "OGO..OGGGGBBDGGGO.......",
    "OGGOOGGGGGBBBOOO........",
    "OGGGGGGGGGBBBBO.........",
    ".OGGGGGGGGBBBbO.........",
    "..OGGGGGGDBBbbO.........",
    "...ODDGGGGDbbO..........",
    "....OOGGGDODDO..........",
    "......OGGO.ODDO.........",
    "......OGGGOODDDO........",
    "......OOOOOOOOOO........",
]

# 발을 디딜 때는 몸이 낮고, 발이 지나갈 때는 한 칸 높아야 들썩이며 걷는다.
LOW_BODY = STAND[:20]
HIGH_BODY = STAND[1:20]

# 앞으로 디딘 발이 다음 그림에서 몸을 받치는 순서다. 바뀌면 뒷걸음처럼 보인다.
WALK_1 = LOW_BODY + [
    "....OOGGGDDDDO..........",
    "....OGGGO.ODDDO.........",
    "...OGGGO...ODDDO........",
    "...OOOOO...OOOOO........",
]
WALK_2 = HIGH_BODY + [
    "....OOGGGGGGGO..........",
    "......ODDDOGGGO.........",
    "......ODDDO.OOO.........",
    "......ODDDDO............",
    "......OOOOOO............",
]
WALK_3 = LOW_BODY + [
    "....OODDDGGGGO..........",
    "....ODDDO.OGGGO.........",
    "...ODDDO...OGGGO........",
    "...OOOOO...OOOOO........",
]
WALK_4 = HIGH_BODY + [
    "....OOGGGGDDDO..........",
    "......OGGGODDDO.........",
    "......OGGGO.OOO.........",
    "......OGGGGO............",
    "......OOOOOO............",
]

# 서 있는 그림과 헷갈리지 않게 놀란 얼굴, 든 팔, 늘어진 꼬리와 다리로 그린다.
HELD = STAND[1:4] + [
    "....ORRGGWWWWGGGGGOGO...",
    "....OrRGGWWKWGGGGGGGO...",
    ".....OOGGWWWWGGGGGGGO...",
    ".....OOGGGGGGGGGGGGGO...",
    "....ORRGGGGGDOOOOOOO....",
    "....OrRGGGGGDrrrrO......",
    ".....OODGGGGGGGGGO......",
    "......OGGGGDOOOOO.......",
    "....OORGGGGBBBO.OO......",
    "....ORRGGGBBBBOOGGO.....",
    ".....OGGGGBBDGGGGO......",
    "....OGGGGGBBBBOOO.......",
    "...OGGGGGGBBBBO.........",
    "..OGGGGGGGBBBbO.........",
    ".OGGGDGGGDBBbbO.........",
    ".OGGDOGGGGDbbO..........",
    "OGGDOOGGGODDDO..........",
    "OGGO.OGGO.ODDO..........",
    "OGO..OGGO.ODDO..........",
    ".O...OGGGOODDDO.........",
    "......OOO..OOO..........",
]

# 머리와 가슴은 STAND를 세 칸 내려 쓰고, 엉덩이와 다리만 새로 그린다.
SIT = ["." * 24] * 3 + STAND[:17] + [
    ".OGGGGGGGGGDBbO.........",
    "..OGGGGGGGGGDOOOOO......",
    "...OGGGDDGGGGGGGGDO.....",
    "....OOOOOOOOOOOOOOO.....",
]

SLEEP = ["." * 24] * 13 + [
    "...........OOOOOOOOOOO..",
    "..........OLLLLLLLLGGGO.",
    ".....OOO..OGGGGGGGGGGGGO",
    "...OORROOOOGGGGGGGGGGOGO",
    "..OGGGGORROGGGGGGGGGGGGO",
    ".OGGGGGGGGDGKKKGGGGGGGGO",
    ".OGGGGGGGGDGGGGGGGGGGGGO",
    "OGGGGGGGGGDGGGGDOOOOOOO.",
    "OGGGGDGGGGDGGGGGGGGGGO..",
    ".ODDDGGGGGDDDDDDDDDDO...",
    "..OOOOOOOOOOOOOOOOOO....",
]

HEART = [
    ".OO.OO.",
    "OWRORRO",
    "ORRRRRO",
    ".ORRRO.",
    "..ORO..",
    "...O...",
]


# 한 입씩 줄어드는 고기. 마지막에는 뼈만 남는다.
MEATS = [
    [
        "..OOOO.",
        ".OMMMMO",
        "OMMMMmO",
        "OMMMmmO",
        ".OMmmO.",
        "..OWO..",
        ".OWWWO.",
        "..OOO..",
    ],
    [
        "....OO.",
        "..OOMMO",
        ".OMMMmO",
        "OMMMmmO",
        ".OMmmO.",
        "..OWO..",
        ".OWWWO.",
        "..OOO..",
    ],
    [
        ".......",
        ".......",
        "...OOO.",
        "..OMmmO",
        "..OMmO.",
        "..OWO..",
        ".OWWWO.",
        "..OOO..",
    ],
    [
        ".......",
        ".......",
        "..O.O..",
        ".OWOWO.",
        ".OWWWO.",
        "..OWO..",
        ".OWWWO.",
        "..OOO..",
    ],
]

SIT_MOUTH_OPEN = SIT[:12] + [
    "....OrRGGGGGDrrrrO......",
    ".....OODGGGGGGGGGO......",
] + SIT[14:]


def overlay(rows, piece, left, top):
    """rows 위에 작은 그림을 겹친다. 작은 그림의 "."은 뒤가 비쳐 보인다."""
    result = list(rows)
    for y, piece_row in enumerate(piece, start=top):
        row = list(result[y])
        for x, letter in enumerate(piece_row, start=left):
            if letter != ".":
                row[x] = letter
        result[y] = "".join(row)
    return result


def place(piece, left):
    """작은 그림을 24×24칸의 맨 아래 줄에 발이 닿게 놓는다."""
    return overlay(["." * 24] * 24, piece, left, 24 - len(piece))


EGG = [
    "....OOOO....",
    "..OOEEEEOO..",
    ".OEEEEEEEEO.",
    ".OEEGGEEEEO.",
    "OEEEGGEEEEeO",
    "OEEEEEEEGEeO",
    "OEEEEEEGGGeO",
    "OEGEEEEEGEeO",
    "OGGGEEEEEEeO",
    "OEGEEEEEEeeO",
    "OEEEEGGEEeeO",
    ".OEEEGGEeeO.",
    ".OOeeeeeeOO.",
    "...OOOOOO...",
]
SMALL_CRACK = [
    ".......O....",
    "......O.O...",
    ".........O..",
]
BIG_CRACK = [
    ".O...O...O..",
    "..O.O.O.O.O.",
    "...O...O....",
    ".......O....",
]
EGGS = [EGG, overlay(EGG, SMALL_CRACK, 0, 4), overlay(EGG, BIG_CRACK, 0, 4)]


def tilt(piece, direction):
    """위쪽 줄일수록 옆으로 더 밀어서 알이 기울어진 것처럼 보이게 한다."""
    tilted = []
    for y, row in enumerate(piece):
        shift = direction * (2 if y < 6 else 1 if y < 9 else 0)
        tilted.append("." * (2 + shift) + row + "." * (2 - shift))
    return tilted


# 갈라진 껍데기 틈으로 눈만 보인다.
HATCH_1 = EGG[:4] + [
    "OOEOEEOEOEOO",
    "ODOGOOGOGODO",
    "ODGWWKGGGGDO",
    "ODGWKKGGGGDO",
    "OEOGOOGOOGeO",
    "OEEOEEOEEOeO",
] + EGG[10:]

SHELL_CAP = [
    "...OOOO...",
    ".OOEEEEOO.",
    "OEEGGEEEEO",
    "OEOEEOEOEO",
    ".O.OO.O.O.",
]
SHELL_BOTTOM = [
    "O.OO..OO..OO",
    "OOEEOOEEOOeO",
] + EGG[9:]

BABY_HEAD = [
    "....OOOOOOOO....",
    "...OLLLLLGGGO...",
    "..OLGGGGGGGGGO..",
    ".ORGGWWWKGGGGO..",
    ".ORGGWWKKGGOGO..",
    "..OGGWWKKGGGGO..",
    "..OGGGGGGDOOOO..",
    "...OGGGGGGGGO...",
    "....OOGGOOOO....",
]
BABY_HEAD_MOUTH_OPEN = BABY_HEAD[:6] + [
    "..OGGGGGDOOOOO..",
    "...OGGGGDrrO....",
    "....OGGGGGOO....",
]
BABY_UPPER = BABY_HEAD + [
    "O...OGGBBGO.....",
    "OO.OGGGBBOO.....",
    "OGOGGGGBBO......",
    ".OGGGGGBbO......",
]
BABY_LOWER = [
    "O...OGGBBGO.....",
    "OO.OGGGBBOO.....",
    "OGGGGGGBbO......",
    ".OGGGGGGGGDO....",
    "..OOOOOOOOOO....",
]
BABY_LEFT = 4
BABY_POSES = {
    "stand": BABY_UPPER + [
        "..OGGODDO.......",
        "..OOOOOOO.......",
    ],
    "walk_1": BABY_UPPER + [
        "..OGGOODDO......",
        "..OOO..OOO......",
    ],
    "walk_2": BABY_UPPER + [
        "..OGGGDDO.......",
        "...ODDOO........",
        "...OOOO.........",
    ],
    "walk_3": BABY_UPPER + [
        "..ODDOOGGO......",
        "..OOO..OOO......",
    ],
    "walk_4": BABY_UPPER + [
        "..OGGGDDO.......",
        "...OGGOO........",
        "...OOOO.........",
    ],
    "sit": BABY_HEAD + BABY_LOWER,
    "sleep": [
        "......OOOOOOO...",
        ".....OLLLLGGGO..",
        ".OOOOGGGGGGGGGO.",
        "OGGGOGGGGGGGOGO.",
        "OGGGDGKKKGGGGGO.",
        "OGGGDGGGGGGGGGO.",
        "OGGGDGGGGGDOOO..",
        ".ODDDDDDDDDDO...",
        "..OOOOOOOOOO....",
    ],
    "held": BABY_HEAD[:3] + [
        ".ORGGWWWWGGGGO..",
        ".ORGGWWKWGGOGO..",
        "..OGGWWWWGGGGO..",
    ] + BABY_HEAD_MOUTH_OPEN[6:] + [
        "....OGGBBGGO....",
        "...OGGGBBOO.....",
        "..OGGGGBBO......",
        ".OGOGGGBbO......",
        ".OGOGGODDO......",
        "..O.OO.OO.......",
    ],
}


NOSE_BUBBLES = [
    [
        ".C.",
        "CcC",
        ".C.",
    ],
    [
        ".CCC.",
        "CWccC",
        "CcccC",
        "CcccC",
        ".CCC.",
    ],
    [
        "..CCC..",
        ".CcccC.",
        "CWWcccC",
        "CWccccC",
        "CcccccC",
        ".CcccC.",
        "..CCC..",
    ],
]
POPPED_BUBBLE = [
    "C..C..C",
    ".......",
    ".C...C.",
    "C.....C",
    ".C...C.",
    ".......",
    "C..C..C",
]


def breathe_in(rows, body_width, bottom):
    """머리는 그대로 두고 왼쪽의 몸통만 한 칸 부풀린다."""
    result = list(rows)
    for y in range(bottom):
        result[y] = rows[y + 1][:body_width] + rows[y][body_width:]
    return result


def sleeping_sprites(rows, body_width, bottom, nose_bottom, bubble_lefts):
    """자는 그림 하나로 숨쉬기와 콧방울 그림을 모두 만든다."""
    small, medium, large = (
        (bubble, left, nose_bottom + 1 - len(bubble))
        for bubble, left in zip(NOSE_BUBBLES, bubble_lefts)
    )
    breathing_in = breathe_in(rows, body_width, bottom)
    return {
        "sleep": rows,
        "sleep_in": breathing_in,
        "sleep_bubble_1": overlay(rows, *small),
        "sleep_bubble_2": overlay(rows, *medium),
        "sleep_bubble_3": overlay(breathing_in, *small),
        "sleep_bubble_4": overlay(rows, *large),
        "sleep_pop": overlay(rows, POPPED_BUBBLE, large[1], large[2]),
    }


def close_eyes(rows):
    """뜬 눈을 몸 색으로 덮고, 맨 아래 줄만 감은 눈의 선으로 남긴다."""
    eye_rows = [y for y, row in enumerate(rows) if "W" in row]
    closed = list(rows)
    for y in eye_rows:
        eyelid = "K" if y == eye_rows[-1] else "G"
        closed[y] = rows[y].replace("W", eyelid).replace("K", eyelid)
    return closed


SPRITES = {
    "stand": STAND,
    "walk_1": WALK_1,
    "walk_2": WALK_2,
    "walk_3": WALK_3,
    "walk_4": WALK_4,
    "sit": SIT,
    "sleep": SLEEP,
    "held": HELD,
    "heart": HEART,
}
for name, piece in BABY_POSES.items():
    SPRITES[f"baby_{name}"] = place(piece, BABY_LEFT)
for name in ("stand", "held", "walk_1", "walk_2", "walk_3", "walk_4", "sit"):
    SPRITES[f"{name}_blink"] = close_eyes(SPRITES[name])
    SPRITES[f"baby_{name}_blink"] = close_eyes(SPRITES[f"baby_{name}"])
# 고기까지 한 그림에 그려 두면 왼쪽을 볼 때 고기도 함께 뒤집힌다.
for number, meat in enumerate(MEATS, start=1):
    body = SIT_MOUTH_OPEN if number % 2 == 1 else SIT
    SPRITES[f"eat_{number}"] = overlay(body, meat, left=16, top=11)
    baby_head = BABY_HEAD_MOUTH_OPEN if number % 2 == 1 else BABY_HEAD
    baby_body = place(baby_head + BABY_LOWER, BABY_LEFT)
    SPRITES[f"baby_eat_{number}"] = overlay(baby_body, meat, left=15, top=15)
SPRITES.update(sleeping_sprites(SLEEP, 10, 19, 16, (20, 19, 17)))
baby_sleeping = sleeping_sprites(SPRITES["baby_sleep"], 8, 20, 18, (16, 16, 16))
for name, rows in baby_sleeping.items():
    SPRITES[f"baby_{name}"] = rows
for number, egg in enumerate(EGGS, start=1):
    SPRITES[f"egg_{number}"] = place(egg, 6)
    SPRITES[f"egg_{number}_left"] = place(tilt(egg, -1), 4)
    SPRITES[f"egg_{number}_right"] = place(tilt(egg, 1), 4)
SPRITES["meat"] = MEATS[0]
to_empty = str.maketrans("MmW", "NNN")
SPRITES["meat_empty"] = [row.translate(to_empty) for row in MEATS[0]]
SPRITES["hatch_1"] = place(HATCH_1, 6)
# 아기 머리, 아래 껍데기, 머리에 쓴 껍데기 순서로 겹친다.
SPRITES["hatch_2"] = overlay(
    overlay(place(SHELL_BOTTOM, 6), BABY_HEAD, 5, 9), SHELL_CAP, 7, 6
)


def draw(rows):
    image = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, letter in enumerate(row):
            if letter != ".":
                image.putpixel((x, y), ImageColor.getcolor(PALETTE[letter], "RGBA"))
    return image


def save_icon():
    """어른 공룡의 머리로 exe 아이콘을 만든다."""
    head = draw(SPRITES["stand"]).crop((5, 0, 21, 16))
    # 크기마다 직접 키워 넣지 않으면 저장할 때 흐릿하게 줄어든다.
    icons = [head.resize((size, size), Image.NEAREST) for size in (256, 48, 32, 16)]
    icons[0].save(
        IMAGES_DIR / "icon.ico",
        sizes=[icon.size for icon in icons],
        append_images=icons[1:],
    )


def main():
    IMAGES_DIR.mkdir(exist_ok=True)
    for name, rows in SPRITES.items():
        draw(rows).save(IMAGES_DIR / f"{name}.png")
    save_icon()


if __name__ == "__main__":
    main()
