#!/usr/bin/env python3
"""Initialize a new knowledge base for Obsidian or SiYuan platforms.

Creates directory structure, initial files, and frontmatter based on the
chosen platform and methodology (PARA, IMF, or Hybrid).

Usage:
    python kb_init.py --platform obsidian --methodology para --name "My KB"
    python kb_init.py --platform siyuan --methodology imf --name "思源知识库" --modules "AI,ML,DL"
    python kb_init.py --dry-run --platform obsidian --methodology hybrid --name "Test"
"""

import argparse
import json
import os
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
# Frontmatter helpers
# ---------------------------------------------------------------------------
TODAY = datetime.now().strftime("%Y-%m-%d")


def _frontmatter(ftype, tags, links=None):
    lines = [
        "---",
        f"type: {ftype}",
        f"tags: [{', '.join(tags)}]",
        f"created: {TODAY}",
        f"updated: {TODAY}",
    ]
    if links:
        lines.append(f'links: "{links}"')
    lines.append("status: draft")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Obsidian generators
# ---------------------------------------------------------------------------
OBSIDIAN_GITIGNORE = """\
.obsidian/workspace.json
.obsidian/workspace-mobile.json
.trash/
"""

OBSIDIAN_APP_JSON = {"minimal": True}

OBSIDIAN_PLUGINS_JSON = []

OBSIDIAN_HOTKEYS_JSON = {}


def _obsidian_config(base: Path, dry: bool):
    """Create minimal .obsidian/ configuration."""
    obsidian_dir = base / ".obsidian"
    files = {
        "app.json": json.dumps(OBSIDIAN_APP_JSON, indent=2, ensure_ascii=False),
        "community-plugins.json": json.dumps(
            OBSIDIAN_PLUGINS_JSON, indent=2, ensure_ascii=False
        ),
        "hotkeys.json": json.dumps(
            OBSIDIAN_HOTKEYS_JSON, indent=2, ensure_ascii=False
        ),
    }
    for name, content in files.items():
        fp = obsidian_dir / name
        if dry:
            _dry(f"  create  {fp}")
        else:
            obsidian_dir.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")
            _ok(f"  created {fp}")


def _obsidian_home(base: Path, name: str, dry: bool):
    """Create 00-导航与索引/首页.md."""
    nav_dir = base / "00-导航与索引"
    fp = nav_dir / "首页.md"
    fm = _frontmatter("index", [name], links="[[首页]]")
    body = f"# {name}\n\n> 本知识库创建于 {TODAY}\n\n## 导航\n\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        nav_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _obsidian_incubator(base: Path, dry: bool):
    """Create _孵化/_孵化说明.md."""
    inc_dir = base / "_孵化"
    fp = inc_dir / "_孵化说明.md"
    fm = _frontmatter("guide", ["孵化"], links="[[首页]]")
    body = "# 孵化区\n\n此处存放尚未归类的笔记草稿。确认内容成熟后，请移动到对应模块目录中。\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        inc_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _obsidian_gitignore(base: Path, dry: bool):
    fp = base / ".gitignore"
    if dry:
        _dry(f"  create  {fp}")
    else:
        fp.write_text(OBSIDIAN_GITIGNORE, encoding="utf-8")
        _ok(f"  created {fp}")


def _obsidian_module(base: Path, number: str, mod_name: str, dry: bool):
    """Create a numbered module directory with a MOC file."""
    mod_dir = base / f"{number}-{mod_name}"
    fp = mod_dir / f"{mod_name}_MOC.md"
    fm = _frontmatter("moc", [mod_name], links="[[首页]]")
    body = f"# {mod_name}\n\n## 概述\n\n<!-- 在此描述本模块的范围和目标 -->\n\n## 笔记\n\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        mod_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _obsidian_para(base: Path, dry: bool):
    """Create PARA directories: Projects, Areas, Resources, Archives."""
    para_map = {
        "10": "Projects",
        "20": "Areas",
        "30": "Resources",
        "40": "Archives",
    }
    for num, name in para_map.items():
        _obsidian_module(base, num, name, dry)


def _obsidian_imf(base: Path, modules: list, dry: bool):
    """Create Index + numbered MOC directories for IMF methodology."""
    idx_dir = base / "00-Index"
    fp = idx_dir / "Index_MOC.md"
    fm = _frontmatter("index", ["Index"], links="[[首页]]")
    body = "# Index\n\n## Map of Content\n\n"
    for mod in modules:
        body += f"- [[{mod}_MOC|{mod}]]\n"
    body += "\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        idx_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")

    for i, mod in enumerate(modules, 1):
        _obsidian_module(base, f"{i:02d}", mod, dry)


def _obsidian_hybrid(base: Path, modules: list, dry: bool):
    """Create PARA directories with MOC files inside each for hybrid methodology."""
    para_map = {
        "10": "Projects",
        "20": "Areas",
        "30": "Resources",
        "40": "Archives",
    }
    for num, name in para_map.items():
        _obsidian_module(base, num, name, dry)


# ---------------------------------------------------------------------------
# SiYuan generators
# ---------------------------------------------------------------------------
SIYUAN_NOTEBOOK_CONF = {
    "name": "",
    "closed": False,
    "sort": 0,
    "icon": "",
    "schema": {"title": "Doc", "type": "NodeDocument"},
}


def _siyuan_notebook_conf(base: Path, name: str, dry: bool):
    fp = base / "data" / ".siyuan" / "conf.json"
    conf = dict(SIYUAN_NOTEBOOK_CONF)
    conf["name"] = name
    content = json.dumps(conf, indent=2, ensure_ascii=False)
    if dry:
        _dry(f"  create  {fp}")
    else:
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _siyuan_home(base: Path, name: str, dry: bool):
    fp = base / "data" / "首页.sy.md"
    fm = _frontmatter("index", [name], links="((首页))")
    body = f"# {name}\n\n> 本知识库创建于 {TODAY}\n\n## 导航\n\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _siyuan_incubator(base: Path, dry: bool):
    inc_dir = base / "data" / "_孵化"
    fp = inc_dir / "_孵化说明.sy.md"
    fm = _frontmatter("guide", ["孵化"], links="((首页))")
    body = "# 孵化区\n\n此处存放尚未归类的笔记草稿。确认内容成熟后，请移动到对应模块目录中。\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        inc_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _siyuan_module(base: Path, number: str, mod_name: str, dry: bool):
    mod_dir = base / "data" / f"{number}-{mod_name}"
    fp = mod_dir / f"{mod_name}_MOC.sy.md"
    fm = _frontmatter("moc", [mod_name], links="((首页))")
    body = f"# {mod_name}\n\n## 概述\n\n<!-- 在此描述本模块的范围和目标 -->\n\n## 笔记\n\n"
    content = fm + body
    if dry:
        _dry(f"  create  {fp}")
    else:
        mod_dir.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        _ok(f"  created {fp}")


def _siyuan_para(base: Path, dry: bool):
    para_map = {
        "10": "Projects",
        "20": "Areas",
        "30": "Resources",
        "40": "Archives",
    }
    for num, name in para_map.items():
        _siyuan_module(base, num, name, dry)


def _siyuan_imf(base: Path, modules: list, dry: bool):
    _siyuan_module(base, "00", "Index", dry)
    for i, mod in enumerate(modules, 1):
        _siyuan_module(base, f"{i:02d}", mod, dry)


def _siyuan_hybrid(base: Path, modules: list, dry: bool):
    _siyuan_para(base, dry)


# ---------------------------------------------------------------------------
# Default modules per methodology
# ---------------------------------------------------------------------------
DEFAULT_MODULES = {
    "para": [],
    "imf": [
        "核心概念",
        "方法论",
        "工具与技术",
        "案例分析",
        "参考资料",
    ],
    "hybrid": [],
}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Initialize a new knowledge base for Obsidian or SiYuan.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Obsidian with PARA
  python kb_init.py --platform obsidian --methodology para --name "My KB"

  # SiYuan with IMF and custom modules
  python kb_init.py --platform siyuan --methodology imf --name "AI知识库" --modules "NLP,CV,LLM"

  # Dry run to preview structure
  python kb_init.py --dry-run --platform obsidian --methodology hybrid --name "Test KB"
""",
    )
    parser.add_argument(
        "--platform",
        required=True,
        choices=["obsidian", "siyuan"],
        help="Target platform: obsidian or siyuan",
    )
    parser.add_argument(
        "--methodology",
        required=True,
        choices=["para", "imf", "hybrid"],
        help="Knowledge organization methodology",
    )
    parser.add_argument(
        "--name",
        required=True,
        help='Knowledge base domain name (e.g. "领域名称")',
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Output directory for the knowledge base (default: current directory)",
    )
    parser.add_argument(
        "--modules",
        default=None,
        help="Comma-separated module names (overrides auto-generation)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be created without creating files",
    )

    args = parser.parse_args()

    platform = args.platform
    methodology = args.methodology
    kb_name = args.name
    output_dir = Path(args.output_dir).resolve()
    dry = args.dry_run

    if args.modules:
        modules = [m.strip() for m in args.modules.split(",") if m.strip()]
    else:
        modules = list(DEFAULT_MODULES.get(methodology, []))

    kb_root = output_dir / kb_name

    print()
    print(f"{BOLD}Knowledge Base Initialization{RESET}")
    print(f"  Platform:     {platform}")
    print(f"  Methodology:  {methodology}")
    print(f"  Name:         {kb_name}")
    print(f"  Root:         {kb_root}")
    print(f"  Modules:      {', '.join(modules) if modules else '(auto)'}")
    print(f"  Dry run:      {dry}")
    print()

    if kb_root.exists() and any(kb_root.iterdir()):
        _err(f"Directory {kb_root} already exists and is not empty.")
        sys.exit(1)

    if platform == "obsidian":
        if dry:
            _dry(f"mkdir -p {kb_root}")
        else:
            kb_root.mkdir(parents=True, exist_ok=True)

        _obsidian_config(kb_root, dry)
        _obsidian_home(kb_root, kb_name, dry)
        _obsidian_incubator(kb_root, dry)
        _obsidian_gitignore(kb_root, dry)

        if methodology == "para":
            _obsidian_para(kb_root, dry)
        elif methodology == "imf":
            _obsidian_imf(kb_root, modules, dry)
        elif methodology == "hybrid":
            _obsidian_hybrid(kb_root, modules, dry)

    elif platform == "siyuan":
        if dry:
            _dry(f"mkdir -p {kb_root}/data")
        else:
            (kb_root / "data").mkdir(parents=True, exist_ok=True)

        _siyuan_notebook_conf(kb_root, kb_name, dry)
        _siyuan_home(kb_root, kb_name, dry)
        _siyuan_incubator(kb_root, dry)

        if methodology == "para":
            _siyuan_para(kb_root, dry)
        elif methodology == "imf":
            _siyuan_imf(kb_root, modules, dry)
        elif methodology == "hybrid":
            _siyuan_hybrid(kb_root, modules, dry)

    print()
    _ok(f"Knowledge base '{kb_name}' initialized at {kb_root}")
    print()


if __name__ == "__main__":
    main()
