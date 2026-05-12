#!/bin/bash
# install.sh - 安装所有自定义 OMC skills
# 用法: ./install.sh [--uninstall]

set -e

# 确定 OMC skills 目录
if [ -n "$HOME" ]; then
    OMC_SKILLS="$HOME/.claude/skills"
else
    echo "错误: 无法确定 HOME 目录"
    exit 1
fi

# 获取脚本所在目录（仓库根目录）
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

install_skills() {
    echo "=== 安装自定义 OMC Skills ==="
    echo "目标目录: $OMC_SKILLS"
    echo ""

    # 确保 OMC skills 目录存在
    mkdir -p "$OMC_SKILLS"

    installed=0
    skipped=0

    # 遍历仓库中的 skill 目录
    for skill_dir in "$REPO_DIR"/*/; do
        skill_name=$(basename "$skill_dir")

        # 跳过非 skill 目录（没有 SKILL.md 的目录）
        if [ ! -f "$skill_dir/SKILL.md" ]; then
            continue
        fi

        # 安装 skill
        target="$OMC_SKILLS/$skill_name"

        if [ -d "$target" ]; then
            echo -e "${YELLOW}[更新]${NC} $skill_name (已存在，覆盖更新)"
        else
            echo -e "${GREEN}[安装]${NC} $skill_name"
        fi

        cp -r "$skill_dir" "$OMC_SKILLS/"
        installed=$((installed + 1))
    done

    echo ""
    if [ $installed -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已安装 $installed 个 skill(s)"
        echo ""
        echo "在 Claude Code 中使用 /oh-my-claudecode:<skill-name> 调用"
    else
        echo "未找到可安装的 skill（目录中需要有 SKILL.md 文件）"
    fi
}

uninstall_skills() {
    echo "=== 卸载自定义 OMC Skills ==="
    echo ""

    uninstalled=0

    for skill_dir in "$REPO_DIR"/*/; do
        skill_name=$(basename "$skill_dir")

        if [ ! -f "$skill_dir/SKILL.md" ]; then
            continue
        fi

        target="$OMC_SKILLS/$skill_name"

        if [ -d "$target" ]; then
            rm -rf "$target"
            echo -e "${RED}[卸载]${NC} $skill_name"
            uninstalled=$((uninstalled + 1))
        else
            echo "[跳过] $skill_name (未安装)"
        fi
    done

    echo ""
    if [ $uninstalled -gt 0 ]; then
        echo -e "${GREEN}完成!${NC} 已卸载 $uninstalled 个 skill(s)"
    else
        echo "没有已安装的 skill 需要卸载"
    fi
}

# 主逻辑
case "${1:-}" in
    --uninstall|-u)
        uninstall_skills
        ;;
    --help|-h)
        echo "用法: $0 [--uninstall|--help]"
        echo ""
        echo "  (无参数)     安装所有 skills"
        echo "  --uninstall  卸载所有本仓库安装的 skills"
        echo "  --help       显示帮助"
        ;;
    *)
        install_skills
        ;;
esac
