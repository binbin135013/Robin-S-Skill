#!/bin/bash
# install.sh - 安装 Skills 到 Trae 或 Claude Code
# 用法: ./install.sh [--target trae|claude|all] [--uninstall] [--help]

set -e

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 获取脚本所在目录
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

# 确定目标目录
if [ -n "$HOME" ]; then
    TRAE_RULES="$HOME/.trae/rules"
    CLAUDE_SKILLS="$HOME/.claude/skills"
else
    echo "错误: 无法确定 HOME 目录"
    exit 1
fi

# 默认安装到 Trae
TARGET="trae"

# 解析参数
while [[ $# -gt 0 ]]; do
    case "$1" in
        --target)
            case "$2" in
                trae|claude|all) TARGET="$2"; shift 2 ;;
                *) echo "错误: --target 需要 trae|claude|all"; exit 1 ;;
            esac
            ;;
        --uninstall|-u) ACTION="uninstall"; shift ;;
        --help|-h) ACTION="help"; shift ;;
        *) echo "未知参数: $1"; ACTION="help"; shift ;;
    esac
done

ACTION="${ACTION:-install}"

# ============ 安装函数 ============

install_to_trae() {
    echo "=== 安装 Skills 到 Trae ==="
    echo "目标目录: $TRAE_RULES"
    echo ""

    mkdir -p "$TRAE_RULES"

    installed=0
    for skill_dir in "$REPO_DIR"/*/; do
        [ ! -f "$skill_dir/SKILL.md" ] && continue
        skill_name=$(basename "$skill_dir")

        if [ -f "$TRAE_RULES/$skill_name.md" ]; then
            echo -e "${YELLOW}[更新]${NC} $skill_name.md"
        else
            echo -e "${GREEN}[安装]${NC} $skill_name.md"
        fi

        cp "$skill_dir/SKILL.md" "$TRAE_RULES/$skill_name.md"
        installed=$((installed + 1))
    done

    echo ""
    if [ $installed -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已安装 $installed 个 skill(s) 到 Trae"
        echo ""
        echo "在 Trae 中打开项目，AI 助手会自动加载这些规则"
    else
        echo "未找到可安装的 skill（目录中需要有 SKILL.md 文件）"
    fi
}

install_to_claude() {
    echo "=== 安装 Skills 到 Claude Code ==="
    echo "目标目录: $CLAUDE_SKILLS"
    echo ""

    mkdir -p "$CLAUDE_SKILLS"

    installed=0
    for skill_dir in "$REPO_DIR"/*/; do
        [ ! -f "$skill_dir/SKILL.md" ] && continue
        skill_name=$(basename "$skill_dir")

        if [ -d "$CLAUDE_SKILLS/$skill_name" ]; then
            echo -e "${YELLOW}[更新]${NC} $skill_name (已存在，覆盖更新)"
        else
            echo -e "${GREEN}[安装]${NC} $skill_name"
        fi

        cp -r "$skill_dir" "$CLAUDE_SKILLS/"
        installed=$((installed + 1))
    done

    echo ""
    if [ $installed -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已安装 $installed 个 skill(s) 到 Claude Code"
        echo ""
        echo "在 Claude Code 中使用 /oh-my-claudecode:<skill-name> 调用"
    else
        echo "未找到可安装的 skill（目录中需要有 SKILL.md 文件）"
    fi
}

install_all() {
    echo "=== 安装 Skills 到 Trae + Claude Code ==="
    echo ""
    install_to_trae
    echo ""
    install_to_claude
}

# ============ 卸载函数 ============

uninstall_from_trae() {
    echo "=== 从 Trae 卸载 Skills ==="
    echo ""

    uninstalled=0
    for skill_dir in "$REPO_DIR"/*/; do
        [ ! -f "$skill_dir/SKILL.md" ] && continue
        skill_name=$(basename "$skill_dir")

        if [ -f "$TRAE_RULES/$skill_name.md" ]; then
            rm "$TRAE_RULES/$skill_name.md"
            echo -e "${RED}[卸载]${NC} $skill_name.md"
            uninstalled=$((uninstalled + 1))
        else
            echo "[跳过] $skill_name (未安装)"
        fi
    done

    echo ""
    if [ $uninstalled -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已卸载 $uninstalled 个 skill(s) 从 Trae"
    else
        echo "没有已安装的 skill 需要卸载"
    fi
}

uninstall_from_claude() {
    echo "=== 从 Claude Code 卸载 Skills ==="
    echo ""

    uninstalled=0
    for skill_dir in "$REPO_DIR"/*/; do
        [ ! -f "$skill_dir/SKILL.md" ] && continue
        skill_name=$(basename "$skill_dir")

        if [ -d "$CLAUDE_SKILLS/$skill_name" ]; then
            rm -rf "$CLAUDE_SKILLS/$skill_name"
            echo -e "${RED}[卸载]${NC} $skill_name"
            uninstalled=$((uninstalled + 1))
        else
            echo "[跳过] $skill_name (未安装)"
        fi
    done

    echo ""
    if [ $uninstalled -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已卸载 $uninstalled 个 skill(s) 从 Claude Code"
    else
        echo "没有已安装的 skill 需要卸载"
    fi
}

uninstall_all() {
    uninstall_from_trae
    echo ""
    uninstall_from_claude
}

# ============ 帮助 ============

show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "  (无参数)                 安装所有 skills 到 Trae (默认)"
    echo "  --target trae            安装到 Trae (~/.trae/rules/)"
    echo "  --target claude          安装到 Claude Code (~/.claude/skills/)"
    echo "  --target all             安装到 Trae + Claude Code"
    echo "  --uninstall              卸载所有 skills (默认从 Trae 卸载)"
    echo "  --uninstall --target claude  从 Claude Code 卸载"
    echo "  --help                   显示帮助"
}

# ============ 主逻辑 ============

case "$ACTION" in
    install)
        case "$TARGET" in
            trae)   install_to_trae ;;
            claude) install_to_claude ;;
            all)    install_all ;;
        esac
        ;;
    uninstall)
        case "$TARGET" in
            trae)   uninstall_from_trae ;;
            claude) uninstall_from_claude ;;
            all)    uninstall_all ;;
        esac
        ;;
    help)
        show_help
        ;;
esac
