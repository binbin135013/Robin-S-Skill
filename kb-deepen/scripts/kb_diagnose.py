#!/usr/bin/env python3
"""Knowledge base diagnostic tool — comprehensive health assessment.

Consolidates scattered diagnostic checks into a single script:
  Phase 1.1: Line analysis (content sufficiency)
  Phase 1.2: Link health check (wikilinks + canvas refs)
  Phase 1.3: Mojibake detection (encoding corruption)
  Phase 1.4: Module statistics (balance check)
  Phase 1.5: Structure assessment (frontmatter + wikilink coverage)
  Health score: 0-10 composite rating

Usage:
    python kb_diagnose.py /path/to/kb
    python kb_diagnose.py /path/to/kb --min-lines 80 --format json
    python kb_diagnose.py /path/to/kb --section links,mojibake
"""

import argparse
import json
import re
import sys
from collections import defaultdict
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
    print(f"{CYAN}[INFO]{RESET} {msg}", file=sys.stderr)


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
    _err("无法自动检测平台类型，请指定 --platform。")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Exclusion patterns
# ---------------------------------------------------------------------------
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

MODULE_DIR_RE = re.compile(r"^\d{1,2}[-_.]")


def is_excluded(fp: Path, root: Path) -> bool:
    """Check if a file should be excluded from content analysis."""
    rel = fp.relative_to(root)
    for part in rel.parts:
        if part in EXCLUDED_DIRS:
            return True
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
    if not search_root.exists():
        return content_files

    for fp in search_root.rglob("*.md"):
        if is_excluded(fp, root):
            continue
        content_files.append(fp)

    return sorted(content_files)


def collect_canvas_files(root: Path, platform: str):
    """Collect all .canvas files for link reference checking."""
    if platform == "obsidian":
        search_root = root
    else:
        search_root = root / "data"

    canvas_files = []
    if not search_root.exists():
        return canvas_files

    for fp in search_root.rglob("*.canvas"):
        canvas_files.append(fp)

    return sorted(canvas_files)


# ---------------------------------------------------------------------------
# Phase 1.1: Line Analysis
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

    fm_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if fm_match:
        fm = fm_match.group(1)
        type_match = re.search(r"^type:\s*(.+)$", fm, re.MULTILINE)
        if type_match:
            return type_match.group(1).strip().lower()

    return "concept"


def analyze_lines(content_files: list, root: Path, min_lines: int):
    """Phase 1.1: Line analysis with 3-tier classification.

    Returns:
        results: list of {path, lines, type} for all files
        severe: files with < 60 lines (or < min_lines if min_lines < 60)
        moderate: files with 60-79 lines
        light: files with 80-99 lines (only if min_lines <= 80)
    """
    results = []
    severe = []
    moderate = []
    light = []

    for fp in content_files:
        lines = count_lines(fp)
        ftype = classify_file(fp)
        rel = str(fp.relative_to(root))
        entry = {"path": rel, "lines": lines, "type": ftype}
        results.append(entry)

        if lines < 60:
            severe.append(entry)
        elif lines < 80:
            moderate.append(entry)
        elif lines < 100 and min_lines <= 80:
            light.append(entry)

    severe.sort(key=lambda x: x["lines"])
    moderate.sort(key=lambda x: x["lines"])
    light.sort(key=lambda x: x["lines"])

    return results, severe, moderate, light


# ---------------------------------------------------------------------------
# Phase 1.2: Link Health Check
# ---------------------------------------------------------------------------
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
EMBED_RE = re.compile(r"!\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
CANVAS_FILE_RE = re.compile(r'"([^"]+\.md)"')


def extract_links_from_md(content: str):
    """Extract wikilink targets from markdown content."""
    return [m.group(1) for m in WIKILINK_RE.finditer(content)]


def extract_embeds_from_md(content: str):
    """Extract embed link targets from markdown content."""
    return [m.group(1) for m in EMBED_RE.finditer(content)]


def extract_links_from_canvas(content: str):
    """Extract .md file references from .canvas JSON content."""
    try:
        data = json.loads(content)
    except (json.JSONDecodeError, ValueError):
        return []
    refs = []
    for node in data.get("nodes", []):
        target = node.get("type", "")
        if target.startswith("file:"):
            ref = target[5:]
            if not ref.endswith(".md"):
                ref += ".md"
            refs.append(ref)
    return refs


def validate_obsidian_link(target: str, root: Path) -> bool:
    """Check if a wikilink target exists as a .md file."""
    candidate = root / (target + ".md")
    if candidate.exists():
        return True
    # Try with the target as a filename anywhere
    name_only = Path(target).name
    for fp in root.rglob(name_only + ".md"):
        if ".obsidian" not in fp.parts:
            return True
    # Try full subpath
    for fp in root.rglob(target + ".md"):
        if ".obsidian" not in fp.parts:
            return True
    return False


def check_link_health(content_files: list, canvas_files: list,
                      root: Path, platform: str):
    """Phase 1.2: Check all wikilinks and canvas references.

    Returns:
        total_links: total number of unique link targets
        valid_links: number of valid link targets
        broken_links: list of {target, source, line}
        file_link_counts: dict mapping file path -> number of outbound links
    """
    # Collect all link targets and their sources
    link_sources = defaultdict(list)  # target -> [(source_file, line)]
    file_link_counts = defaultdict(int)

    for fp in content_files:
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        rel = str(fp.relative_to(root))

        # Check wikilinks
        for m in WIKILINK_RE.finditer(content):
            target = m.group(1)
            line_no = content[:m.start()].count("\n") + 1
            link_sources[target].append((rel, line_no))
            file_link_counts[rel] += 1

        # Check embeds
        for m in EMBED_RE.finditer(content):
            target = m.group(1)
            line_no = content[:m.start()].count("\n") + 1
            link_sources[target].append((rel, line_no))

    # Check canvas files
    for fp in canvas_files:
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        rel = str(fp.relative_to(root))
        refs = extract_links_from_canvas(content)
        for ref in refs:
            link_sources[ref].append((rel, 0))

    # Validate each unique target
    broken_links = []
    valid_count = 0
    search_root = root if platform == "obsidian" else root / "data"

    for target in sorted(link_sources.keys()):
        if validate_obsidian_link(target, search_root):
            valid_count += 1
        else:
            for source, line in link_sources[target]:
                broken_links.append({
                    "target": target,
                    "source": source,
                    "line": line,
                })

    total_links = len(link_sources)
    return total_links, valid_count, broken_links, dict(file_link_counts)


# ---------------------------------------------------------------------------
# Phase 1.3: Mojibake Detection
# ---------------------------------------------------------------------------
MOJIBAKE_RANGES = [
    (0x2980, 0x29FF),  # Miscellaneous Mathematical Symbols-B
    (0x2A00, 0x2AFF),  # Supplemental Mathematical Operators
    (0x2B00, 0x2BFF),  # Miscellaneous Symbols and Arrows
    # CJK rare ranges (exclude common punctuation 3000-303F and ideographs 4E00+)
    (0x2FF0, 0x2FFF),  # CJK Radicals Supplement
    (0x3400, 0x4DBF),  # CJK Unified Ideographs Extension A (rare/ancient)
]


def detect_mojibake(content_files: list, root: Path):
    """Phase 1.3: Detect rare CJK characters indicating encoding corruption.

    Returns:
        issues: list of {path, line, char, codepoint}
    """
    issues = []
    for fp in content_files:
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            issues.append({
                "path": str(fp.relative_to(root)),
                "line": 0,
                "char": "<读取失败>",
                "codepoint": "N/A",
            })
            continue

        for line_no, line in enumerate(content.splitlines(), 1):
            for ch in line:
                cp = ord(ch)
                for start, end in MOJIBAKE_RANGES:
                    if start <= cp <= end:
                        issues.append({
                            "path": str(fp.relative_to(root)),
                            "line": line_no,
                            "char": ch,
                            "codepoint": f"U+{cp:04X}",
                        })
                        break

    return issues


# ---------------------------------------------------------------------------
# Phase 1.4: Module Statistics
# ---------------------------------------------------------------------------
def analyze_modules(content_files: list, root: Path, platform: str):
    """Phase 1.4: Count files per top-level numbered directory.

    Returns:
        modules: list of {name, file_count}
        flagged: list of modules outside the 3-7 file range
    """
    if platform == "obsidian":
        search_root = root
    else:
        search_root = root / "data"

    module_files = defaultdict(int)

    for fp in content_files:
        try:
            rel = fp.relative_to(search_root)
        except ValueError:
            rel = fp.relative_to(root)
        parts = rel.parts
        if len(parts) >= 2 and MODULE_DIR_RE.match(parts[0]):
            module_files[parts[0]] += 1
        elif len(parts) >= 1 and MODULE_DIR_RE.match(parts[0]):
            module_files[parts[0]] += 1

    # Sort modules by their numeric prefix
    def module_sort_key(name):
        num_str = re.match(r"^(\d+)", name)
        if num_str:
            return int(num_str.group(1))
        return 9999

    modules = [
        {"name": name, "file_count": count}
        for name, count in module_files.items()
    ]
    modules.sort(key=lambda x: module_sort_key(x["name"]))

    flagged = [
        m for m in modules
        if m["file_count"] < 3 or m["file_count"] > 10
    ]

    return modules, flagged


# ---------------------------------------------------------------------------
# Phase 1.5: Structure Assessment
# ---------------------------------------------------------------------------
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


def check_frontmatter(content: str) -> dict:
    """Check frontmatter completeness for required fields.

    Returns dict with keys: has_frontmatter, has_type, has_tags, has_description
    """
    result = {
        "has_frontmatter": False,
        "has_type": False,
        "has_tags": False,
        "has_description": False,
    }

    fm_match = FRONTMATTER_RE.match(content)
    if not fm_match:
        return result

    fm = fm_match.group(1)
    result["has_frontmatter"] = True

    if re.search(r"^type:\s*\S+", fm, re.MULTILINE):
        result["has_type"] = True
    if re.search(r"^tags:\s*\S+", fm, re.MULTILINE):
        result["has_tags"] = True
    if re.search(r"^description:\s*\S+", fm, re.MULTILINE):
        result["has_description"] = True

    return result


def check_structure(content_files: list, root: Path, file_link_counts: dict):
    """Phase 1.5: Check frontmatter completeness and wikilink coverage.

    Returns:
        total_files: number of content files checked
        fm_complete: number of files with complete frontmatter
        fm_details: list of {path, has_frontmatter, has_type, has_tags, has_description}
        files_with_links: number of files that have >= 1 outbound wikilink
        files_without_links: list of paths with zero wikilinks
    """
    total = 0
    fm_complete = 0
    fm_details = []
    files_with_links = 0
    files_without_links = []

    for fp in content_files:
        try:
            content = fp.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        total += 1
        rel = str(fp.relative_to(root))
        fm = check_frontmatter(content)
        fm_details.append({**fm, "path": rel})

        if fm["has_frontmatter"] and fm["has_type"] and fm["has_tags"]:
            fm_complete += 1

        link_count = file_link_counts.get(rel, 0)
        if link_count > 0:
            files_with_links += 1
        else:
            files_without_links.append(rel)

    return {
        "total_files": total,
        "fm_complete": fm_complete,
        "fm_details": fm_details,
        "files_with_links": files_with_links,
        "files_without_links": files_without_links,
    }


# ---------------------------------------------------------------------------
# Health Score Calculation
# ---------------------------------------------------------------------------
def calculate_health_score(
    results, min_lines, total_links, valid_links, broken_links,
    file_link_counts, structure_info, modules,
):
    """Calculate a 0-10 composite health score.

    Components:
      - Content sufficiency (30%): % of files above min line threshold
      - Link completeness (25%): % of valid links + files with >=3 links
      - Structure compliance (25%): frontmatter completeness
      - Module balance (20%): modules within 3-7 file range
    """
    total_files = len(results)

    # Content sufficiency (30%)
    if total_files > 0:
        above_threshold = sum(1 for r in results if r["lines"] >= min_lines)
        content_score = above_threshold / total_files
    else:
        content_score = 0.0

    # Link completeness (25%)
    if total_links > 0:
        link_ratio = valid_links / total_links
    else:
        link_ratio = 0.0

    if total_files > 0:
        files_with_3plus = sum(
            1 for count in file_link_counts.values() if count >= 3
        )
        link_coverage = files_with_3plus / total_files
    else:
        link_coverage = 0.0

    link_score = (link_ratio + link_coverage) / 2

    # Structure compliance (25%)
    if structure_info["total_files"] > 0:
        fm_ratio = structure_info["fm_complete"] / structure_info["total_files"]
    else:
        fm_ratio = 0.0

    # Module balance (20%)
    if len(modules) > 0:
        balanced = sum(
            1 for m in modules if 3 <= m["file_count"] <= 7
        )
        module_score = balanced / len(modules)
    else:
        module_score = 1.0  # no modules is not penalized

    # Weighted composite
    composite = (
        content_score * 0.30
        + link_score * 0.25
        + fm_ratio * 0.25
        + module_score * 0.20
    )

    return {
        "total": round(composite * 10, 1),
        "content_sufficiency": round(content_score * 10, 1),
        "link_completeness": round(link_score * 10, 1),
        "structure_compliance": round(fm_ratio * 10, 1),
        "module_balance": round(module_score * 10, 1),
    }


# ---------------------------------------------------------------------------
# Text Output Formatter
# ---------------------------------------------------------------------------
def format_text_report(
    root, platform, results, severe, moderate, light,
    total_links, valid_links, broken_links,
    mojibake_issues, modules, flagged_modules,
    structure_info, health_scores, min_lines,
):
    separator = "=" * 40
    total_files = len(results)
    avg_lines = (
        sum(r["lines"] for r in results) / total_files if total_files > 0 else 0
    )
    module_count = len(modules)

    print()
    print(f"{BOLD}{separator}{RESET}")
    print(f"{BOLD}  知识库诊断报告{RESET}")
    print(f"{BOLD}{separator}{RESET}")

    # Basic stats
    print()
    print(f"  内容文件数: {total_files}")
    print(f"  模块数: {module_count}")
    print(f"  平均行数: {avg_lines:.1f}")

    # Line analysis
    print()
    if severe:
        print(f"{RED}  严重薄弱 (<60行): {len(severe)}个{RESET}")
        for item in severe:
            print(
                f"    {item['lines']:>4}行  "
                f"[{item['type']:<8}]  {item['path']}"
            )
    if moderate:
        print(f"{YELLOW}  中度薄弱 (60-79行): {len(moderate)}个{RESET}")
        for item in moderate:
            print(
                f"    {item['lines']:>4}行  "
                f"[{item['type']:<8}]  {item['path']}"
            )
    if light:
        print(f"{GREEN}  轻度薄弱 (80-99行): {len(light)}个{RESET}")
        for item in light:
            print(
                f"    {item['lines']:>4}行  "
                f"[{item['type']:<8}]  {item['path']}"
            )
    if not severe and not moderate and not light:
        print(f"  {GREEN}所有文件均达到最低行数要求 ({min_lines}行){RESET}")

    # Link health
    print()
    print(f"  链接健康度")
    if total_links > 0:
        pct = valid_links / total_links * 100
        color = GREEN if pct > 95 else YELLOW if pct > 80 else RED
        print(f"    有效链接: {GREEN}{valid_links}{RESET}/{total_links} ({color}{pct:.1f}%{RESET})")
        print(f"    失效链接: {RED}{len(broken_links)}{RESET}")
        for bl in broken_links:
            line_info = f":{bl['line']}" if bl['line'] > 0 else ""
            print(
                f"      BROKEN: [[{bl['target']}]] "
                f"in {bl['source']}{line_info}"
            )
    else:
        print("    未发现 wikilink")

    # Mojibake detection
    print()
    print(f"  乱码检测")
    if mojibake_issues:
        print(f"    发现 {len(mojibake_issues)} 个可疑文件")
        shown = set()
        for issue in mojibake_issues:
            key = (issue["path"], issue["line"])
            if key in shown:
                continue
            shown.add(key)
            print(
                f"      {issue['path']}:{issue['line']} "
                f"疑似乱码字符: '{issue['char']}' ({issue['codepoint']})"
            )
    else:
        print(f"    {GREEN}未检测到乱码{RESET}")

    # Module statistics
    print()
    print(f"  模块统计")
    for mod in modules:
        if mod in flagged_modules:
            reason = "偏少" if mod["file_count"] < 3 else "偏多"
            print(f"    {YELLOW}  {mod['name']}: {mod['file_count']}文件 ({reason}){RESET}")
        else:
            print(f"    {GREEN}  {mod['name']}: {mod['file_count']}文件{RESET}")

    # Structure assessment
    print()
    print(f"  结构检查")
    total_fm = structure_info["total_files"]
    fm_complete = structure_info["fm_complete"]
    if total_fm > 0:
        fm_pct = fm_complete / total_fm * 100
        print(f"    Frontmatter完整率: {fm_complete}/{total_fm} ({fm_pct:.1f}%)")

    files_with = structure_info["files_with_links"]
    if total_fm > 0:
        link_pct = files_with / total_fm * 100
        print(f"    Wikilink覆盖率: {files_with}/{total_fm} ({link_pct:.1f}%)")

    if structure_info["files_without_links"]:
        print(f"    无链接文件 ({len(structure_info['files_without_links'])}个):")
        for path in structure_info["files_without_links"][:10]:
            print(f"      {path}")
        if len(structure_info["files_without_links"]) > 10:
            remaining = len(structure_info["files_without_links"]) - 10
            print(f"      ... 还有 {remaining} 个文件")

    # Health score
    print()
    total_score = health_scores["total"]
    if total_score >= 8:
        score_color = GREEN
    elif total_score >= 6:
        score_color = YELLOW
    else:
        score_color = RED

    print(f"  健康度评分: {score_color}{BOLD}{total_score}/10{RESET}")
    print(f"    内容充实度: {health_scores['content_sufficiency']}/10")
    print(f"    链接完整度: {health_scores['link_completeness']}/10")
    print(f"    结构规范度: {health_scores['structure_compliance']}/10")
    print(f"    模块平衡度: {health_scores['module_balance']}/10")
    print()


# ---------------------------------------------------------------------------
# JSON Output Formatter
# ---------------------------------------------------------------------------
def format_json_report(
    root, platform, results, severe, moderate, light,
    total_links, valid_links, broken_links,
    mojibake_issues, modules, flagged_modules,
    structure_info, health_scores, min_lines,
):
    report = {
        "root": str(root),
        "platform": platform,
        "basic_stats": {
            "total_content_files": len(results),
            "total_modules": len(modules),
            "average_lines": round(
                sum(r["lines"] for r in results) / len(results), 1
            ) if results else 0,
        },
        "line_analysis": {
            "min_lines_threshold": min_lines,
            "severe_weak": {"threshold": 60, "count": len(severe), "files": severe},
            "moderate_weak": {"threshold": "60-79", "count": len(moderate), "files": moderate},
            "light_weak": {"threshold": "80-99", "count": len(light), "files": light},
        },
        "link_health": {
            "total_targets": total_links,
            "valid_targets": valid_links,
            "broken_links": broken_links,
            "validity_rate": round(valid_links / total_links * 100, 1) if total_links > 0 else 0,
        },
        "mojibake": {
            "suspicious_count": len(mojibake_issues),
            "issues": mojibake_issues,
        },
        "modules": {
            "all": modules,
            "flagged": flagged_modules,
        },
        "structure": {
            "frontmatter_completeness": {
                "total": structure_info["total_files"],
                "complete": structure_info["fm_complete"],
                "rate": round(
                    structure_info["fm_complete"] / structure_info["total_files"] * 100, 1
                ) if structure_info["total_files"] > 0 else 0,
            },
            "wikilink_coverage": {
                "files_with_links": structure_info["files_with_links"],
                "files_without_links": structure_info["files_without_links"],
            },
        },
        "health_score": health_scores,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------------------
# Markdown Output Formatter
# ---------------------------------------------------------------------------
def format_markdown_report(
    root, platform, results, severe, moderate, light,
    total_links, valid_links, broken_links,
    mojibake_issues, modules, flagged_modules,
    structure_info, health_scores, min_lines,
):
    total_files = len(results)
    avg_lines = (
        sum(r["lines"] for r in results) / total_files if total_files > 0 else 0
    )

    print("# 知识库诊断报告")
    print()
    print(f"- **平台**: {platform}")
    print(f"- **路径**: `{root}`")
    print()

    # Basic stats
    print("## 基本统计")
    print()
    print("| 指标 | 值 |")
    print("|------|-----|")
    print(f"| 内容文件数 | {total_files} |")
    print(f"| 模块数 | {len(modules)} |")
    print(f"| 平均行数 | {avg_lines:.1f} |")
    print()

    # Line analysis
    print("## 行数分析")
    print()
    if severe:
        print(f"### 严重薄弱 (<60行): {len(severe)}个")
        print()
        print("| 行数 | 类型 | 文件 |")
        print("|------|------|------|")
        for item in severe:
            print(f"| {item['lines']} | {item['type']} | `{item['path']}` |")
        print()

    if moderate:
        print(f"### 中度薄弱 (60-79行): {len(moderate)}个")
        print()
        print("| 行数 | 类型 | 文件 |")
        print("|------|------|------|")
        for item in moderate:
            print(f"| {item['lines']} | {item['type']} | `{item['path']}` |")
        print()

    if light:
        print(f"### 轻度薄弱 (80-99行): {len(light)}个")
        print()
        print("| 行数 | 类型 | 文件 |")
        print("|------|------|------|")
        for item in light:
            print(f"| {item['lines']} | {item['type']} | `{item['path']}` |")
        print()

    if not severe and not moderate and not light:
        print("所有文件均达到最低行数要求。\n")

    # Link health
    print("## 链接健康度")
    print()
    if total_links > 0:
        pct = valid_links / total_links * 100
        print(f"- 有效链接: {valid_links}/{total_links} ({pct:.1f}%)")
        print(f"- 失效链接: {len(broken_links)}")
        if broken_links:
            print()
            print("| 目标 | 来源 | 行号 |")
            print("|------|------|------|")
            for bl in broken_links:
                print(f"| `[[{bl['target']}]]` | `{bl['source']}` | {bl['line']} |")
            print()
    else:
        print("未发现 wikilink。\n")

    # Mojibake
    print("## 乱码检测")
    print()
    if mojibake_issues:
        print(f"发现 {len(mojibake_issues)} 个可疑文件：")
        print()
        print("| 文件 | 行号 | 字符 | 编码 |")
        print("|------|------|------|------|")
        shown = set()
        for issue in mojibake_issues:
            key = (issue["path"], issue["line"])
            if key in shown:
                continue
            shown.add(key)
            print(f"| `{issue['path']}` | {issue['line']} | `{issue['char']}` | {issue['codepoint']} |")
        print()
    else:
        print("未检测到乱码。\n")

    # Module statistics
    print("## 模块统计")
    print()
    print("| 模块 | 文件数 | 状态 |")
    print("|------|--------|------|")
    for mod in modules:
        if mod in flagged_modules:
            reason = "偏少" if mod["file_count"] < 3 else "偏多"
            status = f":warning: {reason}"
        else:
            status = "正常"
        print(f"| {mod['name']} | {mod['file_count']} | {status} |")
    print()

    # Structure
    print("## 结构检查")
    print()
    total_fm = structure_info["total_files"]
    fm_complete = structure_info["fm_complete"]
    if total_fm > 0:
        fm_pct = fm_complete / total_fm * 100
        print(f"- Frontmatter完整率: {fm_complete}/{total_fm} ({fm_pct:.1f}%)")

    files_with = structure_info["files_with_links"]
    if total_fm > 0:
        link_pct = files_with / total_fm * 100
        print(f"- Wikilink覆盖率: {files_with}/{total_fm} ({link_pct:.1f}%)")

    if structure_info["files_without_links"]:
        print()
        print("无链接文件:")
        for path in structure_info["files_without_links"][:10]:
            print(f"- `{path}`")
        if len(structure_info["files_without_links"]) > 10:
            remaining = len(structure_info["files_without_links"]) - 10
            print(f"- ... 还有 {remaining} 个文件")
        print()

    # Health score
    print("## 健康度评分")
    print()
    print(f"**总分: {health_scores['total']}/10**")
    print()
    print("| 维度 | 得分 | 权重 |")
    print("|------|------|------|")
    print(f"| 内容充实度 | {health_scores['content_sufficiency']}/10 | 30% |")
    print(f"| 链接完整度 | {health_scores['link_completeness']}/10 | 25% |")
    print(f"| 结构规范度 | {health_scores['structure_compliance']}/10 | 25% |")
    print(f"| 模块平衡度 | {health_scores['module_balance']}/10 | 20% |")
    print()


# ---------------------------------------------------------------------------
# Section runners
# ---------------------------------------------------------------------------
def run_lines_section(content_files, root, min_lines, fmt):
    """Run only line analysis and output."""
    results, severe, moderate, light = analyze_lines(
        content_files, root, min_lines
    )
    avg_lines = (
        sum(r["lines"] for r in results) / len(results) if results else 0
    )
    if fmt == "json":
        data = {
            "total_files": len(results),
            "average_lines": round(avg_lines, 1),
            "severe_weak": severe,
            "moderate_weak": moderate,
            "light_weak": light,
        }
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print()
        if severe:
            print(f"{RED}  严重薄弱 (<60行): {len(severe)}个{RESET}")
            for item in severe:
                print(f"    {item['lines']:>4}行  [{item['type']:<8}]  {item['path']}")
        if moderate:
            print(f"{YELLOW}  中度薄弱 (60-79行): {len(moderate)}个{RESET}")
            for item in moderate:
                print(f"    {item['lines']:>4}行  [{item['type']:<8}]  {item['path']}")
        if light:
            print(f"{GREEN}  轻度薄弱 (80-99行): {len(light)}个{RESET}")
            for item in light:
                print(f"    {item['lines']:>4}行  [{item['type']:<8}]  {item['path']}")
        if not severe and not moderate and not light:
            print(f"  {GREEN}所有文件均达到最低行数要求 ({min_lines}行){RESET}")
        print()


def run_links_section(content_files, canvas_files, root, platform, fmt):
    """Run only link health check and output."""
    total, valid, broken, _ = check_link_health(
        content_files, canvas_files, root, platform
    )
    if fmt == "json":
        data = {
            "total_targets": total,
            "valid_targets": valid,
            "broken_links": broken,
            "validity_rate": round(valid / total * 100, 1) if total > 0 else 0,
        }
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print()
        if total > 0:
            pct = valid / total * 100
            color = GREEN if pct > 95 else YELLOW if pct > 80 else RED
            print(f"  有效链接: {GREEN}{valid}{RESET}/{total} ({color}{pct:.1f}%{RESET})")
            print(f"  失效链接: {RED}{len(broken)}{RESET}")
            for bl in broken:
                line_info = f":{bl['line']}" if bl['line'] > 0 else ""
                print(f"    BROKEN: [[{bl['target']}]] in {bl['source']}{line_info}")
        else:
            print("  未发现 wikilink")
        print()


def run_mojibake_section(content_files, root, fmt):
    """Run only mojibake detection and output."""
    issues = detect_mojibake(content_files, root)
    if fmt == "json":
        data = {"suspicious_count": len(issues), "issues": issues}
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print()
        if issues:
            print(f"  发现 {len(issues)} 个可疑文件")
            shown = set()
            for issue in issues:
                key = (issue["path"], issue["line"])
                if key in shown:
                    continue
                shown.add(key)
                print(
                    f"    {issue['path']}:{issue['line']} "
                    f"疑似乱码字符: '{issue['char']}' ({issue['codepoint']})"
                )
        else:
            print(f"  {GREEN}未检测到乱码{RESET}")
        print()


def run_modules_section(content_files, root, platform, fmt):
    """Run only module statistics and output."""
    modules, flagged = analyze_modules(content_files, root, platform)
    if fmt == "json":
        data = {"modules": modules, "flagged": flagged}
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print()
        for mod in modules:
            if mod in flagged:
                reason = "偏少" if mod["file_count"] < 3 else "偏多"
                print(f"  {YELLOW}  {mod['name']}: {mod['file_count']}文件 ({reason}){RESET}")
            else:
                print(f"  {GREEN}  {mod['name']}: {mod['file_count']}文件{RESET}")
        print()


def run_structure_section(content_files, root, file_link_counts, fmt):
    """Run only structure assessment and output."""
    info = check_structure(content_files, root, file_link_counts)
    if fmt == "json":
        data = {
            "frontmatter": {
                "total": info["total_files"],
                "complete": info["fm_complete"],
                "rate": round(
                    info["fm_complete"] / info["total_files"] * 100, 1
                ) if info["total_files"] > 0 else 0,
            },
            "wikilink_coverage": {
                "files_with_links": info["files_with_links"],
                "files_without_links": info["files_without_links"],
            },
        }
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print()
        total_fm = info["total_files"]
        if total_fm > 0:
            fm_pct = info["fm_complete"] / total_fm * 100
            print(f"  Frontmatter完整率: {info['fm_complete']}/{total_fm} ({fm_pct:.1f}%)")
            link_pct = info["files_with_links"] / total_fm * 100
            print(f"  Wikilink覆盖率: {info['files_with_links']}/{total_fm} ({link_pct:.1f}%)")

        if info["files_without_links"]:
            print(f"  无链接文件 ({len(info['files_without_links'])}个):")
            for path in info["files_without_links"][:10]:
                print(f"    {path}")
            if len(info["files_without_links"]) > 10:
                remaining = len(info["files_without_links"]) - 10
                print(f"    ... 还有 {remaining} 个文件")
        print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="知识库诊断工具 — 综合健康度评估。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
示例:
  # 完整诊断（自动检测平台）
  python kb_diagnose.py /path/to/kb

  # 自定义行数阈值，JSON输出
  python kb_diagnose.py /path/to/kb --min-lines 80 --format json

  # 仅检查链接和乱码
  python kb_diagnose.py /path/to/kb --section links,mojibake

  # Markdown格式输出
  python kb_diagnose.py /path/to/kb --format markdown

诊断模块:
  lines      - 行数分析（内容充实度）
  links      - 链接健康检查（wikilink + canvas引用）
  mojibake   - 乱码检测（编码损坏）
  modules    - 模块统计（文件分布）
  structure  - 结构评估（frontmatter + wikilink覆盖率）
  all        - 完整诊断（默认）
""",
    )
    parser.add_argument(
        "kb_path",
        help="知识库根目录路径",
    )
    parser.add_argument(
        "--platform",
        choices=["obsidian", "siyuan", "auto"],
        default="auto",
        help="平台类型（默认: 自动检测）",
    )
    parser.add_argument(
        "--min-lines",
        type=int,
        default=80,
        help="最低行数阈值（默认: 80）",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="输出格式（默认: text）",
    )
    parser.add_argument(
        "--section",
        default="all",
        help="指定诊断模块，逗号分隔: lines,links,mojibake,modules,structure,all（默认: all）",
    )

    args = parser.parse_args()

    root = Path(args.kb_path).resolve()
    if not root.is_dir():
        _err(f"不是有效目录: {root}")
        sys.exit(1)

    platform = args.platform
    if platform == "auto":
        platform = detect_platform(root)

    min_lines = args.min_lines
    fmt = args.format
    sections = [s.strip() for s in args.section.lower().split(",")]

    # Collect files
    content_files = collect_content_files(root, platform)
    canvas_files = collect_canvas_files(root, platform)

    _info(f"平台: {platform}")
    _info(f"路径: {root}")
    _info(f"内容文件: {len(content_files)}")

    # If specific sections requested, run only those
    if sections != ["all"]:
        # Need link counts for structure section
        file_link_counts = {}
        if "links" in sections or "structure" in sections:
            _, _, _, file_link_counts = check_link_health(
                content_files, canvas_files, root, platform
            )

        for section in sections:
            if section == "lines":
                run_lines_section(content_files, root, min_lines, fmt)
            elif section == "links":
                run_links_section(content_files, canvas_files, root, platform, fmt)
            elif section == "mojibake":
                run_mojibake_section(content_files, root, fmt)
            elif section == "modules":
                run_modules_section(content_files, root, platform, fmt)
            elif section == "structure":
                run_structure_section(content_files, root, file_link_counts, fmt)
            else:
                _warn(f"未知诊断模块: {section}")
        return

    # Full diagnosis
    # Phase 1.1: Line Analysis
    results, severe, moderate, light = analyze_lines(
        content_files, root, min_lines
    )

    # Phase 1.2: Link Health
    total_links, valid_links, broken_links, file_link_counts = check_link_health(
        content_files, canvas_files, root, platform
    )

    # Phase 1.3: Mojibake Detection
    mojibake_issues = detect_mojibake(content_files, root)

    # Phase 1.4: Module Statistics
    modules, flagged_modules = analyze_modules(content_files, root, platform)

    # Phase 1.5: Structure Assessment
    structure_info = check_structure(
        content_files, root, file_link_counts
    )

    # Health Score
    health_scores = calculate_health_score(
        results, min_lines, total_links, valid_links, broken_links,
        file_link_counts, structure_info, modules,
    )

    # Output
    if fmt == "json":
        format_json_report(
            root, platform, results, severe, moderate, light,
            total_links, valid_links, broken_links,
            mojibake_issues, modules, flagged_modules,
            structure_info, health_scores, min_lines,
        )
    elif fmt == "markdown":
        format_markdown_report(
            root, platform, results, severe, moderate, light,
            total_links, valid_links, broken_links,
            mojibake_issues, modules, flagged_modules,
            structure_info, health_scores, min_lines,
        )
    else:
        format_text_report(
            root, platform, results, severe, moderate, light,
            total_links, valid_links, broken_links,
            mojibake_issues, modules, flagged_modules,
            structure_info, health_scores, min_lines,
        )


if __name__ == "__main__":
    main()
