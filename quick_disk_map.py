#!/usr/bin/env python3
"""
quick-disk-map: A fast CLI disk usage analyzer.

Scans directories and displays a color-coded bar chart of the largest
items, helping you quickly identify what's consuming disk space.

Usage:
    python quick_disk_map.py [path] [-n TOP_N] [-a] [--sort-by NAME|SIZE|COUNT]

Examples:
    python quick_disk_map.py                      # scan current dir
    python quick_disk_map.py /home/user -n 15     # top 15 in /home/user
    python quick_disk_map.py . -a                  # show all items
    python quick_disk_map.py . --sort-by name      # sort alphabetically
"""

import os
import sys
import argparse
from pathlib import Path
from collections import namedtuple
from typing import List, Tuple

Entry = namedtuple("Entry", ["name", "size", "path", "is_dir", "item_count"])


def human_size(size_bytes: int) -> str:
    """Convert bytes to human-readable format."""
    if size_bytes < 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0
    size = float(size_bytes)
    while size >= 1024.0 and unit_index < len(units) - 1:
        size /= 1024.0
        unit_index += 1
    if unit_index == 0:
        return f"{int(size)} B"
    return f"{size:.2f} {units[unit_index]}"


def get_color(size_bytes: int) -> str:
    """Return ANSI color code based on file size severity."""
    gb = size_bytes / (1024 ** 3)
    if gb >= 10:
        return "\033[1;31m"   # bold red
    elif gb >= 1:
        return "\033[0;31m"   # red
    elif size_bytes >= 100 * (1024 ** 2):
        return "\033[0;33m"   # yellow
    elif size_bytes >= 10 * (1024 ** 2):
        return "\033[0;36m"   # cyan
    else:
        return "\033[0;32m"   # green


RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


def get_dir_size(path: Path) -> Tuple[int, int]:
    """Calculate total size and item count of a directory."""
    total_size = 0
    item_count = 0
    try:
        for entry in os.scandir(path):
            try:
                if entry.is_symlink():
                    continue
                if entry.is_file(follow_symlinks=False):
                    total_size += entry.stat(follow_symlinks=False).st_size
                    item_count += 1
                elif entry.is_dir(follow_symlinks=False):
                    sub_size, sub_count = get_dir_size(Path(entry.path))
                    total_size += sub_size
                    item_count += sub_count
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError):
        pass
    return total_size, item_count


def scan_directory(path: Path) -> List[Entry]:
    """Scan immediate children of a directory."""
    entries = []
    try:
        for item in os.scandir(path):
            try:
                if item.is_symlink():
                    continue
                if item.is_dir(follow_symlinks=False):
                    size, count = get_dir_size(Path(item.path))
                    entries.append(Entry(
                        name=item.name + "/",
                        size=size,
                        path=item.path,
                        is_dir=True,
                        item_count=count
                    ))
                elif item.is_file(follow_symlinks=False):
                    st = item.stat(follow_symlinks=False)
                    entries.append(Entry(
                        name=item.name,
                        size=st.st_size,
                        path=item.path,
                        is_dir=False,
                        item_count=0
                    ))
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError) as e:
        print(f"{DIM}Warning: Cannot read {path}: {e}{RESET}", file=sys.stderr)
    return entries


def render_bar(fraction: float, width: int = 30) -> str:
    """Render a simple ASCII bar."""
    filled = int(fraction * width)
    empty = width - filled
    return "█" * filled + "░" * empty


def print_report(entries: List[Entry], target: Path, sort_by: str = "size", show_all: bool = False, top_n: int = 10):
    """Print the disk usage report."""
    if not entries:
        print(f"\n{BOLD}No entries found in {target}{RESET}\n")
        return

    total_size = sum(e.size for e in entries)
    total_size = total_size if total_size > 0 else 1

    # Sort
    if sort_by == "name":
        entries.sort(key=lambda e: e.name.lower())
    elif sort_by == "count":
        entries.sort(key=lambda e: e.item_count, reverse=True)
    else:  # size
        entries.sort(key=lambda e: e.size, reverse=True)

    if not show_all:
        entries = entries[:top_n]

    # Header
    print(f"\n{BOLD}  quick-disk-map{RESET} — Disk usage for {BOLD}{target}{RESET}")
    print(f"  Total: {BOLD}{human_size(total_size)}{RESET} across {len(entries)} items\n")

    # Calculate max widths
    max_name = max(len(e.name) for e in entries) if entries else 10
    max_name = min(max_name, 50)

    for i, e in enumerate(entries):
        fraction = e.size / total_size
        pct = fraction * 100
        color = get_color(e.size)
        bar = render_bar(fraction)
        count_str = f" ({e.item_count} files)" if e.is_dir else ""
        idx = f"{DIM}{i+1:>3}.{RESET}"
        name = e.name[:max_name]
        size_str = f"{color}{human_size(e.size):>10}{RESET}"
        pct_str = f"{DIM}{pct:5.1f}%{RESET}"

        print(f"  {idx} {size_str} {pct_str} {color}{bar}{RESET} {BOLD}{name}{RESET}{DIM}{count_str}{RESET}")

    print()


def main():
    parser = argparse.ArgumentParser(
        description="A fast CLI disk usage analyzer that visualizes directory sizes.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                        Scan current directory
  %(prog)s /var/log -n 20         Show top 20 in /var/log
  %(prog)s . -a                   Show all items (no limit)
  %(prog)s . --sort-by name       Sort alphabetically
        """
    )
    parser.add_argument("path", nargs="?", default=".",
                        help="Directory to scan (default: current directory)")
    parser.add_argument("-n", "--top-n", type=int, default=10,
                        help="Number of top items to display (default: 10)")
    parser.add_argument("-a", "--all", action="store_true",
                        help="Show all items, not just top N")
    parser.add_argument("--sort-by", choices=["size", "name", "count"], default="size",
                        help="Sort entries by: size (default), name, or item count")

    args = parser.parse_args()
    target = Path(args.path).resolve()

    if not target.exists():
        print(f"Error: {target} does not exist", file=sys.stderr)
        sys.exit(1)
    if not target.is_dir():
        print(f"Error: {target} is not a directory", file=sys.stderr)
        sys.exit(1)

    entries = scan_directory(target)
    print_report(entries, target, sort_by=args.sort_by, show_all=args.all, top_n=args.top_n)


if __name__ == "__main__":
    main()
