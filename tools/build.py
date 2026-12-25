"""테스트를 통과하면 dist 폴더에 exe와 공유용 zip을 만든다. py tools/build.py로 실행한다."""

import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from growth import GROWTH_SPEED
from quests import FIRST_WAIT, QUEST_WAIT

APP_NAME = "MyLittleDino"


def run(*arguments):
    # check=True면 실패했을 때 다음으로 넘어가지 않고 여기서 멈춘다.
    subprocess.run([sys.executable, *arguments], cwd=ROOT, check=True)


def main():
    if (GROWTH_SPEED, FIRST_WAIT, QUEST_WAIT) != (1, 1200, 12000):
        sys.exit(
            "시험용 숫자가 남아 있어서 만들지 않았어요. GROWTH_SPEED는 1, "
            "FIRST_WAIT는 1200, QUEST_WAIT는 12000으로 되돌려 주세요."
        )
    run("-m", "unittest")
    run(
        "-m", "PyInstaller",
        "--onefile",
        # 까만 콘솔 창이 함께 뜨지 않게 한다.
        "--windowed",
        "--noconfirm",
        "--name", APP_NAME,
        "--icon", "images/icon.ico",
        "--add-data", "images;images",
        "main.py",
    )
    zip_path = ROOT / "dist" / f"{APP_NAME}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(ROOT / "dist" / f"{APP_NAME}.exe", f"{APP_NAME}.exe")
        archive.write(ROOT / "사용법.txt", "사용법.txt")
    print(f"완성: {zip_path}")


if __name__ == "__main__":
    main()
