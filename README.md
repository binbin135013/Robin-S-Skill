# My Claude Code Skills

自定义 oh-my-claudecode (OMC) skills 集合，统一管理多个自定义 skills。

## 包含的 Skills

| Skill | 说明 |
|-------|------|
| [phase-gate](phase-gate/) | 阶段门禁审查 — 在需求、架构、框架、实现、上线五个关键节点自动编排 Agent 进行全面审查 |
| [obsidian-metrics-kb](obsidian-metrics-kb/) | Obsidian 指标库构建 — 从 xlsx/csv/md 文档构建 Obsidian 格式的指标知识库 |
| [obsidian-metrics-kb-audit](obsidian-metrics-kb-audit/) | Obsidian 指标库审查 — 对指标知识库进行三通道并行深度审查 |
| [obsidian-policy-kb](obsidian-policy-kb/) | 政策合规知识库构建 — 铁律驱动的政策溯源、四层架构设计、并行内容充实与Canvas可视化 |
| [kb-methodology](kb-methodology/) | 知识库建设方法论 — 四层架构设计、编号体系、踩坑预防与维护流程标准化 |
| [kb-create](kb-create/) | 通用知识库创建 — 从零到一构建任意领域知识库，支持Obsidian和思源笔记双平台，PARA/IMF/混合三种方法论 |
| [kb-inbox](kb-inbox/) | 收集箱批量消化 — 对收集箱60+篇待整理文章进行五维度评分，自动分类整合到知识库，支持双平台适配 |
| [kb-deepen](kb-deepen/) | 知识库迭代深化 — 五维诊断、批量并行深化、追问式知识缺口识别、健康度评分 |
| [readme-sync](readme-sync/) | README 同步 — 自动检测并同步项目目录结构与 README.md 文档索引 |

## 安装

### 方式一：一键安装脚本

**Mac / Linux:**
```bash
cd my-claude-skills
chmod +x install.sh
./install.sh
```

**Windows:**
```cmd
cd my-claude-skills
install.bat
```

### 方式二：手动安装

将 skill 目录复制到 OMC skills 目录：

```bash
# Mac / Linux
cp -r kb-create/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r kb-inbox/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r kb-deepen/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r kb-methodology/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r obsidian-metrics-kb/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r obsidian-metrics-kb-audit/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r obsidian-policy-kb/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r phase-gate/ ~/.claude/plugins/marketplaces/omc/skills/
cp -r readme-sync/ ~/.claude/plugins/marketplaces/omc/skills/

# Windows (PowerShell)
Copy-Item -Recurse kb-create\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse kb-inbox\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse kb-deepen\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse kb-methodology\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse obsidian-metrics-kb\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse obsidian-metrics-kb-audit\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse obsidian-policy-kb\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse phase-gate\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
Copy-Item -Recurse readme-sync\ "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\"
```

### 验证安装

在 Claude Code 中运行：
```
/oh-my-claudecode:phase-gate requirements
/oh-my-claudecode:kb-inbox analyze
/oh-my-claudecode:kb-create "AI学习" --platform obsidian --methodology para
/oh-my-claudecode:obsidian-metrics-kb
/oh-my-claudecode:obsidian-metrics-kb-audit
/oh-my-claudecode:obsidian-policy-kb
/oh-my-claudecode:kb-deepen
```

## 卸载

删除对应的 skill 目录：

```bash
# Mac / Linux
rm -rf ~/.claude/plugins/marketplaces/omc/skills/kb-create
rm -rf ~/.claude/plugins/marketplaces/omc/skills/kb-inbox
rm -rf ~/.claude/plugins/marketplaces/omc/skills/kb-deepen
rm -rf ~/.claude/plugins/marketplaces/omc/skills/obsidian-metrics-kb
rm -rf ~/.claude/plugins/marketplaces/omc/skills/obsidian-metrics-kb-audit
rm -rf ~/.claude/plugins/marketplaces/omc/skills/obsidian-policy-kb
rm -rf ~/.claude/plugins/marketplaces/omc/skills/kb-methodology
rm -rf ~/.claude/plugins/marketplaces/omc/skills/kb-deepen
rm -rf ~/.claude/plugins/marketplaces/omc/skills/readme-sync

# Windows (PowerShell)
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\kb-create"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\phase-gate"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\obsidian-metrics-kb"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\obsidian-metrics-kb-audit"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\obsidian-policy-kb"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\kb-methodology"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\kb-deepen"
Remove-Item -Recurse "$env:USERPROFILE\.claude\plugins\marketplaces\omc\skills\readme-sync"
```

## 添加新 Skill

1. 在本仓库根目录创建新的 skill 目录
2. 在目录中创建 `SKILL.md` 文件（参考 [phase-gate/SKILL.md](phase-gate/SKILL.md) 的格式）
3. 重新运行安装脚本
4. 更新本 README 的 skill 列表

## Skill 开发规范

每个 skill 目录必须包含：
- `SKILL.md` — skill 定义文件，包含 frontmatter（name, description, level）和完整指令

SKILL.md frontmatter 格式：
```yaml
---
name: skill-name
description: 一行描述
argument-hint: "<参数提示>"
level: 3
---
```

## 许可证

MIT
