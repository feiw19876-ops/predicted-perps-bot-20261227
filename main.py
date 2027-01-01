import os
import shutil
from pathlib import Path

SRC = Path("PREDICTED.json")
DST_DIR = Path("/output")
DST = DST_DIR / "PREDICTED.json"


def main() -> None:
    DST_DIR.mkdir(parents=True, exist_ok=True)
    if not SRC.exists():
        print("PREDICTED.json missing: bind fresh agent first")
        return
    shutil.copyfile(SRC, DST)
    print(f"Copied {SRC} to {DST}")


if __name__ == "__main__":
    main()
