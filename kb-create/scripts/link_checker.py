#!/usr/bin/env python3
"""Validate links in a knowledge base.

Checks wikilinks [[...]] and embeds ![[...]] for Obsidian, block references
((...)) for SiYuan, and external HTTP/HTTPS URLs for both platforms.

Usage:
    python link_checker.py /path/to/kb
    python link_checker.py --platform obsidian --fix /path/to/kb
    python link_checker.py --report-only --format json /path/to/kb
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from difflib import get_close_matches
from pathlib import Path
from urllib.parse import urlparse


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
    """Auto-detect platform based on directory contents."""
    if (root / ".obsidian").is_dir():
        return "obsidian"
    if (root / "data").is_dir():
        return "siyuan"
    _err("Cannot auto-detect platform. Please specify --platform.")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Link extraction
# ---------------------------------------------------------------------------
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
EMBED_RE = re.compile(r"!\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
BLOCK_RE = re.compile(r"\(\(([^)]+)\)\)")
URL_RE = re.compile(r"https?://[^\s)>\"\']+")


def extract_links(content: str, platform: str):
    """Extract all internal and external links from file content.

    Returns:
        wikilinks: list of raw link targets (without alias)
        embeds:    list of embed targets
        blocks:    list of block IDs (SiYuan only)
        urls:      list of external URLs
    """
    wikilinks = [m.group(1) for m in WIKILINK_RE.finditer(content)]
    embeds = [m.group(1) for m in EMBED_RE.finditer(content)]
    blocks = [m.group(1) for m in BLOCK_RE.finditer(content)] if platform == "siyuan" else []
    urls = [m.group(0).rstrip(".,;:!?)") for m in URL_RE.finditer(content)]
    return wikilinks, embeds, blocks, urls


# ---------------------------------------------------------------------------
# File discovery
# ---------------------------------------------------------------------------
def collect_md_files(root: Path, platform: str):
    """Collect all markdown files in the knowledge base."""
    if platform == "obsidian":
        search_root = root
    else:
        search_root = root / "data"

    files = []
    if not search_root.exists():
        return files
    for fp in search_root.rglob("*.md"):
        if ".obsidian" in fp.parts:
            continue
        files.append(fp)
    return sorted(files)


# ---------------------------------------------------------------------------
# Obsidian link validation
# ---------------------------------------------------------------------------
def validate_obsidian_link(target: str, root: Path) -> bool:
    """Check if a wikilink or embed target exists as a .md file."""
    # Try exact path
    candidate = root / (target + ".md")
    if candidate.exists():
        return True
    # Try as subpath: "dir/file" -> "dir/file.md"
    candidate = root / (target + ".md")
    if candidate.exists():
        return True
    # Try with the target as a filename anywhere
    name_only = Path(target).name
    for fp in root.rglob(name_only + ".md"):
        if ".obsidian" not in fp.parts:
            return True
    # Try with just the stem (link might not include .md)
    for fp in root.rglob(target + ".md"):
        if ".obsidian" not in fp.parts:
            return True
    return False


# ---------------------------------------------------------------------------
# SiYuan block validation
# ---------------------------------------------------------------------------
_SIYUAN_BLOCK_ID_RE = re.compile(r"^\d{14}-[a-zA-Z0-9]+$")


def validate_siyuan_blocks(blocks: list, root: Path) -> dict:
    """Validate SiYuan block IDs by scanning .sy.md files.

    Returns dict mapping block_id -> list of files where found.
    """
    found = defaultdict(list)
    data_dir = root / "data"
    if not data_dir.exists():
        return found
    for fp in data_dir.rglob("*.md"):
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        # SiYuan blocks are often defined as: ^block-id or id: block-id
        for bid in set(blocks):
            if bid in content:
                found[bid].append(str(fp))
    return dict(found)


# ---------------------------------------------------------------------------
# External URL checking (lightweight, no network for report-only)
# ---------------------------------------------------------------------------
def check_url_reachable(url: str, timeout: int = 5) -> bool:
    """Attempt a HEAD request to check if URL is reachable."""
    try:
        import urllib.request
        import urllib.error

        req = urllib.request.Request(url, method="HEAD")
        req.add_header("User-Agent", "kb-link-checker/1.0")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status < 400
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Find similar filenames for auto-fix
# ---------------------------------------------------------------------------
def find_similar_files(target: str, root: Path, platform: str, n: int = 3):
    """Find files with similar names to a broken link target."""
    if platform == "obsidian":
        search_root = root
    else:
        search_root = root / "data"
    if not search_root.exists():
        return []
    all_names = set()
    for fp in search_root.rglob("*.md"):
        rel = fp.relative_to(search_root)
        all_names.add(str(rel.with_suffix("")))
        all_names.add(fp.stem)
    name = Path(target).name if "/" in target or "\\" in target else target
    matches = get_close_matches(name, all_names, n=n, cutoff=0.6)
    return matches


# ---------------------------------------------------------------------------
# Fix broken link
# ---------------------------------------------------------------------------
def fix_link_in_file(
    filepath: Path,
    old_target: str,
    new_target: str,
    link_type: str,
):
    """Replace a broken link target with a fixed one in a file."""
    try:
        content = filepath.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        _err(f"  Cannot read {filepath}")
        return False

    if link_type == "wikilink":
        # Replace [[old]] and [[old|alias]]
        pattern = re.compile(
            r"\[\[" + re.escape(old_target) + r"(?:\|[^\]]+)?\]\]"
        )
        replacement = f"[[{new_target}]]"
        new_content = pattern.sub(replacement, content)
    elif link_type == "embed":
        pattern = re.compile(
            r"!\[\[" + re.escape(old_target) + r"(?:\|[^\]]+)?\]\]"
        )
        replacement = f"![[{new_target}]]"
        new_content = pattern.sub(replacement, content)
    else:
        return False

    if new_content == content:
        return False

    filepath.write_text(new_content, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Validate links in a knowledge base.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Auto-detect platform and check links
  python link_checker.py /path/to/kb

  # Specify platform and auto-fix broken links
  python link_checker.py --platform obsidian --fix /path/to/kb

  # Report only, no suggestions, JSON output
  python link_checker.py --report-only --format json /path/to/kb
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
        "--fix",
        action="store_true",
        help="Attempt to auto-fix broken links by finding similar filenames",
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Only output report without suggesting fixes",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--check-urls",
        action="store_true",
        help="Check external URLs for reachability (slower)",
    )

    args = parser.parse_args()

    root = Path(args.kb_path).resolve()
    if not root.is_dir():
        _err(f"Not a directory: {root}")
        sys.exit(1)

    platform = args.platform
    if platform == "auto":
        platform = detect_platform(root)

    _info(f"Platform: {platform}")
    _info(f"Root:     {root}")

    md_files = collect_md_files(root, platform)
    _info(f"Found {len(md_files)} markdown files")

    # Collect link statistics
    total_wikilinks = 0
    total_embeds = 0
    total_blocks = 0
    total_urls = 0
    broken_wikilinks = []  # (target, source_file)
    broken_embeds = []
    valid_urls = []
    broken_urls = []
    url_list = []

    # Per-file results
    file_results = {}

    # Extract all links
    all_wikilink_targets = set()
    all_embed_targets = set()
    all_block_ids = set()

    for fp in md_files:
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        rel = fp.relative_to(root)
        wikilinks, embeds, blocks, urls = extract_links(content, platform)

        all_wikilink_targets.update(wikilinks)
        all_embed_targets.update(embeds)
        all_block_ids.update(blocks)
        url_list.extend(urls)

        total_wikilinks += len(wikilinks)
        total_embeds += len(embeds)
        total_blocks += len(blocks)
        total_urls += len(urls)

        file_results[str(rel)] = {
            "wikilinks": wikilinks,
            "embeds": embeds,
            "blocks": blocks,
            "urls": urls,
        }

    # Validate Obsidian links
    if platform == "obsidian":
        for target in sorted(all_wikilink_targets):
            if not validate_obsidian_link(target, root):
                broken_wikilinks.append(target)
        for target in sorted(all_embed_targets):
            if not validate_obsidian_link(target, root):
                broken_embeds.append(target)

    # Validate SiYuan block refs
    elif platform == "siyuan":
        if all_block_ids:
            found_blocks = validate_siyuan_blocks(list(all_block_ids), root)
            for bid in sorted(all_block_ids):
                if bid not in found_blocks:
                    broken_wikilinks.append(bid)

    # Validate external URLs (optional)
    if args.check_urls and url_list:
        _info("Checking external URLs...")
        unique_urls = list(set(url_list))
        for i, url in enumerate(unique_urls):
            if (i + 1) % 20 == 0:
                _info(f"  Checked {i + 1}/{len(unique_urls)} URLs...")
            if check_url_reachable(url):
                valid_urls.append(url)
            else:
                broken_urls.append(url)
    elif url_list:
        _info(
            f"Found {len(set(url_list))} unique external URLs. "
            "Use --check-urls to verify reachability."
        )

    # Build report
    valid_internal = (
        total_wikilinks - len(broken_wikilinks) - len(broken_embeds)
    )
    report = {
        "platform": platform,
        "root": str(root),
        "files_scanned": len(md_files),
        "total_internal_links": total_wikilinks + total_embeds + total_blocks,
        "valid_internal_links": valid_internal,
        "broken_internal_links": len(broken_wikilinks) + len(broken_embeds),
        "broken_wikilinks": broken_wikilinks,
        "broken_embeds": broken_embeds,
        "total_external_urls": len(set(url_list)),
        "reachable_urls": len(valid_urls),
        "unreachable_urls": broken_urls,
    }

    # Output report
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
        sys.exit(0)

    if args.format == "markdown":
        print(f"# Link Check Report")
        print(f"- **Platform**: {platform}")
        print(f"- **Files scanned**: {len(md_files)}")
        print(f"- **Total internal links**: {report['total_internal_links']}")
        print(f"- **Valid**: {report['valid_internal_links']}")
        print(f"- **Broken**: {report['broken_internal_links']}")
        if broken_wikilinks:
            print(f"\n## Broken Wikilinks\n")
            for t in broken_wikilinks:
                print(f"- `{t}`")
        if broken_embeds:
            print(f"\n## Broken Embeds\n")
            for t in broken_embeds:
                print(f"- `{t}`")
        if args.check_urls:
            print(f"\n## External URLs\n")
            print(f"- **Checked**: {len(valid_urls) + len(broken_urls)}")
            print(f"- **Reachable**: {len(valid_urls)}")
            print(f"- **Unreachable**: {len(broken_urls)}")
        sys.exit(0)

    # Text output (default)
    print()
    print(f"{BOLD}Link Check Report{RESET}")
    print(f"  Platform:           {platform}")
    print(f"  Files scanned:      {len(md_files)}")
    print(f"  Internal links:     {total_wikilinks} wikilinks, {total_embeds} embeds, {total_blocks} blocks")
    print(f"  Valid internal:     {GREEN}{valid_internal}{RESET}")
    print(f"  Broken internal:    {RED}{len(broken_wikilinks) + len(broken_embeds)}{RESET}")
    print(f"  External URLs:      {len(set(url_list))} unique")

    if args.check_urls:
        print(f"  Reachable:         {GREEN}{len(valid_urls)}{RESET}")
        print(f"  Unreachable:       {RED}{len(broken_urls)}{RESET}")

    if broken_wikilinks:
        print()
        print(f"{YELLOW}Broken Wikilinks ({len(broken_wikilinks)}):{RESET}")
        for t in broken_wikilinks:
            print(f"  - {t}")

    if broken_embeds:
        print()
        print(f"{YELLOW}Broken Embeds ({len(broken_embeds)}):{RESET}")
        for t in broken_embeds:
            print(f"  - {t}")

    if broken_urls:
        print()
        print(f"{YELLOW}Unreachable URLs ({len(broken_urls)}):{RESET}")
        for u in broken_urls:
            print(f"  - {u}")

    # Auto-fix
    if args.fix and not args.report_only:
        all_broken = broken_wikilinks + broken_embeds
        if not all_broken:
            _ok("No broken links to fix.")
            sys.exit(0)

        print()
        _info("Attempting auto-fix...")
        fixes_applied = 0
        for target in all_broken:
            similar = find_similar_files(target, root, platform)
            if not similar:
                _warn(f"  No match found for: {target}")
                continue

            best_match = similar[0]
            _info(f"  Fixing '{target}' -> '{best_match}'")

            # Fix in all files that reference the broken link
            for fp in md_files:
                rel = fp.relative_to(root)
                res = file_results.get(str(rel), {})
                link_type = (
                    "wikilink"
                    if target in res.get("wikilinks", [])
                    else "embed"
                    if target in res.get("embeds", [])
                    else None
                )
                if link_type:
                    if fix_link_in_file(fp, target, best_match, link_type):
                        fixes_applied += 1
                        _ok(f"    Fixed in {rel}")

        print()
        _ok(f"Applied {fixes_applied} fixes.")

    print()


if __name__ == "__main__":
    main()
