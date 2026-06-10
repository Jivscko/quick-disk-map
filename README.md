# quick-disk-map

A fast CLI disk usage analyzer that visualizes directory sizes as a color-coded bar chart right in your terminal.

## Features

- **Color-coded output** — sizes are colored by severity (green → yellow → red)
- **Fast scanning** — uses `os.scandir()` for efficient directory traversal
- **Flexible sorting** — sort by size, name, or item count
- **Configurable** — show top N items or all entries
- **Zero dependencies** — pure Python 3, no pip install needed

## Installation

```bash
git clone https://github.com/Jivscko/quick-disk-map.git
cd quick-disk-map
```

No dependencies required — just Python 3.6+.

## Usage

```bash
# Scan current directory (show top 10 by size)
python quick_disk_map.py

# Scan a specific path
python quick_disk_map.py /home/user

# Show top 20 items
python quick_disk_map.py /var/log -n 20

# Show all items
python quick_disk_map.py . -a

# Sort alphabetically
python quick_disk_map.py . --sort-by name

# Sort by file count (directories first)
python quick_disk_map.py . --sort-by count
```

## Example Output

```
  quick-disk-map — Disk usage for /home/user
  Total: 4.23 GB across 10 items

    1.    1.85 GB  43.7% █████████████░░░░░░░░░░░░░░░░░░ node_modules/ (142857 files)
    2.    892.15 MB  20.6% ██████░░░░░░░░░░░░░░░░░░░░░░░░ .git/ (8934 files)
    3.    456.00 MB  10.5% ███░░░░░░░░░░░░░░░░░░░░░░░░░░░ venv/ (3201 files)
    4.    234.50 MB   5.4% ██░░░░░░░░░░░░░░░░░░░░░░░░░░░░ assets/ (512 files)
    5.     89.20 MB   2.1% █░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ dist/ (47 files)
```

## How It Works

1. Scans the target directory using `os.scandir()` (faster than `os.listdir()`)
2. For each directory entry, recursively calculates total size and file count
3. Skips symlinks to avoid counting the same data twice
4. Renders a color-coded bar chart sorted by the chosen metric

## License

MIT
