#!/usr/bin/env python3
"""Validate Obsidian Canvas (.canvas) files in a policy/metrics knowledge base.

Checks JSON syntax, node integrity, edge references, file path validity,
layout consistency, and reports statistics.

Usage:
    python canvas_validator.py /path/to/kb
    python canvas_validator.py /path/to/kb --canvas /path/to/specific.canvas
    python canvas_validator.py /path/to/kb --fix --format markdown
"""

import argparse
import json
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
    print(f"  {GREEN}\u2705 {msg}{RESET}")


def _info(msg):
    print(f"  {CYAN}{msg}{RESET}")


def _warn(msg):
    print(f"  {YELLOW}\u26a0\ufe0f {msg}{RESET}")


def _err(msg):
    print(f"  {RED}\u274c {msg}{RESET}")


# ---------------------------------------------------------------------------
# Canvas file discovery
# ---------------------------------------------------------------------------
def find_canvas_files(root: Path) -> list:
    """Find all .canvas files under root, excluding .obsidian directory."""
    files = []
    for fp in root.rglob("*.canvas"):
        if ".obsidian" in fp.parts:
            continue
        files.append(fp)
    return sorted(files)


# ---------------------------------------------------------------------------
# Single canvas validation
# ---------------------------------------------------------------------------
def validate_canvas(canvas_path: Path, root: Path) -> dict:
    """Run all validation checks on a single .canvas file.

    Returns a result dict with all findings.
    """
    try:
        rel = canvas_path.relative_to(root)
    except ValueError:
        rel = canvas_path
    result = {
        "file": str(rel),
        "absolute_path": str(canvas_path),
        "json_ok": False,
        "json_error": None,
        "nodes": [],
        "edges": [],
        "node_stats": {"file": 0, "text": 0, "group": 0, "other": 0},
        "edge_count": 0,
        "coverage": {"width": 0, "height": 0},
        "errors": [],
        "warnings": [],
        "info": [],
    }

    # --- 1. JSON syntax ---
    try:
        data = json.loads(canvas_path.read_text(encoding="utf-8"))
        result["json_ok"] = True
    except json.JSONDecodeError as e:
        result["json_error"] = f"第 {e.lineno} 行, 列 {e.colno}: {e.msg}"
        result["errors"].append(f"JSON语法错误: {result['json_error']}")
        return result
    except OSError as e:
        result["json_error"] = str(e)
        result["errors"].append(f"无法读取文件: {e}")
        return result

    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    result["nodes"] = nodes
    result["edges"] = edges
    result["edge_count"] = len(edges)

    # Build node id set (track duplicates)
    node_ids = {}
    node_id_set = set()
    for node in nodes:
        nid = node.get("id", "")
        if nid in node_id_set:
            result["warnings"].append(f"重复节点ID: \"{nid}\"")
        node_id_set.add(nid)
        node_ids[nid] = node

    # --- 2. Node integrity ---
    required_fields = ["id", "type", "x", "y", "width", "height"]
    for node in nodes:
        nid = node.get("id", "<无ID>")
        ntype = node.get("type", "<无类型>")
        missing = [f for f in required_fields if f not in node]

        if missing:
            result["errors"].append(
                f"节点 \"{nid}\": 缺少必填字段 {', '.join(missing)}"
            )
            continue

        if ntype not in ("file", "text", "group", "link"):
            result["node_stats"]["other"] += 1

        # File node: must have "file" field
        if ntype == "file":
            result["node_stats"]["file"] += 1
            if "file" not in node or not node["file"]:
                result["errors"].append(
                    f"文件节点 \"{nid}\": 缺少 file 字段"
                )

        # Text node: must have "text" field
        elif ntype == "text":
            result["node_stats"]["text"] += 1
            if "text" not in node:
                result["errors"].append(
                    f"文本节点 \"{nid}\": 缺少 text 字段"
                )

        # Group node: should have "label"
        elif ntype == "group":
            result["node_stats"]["group"] += 1
            if "label" not in node or not node.get("label"):
                result["warnings"].append(
                    f"分组节点 \"{nid}\": 缺少 label 字段"
                )

        # Link node
        elif ntype == "link":
            result["node_stats"]["other"] += 1

        # Zero or negative dimensions
        w = node.get("width", 0)
        h = node.get("height", 0)
        if isinstance(w, (int, float)) and w <= 0:
            result["warnings"].append(
                f"节点 \"{nid}\": 宽度为零或负值 ({w})"
            )
        if isinstance(h, (int, float)) and h <= 0:
            result["warnings"].append(
                f"节点 \"{nid}\": 高度为零或负值 ({h})"
            )

    # --- 3. Edge reference integrity ---
    for edge in edges:
        eid = edge.get("id", "<无ID>")
        missing_edge_fields = []
        if "id" not in edge:
            missing_edge_fields.append("id")
        if "fromNode" not in edge:
            missing_edge_fields.append("fromNode")
        if "toNode" not in edge:
            missing_edge_fields.append("toNode")

        if missing_edge_fields:
            result["errors"].append(
                f"边 \"{eid}\": 缺少必填字段 {', '.join(missing_edge_fields)}"
            )
            continue

        from_id = edge["fromNode"]
        to_id = edge["toNode"]

        if from_id not in node_id_set:
            result["errors"].append(
                f"边 \"{eid}\": fromNode \"{from_id}\" 不存在"
            )
        if to_id not in node_id_set:
            result["errors"].append(
                f"边 \"{eid}\": toNode \"{to_id}\" 不存在"
            )

    # --- 4. File path validation ---
    canvas_dir = canvas_path.parent
    for node in nodes:
        if node.get("type") != "file":
            continue
        file_ref = node.get("file", "")
        if not file_ref:
            continue
        # Resolve relative to canvas file directory
        target = canvas_dir / file_ref
        if not target.exists():
            result["errors"].append(
                f"节点 \"{node.get('id', '?')}\": "
                f"引用 \"{file_ref}\" 文件不存在"
            )

    # --- 5. Layout consistency ---
    # Coverage area
    if nodes:
        min_x = min(n.get("x", 0) for n in nodes if isinstance(n.get("x"), (int, float)))
        min_y = min(n.get("y", 0) for n in nodes if isinstance(n.get("y"), (int, float)))
        max_x = max(
            n.get("x", 0) + n.get("width", 0)
            for n in nodes
            if isinstance(n.get("x"), (int, float)) and isinstance(n.get("width"), (int, float))
        )
        max_y = max(
            n.get("y", 0) + n.get("height", 0)
            for n in nodes
            if isinstance(n.get("y"), (int, float)) and isinstance(n.get("height"), (int, float))
        )
        result["coverage"]["width"] = int(max_x - min_x)
        result["coverage"]["height"] = int(max_y - min_y)

    # Overlapping nodes (warning only, skip groups)
    non_group = [
        n for n in nodes
        if n.get("type") != "group"
        and isinstance(n.get("x"), (int, float))
        and isinstance(n.get("y"), (int, float))
        and isinstance(n.get("width"), (int, float))
        and isinstance(n.get("height"), (int, float))
    ]
    for i in range(len(non_group)):
        for j in range(i + 1, len(non_group)):
            a, b = non_group[i], non_group[j]
            if (
                a["x"] < b["x"] + b["width"]
                and a["x"] + a["width"] > b["x"]
                and a["y"] < b["y"] + b["height"]
                and a["y"] + a["height"] > b["y"]
            ):
                result["warnings"].append(
                    f"节点重叠: \"{a.get('id')}\" 与 \"{b.get('id')}\""
                )

    # Group containment check
    groups = [
        n for n in nodes
        if n.get("type") == "group"
        and isinstance(n.get("x"), (int, float))
        and isinstance(n.get("y"), (int, float))
        and isinstance(n.get("width"), (int, float))
        and isinstance(n.get("height"), (int, float))
    ]
    for g in groups:
        gid = g.get("id", "?")
        label = g.get("label", gid)
        gx, gy = g["x"], g["y"]
        gw, gh = g["width"], g["height"]
        # A group in Obsidian typically has an internal padding ~20px
        # and the label area takes ~30px at top. We check if any other
        # node falls within the group's bounding box.
        has_child = False
        for n in nodes:
            if n is g:
                continue
            if n.get("type") == "group":
                continue
            if not isinstance(n.get("x"), (int, float)):
                continue
            if not isinstance(n.get("y"), (int, float)):
                continue
            if (
                gx + 20 <= n["x"]
                and n["x"] + n.get("width", 0) <= gx + gw - 20
                and gy + 50 <= n["y"]
                and n["y"] + n.get("height", 0) <= gy + gh - 20
            ):
                has_child = True
                break
        if not has_child:
            result["warnings"].append(
                f"分组 \"{label}\": 无子节点落入其边界内"
            )

    return result


# ---------------------------------------------------------------------------
# Auto-fix
# ---------------------------------------------------------------------------
def fix_canvas(canvas_path: Path, result: dict) -> int:
    """Attempt to auto-fix common issues. Returns number of fixes applied."""
    if not result["json_ok"]:
        return 0

    try:
        data = json.loads(canvas_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return 0

    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    fixes = 0

    # Build valid node id set
    node_ids = set()
    seen_ids = set()
    for node in nodes:
        nid = node.get("id")
        if not nid:
            continue
        if nid in seen_ids:
            # Remove duplicate node
            nodes.remove(node)
            fixes += 1
            continue
        seen_ids.add(nid)
        node_ids.add(nid)

    # Remove dangling edges
    valid_edges = []
    for edge in edges:
        from_id = edge.get("fromNode")
        to_id = edge.get("toNode")
        if from_id not in node_ids or to_id not in node_ids:
            fixes += 1
            continue
        valid_edges.append(edge)

    if fixes > 0:
        data["nodes"] = nodes
        data["edges"] = valid_edges
        canvas_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    return fixes


# ---------------------------------------------------------------------------
# Output formatters
# ---------------------------------------------------------------------------
def format_text(all_results: list):
    """Text-mode output with Chinese labels and emoji."""
    total = len(all_results)
    passed = 0
    warned = 0
    failed = 0
    total_broken_files = 0
    total_empty_groups = 0
    total_dangling_edges = 0

    for r in all_results:
        has_error = len(r["errors"]) > 0
        has_warn = len(r["warnings"]) > 0
        if has_error:
            failed += 1
        elif has_warn:
            warned += 1
        else:
            passed += 1
        total_broken_files += sum(
            1 for e in r["errors"] if "文件不存在" in e
        )
        total_empty_groups += sum(
            1 for w in r["warnings"] if "无子节点" in w
        )
        total_dangling_edges += sum(
            1 for e in r["errors"] if "不存在" in e and ("fromNode" in e or "toNode" in e)
        )

    print()
    print(f"\u2550" * 39)
    print(f"  {BOLD}Canvas \u9a8c\u8bc1\u62a5\u544a{RESET}")
    print(f"\u2550" * 39)
    print()
    print(f"  \U0001f4c2 \u626b\u63cf\u7ed3\u679c: \u53d1\u73b0 {total} \u4e2a .canvas \u6587\u4ef6")
    print()

    for r in all_results:
        fname = r["file"]
        print(f"\u2500" * 38)
        print(f"  \U0001f4c4 {fname}")
        print(f"\u2500" * 38)
        print()

        # JSON syntax
        if r["json_ok"]:
            _ok("JSON\u8bed\u6cd5: \u6b63\u786e")
        else:
            _err(f"JSON\u8bed\u6cd5: {r['json_error']}")
        print()

        # Statistics
        ns = r["node_stats"]
        _info("\U0001f4ca \u7edf\u8ba1:")
        print(
            f"     \u6587\u4ef6\u8282\u70b9: {ns['file']}  "
            f"\u6587\u672c\u8282\u70b9: {ns['text']}  "
            f"\u5206\u7ec4: {ns['group']}"
        )
        print(f"     \u8fb9: {r['edge_count']}")
        print(f"     \u8986\u76d6\u8303\u56f4: {r['coverage']['width']}x{r['coverage']['height']}")
        print()

        # Node integrity
        integrity_errors = [e for e in r["errors"] if "节点" in e and ("缺少" in e or "字段" in e)]
        if not integrity_errors and r["json_ok"]:
            _ok("节点完整性: 全部节点完整")
            print("     - 所有节点有 id, type, x, y, width, height")
            print("     - 文件节点有 file 字段")
            print("     - 文本节点有 text 字段")
        else:
            _err(f"节点完整性: {len(integrity_errors)} 个问题")
            for e in integrity_errors:
                print(f"     {RED}\u274c{RESET} {e}")
        print()

        # File path validation
        file_errors = [e for e in r["errors"] if "文件不存在" in e]
        if not file_errors:
            _ok("文件路径: 全部有效")
        else:
            _warn(f"文件路径: {len(file_errors)} 个失效")
            for e in file_errors:
                print(f"     {RED}\u274c{RESET} {e}")
        print()

        # Edge references
        edge_errors = [e for e in r["errors"] if "fromNode" in e or "toNode" in e]
        if not edge_errors:
            _ok("边引用: 全部有效")
        else:
            _err(f"边引用: {len(edge_errors)} 个问题")
            for e in edge_errors:
                print(f"     {RED}\u274c{RESET} {e}")
        print()

        # Group containment
        group_warns = [w for w in r["warnings"] if "无子节点" in w]
        if not group_warns:
            _ok("分组包含性: 全部正常")
        else:
            _warn(f"分组包含性: {len(group_warns)} 个空分组")
            for w in group_warns:
                print(f"     {YELLOW}\u26a0\ufe0f{RESET} {w}")

        # Other warnings
        other_warns = [
            w for w in r["warnings"]
            if "无子节点" not in w
        ]
        if other_warns:
            print()
            for w in other_warns:
                print(f"     {YELLOW}\u26a0\ufe0f{RESET} {w}")

        print()

    # Summary
    print(f"\u2550" * 39)
    print(f"  {BOLD}\u603b\u7ed3{RESET}")
    print(f"\u2550" * 39)
    print()
    print(
        f"  \u901a\u8fc7: {GREEN}{passed}{RESET}/{total}"
        f"  \u8b66\u544a: {YELLOW}{warned}{RESET}"
        f"  \u5931\u8d25: {RED}{failed}{RESET}"
    )
    print(f"  \u5931\u6548\u6587\u4ef6\u5f15\u7528: {total_broken_files}")
    print(f"  \u7a7a\u5206\u7ec4: {total_empty_groups}")
    print(f"  \u60ac\u7a7a\u8fb9: {total_dangling_edges}")
    print()


def format_json(all_results: list):
    """JSON output."""
    output = {
        "total_files": len(all_results),
        "results": [],
    }
    for r in all_results:
        output["results"].append({
            "file": r["file"],
            "json_ok": r["json_ok"],
            "json_error": r["json_error"],
            "node_stats": r["node_stats"],
            "edge_count": r["edge_count"],
            "coverage": r["coverage"],
            "errors": r["errors"],
            "warnings": r["warnings"],
        })
    print(json.dumps(output, indent=2, ensure_ascii=False))


def format_markdown(all_results: list):
    """Markdown output."""
    total = len(all_results)
    passed = sum(1 for r in all_results if not r["errors"] and not r["warnings"])
    warned = sum(1 for r in all_results if not r["errors"] and r["warnings"])
    failed = sum(1 for r in all_results if r["errors"])

    print("# Canvas 验证报告")
    print()
    print(f"**扫描文件数**: {total}")
    print(f"**通过**: {passed} | **警告**: {warned} | **失败**: {failed}")
    print()

    for r in all_results:
        status = "FAIL" if r["errors"] else ("WARN" if r["warnings"] else "PASS")
        print(f"## {r['file']} [{status}]")
        print()

        if not r["json_ok"]:
            print(f"- **JSON语法错误**: {r['json_error']}")
            print()
            continue

        ns = r["node_stats"]
        print(f"| 指标 | 值 |")
        print(f"|------|------|")
        print(f"| 文件节点 | {ns['file']} |")
        print(f"| 文本节点 | {ns['text']} |")
        print(f"| 分组 | {ns['group']} |")
        print(f"| 边 | {r['edge_count']} |")
        print(f"| 覆盖范围 | {r['coverage']['width']}x{r['coverage']['height']} |")
        print()

        if r["errors"]:
            print("### 错误")
            print()
            for e in r["errors"]:
                print(f"- {e}")
            print()

        if r["warnings"]:
            print("### 警告")
            print()
            for w in r["warnings"]:
                print(f"- {w}")
            print()

    # Summary
    total_broken = sum(
        sum(1 for e in r["errors"] if "文件不存在" in e)
        for r in all_results
    )
    total_empty = sum(
        sum(1 for w in r["warnings"] if "无子节点" in w)
        for r in all_results
    )
    total_dangling = sum(
        sum(1 for e in r["errors"] if ("fromNode" in e or "toNode" in e))
        for r in all_results
    )

    print("## 总结")
    print()
    print(f"| 指标 | 数量 |")
    print(f"|------|------|")
    print(f"| 通过 | {passed}/{total} |")
    print(f"| 警告 | {warned} |")
    print(f"| 失败 | {failed} |")
    print(f"| 失效文件引用 | {total_broken} |")
    print(f"| 空分组 | {total_empty} |")
    print(f"| 悬空边 | {total_dangling} |")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Validate Obsidian Canvas (.canvas) files in a knowledge base.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Scan entire KB for all .canvas files
  python canvas_validator.py /path/to/kb

  # Validate a single canvas file
  python canvas_validator.py /path/to/kb --canvas /path/to/specific.canvas

  # Auto-fix and output as Markdown
  python canvas_validator.py /path/to/kb --fix --format markdown

  # JSON output for scripting
  python canvas_validator.py /path/to/kb --format json
""",
    )
    parser.add_argument(
        "kb_path",
        help="Path to the knowledge base root directory",
    )
    parser.add_argument(
        "--canvas",
        help="Path to a specific .canvas file to validate",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Attempt to auto-fix common issues (remove dangling edges, remove duplicate nodes)",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text)",
    )

    args = parser.parse_args()

    root = Path(args.kb_path).resolve()
    if not root.is_dir():
        _err(f"不是有效的目录: {root}")
        sys.exit(1)

    # Determine which canvas files to validate
    if args.canvas:
        canvas_path = Path(args.canvas).resolve()
        if not canvas_path.exists():
            _err(f"Canvas 文件不存在: {canvas_path}")
            sys.exit(1)
        if canvas_path.suffix != ".canvas":
            _err(f"不是 .canvas 文件: {canvas_path}")
            sys.exit(1)
        canvas_files = [canvas_path]
    else:
        canvas_files = find_canvas_files(root)
        if not canvas_files:
            _err("未找到任何 .canvas 文件")
            sys.exit(1)

    # Validate each canvas
    all_results = []
    for cp in canvas_files:
        result = validate_canvas(cp, root)
        all_results.append(result)

        # Auto-fix if requested
        if args.fix and result["json_ok"]:
            fixes = fix_canvas(cp, result)
            if fixes > 0:
                # Re-validate after fix
                result = validate_canvas(cp, root)
                all_results[-1] = result

    # Output
    if args.format == "json":
        format_json(all_results)
    elif args.format == "markdown":
        format_markdown(all_results)
    else:
        format_text(all_results)

    # Exit code
    has_errors = any(len(r["errors"]) > 0 for r in all_results)
    sys.exit(1 if has_errors else 0)


if __name__ == "__main__":
    main()
