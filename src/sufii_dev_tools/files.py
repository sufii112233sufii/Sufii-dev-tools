"""Organize files into folders by type and find exact duplicates.

Dry-run by default: nothing is moved unless --apply is given.
Duplicates are detected by SHA-256 of file contents (size pre-filtered).
"""
import argparse
import hashlib
import shutil
import sys
from collections import defaultdict
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Audio": {".mp3", ".wav", ".ogg", ".flac", ".m4a"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".odt", ".rtf"},
    "Spreadsheets": {".csv", ".xls", ".xlsx", ".ods"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".c", ".cpp"},
    "Apps": {".apk", ".exe", ".msi", ".dmg", ".deb"},
}


def category_for(path):
    ext = Path(path).suffix.lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return "Other"


def plan_organize(folder):
    """Return list of (source, destination) moves for top-level files."""
    folder = Path(folder)
    moves = []
    taken = set()
    for item in sorted(folder.iterdir()):
        if not item.is_file():
            continue
        dest_dir = folder / category_for(item)
        dest = dest_dir / item.name
        n = 1
        while dest in taken or (dest.exists() and dest != item):
            dest = dest_dir / f"{item.stem} ({n}){item.suffix}"
            n += 1
        taken.add(dest)
        moves.append((item, dest))
    return moves


def apply_organize(moves):
    for src, dest in moves:
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(src), str(dest))
    return len(moves)


def file_hash(path, chunk=65536):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            data = f.read(chunk)
            if not data:
                break
            h.update(data)
    return h.hexdigest()


def find_duplicates(folder, recursive=True):
    """Return list of groups (each a list of Paths) with identical content."""
    folder = Path(folder)
    paths = [p for p in (folder.rglob("*") if recursive else folder.glob("*")) if p.is_file()]
    by_size = defaultdict(list)
    for p in paths:
        try:
            by_size[p.stat().st_size].append(p)
        except OSError:
            continue
    by_hash = defaultdict(list)
    for size, group in by_size.items():
        if len(group) < 2 or size == 0:
            continue
        for p in group:
            try:
                by_hash[file_hash(p)].append(p)
            except OSError:
                continue
    return [sorted(g) for g in by_hash.values() if len(g) > 1]


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sufii-files", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("organize", help="sort top-level files into type folders")
    p.add_argument("folder")
    p.add_argument("--apply", action="store_true", help="actually move files (default: dry-run)")
    p = sub.add_parser("duplicates", help="find files with identical content")
    p.add_argument("folder")
    p.add_argument("--no-recursive", action="store_true")
    args = parser.parse_args(argv)

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Not a folder: {folder}", file=sys.stderr)
        return 2
    if args.cmd == "organize":
        moves = plan_organize(folder)
        for src, dest in moves:
            print(f"{src.name}  ->  {dest.parent.name}/{dest.name}")
        if not moves:
            print("Nothing to organize.")
        elif args.apply:
            print(f"Moved {apply_organize(moves)} files.")
        else:
            print(f"\nDry-run: {len(moves)} files would move. Add --apply to do it.")
    else:
        groups = find_duplicates(folder, recursive=not args.no_recursive)
        wasted = 0
        for group in groups:
            size = group[0].stat().st_size
            wasted += size * (len(group) - 1)
            print(f"\n{len(group)} copies, {human_size(size)} each:")
            for p in group:
                print(f"  {p}")
        print(f"\n{len(groups)} duplicate groups, {human_size(wasted)} could be freed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
