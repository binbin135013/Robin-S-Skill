#!/usr/bin/env python3
"""Convert knowledge bases between Obsidian and SiYuan formats.

Bidirectional conversion:
  - obsidian-to-siyuan: [[wikilink]] -> ((block-id)), generate SiYuan structure
  - siyuan-to-obsidian: SiYuan exports -> Obsidian vault with [[wikilink]]

Usage:
    python platform_adapter.py obsidian-to-siyuan --input-dir /obsidian --output-dir /siyuan
    python platform_adapter.py siyuan-to-obsidian --input-dir /siyuan --output-dir /obsidian
    python platform_adapter.py obsidian-to-siyuan --dry-run --input-dir /obsidian --output-dir /siyuan
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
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


def _dry(msg):
    print(f"{YELLOW}[DRY]{RESET} {msg}")


def _err(msg):
    print(f"{RED}[ERR]{RESET} {msg}")


# ---------------------------------------------------------------------------
# Block ID generation (deterministic for link mapping)
# ---------------------------------------------------------------------------
_block_counter = 0
_block_map = {}  # obsidian_target -> siyuan_block_id


def _generate_block_id(label: str) -> str:
    """Generate a deterministic SiYuan-style block ID from a label."""
    global _block_counter
    if label in _block_map:
        return _block_map[label]
    _block_counter += 1
    # Use a hash-like prefix with timestamp for uniqueness
    prefix = datetime.now().strftime("%Y%m%d%H%M")
    bid = f"{prefix}{_block_counter:06d}"
    _block_map[label] = bid
    return bid


def _reset_state():
    """Reset conversion state for a new run."""
    global _block_counter, _block_map
    _block_counter = 0
    _block_map = {}


# ---------------------------------------------------------------------------
# Obsidian -> SiYuan conversion
# ---------------------------------------------------------------------------
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
EMBED_RE = re.compile(r"!\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


def convert_obsidian_to_siyuan(content: str) -> str:
    """Convert Obsidian markdown to SiYuan format.

    - [[link]] or [[link|alias]] -> ((block-id))
    - ![[embed]] -> SiYuan embed syntax
    - Update frontmatter links format
    """
    result = content

    # Convert wikilinks to block references
    def _replace_wikilink(m):
        target = m.group(1)
        alias = m.group(2)
        bid = _generate_block_id(target)
        display = alias if alias else target
        return f"(({bid}))"
        # Note: SiYuan block refs don't support alias display the same way,
        # but we embed the block ID.

    def _replace_wikilink_with_display(m):
        target = m.group(1)
        alias = m.group(2)
        bid = _generate_block_id(target)
        if alias:
            return f"[{alias}]((({bid})))"
        return f"(({bid}))"

    result = WIKILINK_RE.sub(_replace_wikilink_with_display, result)

    # Convert embeds: ![[file]] -> SiYuan block embed syntax
    def _replace_embed(m):
        target = m.group(1)
        bid = _generate_block_id(target)
        return f"!((({bid})))"

    result = EMBED_RE.sub(_replace_embed, result)

    # Convert frontmatter links
    def _update_frontmatter_links(m):
        fm = m.group(1)
        # Convert links: "[[首页]]" -> "((block-id))"
        fm = re.sub(
            r'\[\[([^\]]+)\]\]',
            lambda lm: f"((({_generate_block_id(lm.group(1))})))",
            fm,
        )
        return f"---\n{fm}\n---"

    result = FRONTMATTER_RE.sub(_update_frontmatter_links, result)

    return result


def convert_obsidian_to_siyuan_dir(input_dir: Path, output_dir: Path, dry: bool):
    """Convert an entire Obsidian vault to SiYuan structure."""
    siyuan_data = output_dir / "data"

    _reset_state()

    md_files = []
    if input_dir.is_dir():
        for fp in input_dir.rglob("*.md"):
            if ".obsidian" in fp.parts or ".git" in fp.parts:
                continue
            md_files.append(fp)

    _info(f"Found {len(md_files)} markdown files to convert")

    # Create SiYuan directory structure
    # Map Obsidian paths to SiYuan data/ paths
    created_dirs = set()

    for fp in md_files:
        rel = fp.relative_to(input_dir)
        # Change extension to .sy.md for SiYuan
        new_rel = str(rel.with_suffix(".sy.md"))
        dest = siyuan_data / new_rel
        parent = dest.parent

        if parent not in created_dirs:
            if dry:
                _dry(f"  mkdir  {parent}")
            else:
                parent.mkdir(parents=True, exist_ok=True)
            created_dirs.add(parent)

        # Convert content
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            _warn(f"  Cannot read: {fp}")
            continue

        converted = convert_obsidian_to_siyuan(content)

        if dry:
            _dry(f"  create {dest}")
        else:
            dest.write_text(converted, encoding="utf-8")
            _ok(f"  converted {rel} -> {new_rel}")

    # Save block ID mapping for reference
    if _block_map:
        map_file = output_dir / "block_id_mapping.json"
        if dry:
            _dry(f"  create {map_file}")
        else:
            map_file.write_text(
                json.dumps(_block_map, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            _info(f"  Block ID mapping saved to {map_file}")


# ---------------------------------------------------------------------------
# SiYuan -> Obsidian conversion
# ---------------------------------------------------------------------------
BLOCK_REF_RE = re.compile(r"\(\(([^)]+)\)\)")
BLOCK_EMBED_RE = re.compile(r"!\(\(\(([^)]+)\)\)\)")
BLOCK_REF_LINK_RE = re.compile(r"\[([^\]]+)\]\(\(\(([^)]+)\)\)\)")
SY_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


def convert_siyuan_to_obsidian(
    content: str,
    block_map: dict,
) -> str:
    """Convert SiYuan markdown to Obsidian format.

    - ((block-id)) -> [[original-label]]
    - !(((block-id))) -> ![[original-label]]
    - [alias](((block-id))) -> [[original-label|alias]]
    - Rebuild frontmatter with wikilink syntax
    """
    result = content

    # Convert block ref links: [alias](((bid))) -> [[label|alias]]
    def _replace_block_link(m):
        alias = m.group(1)
        bid = m.group(2)
        label = block_map.get(bid, bid)
        return f"[[{label}|{alias}]]"

    result = BLOCK_REF_LINK_RE.sub(_replace_block_link, result)

    # Convert block embeds: !(((bid))) -> ![[label]]
    def _replace_block_embed(m):
        bid = m.group(1)
        label = block_map.get(bid, bid)
        return f"![[{label}]]"

    result = BLOCK_EMBED_RE.sub(_replace_block_embed, result)

    # Convert block references: ((bid)) -> [[label]]
    def _replace_block_ref(m):
        bid = m.group(1)
        label = block_map.get(bid, bid)
        return f"[[{label}]]"

    result = BLOCK_REF_RE.sub(_replace_block_ref, result)

    # Convert frontmatter block refs back to wikilinks
    def _update_frontmatter(m):
        fm = m.group(1)
        fm = re.sub(
            r"\(\(([^)]+)\)\)",
            lambda lm: f"[[{block_map.get(lm.group(1), lm.group(1))}]]",
            fm,
        )
        return f"---\n{fm}\n---"

    result = SY_FRONTMATTER_RE.sub(_update_frontmatter, result)

    return result


def convert_siyuan_to_obsidian_dir(
    input_dir: Path,
    output_dir: Path,
    dry: bool,
):
    """Convert a SiYuan data directory to Obsidian vault structure."""
    siyuan_data = input_dir / "data"

    _reset_state()

    # Try to load block ID mapping if available
    block_map = {}
    map_file = input_dir / "block_id_mapping.json"
    if map_file.exists():
        try:
            raw = json.loads(map_file.read_text(encoding="utf-8"))
            # Reverse the map: block_id -> label
            block_map = {v: k for k, v in raw.items()}
            _info(f"Loaded {len(block_map)} block ID mappings from {map_file.name}")
        except (OSError, json.JSONDecodeError):
            _warn("Could not load block_id_mapping.json, using raw IDs")

    # Find SiYuan markdown files (.sy.md and .md)
    md_files = []
    search_root = siyuan_data if siyuan_data.exists() else input_dir
    for fp in search_root.rglob("*.md"):
        md_files.append(fp)

    _info(f"Found {len(md_files)} markdown files to convert")

    for fp in md_files:
        rel = fp.relative_to(search_root)
        # Strip .sy prefix if present
        stem = fp.stem
        if stem.endswith(".sy"):
            stem = stem[:-3]
        new_rel = str(Path(rel).parent / (stem + ".md"))
        dest = output_dir / new_rel
        parent = dest.parent

        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            _warn(f"  Cannot read: {fp}")
            continue

        converted = convert_siyuan_to_obsidian(content, block_map)

        if dry:
            _dry(f"  mkdir  {parent}")
            _dry(f"  create {dest}")
        else:
            parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(converted, encoding="utf-8")
            _ok(f"  converted {rel} -> {new_rel}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Convert knowledge bases between Obsidian and SiYuan formats.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Obsidian -> SiYuan
  python platform_adapter.py obsidian-to-siyuan \\
      --input-dir /my-obsidian-vault \\
      --output-dir /my-siyuan-kb

  # SiYuan -> Obsidian
  python platform_adapter.py siyuan-to-obsidian \\
      --input-dir /my-siyuan-kb \\
      --output-dir /my-obsidian-vault

  # Dry run to preview changes
  python platform_adapter.py obsidian-to-siyuan \\
      --dry-run --input-dir ./obsidian --output-dir ./siyuan

Conversion details:
  - [[wikilink]] -> ((block-id)) and reverse
  - ![[embed]] -> !(((block-id))) and reverse
  - [[link|alias]] -> [alias](((block-id))) and reverse
  - Frontmatter links are converted automatically
  - A block_id_mapping.json file is created for round-trip reference
""",
    )
    parser.add_argument(
        "direction",
        choices=["obsidian-to-siyuan", "siyuan-to-obsidian"],
        help="Conversion direction",
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Input directory (Obsidian vault root or SiYuan KB root)",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Output directory for converted files",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be converted without writing files",
    )

    args = parser.parse_args()

    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    direction = args.direction
    dry = args.dry_run

    if not input_dir.is_dir():
        _err(f"Input directory does not exist: {input_dir}")
        sys.exit(1)

    if output_dir.exists() and any(output_dir.iterdir()):
        _err(f"Output directory is not empty: {output_dir}")
        sys.exit(1)

    print()
    print(f"{BOLD}Platform Adapter: {direction}{RESET}")
    print(f"  Input:   {input_dir}")
    print(f"  Output:  {output_dir}")
    print(f"  Dry run: {dry}")
    print()

    if direction == "obsidian-to-siyuan":
        convert_obsidian_to_siyuan_dir(input_dir, output_dir, dry)
    else:
        convert_siyuan_to_obsidian_dir(input_dir, output_dir, dry)

    print()
    _ok(f"Conversion complete: {direction}")
    print()


if __name__ == "__main__":
    main()
