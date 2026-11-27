#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261127 bounty.

Copies the pre-drawn front page (entry.png, produced by draw_poster.py)
to the output directory as entry.png. Pure standard library, fully
deterministic: the same input bytes always produce the same output bytes.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(here / "entry.png", out_dir / "entry.png")


if __name__ == "__main__":
    main()
