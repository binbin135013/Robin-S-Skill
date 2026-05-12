#!/usr/bin/env python3
"""Content quality checker — count lines per file and report quality.

Flags files below a minimum line threshold (excluding MOC, index, template,
navigation, and incubator files).

Usage:
    python line_counter.py /path/to/kb
    python line_counter.py --min-lines 100 --format json /path/to/kb
    python line_counter.py --sort lines --platform obsidian /path/to/kb
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# ANSI color helpers
# ---------------------------------------------------------------------------
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RED = "\033[91m"
RESET = "\033[0m"
BOLD = "\033[1m"


def _ok(msg):
    print(f"{GREEN}[OK]{RESET} {msg}")


def _info(msg):
    print(f"{CYAN}[INFO]{RESET} {msg}")


def _warn(msg):
    print(f"{YELLOW}[WARN]{RESET} {msg}")


def _err(msg):
    print(f"{RED}[ERR]{RESET} {msg}")


# ---------------------------------------------------------------------------
# Platform detection
# ---------------------------------------------------------------------------
def detect_platform(root: Path) -> str:
    if (root / ".obsidian").is_dir():
        return "obsidian"
    if (root / "data").is_dir():
        return "siyuan"
    _err("Cannot auto-detect platform. Please specify --platform.")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Exclusion patterns
# ---------------------------------------------------------------------------
# Files/dirs to exclude from quality checks
EXCLUDED_DIRS = {
    ".obsidian",
    ".git",
    ".trash",
    "_孵化",
    "templates",
    "template",
}

EXCLUDED_NAME_PATTERNS = re.compile(
    r"(?i)"
    r"(^首页|^home|^index)"
    r"|(_MOC$|_moc$)"
    r"|(模板|template)"
    r"|(导航|nav)"
    r"|(_模板$|_template$)"
    r"|(_说明$|_readme$)"
)


def is_excluded(fp: Path, root: Path) -> bool:
    """Check if a file should be excluded from quality analysis."""
    # Exclude by directory name
    rel = fp.relative_to(root)
    for part in rel.parts:
        if part in EXCLUDED_DIRS:
            return True
    # Exclude by filename pattern
    stem = fp.stem
    if EXCLUDED_NAME_PATTERNS.match(stem):
        return True
    return False


# ---------------------------------------------------------------------------
# File discovery
# ---------------------------------------------------------------------------
def collect_content_files(root: Path, platform: str):
    """Collect all markdown content files, excluding non-content files."""
    if platform == "obsidian":
        search_root = root
    else:
        search_root = root / "data"

    content_files = []
    excluded_files = []

    if not search_root.exists():
        return content_files, excluded_files

    for fp in search_root.rglob("*.md"):
        if is_excluded(fp, root):
            excluded_files.append(fp)
        else:
            content_files.append(fp)

    return sorted(content_files), sorted(excluded_files)


# ---------------------------------------------------------------------------
# Line counting
# ---------------------------------------------------------------------------
def count_lines(fp: Path) -> int:
    """Count non-empty lines in a file."""
    try:
        content = fp.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0
    return sum(1 for line in content.splitlines() if line.strip())


def classify_file(fp: Path) -> str:
    """Classify a file type based on frontmatter and naming."""
    try:
        content = fp.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return "unknown"

    stem = fp.stem.lower()
    if "_moc" in stem:
        return "moc"
    if stem in ("首页", "home", "index"):
        return "index"
    if "模板" in stem or "template" in stem:
        return "template"

    # Check frontmatter
    fm_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if fm_match:
        fm = fm_match.group(1)
        type_match = re.search(r"^type:\s*(.+)$", fm, re.MULTILINE)
        if type_match:
            return type_match.group(1).strip().lower()

    return "concept"


# ---------------------------------------------------------------------------
# Output formatters
# ---------------------------------------------------------------------------
def format_text(results, total, avg, below_threshold, min_lines):
    print()
    print(f"{BOLD}Content Quality Report{RESET}")
    print(f"  Total content files:  {total}")
    print(f"  Average lines:        {avg:.1f}")
    print(f"  Min threshold:        {min_lines} lines")
    print(f"  Below threshold:      {RED}{len(below_threshold)}{RESET}")
    print()

    if below_threshold:
        print(f"{YELLOW}Files below {min_lines} lines:{RESET}")
        for item in below_threshold:
            rel, lines, ftype = item["path"], item["lines"], item["type"]
            print(f"  {lines:>5} lines  [{ftype:<10}]  {rel}")
    else:
        _ok("All files meet the minimum line threshold.")
    print()


def format_json(results, total, avg, below_threshold, min_lines):
    data = {
        "total_content_files": total,
        "average_lines": round(avg, 1),
        "min_threshold": min_lines,
        "below_threshold_count": len(below_threshold),
        "below_threshold": below_threshold,
    }
    print(json.dumps(data, indent=2, ensure_ascii=False))


def format_markdown(results, total, avg, below_threshold, min_lines):
    print("# Content Quality Report")
    print()
    print(f"| Metric | Value |")
    print(f"|--------|-------|")
    print(f"| Total content files | {total} |")
    print(f"| Average lines | {avg:.1f} |")
    print(f"| Min threshold | {min_lines} lines |")
    print(f"| Below threshold | {len(below_threshold)} |")
    print()
    if below_threshold:
        print(f"## Files Below {min_lines} Lines")
        print()
        print("| Lines | Type | File |")
        print("|-------|------|------|")
        for item in below_threshold:
            print(f"| {item['lines']} | {item['type']} | `{item['path']}` |")
        print()
    else:
        print("All files meet the minimum line threshold.\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Content quality checker — count lines and flag short files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Default check (80 line minimum, auto-detect platform)
  python line_counter.py /path/to/kb

  # Custom threshold with JSON output
  python line_counter.py --min-lines 100 --format json /path/to/kb

  # Sort by line count, Markdown output
  python line_counter.py --sort lines --format markdown /path/to/kb

Excluded automatically:
  - MOC / index files, templates, navigation files
  - .obsidian/, _孵化/, .git/ directories
""",
    )
    parser.add_argument(
        "kb_path",
        help="Path to the knowledge base root directory",
    )
    parser.add_argument(
        "--platform",
        choices=["obsidian", "siyuan", "auto"],
        default="auto",
        help="Platform type (default: auto-detect)",
    )
    parser.add_argument(
        "--min-lines",
        type=int,
        default=80,
        help="Minimum line threshold per file (default: 80)",
    )
    parser.add_argument(
        "--format",
        choices=["table", "json", "markdown"],
        default="table",
        help="Output format (default: table)",
    )
    parser.add_argument(
        "--sort",
        choices=["lines", "name", "type"],
        default="lines",
        help="Sort order for below-threshold files (default: lines)",
    )

    args = parser.parse_args()

    root = Path(args.kb_path).resolve()
    if not root.is_dir():
        _err(f"Not a directory: {root}")
        sys.exit(1)

    platform = args.platform
    if platform == "auto":
        platform = detect_platform(root)

    min_lines = args.min_lines
    sort_key = args.sort

    _info(f"Platform: {platform}")
    _info(f"Root:     {root}")
    _info(f"Threshold: {min_lines} lines")

    content_files, excluded_files = collect_content_files(root, platform)
    _info(f"Content files: {len(content_files)} (excluded: {len(excluded_files)})")

    # Analyze each file
    results = []
    total_lines = 0
    for fp in content_files:
        lines = count_lines(fp)
        ftype = classify_file(fp)
        rel = str(fp.relative_to(root))
        results.append({
            "path": rel,
            "lines": lines,
            "type": ftype,
        })
        total_lines += lines

    total = len(results)
    avg = total_lines / total if total > 0 else 0

    # Find files below threshold
    below_threshold = [
        r for r in results if r["lines"] < min_lines
    ]

    # Sort below-threshold list
    if sort_key == "lines":
        below_threshold.sort(key=lambda x: x["lines"])
    elif sort_key == "name":
        below_threshold.sort(key=lambda x: x["path"])
    elif sort_key == "type":
        below_threshold.sort(key=lambda x: (x["type"], x["path"]))

    # Output
    fmt = args.format
    if fmt == "json":
        format_json(results, total, avg, below_threshold, min_lines)
    elif fmt == "markdown":
        format_markdown(results, total, avg, below_threshold, min_lines)
    else:
        format_text(results, total, avg, below_threshold, min_lines)


if __name__ == "__main__":
    main()
