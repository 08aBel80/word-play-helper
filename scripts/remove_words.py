#!/usr/bin/env python3
"""Remove every word in one file from another file.

    python3 scripts/remove_words.py data/georgian.txt data/numeric.txt
    python3 scripts/remove_words.py data/georgian.txt data/numeric.txt --preview

The first file is changed, the second is only read. Only whole words match.
The original is kept next to it as georgian.txt.bak (then .bak2, .bak3...).
"""
import argparse
import os
import shutil
import sys
from pathlib import Path


def read_lines(path):
    try:
        return path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"Cannot read {path}: {e}")


def backup(path):
    """Copy to a new .bak file. Never replaces an older backup."""
    n = 1
    while True:
        copy = path.with_name(f"{path.name}.bak{'' if n == 1 else n}")
        if not copy.exists():
            shutil.copy2(path, copy)
            return copy
        n += 1


def main():
    ap = argparse.ArgumentParser(description="Remove every word in one file from another file.")
    ap.add_argument("file", type=Path, help="file to clean")
    ap.add_argument("words", type=Path, help="file with the words to remove")
    ap.add_argument("--preview", action="store_true", help="show what would go, change nothing")
    args = ap.parse_args()

    lines = read_lines(args.file)
    unwanted = {line.strip() for line in read_lines(args.words)} - {""}
    if args.file.resolve() == args.words.resolve():
        sys.exit("Those are the same file.")
    kept = [line for line in lines if line.strip() not in unwanted]
    removed = [line.strip() for line in lines if line.strip() in unwanted]

    print(f"{len(removed):,} of {len(lines):,} lines match {args.words.name}")
    if removed:
        print("For example: " + ", ".join(removed[:10]))
    if args.preview or not removed:
        print("Nothing was changed.")
        return
    copy = backup(args.file)
    temp = args.file.with_name(args.file.name + ".tmp")
    temp.write_text("".join(line + "\n" for line in kept), encoding="utf-8")
    os.replace(temp, args.file)
    print(f"Saved {args.file} with {len(kept):,} lines. The original is {copy}")


if __name__ == "__main__":
    main()
