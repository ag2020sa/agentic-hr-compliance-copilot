from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FILES_TO_OPEN = [
    PROJECT_ROOT / "docs" / "video" / "SLIDES.html",
    PROJECT_ROOT / "docs" / "video" / "VIDEO_SCRIPT_AR.md",
    PROJECT_ROOT / "docs" / "video" / "SHOT_LIST.md",
    PROJECT_ROOT / "docs" / "demo_artifacts" / "README.md",
]


def open_file(path: Path) -> None:
    opener = shutil.which("xdg-open")
    if not opener:
        raise FileNotFoundError("xdg-open is required to open the recording kit files.")
    subprocess.Popen(
        [opener, str(path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=PROJECT_ROOT,
    )


def main() -> None:
    missing = [path for path in FILES_TO_OPEN if not path.exists()]
    if missing:
        missing_list = "\n".join(str(path) for path in missing)
        raise FileNotFoundError(f"Missing recording kit files:\n{missing_list}")
    for path in FILES_TO_OPEN:
        open_file(path)
    print("Recording kit opened:")
    for path in FILES_TO_OPEN:
        print(f"- {path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
