#!/usr/bin/env python3
"""Copy the pre-rendered 3 December 2026 news broadsheet to the output dir."""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(here, "entry.png"), dst)
    return dst


if __name__ == "__main__":
    main()
