#!/usr/bin/env python3
"""Validate structural integrity of an Obsidian metrics/indicator knowledge base.

Supports the 6-layer architecture (10-报表, 20-指标, 30-维度, 40-统计规则,
50-度量与单位, 90-数据来源) and the extended 8-layer architecture (+ 80-归口管理,
97-模板).

Usage:
    python metrics_validator.py /path/to/metrics-kb
    python metrics_validator.py --format json --section links /path/to/metrics-kb
    python metrics_validator.py --format markdown --section all /path/to/metrics-kb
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
    print(f"{GREEN}{msg}{RESET}")


def _info(msg):
    print(f"{CYAN}{msg}{RESET}")


def _warn(msg):
    print(f"{YELLOW}{msg}{RESET}")


def _err(msg):
    print(f"{RED}{msg}{RESET}")


# ---------------------------------------------------------------------------
# Layer definitions
# ---------------------------------------------------------------------------
CORE_LAYERS = {
    "10-报表": {"prefix": "10", "pattern": r"^10\d{6}-.+\.md$", "short_prefix": "R"},
    "20-指标": {"prefix": "20", "pattern": r"^20\d{6}-.+\.md$", "short_prefix": "I"},
    "30-维度": {"prefix": "30", "pattern": r"^30\d{6}-.+\.md$", "short_prefix": "D"},
    "40-统计规则": {"prefix": "40", "pattern": r"^40\d{4}-.+\.md$", "short_prefix": "S"},
    "50-度量与单位": {"prefix": "50", "pattern": r"^50\d{4}-.+\.md$", "short_prefix": "M"},
    "90-数据来源": {"prefix": "90", "pattern": r"^90\d{6}-.+\.md$", "short_prefix": "DS"},
}

OPTIONAL_LAYERS = {
    "80-归口管理": {"prefix": "80", "pattern": r"^80\d{6}-.+\.md$", "short_prefix": "O"},
    "97-模板": {"prefix": "97", "pattern": r"^97\d{6}-.+\.md$", "short_prefix": "T"},
}

ALL_LAYERS = {**CORE_LAYERS, **OPTIONAL_LAYERS}

# Required sections by layer
INDICATOR_REQUIRED_SECTIONS = ["基本信息", "统计信息", "指标来源", "指标口径", "管理信息"]
REPORT_REQUIRED_SECTIONS = ["基本信息", "字段/指标信息", "数据概览"]

# Section-to-layer mapping for forward link extraction
FORWARD_LINK_SECTIONS = {
    "20-指标": {
        "常用统计维度": "30-维度",
        "常用统计规则": "40-统计规则",
        "常用度量单位": "50-度量与单位",
        "需求来源": "10-报表",
        "数据来源": "90-数据来源",
        "父指标": "20-指标",
    },
    "10-报表": {
        "字段/指标信息": "20-指标",
    },
}

# Reverse link section mapping
REVERSE_LINK_SECTIONS = {
    "30-维度": {"section": "应用指标", "target_layer": "20-指标"},
    "40-统计规则": {"section": "应用指标", "target_layer": "20-指标"},
    "50-度量与单位": {"section": "应用指标", "target_layer": "20-指标"},
    "90-数据来源": {"section": "涉及报表", "target_layer": "10-报表"},
}

# Regex patterns
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
SECTION_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)
ARROW_ASCII_RE = re.compile(r"->")
ARROW_UNICODE_RE = re.compile(r"\u2192")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def read_file(fp: Path) -> str:
    """Read file content, return empty string on failure."""
    try:
        return fp.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def extract_sections(content: str) -> list:
    """Extract all ## headings from content."""
    return SECTION_RE.findall(content)


def extract_links(content: str) -> list:
    """Extract all [[target|alias]] link targets from content."""
    return WIKILINK_RE.findall(content)


def extract_links_in_section(content: str, section_name: str) -> list:
    """Extract wikilinks that appear under a specific ## section."""
    sections = SECTION_RE.split(content)
    links = []
    capture = False
    for i, part in enumerate(sections):
        if i == 0:
            # Text before first section
            continue
        if i % 2 == 1:
            # This is a section heading
            if part.strip() == section_name:
                capture = True
            else:
                capture = False
        else:
            # This is section body
            if capture:
                links.extend(WIKILINK_RE.findall(part))
    return links


def resolve_link_target(target: str, layer_files: dict) -> str:
    """Resolve a wikilink target to an existing filename.

    Returns the resolved filename stem, or empty string if not found.
    """
    if not target:
        return ""
    # Direct match
    if target in layer_files:
        return target
    # Try with .md stripped
    if target.endswith(".md"):
        target_stem = target[:-3]
        if target_stem in layer_files:
            return target_stem
    # Try matching just the filename part
    name_only = Path(target).name
    if name_only in layer_files:
        return name_only
    if name_only.endswith(".md"):
        name_stem = name_only[:-3]
        if name_stem in layer_files:
            return name_stem
    return ""


# ---------------------------------------------------------------------------
# 1. Directory structure check
# ---------------------------------------------------------------------------
def check_structure(root: Path) -> dict:
    """Verify all required layer directories exist."""
    found_core = {}
    found_optional = {}
    missing_core = []

    for layer_name in CORE_LAYERS:
        layer_path = root / layer_name
        if layer_path.is_dir():
            found_core[layer_name] = layer_path
        else:
            missing_core.append(layer_name)

    for layer_name in OPTIONAL_LAYERS:
        layer_path = root / layer_name
        if layer_path.is_dir():
            found_optional[layer_name] = layer_path

    present_optional = list(found_optional.keys())
    missing_optional = [n for n in OPTIONAL_LAYERS if n not in found_optional]

    return {
        "found_core": found_core,
        "missing_core": missing_core,
        "found_optional": found_optional,
        "missing_optional": missing_optional,
        "pass": len(missing_core) == 0,
    }


# ---------------------------------------------------------------------------
# 2. File naming convention check
# ---------------------------------------------------------------------------
def check_naming(structure: dict) -> dict:
    """Check file naming conventions per layer."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}
    results = {}
    total_files = 0
    total_valid = 0
    total_invalid = []
    duplicate_numbers = []
    gap_info = {}

    for layer_name, layer_path in all_layer_dirs.items():
        layer_def = ALL_LAYERS[layer_name]
        pattern = re.compile(layer_def["pattern"])
        files = sorted(layer_path.glob("*.md")) if layer_path else []

        layer_numbers = []
        layer_invalid = []

        for fp in files:
            total_files += 1
            if pattern.match(fp.name):
                total_valid += 1
                # Extract number prefix
                num_match = re.match(r"^(\d+)-", fp.name)
                if num_match:
                    layer_numbers.append(num_match.group(1))
            else:
                total_invalid.append(f"{layer_name}/{fp.name}")

        # Check duplicates within this layer
        seen_nums = defaultdict(list)
        for num in layer_numbers:
            seen_nums[num].append(f"{layer_name}/{num}-*.md")
        for num, occurrences in seen_nums.items():
            if len(occurrences) > 1:
                duplicate_numbers.append({
                    "number": num,
                    "layer": layer_name,
                    "count": len(occurrences),
                })

        # Check gaps
        if layer_numbers:
            sorted_nums = sorted(layer_numbers)
            numeric_nums = sorted(int(n) for n in sorted_nums)
            prefix = layer_def["prefix"]
            num_digit_count = len(str(numeric_nums[0]))
            prefix_digit_count = len(prefix)
            expected = set(range(numeric_nums[0], numeric_nums[-1] + 1))
            actual = set(numeric_nums)
            gaps = expected - actual
            if gaps:
                gap_info[layer_name] = sorted(gaps)

        results[layer_name] = {
            "total": len(files),
            "valid": len(layer_numbers),
            "invalid": layer_invalid,
            "numbers": layer_numbers,
        }

    return {
        "layers": results,
        "total_files": total_files,
        "total_valid": total_valid,
        "total_invalid": total_invalid,
        "duplicate_numbers": duplicate_numbers,
        "gap_info": gap_info,
        "pass": len(total_invalid) == 0 and len(duplicate_numbers) == 0,
    }


# ---------------------------------------------------------------------------
# 3. Bidirectional link integrity
# ---------------------------------------------------------------------------
def check_links(root: Path, structure: dict) -> dict:
    """Check forward and reverse link integrity across layers."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}

    # Build layer -> {stem: filepath} mapping
    layer_files = {}  # layer_name -> {stem: Path}
    file_to_layer = {}  # stem -> layer_name
    file_contents = {}  # stem -> content string

    for layer_name, layer_path in all_layer_dirs.items():
        layer_files[layer_name] = {}
        if not layer_path:
            continue
        for fp in sorted(layer_path.glob("*.md")):
            stem = fp.stem
            layer_files[layer_name][stem] = fp
            file_to_layer[stem] = layer_name
            file_contents[stem] = read_file(fp)

    # Extract forward links per file
    forward_links = defaultdict(list)  # source_stem -> [(target_stem, section, target_layer)]
    for layer_name, section_map in FORWARD_LINK_SECTIONS.items():
        if layer_name not in layer_files:
            continue
        for stem, fp in layer_files[layer_name].items():
            content = file_contents.get(stem, "")
            for section_name, target_layer in section_map.items():
                targets = extract_links_in_section(content, section_name)
                for target in targets:
                    resolved = resolve_link_target(target, layer_files.get(target_layer, {}))
                    if resolved:
                        forward_links[stem].append((resolved, section_name, target_layer))

    # Check reverse links
    reverse_links = defaultdict(list)  # target_stem -> [(source_stem, section)]
    for layer_name, config in REVERSE_LINK_SECTIONS.items():
        if layer_name not in layer_files:
            continue
        section_name = config["section"]
        target_layer = config["target_layer"]
        for stem, fp in layer_files[layer_name].items():
            content = file_contents.get(stem, "")
            targets = extract_links_in_section(content, section_name)
            for target in targets:
                resolved = resolve_link_target(target, layer_files.get(target_layer, {}))
                if resolved:
                    reverse_links[stem].append((resolved, section_name))

    # Build expected reverse map from forward links
    expected_reverse = defaultdict(set)  # target_stem -> set of source_stems
    for source_stem, links in forward_links.items():
        for target_stem, section_name, target_layer in links:
            # Determine which reverse section should contain the back-link
            rev_config = None
            for rl, rc in REVERSE_LINK_SECTIONS.items():
                if rc["target_layer"] == file_to_layer.get(source_stem, ""):
                    rev_config = rc
                    break
            if rev_config:
                expected_reverse[target_stem].add(source_stem)

    # Check unmatched
    unmatched_forward = []  # forward links without reverse
    total_forward = len(list(forward_links.values()))
    flat_forward = 0
    matched_count = 0

    for source_stem, links in forward_links.items():
        for target_stem, section_name, target_layer in links:
            flat_forward += 1
            # Check if target has a reverse link back to source
            reverse_entries = reverse_links.get(target_stem, [])
            found_reverse = any(
                src == source_stem for src, _ in reverse_entries
            )
            if not found_reverse:
                unmatched_forward.append({
                    "source": source_stem,
                    "target": target_stem,
                    "section": section_name,
                })
            else:
                matched_count += 1

    total_reverse = sum(len(v) for v in reverse_links.values())

    return {
        "forward_links": dict(forward_links),
        "reverse_links": dict(reverse_links),
        "total_forward": flat_forward,
        "matched_forward": matched_count,
        "unmatched_forward": unmatched_forward,
        "total_reverse": total_reverse,
        "match_rate": round(matched_count / flat_forward * 100, 1) if flat_forward > 0 else 100.0,
        "pass": flat_forward == 0 or len(unmatched_forward) == 0,
    }


# ---------------------------------------------------------------------------
# 4. Orphan detection
# ---------------------------------------------------------------------------
def check_orphans(root: Path, structure: dict, link_data: dict) -> dict:
    """Find indicators/references not linked from any parent."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}

    # Build layer file sets
    layer_stems = {}
    for layer_name, layer_path in all_layer_dirs.items():
        if not layer_path:
            layer_stems[layer_name] = set()
            continue
        layer_stems[layer_name] = {fp.stem for fp in layer_path.glob("*.md")}

    # Collect all referenced indicators from reports
    referenced_indicators = set()
    referenced_dimensions = set()
    referenced_rules = set()
    referenced_measures = set()
    referenced_sources = set()

    forward = link_data.get("forward_links", {})
    for source_stem, links in forward.items():
        for target_stem, section_name, target_layer in links:
            if target_layer == "20-指标" and section_name == "字段/指标信息":
                referenced_indicators.add(target_stem)
            elif target_layer == "30-维度":
                referenced_dimensions.add(target_stem)
            elif target_layer == "40-统计规则":
                referenced_rules.add(target_stem)
            elif target_layer == "50-度量与单位":
                referenced_measures.add(target_stem)
            elif target_layer == "90-数据来源":
                referenced_sources.add(target_stem)

    orphan_indicators = layer_stems.get("20-指标", set()) - referenced_indicators
    orphan_dimensions = layer_stems.get("30-维度", set()) - referenced_dimensions
    orphan_rules = layer_stems.get("40-统计规则", set()) - referenced_rules
    orphan_measures = layer_stems.get("50-度量与单位", set()) - referenced_measures
    orphan_sources = layer_stems.get("90-数据来源", set()) - referenced_sources

    # Also consider indicators referenced by other indicators (parent links)
    all_referenced_indicators = referenced_indicators.copy()
    for source_stem, links in forward.items():
        for target_stem, section_name, target_layer in links:
            if target_layer == "20-指标":
                all_referenced_indicators.add(target_stem)
    orphan_indicators -= all_referenced_indicators

    total_orphans = (
        len(orphan_indicators) + len(orphan_dimensions)
        + len(orphan_rules) + len(orphan_measures)
        + len(orphan_sources)
    )

    return {
        "orphan_indicators": sorted(orphan_indicators),
        "orphan_dimensions": sorted(orphan_dimensions),
        "orphan_rules": sorted(orphan_rules),
        "orphan_measures": sorted(orphan_measures),
        "orphan_sources": sorted(orphan_sources),
        "total_orphans": total_orphans,
        "pass": total_orphans == 0,
    }


# ---------------------------------------------------------------------------
# 5. Template compliance
# ---------------------------------------------------------------------------
def check_template(root: Path, structure: dict) -> dict:
    """Check that files have required sections."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}
    missing_sections = []
    total_checked = 0
    total_compliant = 0

    # Check indicator files
    if "20-指标" in all_layer_dirs and all_layer_dirs["20-指标"]:
        for fp in sorted(all_layer_dirs["20-指标"].glob("*.md")):
            total_checked += 1
            content = read_file(fp)
            sections = extract_sections(content)
            for req in INDICATOR_REQUIRED_SECTIONS:
                if req not in sections:
                    missing_sections.append({
                        "file": f"20-指标/{fp.name}",
                        "missing": req,
                    })
            if all(req in sections for req in INDICATOR_REQUIRED_SECTIONS):
                total_compliant += 1

    # Check report files
    if "10-报表" in all_layer_dirs and all_layer_dirs["10-报表"]:
        for fp in sorted(all_layer_dirs["10-报表"].glob("*.md")):
            total_checked += 1
            content = read_file(fp)
            sections = extract_sections(content)
            for req in REPORT_REQUIRED_SECTIONS:
                if req not in sections:
                    missing_sections.append({
                        "file": f"10-报表/{fp.name}",
                        "missing": req,
                    })
            if all(req in sections for req in REPORT_REQUIRED_SECTIONS):
                total_compliant += 1

    compliance_rate = round(total_compliant / total_checked * 100, 1) if total_checked > 0 else 100.0

    return {
        "total_checked": total_checked,
        "total_compliant": total_compliant,
        "compliance_rate": compliance_rate,
        "missing_sections": missing_sections,
        "pass": len(missing_sections) == 0,
    }


# ---------------------------------------------------------------------------
# 6. Arrow consistency
# ---------------------------------------------------------------------------
def check_arrows(root: Path, structure: dict) -> dict:
    """Check that files use Unicode arrows not ASCII arrows."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}
    total_files = 0
    total_lines_checked = 0
    ascii_arrow_violations = []
    unicode_arrow_count = 0

    for layer_name, layer_path in all_layer_dirs.items():
        if not layer_path:
            continue
        for fp in sorted(layer_path.glob("*.md")):
            content = read_file(fp)
            if not content:
                continue
            total_files += 1
            lines = content.splitlines()
            for i, line in enumerate(lines, 1):
                total_lines_checked += 1
                ascii_matches = ARROW_ASCII_RE.findall(line)
                if ascii_matches:
                    ascii_arrow_violations.append({
                        "file": f"{layer_name}/{fp.name}",
                        "line": i,
                        "content": line.strip(),
                    })
                unicode_arrow_count += len(ARROW_UNICODE_RE.findall(line))

    total_arrow_instances = len(ascii_arrow_violations) + unicode_arrow_count
    correct_rate = (
        round(unicode_arrow_count / total_arrow_instances * 100, 1)
        if total_arrow_instances > 0
        else 100.0
    )

    return {
        "total_files": total_files,
        "total_lines_checked": total_lines_checked,
        "unicode_arrows": unicode_arrow_count,
        "ascii_violations": ascii_arrow_violations,
        "total_arrow_instances": total_arrow_instances,
        "correct_rate": correct_rate,
        "pass": len(ascii_arrow_violations) == 0,
    }


# ---------------------------------------------------------------------------
# 7. Summary score
# ---------------------------------------------------------------------------
def compute_score(results: dict) -> dict:
    """Compute overall quality assessment based on available check results."""
    all_checks = {
        "structure": ("structure", 1.5),
        "naming": ("naming", 1.0),
        "links": ("links", 2.5),
        "orphans": ("orphans", 1.5),
        "template": ("template", 2.0),
        "arrows": ("arrows", 0.5),
    }

    checks = {}
    weights = {}
    for key, (result_key, weight) in all_checks.items():
        if result_key in results and isinstance(results[result_key], dict):
            checks[key] = results[result_key]["pass"]
            weights[key] = weight

    if not checks:
        return {"checks": {}, "passed": 0, "total": 0, "score": 0.0, "grade": "N/A"}

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)

    score = sum(weights[k] * (1 if v else 0) for k, v in checks.items())
    max_score = sum(weights.values())
    normalized = round(score / max_score * 10, 1)

    if normalized >= 9:
        grade = "优秀"
    elif normalized >= 7:
        grade = "良好"
    elif normalized >= 5:
        grade = "一般"
    elif normalized >= 3:
        grade = "较差"
    else:
        grade = "不合格"

    return {
        "checks": checks,
        "passed": passed,
        "total": total,
        "score": normalized,
        "grade": grade,
    }


# ---------------------------------------------------------------------------
# Collect basic stats
# ---------------------------------------------------------------------------
def collect_stats(structure: dict) -> dict:
    """Count files per layer."""
    all_layer_dirs = {**structure["found_core"], **structure["found_optional"]}
    stats = {}
    for layer_name, layer_path in all_layer_dirs.items():
        if layer_path:
            count = len(list(layer_path.glob("*.md")))
        else:
            count = 0
        stats[layer_name] = count
    return stats


# ---------------------------------------------------------------------------
# Output formatters
# ---------------------------------------------------------------------------
def format_text(results: dict, stats: dict, score: dict):
    """Text output with ANSI colors."""
    print()
    print(f"{BOLD}{'=' * 40}{RESET}")
    print(f"{BOLD}  指标库验证报告{RESET}")
    print(f"{BOLD}{'=' * 40}{RESET}")

    # Basic stats
    print(f"\n  报表: {stats.get('10-报表', 0)}  "
          f"指标: {stats.get('20-指标', 0)}  "
          f"维度: {stats.get('30-维度', 0)}  "
          f"统计规则: {stats.get('40-统计规则', 0)}")
    print(f"  度量: {stats.get('50-度量与单位', 0)}  "
          f"数据来源: {stats.get('90-数据来源', 0)}  "
          f"归口管理: {stats.get('80-归口管理', 0)}")

    structure = results["structure"]
    core_count = len(structure["found_core"])
    core_total = len(CORE_LAYERS)

    # Structure
    if structure["pass"]:
        print(f"\n{GREEN}目录结构: 完整 ({core_count}/{core_total} 核心层){RESET}")
    else:
        missing = ", ".join(structure["missing_core"])
        print(f"\n{RED}目录结构: 不完整 ({core_count}/{core_total} 核心层){RESET}")
        print(f"   缺失: {missing}")

    if structure["missing_optional"]:
        missing_opt = ", ".join(structure["missing_optional"])
        print(f"   {YELLOW}可选层缺失: {missing_opt}{RESET}")

    # Naming
    if "naming" in results:
        naming = results["naming"]
        if naming["pass"]:
            print(f"{GREEN}文件命名: 全部符合规范{RESET}")
        else:
            print(f"{YELLOW}文件命名: 存在问题{RESET}")
            if naming["total_invalid"]:
                print(f"   不合规文件 ({len(naming['total_invalid'])}):")
                for fn in naming["total_invalid"][:10]:
                    print(f"     - {fn}")
                if len(naming["total_invalid"]) > 10:
                    print(f"     ... 还有 {len(naming['total_invalid']) - 10} 个")
            if naming["duplicate_numbers"]:
                print(f"   编号冲突 ({len(naming['duplicate_numbers'])}):")
                for dup in naming["duplicate_numbers"]:
                    print(f"     - {dup['layer']}: 编号 {dup['number']} 出现 {dup['count']} 次")
            if naming["gap_info"]:
                print(f"   编号断号:")
                for layer, gaps in naming["gap_info"].items():
                    gap_strs = [str(g) for g in gaps[:5]]
                    suffix = f" ... 共{len(gaps)}个" if len(gaps) > 5 else ""
                    print(f"     - {layer}: {', '.join(gap_strs)}{suffix}")

    # Links
    if "links" in results:
        links = results["links"]
        rate = links["match_rate"]
        if links["pass"]:
            print(f"{GREEN}双向链接完整性: {rate}%{RESET}")
        else:
            color = GREEN if rate >= 90 else YELLOW if rate >= 70 else RED
            print(f"{color}双向链接完整性: {rate}%{RESET}")
        print(f"   前向链接总数: {links['total_forward']}  反向链接匹配: {links['matched_forward']}")
        if links["unmatched_forward"]:
            print(f"   未匹配链接 ({len(links['unmatched_forward'])}):")
            for item in links["unmatched_forward"][:15]:
                print(f"     - {item['source']} 引用了 [[{item['target']}]] 但未找到反向引用")
            if len(links["unmatched_forward"]) > 15:
                print(f"     ... 还有 {len(links['unmatched_forward']) - 15} 处")

    # Orphans
    if "orphans" in results:
        orphans = results["orphans"]
        if orphans["pass"]:
            print(f"{GREEN}孤立节点: 无{RESET}")
        else:
            print(f"{YELLOW}孤立节点:{RESET}")
            if orphans["orphan_indicators"]:
                items = ", ".join(orphans["orphan_indicators"][:5])
                suffix = f" ... 共{len(orphans['orphan_indicators'])}个" if len(orphans["orphan_indicators"]) > 5 else ""
                print(f"   孤立指标: {items}{suffix}")
            if orphans["orphan_dimensions"]:
                items = ", ".join(orphans["orphan_dimensions"][:5])
                suffix = f" ... 共{len(orphans['orphan_dimensions'])}个" if len(orphans["orphan_dimensions"]) > 5 else ""
                print(f"   孤立维度: {items}{suffix}")
            if orphans["orphan_rules"]:
                items = ", ".join(orphans["orphan_rules"][:5])
                suffix = f" ... 共{len(orphans['orphan_rules'])}个" if len(orphans["orphan_rules"]) > 5 else ""
                print(f"   孤立统计规则: {items}{suffix}")
            if orphans["orphan_measures"]:
                items = ", ".join(orphans["orphan_measures"][:5])
                suffix = f" ... 共{len(orphans['orphan_measures'])}个" if len(orphans["orphan_measures"]) > 5 else ""
                print(f"   孤立度量: {items}{suffix}")
            if orphans["orphan_sources"]:
                items = ", ".join(orphans["orphan_sources"][:5])
                suffix = f" ... 共{len(orphans['orphan_sources'])}个" if len(orphans["orphan_sources"]) > 5 else ""
                print(f"   孤立数据来源: {items}{suffix}")

    # Template
    if "template" in results:
        template = results["template"]
        if template["pass"]:
            print(f"{GREEN}模板合规度: {template['compliance_rate']}%{RESET}")
        else:
            color = GREEN if template["compliance_rate"] >= 90 else YELLOW if template["compliance_rate"] >= 70 else RED
            print(f"{color}模板合规度: {template['compliance_rate']}%{RESET}")
            if template["missing_sections"]:
                print(f"   缺失章节 ({len(template['missing_sections'])}):")
                # Group by file
                by_file = defaultdict(list)
                for item in template["missing_sections"]:
                    by_file[item["file"]].append(item["missing"])
                for fn, sections in list(by_file.items())[:10]:
                    print(f"     - {fn}: 缺少「{'、'.join(sections)}」章节")
                if len(by_file) > 10:
                    print(f"     ... 还有 {len(by_file) - 10} 个文件")

    # Arrows
    if "arrows" in results:
        arrows = results["arrows"]
        if arrows["pass"]:
            print(f"{GREEN}箭头一致性: {arrows['correct_rate']}%{RESET}")
        else:
            color = GREEN if arrows["correct_rate"] >= 95 else YELLOW if arrows["correct_rate"] >= 80 else RED
            print(f"{color}箭头一致性: {arrows['correct_rate']}%{RESET}")
            if arrows["ascii_violations"]:
                print(f"   发现 {len(arrows['ascii_violations'])} 处使用 -> 而非 ->")
                for item in arrows["ascii_violations"][:10]:
                    print(f"     - {item['file']}:{item['line']}  {item['content']}")
                if len(arrows["ascii_violations"]) > 10:
                    print(f"     ... 还有 {len(arrows['ascii_violations']) - 10} 处")

    # Overall score
    print()
    if score["score"] >= 9:
        grade_color = GREEN
    elif score["score"] >= 7:
        grade_color = CYAN
    elif score["score"] >= 5:
        grade_color = YELLOW
    else:
        grade_color = RED
    print(f"{grade_color}{BOLD}总体评估: {score['grade']} ({score['score']}/10){RESET}")
    print(f"   通过检查: {score['passed']}/{score['total']}")
    checks_detail = []
    labels = {
        "structure": "目录结构",
        "naming": "文件命名",
        "links": "双向链接",
        "orphans": "孤立节点",
        "template": "模板合规",
        "arrows": "箭头一致性",
    }
    for k, v in score["checks"].items():
        checks_detail.append(f"{labels[k]}:{'PASS' if v else 'FAIL'}")
    print(f"   {'  '.join(checks_detail)}")
    print()


def format_json_output(results: dict, stats: dict, score: dict):
    """JSON output."""
    output = {
        "stats": stats,
        "structure": {
            "pass": results["structure"]["pass"],
            "found_core": list(results["structure"]["found_core"].keys()),
            "missing_core": results["structure"]["missing_core"],
            "found_optional": list(results["structure"]["found_optional"].keys()),
            "missing_optional": results["structure"]["missing_optional"],
        },
    }
    if "naming" in results:
        n = results["naming"]
        output["naming"] = {
            "pass": n["pass"],
            "total_files": n["total_files"],
            "total_valid": n["total_valid"],
            "total_invalid_count": len(n["total_invalid"]),
            "total_invalid": n["total_invalid"],
            "duplicate_numbers": n["duplicate_numbers"],
            "gap_info": {k: [str(g) for g in v] for k, v in n["gap_info"].items()},
        }
    if "links" in results:
        l = results["links"]
        output["links"] = {
            "pass": l["pass"],
            "total_forward": l["total_forward"],
            "matched_forward": l["matched_forward"],
            "match_rate": l["match_rate"],
            "unmatched_forward": l["unmatched_forward"],
        }
    if "orphans" in results:
        o = results["orphans"]
        output["orphans"] = {
            "pass": o["pass"],
            "total_orphans": o["total_orphans"],
            "orphan_indicators": o["orphan_indicators"],
            "orphan_dimensions": o["orphan_dimensions"],
            "orphan_rules": o["orphan_rules"],
            "orphan_measures": o["orphan_measures"],
            "orphan_sources": o["orphan_sources"],
        }
    if "template" in results:
        t = results["template"]
        output["template"] = {
            "pass": t["pass"],
            "total_checked": t["total_checked"],
            "total_compliant": t["total_compliant"],
            "compliance_rate": t["compliance_rate"],
            "missing_sections": t["missing_sections"],
        }
    if "arrows" in results:
        a = results["arrows"]
        output["arrows"] = {
            "pass": a["pass"],
            "total_files": a["total_files"],
            "unicode_arrows": a["unicode_arrows"],
            "violation_count": len(a["ascii_violations"]),
            "correct_rate": a["correct_rate"],
            "violations": a["ascii_violations"],
        }
    output["score"] = score
    print(json.dumps(output, indent=2, ensure_ascii=False))


def format_markdown_output(results: dict, stats: dict, score: dict):
    """Markdown output."""
    print("# 指标库验证报告")
    print()

    # Stats
    print("## 基本统计")
    print()
    print("| 层 | 文件数 |")
    print("|---|--------|")
    for layer, count in stats.items():
        print(f"| {layer} | {count} |")
    print()

    # Structure
    structure = results["structure"]
    status = "PASS" if structure["pass"] else "FAIL"
    print(f"## 目录结构: {status}")
    print()
    core_count = len(structure["found_core"])
    print(f"- 核心层: {core_count}/{len(CORE_LAYERS)}")
    if structure["missing_core"]:
        print(f"- 缺失核心层: {', '.join(structure['missing_core'])}")
    if structure["found_optional"]:
        print(f"- 可选层已存在: {', '.join(structure['found_optional'].keys())}")
    if structure["missing_optional"]:
        print(f"- 可选层缺失: {', '.join(structure['missing_optional'])}")
    print()

    # Naming
    if "naming" in results:
        naming = results["naming"]
        status = "PASS" if naming["pass"] else "FAIL"
        print(f"## 文件命名: {status}")
        print()
        print(f"- 总文件数: {naming['total_files']}")
        print(f"- 合规: {naming['total_valid']}")
        print(f"- 不合规: {len(naming['total_invalid'])}")
        if naming["duplicate_numbers"]:
            print(f"- 编号冲突: {len(naming['duplicate_numbers'])}")
        if naming["gap_info"]:
            for layer, gaps in naming["gap_info"].items():
                print(f"- {layer} 断号: {len(gaps)} 个")
        if naming["total_invalid"]:
            print()
            print("### 不合规文件")
            print()
            for fn in naming["total_invalid"]:
                print(f"- `{fn}`")
        print()

    # Links
    if "links" in results:
        links = results["links"]
        status = "PASS" if links["pass"] else "FAIL"
        print(f"## 双向链接完整性 ({links['match_rate']}%): {status}")
        print()
        print(f"- 前向链接总数: {links['total_forward']}")
        print(f"- 反向链接匹配: {links['matched_forward']}")
        if links["unmatched_forward"]:
            print(f"- 未匹配链接: {len(links['unmatched_forward'])}")
            print()
            print("### 未匹配链接")
            print()
            for item in links["unmatched_forward"]:
                print(f"- `{item['source']}` -> `[[{item['target']}]]` (section: {item['section']})")
        print()

    # Orphans
    if "orphans" in results:
        orphans = results["orphans"]
        status = "PASS" if orphans["pass"] else "FAIL"
        print(f"## 孤立节点: {status}")
        print()
        if orphans["orphan_indicators"]:
            print(f"- 孤立指标 ({len(orphans['orphan_indicators'])}): {', '.join(orphans['orphan_indicators'][:10])}")
        if orphans["orphan_dimensions"]:
            print(f"- 孤立维度 ({len(orphans['orphan_dimensions'])}): {', '.join(orphans['orphan_dimensions'])}")
        if orphans["orphan_rules"]:
            print(f"- 孤立统计规则 ({len(orphans['orphan_rules'])}): {', '.join(orphans['orphan_rules'])}")
        if orphans["orphan_measures"]:
            print(f"- 孤立度量 ({len(orphans['orphan_measures'])}): {', '.join(orphans['orphan_measures'])}")
        if orphans["orphan_sources"]:
            print(f"- 孤立数据来源 ({len(orphans['orphan_sources'])}): {', '.join(orphans['orphan_sources'])}")
        if orphans["total_orphans"] == 0:
            print("- 无孤立节点")
        print()

    # Template
    if "template" in results:
        template = results["template"]
        status = "PASS" if template["pass"] else "FAIL"
        print(f"## 模板合规度 ({template['compliance_rate']}%): {status}")
        print()
        print(f"- 检查文件数: {template['total_checked']}")
        print(f"- 合规文件数: {template['total_compliant']}")
        if template["missing_sections"]:
            print(f"- 缺失章节: {len(template['missing_sections'])} 处")
            print()
            print("### 缺失章节详情")
            print()
            print("| 文件 | 缺失章节 |")
            print("|------|----------|")
            for item in template["missing_sections"]:
                print(f"| `{item['file']}` | {item['missing']} |")
        print()

    # Arrows
    if "arrows" in results:
        arrows = results["arrows"]
        status = "PASS" if arrows["pass"] else "FAIL"
        print(f"## 箭头一致性 ({arrows['correct_rate']}%): {status}")
        print()
        print(f"- Unicode 箭头: {arrows['unicode_arrows']}")
        print(f"- ASCII 箭头违规: {len(arrows['ascii_violations'])}")
        if arrows["ascii_violations"]:
            print()
            print("### ASCII 箭头违规")
            print()
            print("| 文件 | 行号 | 内容 |")
            print("|------|------|------|")
            for item in arrows["ascii_violations"]:
                print(f"| `{item['file']}` | {item['line']} | `{item['content']}` |")
        print()

    # Score
    labels = {
        "structure": "目录结构",
        "naming": "文件命名",
        "links": "双向链接",
        "orphans": "孤立节点",
        "template": "模板合规",
        "arrows": "箭头一致性",
    }
    print(f"## 总体评估: {score['grade']} ({score['score']}/10)")
    print()
    print("| 检查项 | 结果 |")
    print("|--------|------|")
    for k, v in score["checks"].items():
        icon = "PASS" if v else "FAIL"
        print(f"| {labels[k]} | {icon} |")
    print(f"| **通过** | **{score['passed']}/{score['total']}** |")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def run_validation(root: Path, sections: list) -> dict:
    """Run selected validation checks."""
    structure = check_structure(root)

    results = {}
    if "structure" in sections or "all" in sections:
        results["structure"] = structure
    else:
        results["structure"] = structure

    stats = collect_stats(structure)
    results["_stats"] = stats

    if "naming" in sections or "all" in sections:
        results["naming"] = check_naming(structure)

    if "links" in sections or "all" in sections:
        results["links"] = check_links(root, structure)

    if "orphans" in sections or "all" in sections:
        if "links" not in results:
            results["links"] = check_links(root, structure)
        results["orphans"] = check_orphans(root, structure, results["links"])

    if "template" in sections or "all" in sections:
        results["template"] = check_template(root, structure)

    if "arrows" in sections or "all" in sections:
        results["arrows"] = check_arrows(root, structure)

    results["_score"] = compute_score(results)
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Validate structural integrity of a metrics/indicator knowledge base.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Run all checks (default)
  python metrics_validator.py /path/to/metrics-kb

  # JSON output for programmatic use
  python metrics_validator.py --format json /path/to/metrics-kb

  # Markdown report
  python metrics_validator.py --format markdown /path/to/metrics-kb

  # Only check link integrity
  python metrics_validator.py --section links /path/to/metrics-kb

  # Check structure and template compliance
  python metrics_validator.py --section structure --section template /path/to/metrics-kb

Supported sections:
  structure  - Directory structure check
  naming     - File naming convention check
  links      - Bidirectional link integrity
  orphans    - Orphan node detection
  template   - Template section compliance
  arrows     - Arrow notation consistency
  all        - All checks (default)
""",
    )
    parser.add_argument(
        "kb_path",
        help="Path to the metrics knowledge base root directory",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--section",
        choices=["structure", "naming", "links", "orphans", "template", "arrows", "all"],
        action="append",
        default=[],
        help="Section to check (can specify multiple, default: all)",
    )

    args = parser.parse_args()

    root = Path(args.kb_path).resolve()
    if not root.is_dir():
        _err(f"Not a directory: {root}")
        sys.exit(1)

    sections = args.section if args.section else ["all"]

    _info(f"Root: {root}")
    _info(f"Sections: {', '.join(sections)}")

    results = run_validation(root, sections)

    stats = results.pop("_stats")
    score = results.pop("_score")

    if args.format == "json":
        format_json_output(results, stats, score)
    elif args.format == "markdown":
        format_markdown_output(results, stats, score)
    else:
        format_text(results, stats, score)


if __name__ == "__main__":
    main()
